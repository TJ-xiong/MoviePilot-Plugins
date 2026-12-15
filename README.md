# kkpan

MoviePilot V3 夸克网盘同步插件：把 MoviePilot 下载/整理到本地的媒体文件，增量同步上传到夸克网盘，配合 [LitePan](https://github.com/Ponphil/LitePan) 等网盘项目实现海报刮削与在线播放。

## 功能

- 登录：手动填写 Cookie，或扫码登录（插件 API 返回二维码并自动保存 Cookie）
- 文件操作：列目录、创建目录、重命名、移动、删除、分片上传（含秒传）
- 触发方式：
  - 整理入库完成事件（`TransferComplete`）
  - 下载完成事件（`DownloadCompleted`，可选）
  - 定时扫描（cron）配置的本地目录，增量上传新增媒体文件
- 目标目录可配置（通过目录 ID 指定）

## 目录结构

```text
kkpan/
├── package.v3.json          # MoviePilot V3 插件市场索引
├── plugins.v3/
│   └── kkpan/
│       ├── __init__.py      # 插件主类 Kkpan
│       ├── quark_client.py  # 夸克网盘客户端（参考 LitePan 移植）
│       ├── pyproject.toml   # 插件依赖
│       └── README.md
└── icons/
    └── kkpan.png
```

## 安装

MoviePilot V3 → 插件市场 → 添加插件仓库：

```text
https://github.com/TJ-xiong/kkpan
```

然后在市场里搜索「夸克网盘同步」安装。也可以直接克隆本项目，把 `plugins.v3/kkpan` 目录放入 MoviePilot 的插件目录本地加载。

## 配置说明

| 配置项 | 说明 |
| --- | --- |
| 启用插件 | 总开关 |
| Cookie | 从浏览器开发者工具复制夸克网盘 Cookie，或使用扫码登录自动填充 |
| 根目录 ID | 夸克根目录，默认 `0` |
| 目标目录 ID | 上传到的目录 ID，默认 `0`（根目录）。可通过 `/folders` 接口浏览 |
| 监控目录 | 本地媒体库/下载目录的绝对路径，每行一个 |
| 同名文件处理 | overwrite 覆盖 / skip 跳过 / rename 自动重命名 / fail 报错 |
| 入库完成后上传 | 监听 `TransferComplete` 事件 |
| 下载完成后扫描上传 | 监听 `DownloadCompleted` 事件 |
| 定时扫描（cron） | 周期扫描监控目录，默认每小时 `0 * * * *` |

## 扫码登录

1. 调用 `POST /api/v1/plugin/Kkpan/qrcode` 获取 `state_id` 与二维码图片（base64）。
2. 手机夸克 App 扫码确认。
3. 轮询 `GET /api/v1/plugin/Kkpan/qrcode/poll?state_id=xxx`，成功后 Cookie 自动写入插件配置。

## 说明

- 夸克网盘接口为非官方逆向接口，可能随时变更或触发风控，登录态过期后需重新扫码/更新 Cookie。
- 上传记录按“绝对路径 + 文件大小”去重，重复触发不会重复上传。
- 本项目参考 [LitePan](https://github.com/Ponphil/LitePan) 的夸克驱动实现，仅用于个人非商业用途。

## 许可证

本项目代码遵循 MIT 许可（另见 LICENSE）。其中夸克接口协议参考自 LitePan（PolyForm Noncommercial），请勿用于商业用途。
