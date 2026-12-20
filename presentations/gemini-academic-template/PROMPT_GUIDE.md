# Prompt 使用规范 · Gemini Editorial 2026 图解增强 PPT 体系

本规范用于指导 **人或 AI Agent** 基于 [`gemini_academic_engine.py`](gemini_academic_engine.py) 生成高审美、强结构、零“AI 味”的技术演示文稿。编写新 PPT 脚本前，请完整遵循以下五节规则。

---

## 1. 先选页型，再写代码（页型决策树）

每页先问一个问题：**“这一页最想让观众记住的是结构关系、单一震撼数字，还是完整参数证据？”**

```text
这一页是什么角色？
├─ 封面 / 章节开篇
│   └─ 用「封面变体（带拓扑示意）」：BG_HERO_SKY + 渐变关键词 + 右侧 topology_grid
├─ 对外演讲 / 客户布道 / 管理层核心结论（观众 3 秒看懂）
│   └─ 用「对外布道版式」：add_evangelism_chrome + 左侧 54–58pt 渐变大数字 + ≤120 字 + 右侧 55% 主角图解
├─ 需要讲清系统结构、闭环流程、占比构成、包含关系或链路风险
│   └─ 用「图解页型」：add_academic_chrome + 对应矢量图解（占 60–70%）+ 右侧/底部精炼结论
│       ├─ 节点集群 / 故障分布 / 备机替换   -> s.topology_grid(...)
│       ├─ 软硬件分层 / 控制流与数据流     -> s.layer_diagram(...)
│       ├─ 多步闭环 / 耗时瓶颈 / 失败回退  -> s.flow_chain_v(...)
│       ├─ 构成占比 / 根因分布（≤5 项）    -> s.donut(...)
│       ├─ 集群→节点→芯片 / 爆炸半径边界   -> s.nested_hierarchy(...)
│       └─ 多通道通信 / 带宽规格 / 风险点  -> s.channel_diagram(...)
└─ 必须保留完整数据对照、接口规格、状态机或文献核对
    └─ 用「学术高密度页型」：add_academic_chrome + add_academic_table + FlowColumn + balance_columns
```

> **节奏建议**：一套 10–20 页技术汇报中，**图解页型 + 布道页型应占 50% 以上**，连续超过 3 页纯表格会明显降低听众注意力。

---

## 2. 配色纪律（必须写进 System Prompt）

可直接将以下规则复制到你的生成 Prompt 中：

- **文字三级墨灰**：标题一律 `INK_PRIMARY (#1F242A)`；正文一律 `INK_BODY (#2B333C)`；副说明/Kicker/规格/页脚一律 `INK_MUTED (#54606E)` 或 `INK_SUBTLE (#7A8694)`。
- **渐变极度克制**：品牌渐变 `TEXT_GRAD_BRAND` **只能**用在两处——① 封面标题中的 2–4 字核心关键词；② 关键主角数字（对外布道页 54–58pt 大数字、环形图中心总量）。正文、表格、卡片、按钮一律不用渐变。
- **玫瑰红单一语义**：`ROSE_ALERT (#C8374D)` / `ROSE_BG (#FDF1F3)` / `ROSE_BORDER (#E8A4AF)` **只能**标记故障点、风险点、主瓶颈、能力空白或异常回退路径；严禁用玫瑰红做常规装饰或章节色。
- **单色阶数据图**：环形图常规切片使用 `DONUT_MONOCHROME`（墨黑 → 炭灰 → 雾灰）；架构分层使用 `WHITE` 与 `SURFACE_BAND (#F6F7F9)` 交替，焦点层最多 1 个模块用 `tone="ink"`。
- **四项硬性禁止**：
  1. 禁止页面顶部彩色横条（保持 `add_academic_chrome(..., top_bar=False)`）。
  2. 禁止卡片/公式条/标题左侧的彩色装饰竖条。
  3. 禁止无意义的图标瓷砖（Icon Tiles）与 emoji 装饰。
  4. 禁止高饱和 AI 配色（蓝紫霓虹、彩虹多色卡片、荧光描边）。

---

## 3. 数字出处标注规范

