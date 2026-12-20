# Gemini Editorial 2026 · Academic & Diagram-Enhanced PPTX Engine (v2.1)

基于 [Google Editorial 2026 Design Tokens](../../tokens/google-editorial-2026.md) 扩展的**学术高密度 + 原生矢量图解 PPT 引擎**。纯 Python 标准库实现，**100% 原生 OpenXML 矢量图形、连接线箭头、贝塞尔环形与可编辑表格（零外部依赖、零位图）**，跨 PowerPoint / Keynote / WPS / Google Slides 无损编辑。

## 目录与交付物

| 文件 | 说明 |
| :--- | :--- |
| [gemini_academic_engine.py](gemini_academic_engine.py) | 核心原生 OOXML 引擎（流式多栏均衡 + 6 类矢量图解组件 + 4 类页型骨架 + 出处徽章 + 空气感表面） |
| [Gemini_Diagram_Archetypes_Showcase.pptx](Gemini_Diagram_Archetypes_Showcase.pptx) | **9 页全页型与全图解组件样张**（覆盖 4 类页型 × 6 类图解组件，0 构建告警 / 0 溢出告警） |
| [build_archetype_showcase.py](build_archetype_showcase.py) | 9 页图解版式样张生成脚本 |
| [PAI_20_Academic_Gemini_Editorial.pptx](PAI_20_Academic_Gemini_Editorial.pptx) | 20 页阿里云 PAI 容错高密度实战样张（单页 900–1,434 字，0 构建告警 / 0 溢出告警） |
| [build_pai_20_demo.py](build_pai_20_demo.py) | 20 页高密度样张生成脚本 |
| [PROMPT_GUIDE.md](PROMPT_GUIDE.md) | **AI Prompt 与创作规范**（可直接粘贴给 Agent / LLM 生成新 deck，含选型规则、Google Slides 实机 QA 闭环、自检清单） |

---

## 一、四类模板页型与选型矩阵

不要整套 PPT 全用同一种高密度表格页！按每页的**核心叙事任务**选择页型，让整套演示有呼吸与节奏：

| 页型 | 适用场景 | 核心特征与推荐骨架 | 样张参考 |
| :--- | :--- | :--- | :--- |
| **1. 封面变体（带漂浮拓扑示意）** | 技术报告 / 架构评审 / 峰会开篇 | 极浅冰蓝渐白底 + 墨色主标题（仅关键词用品牌渐变）+ 右侧漂浮白卡 `topology_grid(..., floating=True)` + 出处分级胶囊 | `Showcase S01` |
| **2. 图解页型（架构/流程/构成/链路/层级）** | 讲清系统分层、闭环耗时、故障占比、爆炸半径、链路风险 | `add_academic_chrome` + 左侧/主体大面积矢量图解（占 60%–70%）+ 右侧/底部精炼结论（`FlowColumn` + `balance_columns`） | `Showcase S02–S06` |
| **3. 学术高密度页型** | 参数对照矩阵、接口规格、状态机详表、论文卡片、文献核对 | `add_academic_chrome` + `add_academic_table` + `FlowColumn` + 原生透明细线 `kv_rows` + `balance_columns` + `center_content_vertically` | `Showcase S07` / `PAI 20 页` |
| **4. 对外布道版式（低密度大字 + 图解主角）** | 发布会 Keynote、客户宣讲、管理层汇报、章节核心结论页 | `add_evangelism_chrome`（极简无顶线白底）+ 左侧超大渐变关键数字（48–58pt）与一句话墨色金句（≤120 字）+ 右侧 55% 主角图解 | `Showcase S08–S09` |

---

## 二、6 类原生 OOXML 矢量图解组件 API

所有图解组件均为 `SlideBuilder` 的一等方法，纯原生 `<p:sp>` / `<p:cxnSp>` / `<a:custGeom>` 矢量构成，零位图、无限缩放清晰：

