"""kkpan - MoviePilot V3 夸克网盘同步插件。

把 MoviePilot 下载/整理到本地的媒体文件，增量同步上传到夸克网盘，
配合 LitePan 等网盘项目实现海报刮削与在线播放。

触发方式：
- 事件：整理入库完成（TransferComplete）、下载完成（DownloadCompleted）
- 定时：get_service() 周期扫描配置的本地目录，增量上传新增媒体文件
登录方式：
- 手动填写 Cookie（设置项）
- 扫码登录（插件 API /qrcode 与 /qrcode/poll）
"""

import asyncio
import os
from typing import Any, Dict, List, Optional

from apscheduler.triggers.cron import CronTrigger

from app.schemas.types import EventType, MessageType
from app.sdk import scheduler
from app.sdk.events import Event, eventmanager
from app.sdk.logging import logger
from app.sdk.plugin import _PluginBase

from .quark_client import QuarkClient, QuarkError, QuarkQrLogin

# 需要上传的媒体文件扩展名（视频 + STRM）
MEDIA_EXTENSIONS = {
    ".mkv", ".mp4", ".m2ts", ".ts", ".mov", ".avi", ".wmv", ".rmvb",
    ".rm", ".flv", ".iso", ".m4v", ".webm", ".strm", ".mpg", ".mpeg",
}

CONFLICT_OPTIONS = [
    {"title": "覆盖同名文件", "value": "overwrite"},
    {"title": "跳过已存在", "value": "skip"},
    {"title": "自动重命名", "value": "rename"},
    {"title": "存在则报错", "value": "fail"},
]


