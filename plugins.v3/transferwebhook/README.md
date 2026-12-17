# 整理完成Webhook（TransferWebhook）

监听 MoviePilot「整理完成」（`TransferComplete`）事件，向指定 Webhook 发送 JSON 通知。

## 配置

- `enabled`：启用插件
- `webhook_url`：Webhook 地址
- `event_name`：JSON 里的 `event` 字段，默认 `a_task`
- `task_name`：JSON 里的 `task.name` 字段，默认 `movie_task`
- `notify`：是否发送站内通知

## 发送内容

```json
{
  "event": "a_task",
  "task": {
    "name": "movie_task"
  }
}
```

## 测试

保存配置后调用：

```text
POST /api/v1/plugin/TransferWebhook/test
```
