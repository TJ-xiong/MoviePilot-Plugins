"""夸克网盘客户端（同步、自包含）。

参考 LitePan 的夸克驱动实现移植而来，只保留 MoviePilot 插件需要的核心能力：
登录（Cookie / 扫码）、列目录、创建目录、重命名、移动、删除、分片上传（含秒传）。

本模块不依赖 MoviePilot 宿主，只依赖标准库与 requests / qrcode，方便独立测试。
"""

import base64
import hashlib
import io
import json
import mimetypes
import os
import re
import time
import uuid
from email.utils import formatdate
from typing import Any, Callable, Dict, List, Optional, Tuple

import requests

# ---------------------------------------------------------------------------
# 常量与端点（来自 LitePan drivers/Quark_Reverse/api.py）
# ---------------------------------------------------------------------------

BASE_URL = "https://drive.quark.cn/1/clouddrive"
REFERER = "https://pan.quark.cn"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) quark-cloud-drive/2.5.20 Chrome/100.0.4896.160 "
    "Electron/18.3.5.4-b478491100 Safari/537.36 Channel/pckk_other_ch"
)

QR_LOGIN_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
)

ENDPOINTS = {
    "file_list": "/file/sort",
    "download": "/file/download",
    "create_folder": "/file",
    "upload_pre": "/file/upload/pre",
    "update_hash": "/file/update/hash",
    "upload_auth": "/file/upload/auth",
    "upload_finish": "/file/upload/finish",
    "rename": "/file/rename",
    "move": "/file/move",
    "trash": "/file/delete",
}

# 业务字段映射：插件内部字段名 -> 夸克接口字段名
FIELD_MAPPING = {
    "file_list": {"parent_id": "pdir_fid", "page": "_page", "size": "_size", "fetch_total": "_fetch_total"},
    "download": {"file_ids": "fids"},
    "create_folder": {"parent_id": "pdir_fid", "name": "file_name"},
    "rename": {"file_id": "fid", "new_name": "file_name"},
    "move": {"file_ids": "fids", "target_parent_id": "pdir_fid"},
    "trash": {"file_ids": "filelist", "action_type": "action_type"},
}

DEFAULT_PARAMS = {"pr": "ucpro", "fr": "pc"}

# CAS 扫码登录端点
CAS_GET_TOKEN = "https://uop.quark.cn/cas/ajax/getTokenForQrcodeLogin"
CAS_GET_TICKET = "https://uop.quark.cn/cas/ajax/getServiceTicketByQrcodeToken"
PAN_ACCOUNT_INFO = "https://pan.quark.cn/account/info"
QR_BASE_URL = "https://su.quark.cn/4_eMHBJ"
CLIENT_ID = "532"
CAS_STATUS_OK = 2000000
CAS_STATUS_FAIL = {50004002, 50004003, 50004004}
QR_CODE_TIMEOUT_SEC = 300

COOKIE_IGNORE_KEYS = {"_gid", "_ga", "isg", "l"}

OSS_USER_AGENT = "aliyun-sdk-js/6.6.1 Chrome 98.0.4758.80 on Windows 10 64-bit"

_ALREADY_DELETED_CODE = 23004


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _map_params(params: Dict[str, Any], operation: str) -> Dict[str, Any]:
    mapping = FIELD_MAPPING.get(operation, {})
    return {mapping.get(k, k): v for k, v in params.items()}


def _get_path(data: Any, path: str) -> Any:
    cur = data
    for key in path.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return None
    return cur


def _check_success(data: Dict[str, Any]) -> Tuple[bool, str]:
    status = data.get("status", 0)
    code = data.get("code", 0)
    message = data.get("message", "未知错误")
    if status >= 400 or code != 0:
        return False, message
    return True, ""


def _guess_mime_type(file_name: str) -> str:
    mime, _ = mimetypes.guess_type(file_name or "")
    return mime or "application/octet-stream"


def _oss_date() -> str:
    return formatdate(timeval=None, localtime=False, usegmt=True)


def _normalize_etag(etag: str) -> str:
    normalized = str(etag or "").strip().strip('"')
    return f'"{normalized}"' if normalized else ""


