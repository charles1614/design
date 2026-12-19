# Calendar + Events/Reminders + Weather (iOS Scriptable Medium Widget)

一款 100% 独立可控的 iOS **Scriptable** 中号桌面小组件，集成了**实时天气、日历日程与系统提醒事项混排、超大光学字距日期、底部同心圆角周历托底**以及 **iOS 26/27 风格液态玻璃高光边缘**。

## 核心特性

- **零 API Key 实时天气**：接入免费的 Open-Meteo 天气接口 + 20 分钟本地缓存（定位失败自动回退缓存；也支持在桌面小组件 `Parameter` 栏直接输入 `纬度,经度` 固定城市）。
- **日历日程 + 提醒事项（Reminders）混排融合**：
  - 日程用彩色竖条 `|`、提醒事项用空心圆圈 `○`，混排时自动等宽对齐；
  - 未完成的已过期提醒自动标红置顶提醒；
  - 底部 `周一`～`周日` 右上角自动亮起双色角标（蓝点 = 有日程，橙点 = 有提醒）。
- **分区精准点击**：
  - 点 **天气图标 + 温度** → 打开系统「天气」(`weather://`)
  - 点 **某条日程** → 直接跳到系统「日历」中**该日程当天**
  - 点 **某条提醒事项** → 直接打开系统「提醒事项」(`x-apple-reminderkit://`)
  - 点 **底部 `周一`～`周日` 任意一天** → 日历直接跳到那一天
- **精致视觉细节**：
  - 自动适配 iOS 浅色 / 深色模式（保留纯净 `#FFFFFF` / `#1C1C1E` 原色）；
  - 可选液态玻璃高光边缘（`glassStyle`: `"subtle"` / `"vivid"` / `"off"`）；
  - `DrawContext` 3x Retina 渲染超大日期 + 逐字光学字距（修复 `18` 间距过宽问题）；
  - 全机型自适应（Pro Max / Pro / 标准版 / Mini & SE）。

## 安装与使用（3 步）

1. 在 iPhone App Store 免费安装 **Scriptable**。
2. 将 [CalendarWeatherWidget.js](CalendarWeatherWidget.js) 通过 **AirDrop** 发送至 iPhone（或放入 `iCloud 云盘 → Scriptable` 文件夹）。
3. 在 Scriptable 中先点一次 **▶ 运行**，授权「日历」「提醒事项」「定位」权限 → 回到桌面添加 **Scriptable 中号小组件** → 长按「编辑小组件」将 `Script` 设为 `CalendarWeatherWidget`。

## 常用顶部 `CONFIG` 配置项

- `autoDarkMode`: `true` 随系统深浅色切换 / `false` 始终纯白浅色
- `glassStyle`: `"subtle"`（精致微光，默认）/ `"vivid"`（通透高光）/ `"off"`（关闭）
- `showReminders`: `true` 混排提醒事项 / `false` 仅显示日历日程
- `includeUndatedReminders`: `false` 仅显示带截止日期的提醒 / `true` 包含无日期待办
- `useCalendarColor`: `false` 经典珊瑚红+暖黄撞色 / `true` 跟随系统日历本色
- `fixedLocation`: 留空 `null` 自动定位，或填 `{ lat: 31.2304, lon: 121.4737 }`
