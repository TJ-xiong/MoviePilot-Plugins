# kkpan - 夸克网盘同步

把 MoviePilot 下载/整理到本地的媒体文件，增量同步上传到夸克网盘。

## 配置

- `enabled`：启用插件
- `cookie`：夸克 Cookie（或扫码登录自动写入）
- `root_folder_id`：根目录 ID，默认 `0`
- `target_folder_id`：上传目标目录 ID，默认 `0`
- `watch_dirs`：本地监控目录，每行一个绝对路径
- `upload_on_transfer`：入库完成后上传
- `upload_on_download`：下载完成后扫描上传
- `cron`：定时扫描表达式，默认 `0 * * * *`
- `conflict_policy`：同名文件处理（overwrite / skip / rename / fail）
- `notify`：完成后发送通知

## 扫码登录 API

- `POST /api/v1/plugin/Kkpan/qrcode` → 返回 `state_id` 与 `qr_image_base64`
- `GET /api/v1/plugin/Kkpan/qrcode/poll?state_id=xxx` → 轮询结果，成功后自动保存 Cookie

## 目录浏览 API

- `GET /api/v1/plugin/Kkpan/folders?parent_id=0` → 返回子目录列表，用于选择目标目录
