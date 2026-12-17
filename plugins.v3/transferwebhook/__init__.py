"""整理完成 Webhook 通知插件。

监听 MoviePilot 的整理完成（TransferComplete）事件，向指定 Webhook 发送 JSON 通知。
前端配置页提供「发送测试 Webhook」按钮，直接向填写的 Webhook 地址发送。
"""

from typing import Any, Dict, List, Optional

import requests

from app.schemas.types import EventType, MessageType
from app.sdk.events import Event, eventmanager
from app.sdk.logging import logger
from app.sdk.plugin import _PluginBase


class TransferWebhook(_PluginBase):
    """整理完成后调用 Webhook。"""

    plugin_name = "整理完成Webhook"
    plugin_desc = "整理任务完成后，向指定 Webhook 发送通知。"
    plugin_icon = "webhook.png"
    plugin_version = "1.0.3"
    plugin_author = "TJ-xiong"
    author_url = "https://github.com/TJ-xiong/MoviePilot-Plugins"
    plugin_config_prefix = "transferwebhook_"
    plugin_order = 60
    auth_level = 1

    _enabled: bool = False
    _webhook_url: str = ""
    _event_name: str = "a_task"
    _task_name: str = "movie_task"
    _notify: bool = True

    def init_plugin(self, config: Optional[Dict[str, Any]] = None) -> None:
        config = config or {}
        self._enabled = bool(config.get("enabled"))
        self._webhook_url = str(config.get("webhook_url") or "").strip()
        self._event_name = str(config.get("event_name") or "a_task").strip() or "a_task"
        self._task_name = str(config.get("task_name") or "movie_task").strip() or "movie_task"
        self._notify = bool(config.get("notify", True))

    def get_state(self) -> bool:
        return self._enabled

    @staticmethod
    def get_render_mode() -> tuple[str, Optional[str]]:
        """使用 Vue 联邦前端渲染配置页与详情页。"""
        return "vue", "dist/assets"

    def get_form(self) -> tuple[None, Dict[str, Any]]:
        # Vue 模式下由 dist/assets 提供的 Config 组件渲染配置页
        return None, {
            "enabled": False,
            "notify": True,
            "webhook_url": "",
            "event_name": "a_task",
            "task_name": "movie_task",
        }

    def get_page(self) -> Optional[List[Dict[str, Any]]]:
        # Vue 模式下由 dist/assets 提供的 Page 组件渲染详情页
        return []

    def get_api(self) -> List[Dict[str, Any]]:
        return []

    def stop_service(self) -> None:
        """退出插件时的清理。"""
        pass

    @eventmanager.register(EventType.TransferComplete)
    def on_transfer_complete(self, event: Event) -> None:
        """整理完成事件：发送 Webhook。"""
        if not self._enabled:
            return
        self._send_webhook()

    def _send_webhook(self, url: str = "", event_name: str = "", task_name: str = "") -> None:
        url = (url or self._webhook_url).strip()
        event_name = (event_name or self._event_name).strip() or "a_task"
        task_name = (task_name or self._task_name).strip() or "movie_task"
        if not url:
            logger.warning("整理完成Webhook：未配置 Webhook 地址")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="未配置 Webhook 地址")
            return

        body = {"event": event_name, "task": {"name": task_name}}
        try:
            resp = requests.post(url, json=body, headers={"Content-Type": "application/json"}, timeout=10)
            resp.raise_for_status()
            logger.info(f"整理完成Webhook：发送成功 {url}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="Webhook 发送成功")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"整理完成Webhook：发送失败 {exc}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text=f"发送失败：{exc}")