| 方法 | 中文名 | 典型场景 | 关键参数 |
| :--- | :--- | :--- | :--- |
| `s.topology_grid(x, y, w, h, ...)` | **集群拓扑网格** | 万卡集群视图、故障点高亮、备机隔离与热替换 | `rows`, `cols`, `fault_nodes=[{"pos":(r,c),"label":...}]`, `isolated_nodes`, `highlight_nodes`, `row_labels`, `show_links`, `legend`, `floating=True` |
| `s.layer_diagram(x, y, w, h, layers, flows=...)` | **分层架构图** | 软硬件分层、控制面/数据面解耦、跨层流向 | `layers=[{"name","sub","modules":[...]}]`, `flows=[{"between":(i,j),"x_frac","direction":"both"\|"down"\|"up","label","style":"solid"\|"dashed"\|"rose"}]` |
| `s.flow_chain_v(x, y, w, h, steps, loop_back=...)` | **纵向流程链** | 检测→隔离→恢复→验证闭环、耗时瓶颈与回退路径 | `steps=[{"num","title","desc","metric","metric_sub","transition","tone":"normal"\|"focus"\|"rose"}]`, `loop_back=(from_idx, to_idx, label)` |
| `s.donut(x, y, w, h, segments, ...)` | **环形构成图** | 故障根因构成、停机耗时占比、资源分布（≤5 项） | `segments=[{"label","value","val_text","sub","risk":bool}]`, `center_value`, `center_label`, `center_gradient=True`, `legend_pos="right"\|"bottom"` |
| `s.nested_hierarchy(x, y, w, h, levels, callouts=...)` | **嵌套层级图** | 集群→节点→芯片包含关系、爆炸半径与隔离域 | `levels=[{"title","sub","badge","sibling_label","leaf_grid":{...}}]`, `callouts=[{"level","title","desc","risk":bool}]` |
| `s.channel_diagram(x, y, w, h, left_node=..., right_node=..., channels=...)` | **多通道链路图** | 训练网/NVLink/控制面/存储并行通道与链路风险点 | `left_node`, `right_node`, `channels=[{"label","spec","direction","style","risk":{"pos","tag","detail"}}]` |

### 快速调用示例

```python
from gemini_academic_engine import (
    SlideBuilder, FlowColumn, TEXT_GRAD_BRAND, BORDER_SUBTLE, INK_PRIMARY, ROSE_ALERT, write_pptx
)

s = SlideBuilder("Architecture")
s.add_academic_chrome(
    "图解页型 · 架构视图",
    "四层容错架构：控制流下沉编排层，数据流留通信层",
    "实线 = 数据流 · 虚线 = 控制流",
    "来源：C4（HPCA'25，同行评审）· PAI 产品文档（厂商自报）",
    page_num=2, total=9, deck_short="架构评审"
)

s.layer_diagram(
    0.64, 1.44, 8.10, 5.12,
    layers=[
        {"name": "训练框架层", "sub": "Runtime", "tone": "white", "modules": [
            {"title": "Megatron", "sub": "3D 并行"},
            {"title": "无感恢复", "sub": "未产品化缺口", "tone": "rose"},
        ]},
        {"name": "作业编排层", "sub": "Control", "tone": "surface", "modules": [
            {"title": "JobMaster", "sub": "状态机与重调度", "tone": "focus"},
            {"title": "节点隔离", "sub": "备机热替换"},
        ]},
    ],
    flows=[
        {"between": (0, 1), "x_frac": 0.25, "direction": "both", "label": "控制流 · 心跳 / 重启", "style": "dashed"},
        {"between": (0, 1), "x_frac": 0.72, "direction": "down", "label": "数据流 · 状态快照", "style": "solid"},
    ],
)

col = FlowColumn(s, 9.04, 1.44, 3.65)
col.section_head("层间解耦原则", color=INK_PRIMARY)
col.kv_rows([("核心缺口", "训练框架层尚缺生产级弹性恢复。", ROSE_ALERT)])
s.balance_columns([col], divider_xs=[8.88], ref_y0=1.44, ref_y1=6.56, divider_color=BORDER_SUBTLE)
s.center_content_vertically()
```

### 配套通用排版与微件 API
- **跨端抗字体偏移**：`FlowColumn.kv_rows(...)`（原生透明细线 `<a:tbl>`，`anchor="ctr"`）与 `add_callout(...)`（无边框柔灰/淡冰蓝单形状垂直居中）。
- **多栏自动齐底与光学居中**：`SlideBuilder.balance_columns(...)` / `FlowColumn.balance_to(...)` 与 `SlideBuilder.center_content_vertically(...)`。
- **低密度布道页骨架**：`SlideBuilder.add_evangelism_chrome(kicker, citation, page_num, total, deck_short)`。
- **矢量箭头与出处徽章**：`SlideBuilder.add_arrow(...)`、`SlideBuilder.add_provenance_tag(x, y, tier, detail=...)`。

---

## 三、配色纪律（Google Editorial 2026 空气编辑风，零妥协）

为避免“AI 生成味”和冷硬线框噪音，全套模板强制执行以下克制编辑风色板：