class QuarkError(Exception):
    """夸克接口或业务错误。"""


class QuarkClient:
    """夸克网盘同步客户端。"""

    def __init__(self, cookie: str = "", root_folder_id: str = "0", timeout: int = 30):
        self.cookie = cookie or ""
        self.root_folder_id = root_folder_id or "0"
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "User-Agent": USER_AGENT,
                "Referer": REFERER,
                "Accept": "application/json, text/plain, */*",
            }
        )
        self._apply_cookie_header()

    # ------------------------------------------------------------------
    # 认证
    # ------------------------------------------------------------------

    def _apply_cookie_header(self) -> None:
        if self.cookie:
            self._session.headers["Cookie"] = self.cookie
        else:
            self._session.headers.pop("Cookie", None)

    def set_cookie(self, cookie: str) -> None:
        self.cookie = cookie or ""
        self._apply_cookie_header()

    def _update_cookies_from_response(self, resp: requests.Response) -> bool:
        """跟踪响应 Cookie 中的 __puus/__pus，自动刷新登录态。"""
        incoming: Dict[str, str] = {}
        for name in ("__puus", "__pus"):
            if name in resp.cookies and resp.cookies.get(name):
                incoming[name] = resp.cookies.get(name)

        if not incoming:
            return False

        current: Dict[str, str] = {}
        for item in (self.cookie or "").split(";"):
            item = item.strip()
            if "=" in item:
                k, v = item.split("=", 1)
                current[k.strip()] = v.strip()

        changed = False
        for name, value in incoming.items():
            if current.get(name) != value:
                current[name] = value
                changed = True

        if changed:
            self.cookie = "; ".join(f"{k}={v}" for k, v in current.items())
            self._apply_cookie_header()
        return changed

    # ------------------------------------------------------------------
    # 通用请求
    # ------------------------------------------------------------------

    def _api_request(self, operation: str, method: str, **kwargs) -> Dict[str, Any]:
        params = dict(kwargs.pop("params", {}) or {})
        if params:
            params = _map_params(params, operation)
        params.update(DEFAULT_PARAMS)
        if operation == "rename":
            params["uc_param_str"] = ""

        url = BASE_URL + ENDPOINTS[operation]
        resp = self._session.request(method, url, params=params, timeout=self.timeout, **kwargs)

        self._update_cookies_from_response(resp)

        if resp.status_code >= 400:
            text = resp.text[:500]
            if resp.status_code == 401:
                raise QuarkError("Cookie 认证失败，请检查 Cookie 是否有效或已过期")
            if resp.status_code == 403:
                raise QuarkError("访问被拒绝，可能是 Cookie 权限不足")
            raise QuarkError(f"HTTP {resp.status_code}: {text}")

        try:
            data = resp.json()
        except Exception:
            raise QuarkError(f"API 返回非 JSON 内容: {resp.text[:200]}")

        ok, message = _check_success(data)
        if not ok:
            raise QuarkError(message)
        return data

    # ------------------------------------------------------------------
    # 连接测试
    # ------------------------------------------------------------------

    def test_connection(self) -> Tuple[bool, str]:
        if not self.cookie:
            return False, "Cookie 为空"
        try:
            self._api_request(
                "file_list",
                "GET",
                params={"pdir_fid": self.root_folder_id, "_page": 1, "_size": 1, "_fetch_total": 1},
            )
            return True, "夸克网盘连接成功"
        except Exception as exc:  # noqa: BLE001
            return False, str(exc)

    def account_info(self) -> Dict[str, Any]:
        """获取夸克账号与空间信息（兼容多种返回结构）。"""
        info = {
            "connected": False,
            "space_total": 0,
            "space_used": 0,
            "space_free": 0,
            "member_type": "",
            "nickname": "",
            "expire_time": "",
            "error": "",
        }
        if not self.cookie:
            info["error"] = "未配置 Cookie"
            return info

        # 优先：member 端点（含容量 + 会员信息）
        try:
            resp = self._session.get(
                "https://pan.quark.cn/1/clouddrive/member",
                params=dict(DEFAULT_PARAMS),
                timeout=self.timeout,
            )
            self._update_cookies_from_response(resp)
            data = resp.json()
            if resp.status_code == 200 and data.get("code") == 0:
                d = data.get("data", {}) or {}
                total = self._to_int(d.get("total_capacity") or d.get("total"))
                used = self._to_int(d.get("use_capacity") or d.get("used"))
                if total or used:
                    info["space_total"] = total
                    info["space_used"] = used
                    info["space_free"] = max(total - used, 0)
                    info["connected"] = True
                info["member_type"] = str(d.get("member_type") or d.get("memberType") or "")
                info["nickname"] = str(d.get("nickname") or d.get("user_name") or d.get("name") or "")
                info["expire_time"] = str(d.get("expire_time") or d.get("member_expire_time") or "")
        except Exception as exc:  # noqa: BLE001
            info["error"] = f"账号信息获取失败：{exc}"

        # 回退：capacity 端点
        if not info["connected"] or (info["space_total"] == 0 and info["space_used"] == 0):
            try:
                resp = self._session.get(
                    f"{BASE_URL}/capacity",
                    params=dict(DEFAULT_PARAMS),
                    timeout=self.timeout,
                )
                self._update_cookies_from_response(resp)
                data = resp.json()
                if resp.status_code == 200 and data.get("code") == 0:
                    d = data.get("data", {}) or {}
                    cap = d.get("cap_info", {}) or d
                    total = self._to_int(cap.get("total_capacity") or cap.get("total") or d.get("total"))
                    used = self._to_int(cap.get("use_capacity") or cap.get("used") or d.get("used"))
                    if total or used:
                        info["space_total"] = total
                        info["space_used"] = used
                        info["space_free"] = max(total - used, 0)
                        info["connected"] = True
            except Exception:  # noqa: BLE001
                pass

        return info

    @staticmethod
    def _to_int(value: Any) -> int:
        try:
            return int(float(value or 0))
        except (TypeError, ValueError):
            return 0

    # ------------------------------------------------------------------
    # 文件操作
    # ------------------------------------------------------------------

    def list_files(self, parent_id: str = "0") -> List[Dict[str, Any]]:
        """列出目录内容，返回 [{fid, name, is_dir, size, ...}]。"""
        api_parent_id = parent_id if parent_id != "0" else self.root_folder_id
        all_files: List[Dict[str, Any]] = []
        page = 1
        page_size = 200
        while True:
            resp = self._api_request(
                "file_list",
                "GET",
                params={
                    "pdir_fid": api_parent_id,
                    "_page": page,
                    "_size": page_size,
                    "_fetch_total": 1,
                    "fetch_all_file": "1",
                    "fetch_risk_file_name": "1",
                },
            )
            items = resp.get("data", {}).get("list", []) or []
            for item in items:
                if item.get("status") == 2:  # 已删除/回收站
                    continue
                all_files.append(
                    {
                        "fid": str(item.get("fid", "")),
                        "name": item.get("file_name", ""),
                        "is_dir": bool(item.get("dir")) or item.get("file_type") == 0,
                        "size": int(item.get("size") or 0),
                        "parent_id": str(item.get("pdir_fid") or ""),
                    }
                )
            if len(items) < page_size:
                break
            page += 1
        return all_files

    def list_folders(self, parent_id: str = "0") -> List[Dict[str, Any]]:
        return [f for f in self.list_files(parent_id) if f["is_dir"]]

    def create_folder(self, parent_id: str, name: str) -> str:
        api_parent_id = parent_id if parent_id != "0" else self.root_folder_id
        resp = self._api_request(
            "create_folder",
            "POST",
            json={
                "parent_id": api_parent_id,
                "name": name,
                "dir_init_lock": False,
                "dir_path": "",
            },
        )
        return str(resp.get("data", {}).get("fid") or "")

    def rename_file(self, file_id: str, new_name: str) -> None:
        self._api_request("rename", "POST", json={"fid": file_id, "file_name": new_name.strip()})

    def move_file(self, file_ids: List[str], target_parent_id: str) -> None:
        self._api_request(
            "move",
            "POST",
            json={
                "action_type": 1,
                "exclude_fids": [],
                "filelist": [str(i) for i in file_ids],
                "to_pdir_fid": target_parent_id,
            },
        )

    def delete_file(self, file_ids: List[str]) -> None:
        try:
            self._api_request(
                "trash",
                "POST",
                json={"filelist": [str(i) for i in file_ids], "action_type": 1},
            )
        except QuarkError as exc:
            # 文件已不存在视为删除成功
            if str(_ALREADY_DELETED_CODE) not in str(exc):
                raise

    def get_download_url(self, file_id: str) -> str:
        resp = self._api_request("download", "POST", json={"fids": [file_id]})
        items = resp.get("data") or []
        if not items:
            raise QuarkError("API 返回数据为空")
        url = items[0].get("download_url")
        if not url:
            raise QuarkError("未找到下载链接")
        return url

    # ------------------------------------------------------------------
    # 上传
    # ------------------------------------------------------------------

    @staticmethod
    def _calc_hashes(local_path: str) -> Tuple[str, str]:
        md5 = hashlib.md5()
        sha1 = hashlib.sha1()
        with open(local_path, "rb") as fp:
            for chunk in iter(lambda: fp.read(1024 * 1024), b""):
                md5.update(chunk)
                sha1.update(chunk)
        return md5.hexdigest(), sha1.hexdigest()

    @staticmethod
    def _build_object_url(upload_url: str, bucket: str, obj_key: str) -> str:
        host = str(upload_url or "").strip()
        if host.startswith("https://"):
            host = host[8:]
        elif host.startswith("http://"):
            host = host[7:]
        host = host.rstrip("/")
        key = str(obj_key or "").lstrip("/")
        return f"https://{bucket}.{host}/{key}"

    def _request_upload_auth(self, auth_info: str, auth_meta: str, task_id: str) -> str:
        resp = self._api_request(
            "upload_auth",
            "POST",
            json={"auth_info": auth_info, "auth_meta": auth_meta, "task_id": task_id},
        )
        auth_key = str(resp.get("data", {}).get("auth_key") or "").strip()
        if not auth_key:
            raise QuarkError("夸克上传未返回 auth_key")
        return auth_key

    def upload(
        self,
        local_path: str,
        parent_id: str = "0",
        file_name: str = "",
        conflict_policy: str = "overwrite",
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> Dict[str, Any]:
        """上传本地文件到夸克目录。conflict_policy: overwrite / skip / fail / rename。"""
        target_name = os.path.basename((file_name or "").strip()) or os.path.basename(local_path)
        if not target_name:
            raise QuarkError("上传文件名不能为空")
        if not local_path or not os.path.exists(local_path):
            raise QuarkError("待上传文件不存在")

        file_size = os.path.getsize(local_path)
        mime_type = _guess_mime_type(target_name)
        file_md5, file_sha1 = self._calc_hashes(local_path)

        api_parent_id = parent_id if parent_id != "0" else self.root_folder_id

        # 冲突处理
        resolved_name = self._resolve_conflict(api_parent_id, target_name, conflict_policy)
        if resolved_name is None:
            return {"skipped": True, "file_name": target_name}
        target_name = resolved_name

        if progress_callback:
            progress_callback(0, file_size, "正在准备上传")

        now_ms = int(time.time() * 1000)
        pre_resp = self._api_request(
            "upload_pre",
            "POST",
            json={
                "ccp_hash_update": True,
                "dir_name": "",
                "file_name": target_name,
                "format_type": mime_type,
                "l_created_at": now_ms,
                "l_updated_at": now_ms,
                "pdir_fid": api_parent_id,
                "size": file_size,
            },
        )
        pre_data = pre_resp.get("data", {}) or {}
        pre_metadata = pre_resp.get("metadata", {}) or {}
        task_id = str(pre_data.get("task_id") or "").strip()
        if not task_id:
            raise QuarkError("夸克上传预处理未返回 task_id")

        # 秒传：先上报 md5/sha1
        hash_resp = self._api_request(
            "update_hash",
            "POST",
            json={"md5": file_md5, "sha1": file_sha1, "task_id": task_id},
        )
        if (hash_resp.get("data", {}) or {}).get("finish"):
            if progress_callback:
                progress_callback(file_size, file_size, "秒传成功")
            return {
                "skipped": False,
                "rapid_upload": True,
                "file_id": str(hash_resp.get("data", {}).get("fid") or ""),
                "file_name": target_name,
                "size": file_size,
            }

        obj_key = str(pre_data.get("obj_key") or "").strip()
        upload_id = str(pre_data.get("upload_id") or "").strip()
        bucket = str(pre_data.get("bucket") or "").strip()
        upload_url = str(pre_data.get("upload_url") or "").strip()
        auth_info = str(pre_data.get("auth_info") or "").strip()
        callback = pre_data.get("callback") or {}
        if not (bucket and obj_key and upload_id and upload_url):
            raise QuarkError("夸克上传预处理缺少 bucket、obj_key、upload_id 或 upload_url")

        part_size = int(pre_metadata.get("part_size") or 0) or (16 * 1024 * 1024)
        upload_nums = max(1, (file_size + part_size - 1) // part_size)
        object_url = self._build_object_url(upload_url, bucket, obj_key)

        etags: List[str] = []
        oss_session = requests.Session()
        try:
            for part_number in range(1, upload_nums + 1):
                offset = (part_number - 1) * part_size
                current_size = min(part_size, file_size - offset)
                if current_size <= 0:
                    break

                date_str = _oss_date()
                auth_meta = (
                    f"PUT\n\n{mime_type}\n{date_str}\n"
                    f"x-oss-date:{date_str}\n"
                    f"x-oss-user-agent:{OSS_USER_AGENT}\n"
                    f"/{bucket}/{obj_key}?partNumber={part_number}&uploadId={upload_id}"
                )
                auth_key = self._request_upload_auth(auth_info, auth_meta, task_id)

                with open(local_path, "rb") as fp:
                    fp.seek(offset)
                    part_data = fp.read(current_size)

                resp = oss_session.put(
                    object_url,
                    params={"partNumber": str(part_number), "uploadId": upload_id},
                    data=part_data,
                    headers={
                        "Authorization": auth_key,
                        "Content-Length": str(current_size),
                        "Content-Type": mime_type,
                        "Referer": f"{REFERER}/",
                        "x-oss-date": date_str,
                        "x-oss-user-agent": OSS_USER_AGENT,
                    },
                    timeout=(60, None),
                )
                if resp.status_code != 200:
                    body = resp.text
                    if resp.status_code == 409 and "PartAlreadyExist" in body:
                        m = re.search(r"<PartEtag>(.*?)</PartEtag>", body, re.IGNORECASE | re.DOTALL)
                        etag = _normalize_etag(m.group(1) if m else "")
                        if etag:
                            etags.append(etag)
                            continue
                    raise QuarkError(f"夸克上传分片 {part_number} 失败: HTTP {resp.status_code}, {body}")

                etag = _normalize_etag(resp.headers.get("ETag") or resp.headers.get("Etag") or "")
                if not etag:
                    raise QuarkError(f"夸克上传分片 {part_number} 未返回 ETag")
                etags.append(etag)

                if progress_callback:
                    uploaded = min(file_size, part_number * part_size)
                    progress_callback(uploaded, file_size, f"正在上传分片 {part_number}/{upload_nums}")

            self._complete_upload(object_url, upload_id, bucket, obj_key, auth_info, callback, task_id, etags)
            self._api_request("upload_finish", "POST", json={"obj_key": obj_key, "task_id": task_id})
        finally:
            oss_session.close()

        if progress_callback:
            progress_callback(file_size, file_size, "上传成功")
        return {
            "skipped": False,
            "rapid_upload": False,
            "file_id": str(pre_data.get("fid") or ""),
            "file_name": target_name,
            "size": file_size,
        }

    def _resolve_conflict(self, parent_id: str, file_name: str, policy: str) -> Optional[str]:
        files = self.list_files(parent_id)
        names = {f["name"] for f in files}
        has_same = file_name in names
        if not has_same:
            return file_name

        policy = (policy or "overwrite").strip().lower()
        if policy == "skip":
            return None
        if policy == "fail":
            raise QuarkError(f"目标目录中已存在同名文件 '{file_name}'")
        if policy == "rename":
            base, ext = os.path.splitext(file_name)
            idx = 1
            while f"{base} ({idx}){ext}" in names:
                idx += 1
            return f"{base} ({idx}){ext}"
        # overwrite：删除同名文件后重传
        same = [f for f in files if f["name"] == file_name and not f["is_dir"]]
        if same:
            self.delete_file([f["fid"] for f in same])
        return file_name

    def _complete_upload(
        self,
        object_url: str,
        upload_id: str,
        bucket: str,
        obj_key: str,
        auth_info: str,
        callback: Dict[str, Any],
        task_id: str,
        etags: List[str],
    ) -> None:
        parts = ['<?xml version="1.0" encoding="UTF-8"?>', "<CompleteMultipartUpload>"]
        for index, etag in enumerate(etags, start=1):
            parts.append("<Part>")
            parts.append(f"<PartNumber>{index}</PartNumber>")
            parts.append(f"<ETag>{etag}</ETag>")
            parts.append("</Part>")
        parts.append("</CompleteMultipartUpload>")
        body = "\n".join(parts)

        content_md5 = base64.b64encode(hashlib.md5(body.encode("utf-8")).digest()).decode("utf-8")
        callback_b64 = base64.b64encode(json.dumps(callback, ensure_ascii=False).encode("utf-8")).decode("utf-8")
        date_str = _oss_date()
        auth_meta = (
            f"POST\n{content_md5}\napplication/xml\n{date_str}\n"
            f"x-oss-callback:{callback_b64}\n"
            f"x-oss-date:{date_str}\n"
            f"x-oss-user-agent:{OSS_USER_AGENT}\n"
            f"/{bucket}/{obj_key}?uploadId={upload_id}"
        )
        auth_key = self._request_upload_auth(auth_info, auth_meta, task_id)

        resp = requests.post(
            object_url,
            params={"uploadId": upload_id},
            data=body.encode("utf-8"),
            headers={
                "Authorization": auth_key,
                "Content-MD5": content_md5,
                "Content-Type": "application/xml",
                "Referer": f"{REFERER}/",
                "x-oss-callback": callback_b64,
                "x-oss-date": date_str,
                "x-oss-user-agent": OSS_USER_AGENT,
            },
            timeout=(60, None),
        )
        if resp.status_code != 200:
            raise QuarkError(f"夸克完成分片上传失败: HTTP {resp.status_code}, {resp.text}")


# ---------------------------------------------------------------------------
# 扫码登录
# ---------------------------------------------------------------------------

class QuarkQrLogin:
    """夸克 CAS 扫码登录（同步，进程内状态）。"""

    def __init__(self):
        self._states: Dict[str, Dict[str, Any]] = {}

    def _gc(self) -> None:
        now = time.time()
        for sid in [s for s, st in self._states.items() if now - st["created_at"] > 360]:
            self._states.pop(sid, None)

    @staticmethod
    def _make_qr_image(qr_url: str) -> str:
        try:
            import qrcode
            from qrcode.image.svg import SvgImage
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("缺少依赖 qrcode，请安装 'qrcode'") from exc
        img = qrcode.make(qr_url, box_size=8, border=2, image_factory=SvgImage)
        buf = io.BytesIO()
        img.save(buf)
        svg = buf.getvalue().decode("utf-8")
        return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()

    @staticmethod
    def _cookies_to_string(session: requests.Session) -> str:
        grouped: Dict[str, str] = {}
        for cookie in session.cookies:
            if not cookie.name:
                continue
            if cookie.name in COOKIE_IGNORE_KEYS or cookie.name.startswith("_ga"):
                continue
            domain = (cookie.domain or "").lower()
            if domain and "quark" not in domain:
                continue
            grouped[cookie.name] = cookie.value
        return "; ".join(f"{k}={v}" for k, v in sorted(grouped.items()))

    def start(self) -> Dict[str, Any]:
        self._gc()
        session = requests.Session()
        session.headers.update(
            {"User-Agent": QR_LOGIN_UA, "Accept": "application/json, text/plain, */*", "Referer": "https://pan.quark.cn/"}
        )
        state_id = uuid.uuid4().hex
        try:
            params = {"client_id": CLIENT_ID, "v": "1.2", "request_id": str(uuid.uuid4())}
            resp = session.get(CAS_GET_TOKEN, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") != CAS_STATUS_OK:
                raise RuntimeError(f"获取二维码 token 失败：{data.get('message') or data.get('status')}")
            token = (data.get("data") or {}).get("members", {}).get("token")
            if not token:
                raise RuntimeError("获取二维码 token 失败：响应里没有 token 字段")

            qr_url = (
                f"{QR_BASE_URL}?token={token}&client_id={CLIENT_ID}&ssb=weblogin"
                f"&uc_param_str=&uc_biz_str=S%3Acustom%7COPT%3ASAREA%400"
                f"%7COPT%3AIMMERSIVE%401%7COPT%3ABACK_BTN_STYLE%400"
            )
            qr_png = self._make_qr_image(qr_url)

            self._states[state_id] = {
                "token": token,
                "session": session,
                "created_at": time.time(),
                "status": "waiting",
            }
            return {"state_id": state_id, "qr_image_base64": qr_png, "expires_in": QR_CODE_TIMEOUT_SEC}
        except Exception:
            session.close()
            raise

    def poll(self, state_id: str) -> Dict[str, Any]:
        state = self._states.get(state_id)
        if not state:
            return {"status": "expired", "message": "扫码会话不存在或已过期"}
        if state["status"] == "success":
            return {"status": "success", "cookie": state["cookie"]}
        if state["status"] == "failed":
            return {"status": "failed", "message": state.get("message", "登录失败")}
        if time.time() - state["created_at"] > QR_CODE_TIMEOUT_SEC:
            state["status"] = "expired"
            self._close(state)
            return {"status": "expired", "message": "二维码已过期，请重新获取"}

        session: requests.Session = state["session"]
        try:
            params = {"client_id": CLIENT_ID, "v": "1.2", "token": state["token"], "request_id": str(uuid.uuid4())}
            resp = session.get(CAS_GET_TICKET, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:  # noqa: BLE001
            return {"status": "waiting", "message": f"轮询异常：{exc}"}

        status_code = data.get("status")
        message = data.get("message", "")
        service_ticket = (data.get("data") or {}).get("members", {}).get("service_ticket")

        if status_code == CAS_STATUS_OK and service_ticket:
            return self._finalize(state, service_ticket)
        if status_code in CAS_STATUS_FAIL:
            state["status"] = "failed"
            state["message"] = message or "登录失败"
            self._close(state)
            return {"status": "failed", "message": state["message"]}
        return {"status": "waiting"}

    def _finalize(self, state: Dict[str, Any], service_ticket: str) -> Dict[str, Any]:
        session: requests.Session = state["session"]
        try:
            resp = session.get(PAN_ACCOUNT_INFO, params={"st": service_ticket, "lw": "scan"}, timeout=10)
            resp.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            state["status"] = "failed"
            state["message"] = f"获取登录 cookie 异常：{exc}"
            self._close(state)
            return {"status": "failed", "message": state["message"]}

        self._bootstrap(session)
        cookie_str = self._cookies_to_string(session)
        if not cookie_str.strip():
            state["status"] = "failed"
            state["message"] = "登录完成但未收到 cookie，请重试"
            self._close(state)
            return {"status": "failed", "message": state["message"]}
        state["cookie"] = cookie_str
        state["status"] = "success"
        self._close(state)
        return {"status": "success", "cookie": cookie_str}

    @staticmethod
    def _bootstrap(session: requests.Session) -> None:
        try:
            session.get("https://pan.quark.cn/", timeout=20)
        except Exception:  # noqa: BLE001
            pass
        try:
            session.get(
                f"{BASE_URL}{ENDPOINTS['file_list']}",
                params={**DEFAULT_PARAMS, "pdir_fid": "0", "_page": 1, "_size": 1, "_fetch_total": 1},
                timeout=20,
            )
        except Exception:  # noqa: BLE001
            pass

    @staticmethod
    def _close(state: Dict[str, Any]) -> None:
        session = state.get("session")
        if session is not None:
            try:
                session.close()
            except Exception:  # noqa: BLE001
                pass
        state["session"] = None
