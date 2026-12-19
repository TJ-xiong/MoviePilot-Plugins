# 整理完成Webhook（TransferWebhook）

监听 MoviePilot 的广播事件（可多选），命中后向指定 Webhook 发送 JSON 通知。

新版保留旧整理完成处理器的兼容入口，用于结算升级前留下的历史事件；实际通知由通用广播处理器发送一次。

## 配置

- `enabled`：启用插件
- `webhook_url`：Webhook 地址
- `events`：要监听的事件（多选），默认为「整理完成」（`transfer.complete`）
- `request_body`：发送到 Webhook 的请求体，需为合法 JSON 字符串
- `notify`：是否发送站内通知（默认开）

## 发送内容

插件按 `request_body` 原样发送，例如：

```json
{
  "event": "a_task",
  "task": {
    "name": "movie_task"
  }
}
```

请求体由用户自行填写，可任意定义字段，通用性更强。

## 可监听事件

| 事件 | 事件值 |
| --- | --- |
| 整理完成 | `transfer.complete` |
| 整理失败 | `transfer.failed` |
| 字幕整理完成 | `transfer.subtitle.complete` |
| 字幕整理失败 | `transfer.subtitle.failed` |
| 音频整理完成 | `transfer.audio.complete` |
| 音频整理失败 | `transfer.audio.failed` |
| 添加下载 | `download.added` |
| 删除下载任务 | `download.deleted` |
| 删除下载源文件 | `downloadfile.deleted` |
| 删除历史记录 | `history.deleted` |
| 添加订阅 | `subscribe.added` |
| 订阅已调整 | `subscribe.modified` |
| 订阅已删除 | `subscribe.deleted` |
| 订阅已完成 | `subscribe.complete` |
| 站点已刷新 | `site.refreshed` |
| 站点已更新 | `site.updated` |
| 站点已删除 | `site.deleted` |
| 刮削元数据 | `metadata.scrape` |
| 系统错误 | `system.error` |
| 收到用户消息 | `user.message` |
| 收到Webhook消息 | `webhook.message` |
| 发送消息通知 | `notice.message` |
| 触发插件动作 | `plugin.action` |
| 触发插件事件 | `plugin.triggered` |
| 插件重载 | `plugin.reload` |
| 执行命令 | `command.excute` |
| 消息交互动作 | `message.action` |
| 执行工作流 | `workflow.execute` |
| 模块重载 | `module.reload` |
| 配置项更新 | `config.updated` |
| Agent Tokens 用量 | `agent.tokens.usage` |

## 测试

配置页提供「发送测试 Webhook」按钮，保存配置前即可直接向填写的 Webhook 地址发送当前请求体验证。