| 视觉角色 | Token / Hex | 允许使用范围 |
| :--- | :--- | :--- |
| **墨色标题** | `INK_PRIMARY` `#1F242A` | 主标题、表头、图解一级节点名 |
| **深灰正文** | `INK_BODY` `#2B333C` | 正文段落、表格数据单元格、图解说明 |
| **浅灰次要** | `INK_MUTED` `#54606E` / `INK_SUBTLE` `#7A8694` | Kicker、副说明、坐标/规格标签、页脚出处、次要箭头 |
| **空气柔灰与极轻细线** | `SURFACE_BAND` `#F8F9FA` / `BORDER_SUBTLE` `#E2E8F0` | 无边框带状容器、辅助卡、底注卡、极细分割线 |
| **淡冰蓝聚焦态** | `ICE_FOCUS` `#EDF3FA` / `ICE_FOCUS_BORDER` `#CBD9EC` | 核心模块（`tone="focus"`）、正向突破步骤、P0 焦点卡（替代生硬纯黑实心块） |
| **温润炭灰数据阶** | `DONUT_MONOCHROME` `["334155", "5B6B7F", "8A99AC", "BDC7D4", "E2E8F0"]` | 环形图常规切片、排名条形图冷阶 |
| **品牌渐变** | `TEXT_GRAD_BRAND` `#174EA6 → #1A73E8 → #5B6DF8` | **仅限两处**：① 封面核心关键词；② 关键主角数字（如布道页大数字、环形中心总量） |
| **玫瑰红** | `ROSE_ALERT` `#C8374D` / `ROSE_BG` `#FDF1F3` / `ROSE_BORDER` `#E8A4AF` | **仅限故障、风险点、主瓶颈、能力空白与失控回退路径**（严禁用于正向指标） |

### 明确禁止项（Hard Bans）
1. **禁止纯黑实心块与粗黑外框**：禁止在模块/卡片上使用死黑底块或 `≥1pt` 纯黑边框，改用无边框柔灰 `#F8F9FA`、淡冰蓝 `#EDF3FA` 或漂浮白卡 `floating=True`。
2. **禁止彩色顶条**：正文页顶部默认无任何彩色横条（`add_academic_chrome(..., top_bar=False)`）。
3. **禁止彩色竖条**：禁止在卡片、公式条或标题左侧加 3–4px 彩色装饰竖条。
4. **禁止图标瓷砖（Icon Tiles）**：禁止堆砌彩色圆角方底 emoji / 装饰小图标，用真实矢量结构图解表达含义。
5. **禁止饱和 AI 配色与框套框**：禁止紫粉霓虹渐变、赛博暗黑荧光、多色彩虹卡片或无意义的框内套框。

---

## 四、数字出处标注规范

凡涉及性能、故障率、延迟、占比、规模等量化结论，**必须区分证据等级并落位页脚来源**，严禁混写不同口径：

| 级别 | 标识 / `add_provenance_tag` tier | 适用范围 | 书写要求 |
| :--- | :--- | :--- | :--- |
| **同行评审** | `同行评审`（`tier="peer"`） | SIGCOMM / NSDI / OSDI / HPCA / ATC / SC 等正式会议/期刊论文 | 注明论文简称与章节/图表号（如 `C4 Table I, HPCA'25`） |
| **预印本** | `预印本`（`tier="preprint"`） | arXiv 预印本或未正式发表工作 | 注明版本号，并明示“测试床 / 无生产部署声明”等边界 |
| **厂商自报** | `厂商自报`（`tier="vendor"`） | 云厂商产品文档、Release Notes、官方博客、大会演讲 | 注明文档日期或版本，严禁与论文实测值无说明混比 |
| **推算值** | `[推算]` / `[inferred]`（`tier="inferred"`） | 经公式反推、归一化换算或读图估算所得数字 | 必须显式加注 `[推算]` / `[inferred]` 并交代假设 |

**页脚强制规范**：每页底部统一通过 `citation` 参数写出本页全部引用清单（格式：`来源：名称（会议/年份，分级）· ...`）。

---

## 五、样张生成与验证

```bash
# 1. 生成 9 页全页型与 6 类图解组件样张（验证 0 构建告警）
python3 build_archetype_showcase.py

# 2. 生成 20 页高密度学术实战样张（验证 0 构建告警）
python3 build_pai_20_demo.py
```

详细 AI 生成 Prompt 与逐页 QA 检查清单见 [PROMPT_GUIDE.md](PROMPT_GUIDE.md)。