1. **三类原始出处 + 一类推算**：
   - **同行评审**：正式会议/期刊论文（SIGCOMM / NSDI / OSDI / HPCA / SC 等），标明 `（会议'年份，同行评审）` 或调用 `add_provenance_tag(..., "peer", detail=...)`。
   - **预印本**：arXiv 论文，标明 `（预印本）` 并说明是否仅在测试床验证、有无生产声明。
   - **厂商自报**：官方产品文档、博客、Release Notes 或发布会数据，标明 `（厂商自报）`。
   - **推算值**：反推、换算或读图数据一律带 `[推算]` 或 `[inferred]`。
2. **禁止跨口径混比**：产品默认 SLA 与论文测试床峰值不得并列而不标注出处分级。
3. **每页页脚必有来源**：`citation` 参数必须列出本页所有引用及其分级（例：`来源：C4 Table I（HPCA'25，同行评审）· C4D 文档（厂商自报）· 损失拆解[推算]`）。

---

## 4. 排版与可读性底线

- **标题单行化**：`add_academic_chrome` 含右侧 `note_right` 时，标题宽度为 `8.35"`，中文标题控制在 **22–24 字以内**，避免出现 1–2 字孤行折行。
- **多栏必须齐底**：凡双栏/三栏或“左图解 + 右说明”，结尾必须调用 `s.balance_columns([col_r], divider_xs=[...], ref_y0=..., ref_y1=..., divider_color=BORDER_SUBTLE)`，禁止短栏顶格悬空。
- **整页光学居中**：常规内容页与图解页收尾调用 `s.center_content_vertically()`；对外布道页与封面保持手工设计的黄金留白。
- **信息量上限**：
  - 图解页型：每页 1 个核心图解 + 右侧/底部 ≤ 4 条要点；环形图切片 ≤ 5 项；架构分层 3–5 层；流程链 3–5 步；链路图 3–5 通道。
  - 对外布道页：1 个超大数字 + 1 句 20 字内主结论 + ≤ 3 行说明 + 1 个主角图解。
  - 学术高密度页：表格行高交由 `add_academic_table` 自动估算，表头底线推荐 `header_rule_color=INK_PRIMARY`。

---

## 5. 可直接复用的生成 Prompt 模板

```markdown
请使用 `presentations/gemini-academic-template/gemini_academic_engine.py` 编写 Python 脚本生成一份原生 OOXML `.pptx` 演示文稿。

硬性约束：
1. 100% 原生矢量，禁止插入位图图片或外部依赖。
2. 按内容节奏混用四类页型：拓扑封面、图解页型（优先调用 `topology_grid` / `layer_diagram` / `flow_chain_v` / `donut` / `nested_hierarchy` / `channel_diagram`）、学术高密度页型（仅参数表与文献核对）、对外布道版式（`add_evangelism_chrome`，低密度大字+图解主角）。
3. 严格执行配色纪律：墨色标题 `#1F242A`、深灰正文 `#2B333C`、浅灰次要 `#54606E/#7A8694`；`TEXT_GRAD_BRAND` 渐变仅用于封面关键词与关键主角数字；`ROSE_ALERT` 玫瑰红仅用于故障/风险/瓶颈点；严禁彩色顶条、彩色竖条、图标瓷砖和饱和 AI 配色。
4. 所有量化数字必须标明出处分级（同行评审 / 预印本 / 厂商自报 / [推算]），每页页脚必须填写完整来源。
5. 多栏页必须调用 `balance_columns(...)`，常规页收尾调用 `center_content_vertically()`；中文标题控制在 23 字以内确保单行不折行。
6. 生成后执行脚本确认 `Build-time warnings: 0`，校验全部 slide XML 合法，并逐页渲染目检无文字溢出、无箭头压字、无底栏裁切。
```

---

## 6. 交付前 QA 自检清单

- [ ] `python3 <your_build_script>.py` 输出 `Build-time warnings: 0`
- [ ] 全部 `ppt/slides/slide*.xml` 通过 `xml.etree.ElementTree` 解析校验
- [ ] 全套所有主标题均为利落单行，无 1–2 字孤行折行
- [ ] 封面外无彩色顶条、无彩色竖条、无图标瓷砖、无越界渐变
- [ ] 玫瑰红仅出现在真实故障、风险点、瓶颈或能力缺口处
- [ ] 矢量箭头与标签/节点之间无重叠遮挡，圆角弧度视觉统一
- [ ] 每个多栏页左右/三栏齐顶齐底，竖分割线长度精确匹配
- [ ] 每个核心数字均已标注出处分级且页脚来源完整
