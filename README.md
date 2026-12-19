# MoviePilot 插件仓库

个人 MoviePilot V3 插件集合。当前包含以下插件：

| 插件 | 目录 | 说明 |
| --- | --- | --- |
| 夸克网盘（Kkpan） | [`plugins.v3/kkpan`](plugins.v3/kkpan) | MoviePilot 存储后端，支持文件管理、分享、缩略图、扫码登录，以及在后台任务和状态页底部独占整行的上传区域查看单文件、文件夹上传进度 |
| 整理完成 Webhook（TransferWebhook） | [`plugins.v3/transferwebhook`](plugins.v3/transferwebhook) | 监听 MoviePilot 广播事件，并按所选事件向指定 Webhook 发送 JSON 通知 |

## 目录结构

```text
.
├── package.v3.json      # V3 插件市场索引
├── package.v2.json      # V2 索引（当前为空）
├── package.json         # 默认/V1 索引（当前为空）
├── plugins.v3/          # V3 插件源码目录
│   ├── kkpan/           # 夸克网盘存储插件
│   └── transferwebhook/  # 整理完成 Webhook 通知插件
├── icons/               # 插件图标
├── LICENSE
└── README.md
```

## 使用

MoviePilot V3 → 插件市场 → 添加插件仓库：

```text
https://github.com/TJ-xiong/MoviePilot-Plugins
```

然后在市场里搜索「夸克网盘」安装。

插件列表按 `plugins.v3/` 中的插件目录维护；添加插件时，请同步更新此列表及对应插件说明。

## 新增插件

参考 [MoviePilot 插件开发指南（V3）](https://github.com/jxxghp/MoviePilot-Plugins/blob/main/docs/Plugin_Development.md)：

1. 在 `plugins.v3/` 下新建「插件类名小写」目录，主类写在 `__init__.py`；
2. 在 `package.v3.json` 中增加对应条目；
3. 图标放入 `icons/`。

## 许可证

MIT（详见 LICENSE）。其中「夸克网盘」插件的夸克接口实现复刻自 [xijin285/MoviePilot-Plugins](https://github.com/xijin285/MoviePilot-Plugins) 的 VueQuarkDisk，仅限个人非商业使用。