class Kkpan(_PluginBase):
    """夸克网盘同步插件。"""

    plugin_name = "夸克网盘同步"
    plugin_desc = "下载/入库完成后，自动把本地媒体文件增量上传到夸克网盘。"
    plugin_icon = "kkpan.png"
    plugin_version = "1.0.0"
    plugin_author = "TJ-xiong"
    author_url = "https://github.com/TJ-xiong/kkpan"
    plugin_config_prefix = "kkpan_"
    plugin_order = 50
    auth_level = 2

    # 配置属性
    _enabled: bool = False
    _cookie: str = ""
    _root_folder_id: str = "0"
    _target_folder_id: str = "0"
    _watch_dirs: List[str] = []
    _upload_on_transfer: bool = True
    _upload_on_download: bool = False
    _cron: str = "0 * * * *"
    _conflict_policy: str = "overwrite"
    _notify: bool = True

    # 运行时状态
    _qr_login: Optional[QuarkQrLogin] = None
    _scanning: bool = False

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------

    def init_plugin(self, config: dict | None = None) -> None:
        config = config or {}
        self._enabled = bool(config.get("enabled"))
        self._cookie = str(config.get("cookie") or "")
        self._root_folder_id = str(config.get("root_folder_id") or "0") or "0"
        self._target_folder_id = str(config.get("target_folder_id") or "0") or "0"
        self._watch_dirs = self._normalize_watch_dirs(config.get("watch_dirs"))
        self._upload_on_transfer = bool(config.get("upload_on_transfer", True))
        self._upload_on_download = bool(config.get("upload_on_download", False))
        self._cron = str(config.get("cron") or "0 * * * *")
        self._conflict_policy = str(config.get("conflict_policy") or "overwrite")
        self._notify = bool(config.get("notify", True))
        self._qr_login = QuarkQrLogin()

        if config.get("onlyonce"):
            self._schedule_scan("立即运行一次", delay_seconds=3)
            config["onlyonce"] = False
            self.update_config(config)

    def get_state(self) -> bool:
        return self._enabled

    def stop_service(self) -> None:
        """释放资源。当前无持久连接，仅清空扫码会话与运行标记。"""
        self._qr_login = None
        self._scanning = False

    # ------------------------------------------------------------------
    # 表单 / 页面
    # ------------------------------------------------------------------

    def get_form(self) -> tuple[list[dict], dict[str, Any]]:
        return [
            {
                "component": "VForm",
                "content": [
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VSwitch",
                                        "props": {"model": "enabled", "label": "启用插件"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VSwitch",
                                        "props": {"model": "upload_on_transfer", "label": "入库完成后上传"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VSwitch",
                                        "props": {"model": "upload_on_download", "label": "下载完成后扫描上传"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VSwitch",
                                        "props": {"model": "notify", "label": "发送通知"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 8},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "cron", "label": "定时扫描（cron）", "placeholder": "0 * * * *"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VTextarea",
                        "props": {
                            "model": "cookie",
                            "label": "Cookie",
                            "rows": 3,
                            "placeholder": "从浏览器开发者工具粘贴夸克网盘 Cookie，或使用详情页的扫码登录",
                        },
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "target_folder_id", "label": "目标目录 ID", "placeholder": "0 表示网盘根目录"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "root_folder_id", "label": "根目录 ID", "placeholder": "0"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VSelect",
                        "props": {
                            "model": "conflict_policy",
                            "label": "同名文件处理",
                            "items": CONFLICT_OPTIONS,
                        },
                    },
                    {
                        "component": "VTextarea",
                        "props": {
                            "model": "watch_dirs",
                            "label": "监控目录（每行一个）",
                            "rows": 3,
                            "placeholder": "填写 MoviePilot 本地媒体库/下载目录的绝对路径，每行一个",
                        },
                    },
                ],
            }
        ], {
            "enabled": False,
            "upload_on_transfer": True,
            "upload_on_download": False,
            "notify": True,
            "cron": "0 * * * *",
            "cookie": "",
            "target_folder_id": "0",
            "root_folder_id": "0",
            "conflict_policy": "overwrite",
            "watch_dirs": "",
        }

    def get_page(self) -> list[dict]:
        cookie_state = "已配置" if self._cookie else "未配置（请填写 Cookie 或扫码登录）"
        return [
            {
                "component": "VAlert",
                "props": {"type": "info", "variant": "tonal", "text": f"Cookie 状态：{cookie_state}"},
            },
            {
                "component": "VAlert",
                "props": {
                    "type": "warning",
                    "variant": "tonal",
                    "text": "扫码登录请调用插件接口：POST /api/v1/plugin/Kkpan/qrcode 获取二维码，"
                    "再用 GET /api/v1/plugin/Kkpan/qrcode/poll?state_id=... 轮询登录结果。",
                },
            },
        ]

    # ------------------------------------------------------------------
    # 插件 API
    # ------------------------------------------------------------------

    def get_api(self) -> list[dict[str, Any]]:
        return [
            {
                "path": "/test",
                "endpoint": self.api_test,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "测试夸克连接",
            },
            {
                "path": "/folders",
                "endpoint": self.api_folders,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "浏览目录（用于选择目标目录）",
            },
            {
                "path": "/qrcode",
                "endpoint": self.api_qrcode,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "开始扫码登录，返回二维码",
            },
            {
                "path": "/qrcode/poll",
                "endpoint": self.api_qrcode_poll,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "轮询扫码登录结果",
            },
            {
                "path": "/scan",
                "endpoint": self.api_scan,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "立即扫描监控目录并上传",
            },
        ]

    def api_test(self) -> dict[str, Any]:
        try:
            ok, message = self._build_client().test_connection()
            return {"success": ok, "message": message}
        except Exception as exc:  # noqa: BLE001
            return {"success": False, "message": str(exc)}

    def api_folders(self, parent_id: str = "0") -> list[dict[str, Any]]:
        try:
            folders = self._build_client().list_folders(parent_id)
            return [{"fid": f["fid"], "name": f["name"]} for f in folders]
        except Exception as exc:  # noqa: BLE001
            logger.error(f"浏览夸克目录失败：{exc}")
            return []

    def api_qrcode(self) -> dict[str, Any]:
        if not self._qr_login:
            self._qr_login = QuarkQrLogin()
        try:
            return self._qr_login.start()
        except Exception as exc:  # noqa: BLE001
            return {"status": "failed", "message": str(exc)}

    def api_qrcode_poll(self, state_id: str = "") -> dict[str, Any]:
        if not self._qr_login or not state_id:
            return {"status": "failed", "message": "缺少 state_id"}
        result = self._qr_login.poll(state_id)
        if result.get("status") == "success" and result.get("cookie"):
            # 扫码成功自动写入配置
            self._cookie = result["cookie"]
            self.update_config({"cookie": self._cookie})
            result["message"] = "登录成功，Cookie 已保存"
        return result

    def api_scan(self) -> dict[str, Any]:
        if not self._enabled:
            return {"success": False, "message": "插件未启用"}
        self._schedule_scan("手动触发", delay_seconds=1)
        return {"success": True, "message": "已提交扫描任务"}

    # ------------------------------------------------------------------
    # 定时服务
    # ------------------------------------------------------------------

    def get_service(self) -> list[dict[str, Any]]:
        if not self._enabled:
            return []
        return [
            {
                "id": "Kkpan.Scan",
                "name": "夸克网盘同步扫描",
                "trigger": CronTrigger.from_crontab(self._cron),
                "func": self._scan_dirs,
                "kwargs": {"trigger": "cron"},
            }
        ]

    # ------------------------------------------------------------------
    # 事件处理
    # ------------------------------------------------------------------

    @eventmanager.register(EventType.TransferComplete)
    def on_transfer_complete(self, event: Event) -> None:
        """整理入库完成：延迟扫描监控目录，增量上传。"""
        if not self._enabled or not self._upload_on_transfer:
            return
        self._schedule_scan("整理入库完成", delay_seconds=5)

    @eventmanager.register(EventType.DownloadCompleted)
    def on_download_complete(self, event: Event) -> None:
        """下载完成：延迟扫描监控目录。"""
        if not self._enabled or not self._upload_on_download:
            return
        self._schedule_scan("下载完成", delay_seconds=10)

    # ------------------------------------------------------------------
    # 内部逻辑
    # ------------------------------------------------------------------

    def _build_client(self) -> QuarkClient:
        return QuarkClient(cookie=self._cookie, root_folder_id=self._root_folder_id)

    @staticmethod
    def _normalize_watch_dirs(value: Any) -> List[str]:
        if isinstance(value, list):
            raw = value
        elif isinstance(value, str):
            raw = value.splitlines()
        else:
            raw = []
        return [os.path.normpath(str(p).strip()) for p in raw if str(p).strip()]

    def _schedule_scan(self, reason: str, delay_seconds: int = 3) -> None:
        """把扫描任务交给宿主调度器，避免阻塞事件循环。"""
        add_job = getattr(scheduler, "add_plugin_once_job", None)
        if not add_job:
            logger.warning("当前宿主不支持 add_plugin_once_job，跳过本次扫描")
            return
        add_job(
            self.__class__.__name__,
            "scan_once",
            self._scan_dirs,
            f"夸克网盘同步（{reason}）",
            delay_seconds=delay_seconds,
            kwargs={"trigger": reason},
        )

    def _scan_dirs(self, trigger: str = "manual") -> None:
        """扫描监控目录，把新增媒体文件上传到夸克。"""
        if self._scanning:
            return
        if not self._watch_dirs:
            logger.warning("夸克网盘同步：未配置监控目录")
            return

        self._scanning = True
        try:
            client = self._build_client()
            uploaded = self._load_uploaded()
            target = self._target_folder_id

            new_files = self._collect_new_files(uploaded)
            if not new_files:
                logger.info("夸克网盘同步：没有发现需要上传的新文件")
                return

            success = 0
            failed = 0
            for abs_path, size in new_files:
                try:
                    result = client.upload(
                        abs_path,
                        parent_id=target,
                        conflict_policy=self._conflict_policy,
                    )
                    if result.get("skipped"):
                        logger.info(f"夸克网盘同步：跳过已存在文件 {abs_path}")
                        success += 1
                    else:
                        logger.info(
                            f"夸克网盘同步：上传成功 {abs_path}"
                            + ("（秒传）" if result.get("rapid_upload") else "")
                        )
                        success += 1
                    uploaded[abs_path] = {"size": size}
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    logger.error(f"夸克网盘同步：上传失败 {abs_path}：{exc}")

            self._save_uploaded(uploaded)
            if self._notify:
                self.post_message(
                    mtype=MessageType.Plugin,
                    title="夸克网盘同步完成",
                    text=f"新增 {success} 个，失败 {failed} 个（触发：{trigger}）。",
                )
        finally:
            self._scanning = False

    def _collect_new_files(self, uploaded: Dict[str, Dict[str, Any]]) -> List[tuple[str, int]]:
        """收集监控目录下尚未上传的媒体文件，返回 [(abs_path, size)]。"""
        result: List[tuple[str, int]] = []
        seen: set = set()
        for root in self._watch_dirs:
            if not os.path.isdir(root):
                logger.warning(f"夸克网盘同步：监控目录不存在 {root}")
                continue
            for dirpath, _dirnames, filenames in os.walk(root):
                for filename in filenames:
                    ext = os.path.splitext(filename)[1].lower()
                    if ext not in MEDIA_EXTENSIONS:
                        continue
                    abs_path = os.path.normpath(os.path.join(dirpath, filename))
                    if abs_path in seen:
                        continue
                    seen.add(abs_path)
                    try:
                        size = os.path.getsize(abs_path)
                    except OSError:
                        continue
                    if size <= 0:
                        continue
                    record = uploaded.get(abs_path)
                    if record and int(record.get("size") or 0) == size:
                        continue
                    result.append((abs_path, size))
        return result

    # 上传记录持久化（按绝对路径去重）
    def _load_uploaded(self) -> Dict[str, Dict[str, Any]]:
        try:
            data = self.get_data("uploaded")
            return data if isinstance(data, dict) else {}
        except Exception:  # noqa: BLE001
            return {}

    def _save_uploaded(self, uploaded: Dict[str, Dict[str, Any]]) -> None:
        self.save_data("uploaded", uploaded)

    # 事件里需要的辅助：保持异步安全，仅在此占位说明。
    # 上传是同步阻塞操作，统一放在宿主调度线程（get_service / once-job）里执行。
