# Personal Design Studio

个人多场景视觉设计资产、设计规范（Design Tokens）与可复用模板库，按场景模块化组织，方便不同项目之间互相参考与复用。

## 目录结构

```text
design/
├── tokens/                                  # 跨场景设计语言、色板与动效/质感规范
│   ├── google-editorial-2026.md             # 冰蓝渐白、柔灰块与淡彩聚焦渐变体系
│   └── ios-liquid-glass.md                  # iOS 液态玻璃边缘高光、同心圆角与光学字距规范
├── ios-widgets/                             # iOS 桌面小组件
│   └── calendar-weather-reminders/          # Scriptable 日历 + 日程/提醒混排 + 天气中号组件
│       ├── CalendarWeatherWidget.js
│       └── README.md
└── presentations/                           # PPT / Keynote 演示文稿模板
    ├── gemini-editorial-template/           # 12 页 Google 编辑风通用 PPT 模板
    │   ├── Gemini_Design_Template.pptx
    │   ├── build_gemini_pptx.py             # 原生 OOXML 生成脚本（支持快速换色与扩页）
    │   └── README.md
    └── gemini-academic-template/            # 学术高密度 + 原生矢量图解 PPT 引擎（v2.0）
        ├── gemini_academic_engine.py        # 流式多栏均衡 + 6 类原生矢量图解组件 + 4 类页型引擎
        ├── Gemini_Diagram_Archetypes_Showcase.pptx  # 9 页全页型与全图解组件样张
        ├── build_archetype_showcase.py
        ├── PAI_20_Academic_Gemini_Editorial.pptx    # 20 页高密度学术实战样张
        ├── build_pai_20_demo.py
        ├── PROMPT_GUIDE.md                  # 选型规则、配色纪律、出处规范与 AI Prompt 模板
        └── README.md
```

## 收录作品一览

| 场景分类 | 项目名称 | 核心风格 / 设计亮点 | 入口 |
| :--- | :--- | :--- | :--- |
| **Design Tokens** | Google Editorial 2026 | 冰蓝渐白 + 纯白画布 + `#F8F9FA` 柔灰块 + 薄荷/薰衣草聚焦渐变 + 星尘微粒 | [google-editorial-2026.md](tokens/google-editorial-2026.md) |
| **Design Tokens** | iOS Liquid Glass | 方向性对角镜面高光、同心圆角公式、HelveticaNeue 光学字距 | [ios-liquid-glass.md](tokens/ios-liquid-glass.md) |
| **iOS Widget** | Calendar + Weather + Reminders | 浅/深色自动适配、分区精准点击、日历与提醒混排、液态玻璃边缘 | [calendar-weather-reminders/](ios-widgets/calendar-weather-reminders/) |
| **Presentation** | Gemini Editorial PPT Template | 12 页原生矢量 `.pptx`、纯白内容页、无多余图标装饰、代码可再生 | [gemini-editorial-template/](presentations/gemini-editorial-template/) |
| **Presentation** | Gemini Academic & Diagram Engine (v2.0) | 4 类页型（拓扑封面/图解/高密度/对外布道）+ 6 类原生 OOXML 矢量图解组件 + 严格配色与出处规范 | [gemini-academic-template/](presentations/gemini-academic-template/) |

## 后续扩展约定

新增不同场景的设计时，建议按顶层场景目录归类并把可复用的色板与排版原则沉淀到 `tokens/`：
- `web-ui/` — 网页界面、Landing Page 与交互组件原型
- `mobile-ui/` — App 界面与交互规范
- `brand-assets/` — 头像、封面图、壁纸与图标套件
