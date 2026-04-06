# ACGNews - AstrBot B站周刊插件

B站各系列最新视频标题获取插件，支持定时推送功能。

## 功能特性

- 获取科技补全系列最新视频
- 获取ACG周讯系列最新视频
- 获取游戏圈子周报系列最新视频
- 获取二游周报系列最新视频
- 一键获取所有系列最新视频
- 定时推送功能（每周二9:00自动推送）

## 指令列表

| 指令 | 功能 |
|------|------|
| `/acgall` | 获取所有系列最新视频 |
| `/acgpush` | 查看/设置定时推送状态 |

## 定时推送

发送 `/acgpush` 可查看当前定时推送状态，支持开启/关闭按钮。

### 管理面板配置

在插件管理页面可以配置以下选项：

- `enable_scheduled_push`: 是否启用定时推送
- `push_time`: 推送时间（默认09:00）
- `push_day`: 推送日期（默认tuesday）
- `target_sessions`: 推送目标会话列表

## 安装依赖

本插件依赖以下Python库：

```
requests
```

## 开发者文档

- [AstrBot 插件开发指南](https://docs.astrbot.app/dev/star/plugin-new.html)
- [AstrBot GitHub](https://github.com/AstrBotDevs/AstrBot)