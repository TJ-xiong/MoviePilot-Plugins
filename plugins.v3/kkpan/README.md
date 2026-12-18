# 夸克网盘（Kkpan）

把夸克网盘注册为 MoviePilot 存储后端，支持完整文件管理。

## 功能

- 注册为 MoviePilot 存储（`StorageHelper` + `StorageOperSelection` 注入）
- 文件管理：浏览、上传、下载、新建目录、重命名、移动、删除（含彻底删除）
- 上传进度：按 OSS 分片实际发送量同步 MoviePilot 存储传输进度
- 分享：创建、列表、删除、转存
- 视频缩略图代理
- 扫码登录 / 退出登录 + Cookie 保活
- iOS Liquid Glass 毛玻璃风格前端

## 配置

- 启用插件
- 彻底删除（先普通删除，再到回收站二次删除）
- 分页大小、排序字段、排序方向
- Cookie（扫码登录后自动写入）

## 说明

夸克网盘接口实现复刻自 [xijin285/MoviePilot-Plugins](https://github.com/xijin285/MoviePilot-Plugins) 的 VueQuarkDisk，仅限个人非商业使用。
