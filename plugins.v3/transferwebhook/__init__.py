"""整理完成 Webhook 通知插件。

监听 MoviePilot 的整理完成（TransferComplete）事件，向指定 Webhook 发送 JSON 通知。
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
    plugin_version = "1.0.1"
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

    def get_form(self) -> tuple[Optional[List[Dict[str, Any]]], Dict[str, Any]]:
        return [
            {
                "component": "VForm",
                "content": [
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "enabled", "label": "启用插件"}},
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "notify", "label": "发送结果站内通知"}},
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VTextField",
                        "props": {
                            "model": "webhook_url",
                            "label": "Webhook 地址",
                            "placeholder": "http://127.0.0.1:8024/webhook/9dfb5769ad483e83",
                        },
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VTextField", "props": {"model": "event_name", "label": "event", "placeholder": "a_task"}},
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VTextField", "props": {"model": "task_name", "label": "task.name", "placeholder": "movie_task"}},
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VAlert",
                        "props": {
                            "type": "info",
                            "variant": "tonal",
                            "text": '整理完成后发送 JSON：{"event": "...", "task": {"name": "..."}}',
                        },
                    },
                    {
                        "component": "VBtn",
                        "props": {
                            "color": "primary",
                            "variant": "tonal",
                            "block": True,
                            "prepend-icon": "mdi-send",
                        },
                        "text": "发送测试 Webhook",
                        "events": {
                            "click": {
                                "api": "plugin/TransferWebhook/test",
                                "method": "get",
                                "params": {
                                    "webhook_url": "{{ fields['webhook_url'] }}",
                                    "event_name": "{{ fields['event_name'] }}",
                                    "task_name": "{{ fields['task_name'] }}",
                                },
                            }
                        },
                    },
                ],
            }
        ], {
            "enabled": False,
            "notify": True,
            "webhook_url": "",
            "event_name": "a_task",
            "task_name": "movie_task",
        }

    def get_page(self) -> Optional[List[Dict[str, Any]]]:
        return [
            {
                "component": "VAlert",
                "props": {
                    "type": "info",
                    "variant": "tonal",
                    "text": "监听「整理完成」事件，向配置的 Webhook 发送通知。可在配置页点击保存后，用 API POST /api/v1/plugin/TransferWebhook/test 发送测试。",
                },
            }
        ]

    def get_api(self) -> List[Dict[str, Any]]:
        return [
            {
                "path": "/test",
                "endpoint": self.api_test,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "发送测试 Webhook",
            },
        ]

    def api_test(self, webhook_url: str = "", event_name: str = "", task_name: str = "") -> Dict[str, Any]:
        try:
            self._send_webhook(url=webhook_url, event_name=event_name, task_name=task_name)
            return {"success": True, "message": "测试 Webhook 已发送"}
        except Exception as exc:  # noqa: BLE001
            return {"success": False, "message": str(exc)}

    @eventmanager.register(EventType.TransferComplete)
    def on_transfer_complete(self, event: Event) -> None:
        """整理完成事件：发送 Webhook。"""
        if not self._enabled:
            return
        self._send_webhook()

    def _send_webhook(self, url: str = "", event_name: str = "", task_name: str = "") -> None:
        url = (url or "").strip()
        if not url or "{{" in url:
            url = self._webhook_url
        event_name = (event_name or "").strip()
        if not event_name or "{{" in event_name:
            event_name = self._event_name
        task_name = (task_name or "").strip()
        if not task_name or "{{" in task_name:
            task_name = self._task_name

        if not url:
            logger.warning("整理完成Webhook：未配置 Webhook 地址")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="未配置 Webhook 地址")
            return

        body = {"event": event_name, "task": {"name": task_name}}
        try:
            resp = requests.post(
                url,
                json=body,
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            resp.raise_for_status()
            logger.info(f"整理完成Webhook：发送成功 {url}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text="Webhook 发送成功")
        except Exception as exc:  # noqa: BLE001
            logger.error(f"整理完成Webhook：发送失败 {exc}")
            if self._notify:
                self.post_message(mtype=MessageType.Plugin, title="整理完成Webhook", text=f"发送失败：{exc}")
