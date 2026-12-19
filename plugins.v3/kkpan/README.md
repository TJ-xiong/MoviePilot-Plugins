# 夸克网盘（Kkpan）

把夸克网盘注册为 MoviePilot 存储后端，支持完整文件管理。

## 功能

- 注册为 MoviePilot 存储（`StorageHelper` + `StorageOperSelection` 注入）
- 文件管理：浏览、上传、下载、新建目录、重命名、移动、删除（含彻底删除）
- 上传任务：在 MoviePilot 3.3.5 中，单文件和文件夹上传会注册为后台任务并显示进度
- 上传进度：单文件按 OSS 分片实际发送量更新；文件夹按文件大小汇总子文件进度
- 上传调用保持同步，任务完成后返回上传结果，失败时返回失败结果
- 兼容性：不支持后台任务接口的旧版本仍按原同步流程上传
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
