"""Webhook 通知插件。

监听 MoviePilot 的广播事件（可多选），向指定 Webhook 发送 JSON 请求体。
前端配置页提供「发送测试 Webhook」按钮，直接向填写的 Webhook 地址发送请求体。
"""

import json
from typing import Any, Dict, List, Optional

import requests

from app.schemas.types import EventType, MessageType
from app.sdk.events import Event, eventmanager
from app.sdk.logging import logger
from app.sdk.plugin import _PluginBase


class TransferWebhook(_PluginBase):
    """监听广播事件并调用 Webhook。"""

    plugin_name = "整理完成Webhook"
    plugin_desc = "监听广播事件，向指定 Webhook 发送 JSON 通知。"
    plugin_icon = "webhook.png"
    plugin_version = "1.1.1"
    plugin_author = "TJ-xiong"
    author_url = "https://github.com/TJ-xiong/MoviePilot-Plugins"
    plugin_config_prefix = "transferwebhook_"
    plugin_order = 60
    auth_level = 1

    _enabled: bool = False
    _notify: bool = True
    _webhook_url: str = ""
    _request_body: str = ""
    _events: set = set()

    def init_plugin(self, config: Optional[Dict[str, Any]] = None) -> None:
        config = config or {}
        self._enabled = bool(config.get("enabled"))
        self._notify = bool(config.get("notify", True))
        self._webhook_url = str(config.get("webhook_url") or "").strip()
        self._request_body = str(config.get("request_body") or "").strip()
        self._events = self._parse_events(config.get("events"))

    @staticmethod
    def _parse_events(value: Any) -> set:
        """将配置的事件列表规整为合法的 EventType 字符串集合。"""
        valid = {e.value for e in EventType}
        if value is None:
            return {"transfer.complete"}
        if isinstance(value, str):
            value = [value]
        return {str(v) for v in value if str(v) in valid}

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
            "request_body": '{"event": "a_task", "task": {"name": "movie_task"}}',
            "events": ["transfer.complete"],
        }

    def get_page(self) -> Optional[List[Dict[str, Any]]]:
        # Vue 模式下由 dist/assets 提供的 Page 组件渲染详情页
        return []

    def get_api(self) -> List[Dict[str, Any]]:
        return []

    def stop_service(self) -> None:
        """退出插件时的清理。"""
        pass

    @eventmanager.register(EventType)
    def on_broadcast_event(self, event: Event) -> None:
        """广播事件：命中订阅的事件时发送 Webhook。"""
        if not self._enabled:
            return
        if event.event_type.value not in self._events:
            return
        self._send_webhook()

    def on_transfer_complete(self, event: Event) -> None:
        """兼容历史事件处理器标识，避免新版通用处理器重复发送通知。"""
        del event

    def _send_webhook(self, url: str = "", body: str = "") -> None:
        url = (url or self._webhook_url).strip()
        body = (body or self._request_body).strip()
        if not url:
            logger.warning("整理完成Webhook：未配置 Webhook 地址")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="未配置 Webhook 地址")
            return

        if not body:
            payload: Any = {}
        else:
            try:
                payload = json.loads(body)
            except (TypeError, ValueError) as exc:
                logger.error(f"整理完成Webhook：请求体不是合法 JSON：{exc}")
                if self._notify:
                    self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook",
                                      text=f"请求体不是合法 JSON：{exc}")
                return

        try:
            resp = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
            resp.raise_for_status()
            logger.info(f"整理完成Webhook：发送成功 {url}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="Webhook 发送成功")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"整理完成Webhook：发送失败 {exc}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text=f"发送失败：{exc}")
