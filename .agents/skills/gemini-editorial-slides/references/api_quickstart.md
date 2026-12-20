# Gemini Academic Engine v2.1 — Cold-Start API Quickstart

## 1. Boilerplate Import (Never call `get_skill_resources` on the 107 KB engine!)

```python
import os, sys

# Locate engine directly on disk (workspace skill -> user skill -> repo fallback)
for candidate in [
    os.path.abspath(".agents/skills/gemini-editorial-slides/scripts"),
    os.path.expanduser("~/.gemini/skills/gemini-editorial-slides/scripts"),
    os.path.abspath("presentations/gemini-academic-template"),
]:
    if os.path.isfile(os.path.join(candidate, "gemini_academic_engine.py")):
        sys.path.insert(0, candidate)
        break

from gemini_academic_engine import (
    SlideBuilder, FlowColumn, write_pptx,
    BG_HERO_SKY, COVER_STARDUST, TEXT_GRAD_BRAND,
    INK_PRIMARY, INK_BODY, INK_MUTED, INK_SUBTLE, WHITE,
    SURFACE_BAND, ICE_FOCUS, ICE_FOCUS_BORDER,
    BORDER_SUBTLE, BORDER_MID, DONUT_MONOCHROME,
    ROSE_ALERT, ROSE_BG, ROSE_BORDER,
)
```

> **CRITICAL PARAMETER DEFAULTS TO OVERRIDE** (for strict Google Editorial 2026 airy style):
> - `write_pptx(output_path, slides)` — **`output_path` is FIRST, `slides` is SECOND!**
> - `col.section_head(title, color=INK_PRIMARY)` — always pass `color=INK_PRIMARY`.
> - `col.callout(text, label=..., style="surface"|"focus"|"rose")` — always pass `style=` (default is legacy `"mint"`).
> - `col.table(..., header_rule_color=INK_PRIMARY)` — always pass `header_rule_color=INK_PRIMARY`.
> - `s.balance_columns([col_r], divider_xs=[...], ref_y0=..., ref_y1=..., divider_color=BORDER_SUBTLE)` — always pass `divider_color=BORDER_SUBTLE`.

---

## 2. Slide Chrome & Finalization

```python
# Standard Academic / Diagram slide (header ends y=1.24", body y=1.44..6.68", footer y=6.93")
s = SlideBuilder("S02 Architecture")
s.add_academic_chrome(
    kicker="01 架构层 · 核心分层",
    title="不超过 23 字的利落单行中文主标题",
    note_right="右栏补充说明（可两行）\n玫瑰红仅标风险",
    citation="来源：论文简称（OSDI'26，同行评审）· 文档（厂商自报）",
    page_num=2, total=10, deck_short="主题简称",  # <=8 CJK chars
    top_bar=False,
)
# ... add content ...
s.balance_columns([col_l, col_r], divider_xs=[8.88], divider_color=BORDER_SUBTLE)
s.center_content_vertically()

# Low-density Evangelism / Keynote slide (do NOT call center_content_vertically)
sk = SlideBuilder("S08 Keynote")
sk.add_evangelism_chrome("核心结论", "来源：...", page_num=8, total=10, deck_short="主题简称")
```

---

## 3. Cover Variant (Airy Sky Gradient + Floating Topology)

```python
s1 = SlideBuilder("S01 Cover")
s1.bg_gradient(*BG_HERO_SKY)
s1.add_stardust(COVER_STARDUST)
s1.add_text(0.72, 0.72, 5.6, 0.26, "TECHNICAL BRIEF  ·  2026", size=9.8, color=INK_MUTED, bold=True, pad_lr=0, pad_tb=0)
s1.add_text(0.72, 1.15, 5.5, 1.75, [
    {"text": "大规模集群", "size": 34.0, "color": INK_PRIMARY, "bold": True, "line_spacing": 1.15, "space_after": 4},
    {"runs": [
        {"text": "容错与自愈", "size": 34.0, "gradient": TEXT_GRAD_BRAND, "bold": True},
        {"text": "基础设施", "size": 34.0, "color": INK_PRIMARY, "bold": True},
    ], "line_spacing": 1.15},
], pad_lr=0, pad_tb=0)

# Provenance pills
px = 0.72
for tier in ("peer", "preprint", "vendor", "inferred"):
    px += s1.add_provenance_tag(px, 5.60, tier, size=8.6) + 0.12

# Floating white Antigravity card on right
s1.topology_grid(
    6.48, 0.96, 6.20, 5.05,
    rows=4, cols=4, row_labels=["Rack 0", "Rack 1", "Rack 2", "Rack 3"],
    fault_nodes=[{"pos": (0, 2), "label": "N-03 · Hang"}, {"pos": (2, 1), "label": "N-10 · SDC"}],
    isolated_nodes=[(0, 3), (2, 3)], highlight_nodes=[(0, 0)],
    title="集群弹性拓扑示意", subtitle="温备池热替换 < 65 s",
    legend=True, framed=True, floating=True,
)
```

---

## 4. Six Native Vector Diagram Components (Exact Dict Keys)

### A. `layer_diagram`
```python
s.layer_diagram(
    0.64, 1.44, 8.10, 5.10,
    layers=[
        {"name": "L3 控制层", "sub": "可复用", "tone": "white", "modules": [
            {"title": "调度器", "sub": "温备热替换", "tone": "focus", "flex": 1.2},  # soft #EDF3FA
            {"title": "快照管理", "sub": "异步持久化", "flex": 1.0},
        ]},
        {"name": "L2 通信层", "sub": "高风险", "tone": "surface", "modules": [
            {"title": "自研 CCL", "sub": "脱离 NCCL", "tone": "rose", "flex": 1.0},
        ]},
    ],
    flows=[
        {"between": (0, 1), "x_frac": 0.25, "direction": "both", "label": "控制流", "style": "dashed"},
        {"between": (0, 1), "x_frac": 0.72, "direction": "up", "label": "故障上报", "style": "rose"},
    ],
    label_col_w=1.48, band_gap=0.38,
)
```

### B. `flow_chain_v`
```python
s.flow_chain_v(
    0.64, 1.46, 7.60, 5.10,
    steps=[
        {"num": "01", "title": "在线采样", "desc": "前向轻量校验。", "metric": "0.86%", "metric_sub": "同行评审", "transition": "发现异常触发复核", "tone": "normal"},
        {"num": "02", "title": "快速定位", "desc": "逐层签名比对。", "metric": "<1 小时", "metric_sub": "同行评审", "tone": "focus"},  # positive -> focus, NEVER rose!
    ],
    loop_back=(1, 0, "绕过离线\n盲区闭环"),  # optional dashed rose feedback loop
)
```

### C. `donut`
```python
s.donut(
    0.64, 1.76, 7.70, 2.75,
    segments=[
        {"label": "HBM3 故障", "value": 22.9, "val_text": "22.9%", "sub": "首要根因", "risk": True},
        {"label": "PCIe 链路", "value": 18.0, "val_text": "18.0%", "sub": "卡间互联"},
        {"label": "其他系统", "value": 59.1, "val_text": "59.1%", "sub": "CPU/电源"},
    ],
    center_value="40.9%", center_label="HBM3 + PCIe", center_gradient=True, legend_pos="right",
)
```

### D. `nested_hierarchy`
```python
s.nested_hierarchy(
    0.64, 1.46, 12.05, 5.10,
    levels=[
        {"title": "L3 集群调度层", "sub": "统一压测", "badge": "P0 破局点", "tone": "surface"},
        {"title": "L1 单卡基板（8×GPU）", "sub": "HBM3e", "badge": "最深盲区", "tone": "rose",
         "leaf_grid": {"rows": 2, "cols": 4, "labels": [f"GPU {i}" for i in range(8)], "faults": [(1, 2)]}},
    ],
    callouts=[
        {"level": 0, "title": "空白 02", "desc": "缺少标准化混沌注入基线。"},
        {"level": 1, "title": "空白 01", "desc": "缺少在线软校验拦截 SDC。", "risk": True},
    ],
)
```

### E. `channel_diagram`
```python
s.channel_diagram(
    0.64, 1.44, 12.05, 4.10,
    left_node={"title": "Trainer 池", "sub": "RL Actor", "items": ["局部权重", "Top-k 掩码"]},
    right_node={"title": "Rollout 池", "sub": "Inference", "items": ["直写区", "双缓冲"]},
    channels=[
        {"label": "通道 A · 稀疏同步", "spec": "60–101× 压缩 · 10.5 s", "direction": "right", "style": "solid"},
        {"label": "风险基线 · 裸 TCP 回退", "spec": "约 5 min [推算]", "direction": "right", "style": "rose",
         "risk": {"pos": 0.50, "tag": "吞吐断崖", "detail": "全量搬运致推理池停摆"}},
    ],
)
```

### F. `add_compact_bars` + `FlowColumn`
```python
b_idx = len(s.shapes)
b_h = s.add_compact_bars(
    0.64, 1.78, 7.55,
    [
        {"label": "方案 A（同行评审）", "val": 97.0, "val_text": "97.0%", "color": DONUT_MONOCHROME[0], "val_color": INK_PRIMARY, "val_bold": True},
        {"label": "风险基线 [推算]", "val": 44.0, "val_text": "44.0% 崩塌", "color": ROSE_ALERT, "val_color": ROSE_ALERT, "val_bold": True},
    ],
    max_val=100.0, row_h=0.66, label_w=2.45, val_w=1.22, bar_h=0.16, font_size=10.2,
)
col_l = FlowColumn(s, 0.64, 1.44, 7.55, y_max=6.66)
col_l.track_bars(b_idx, 1.44, 0.34 + b_h, space_after=0.16)
col_l.callout("结论说明。", label="核心机理", style="surface", size=9.8)

col_r = FlowColumn(s, 8.58, 1.44, 4.10, y_max=6.66)
col_r.section_head("核对要点", color=INK_PRIMARY)
col_r.kv_rows([
    ("指标一", "普通说明（同行评审）。"),
    ("高危项", "风险说明（预印本）。", ROSE_ALERT),  # optional 3rd element = key color
], key_w=0.88, key_size=9.5, val_size=9.6, key_color=INK_MUTED, val_color=INK_BODY)
col_r.callout("红线说明。", label="高危警示", style="rose", size=9.6)

# Academic table inside FlowColumn:
# col.table([1.6, 2.5, 3.9], [header_row, row1, ...], highlight_rows=[2], highlight_row_colors={2: ROSE_BG}, header_rule_color=INK_PRIMARY)
# Any cell may be str or {"text": str, "color": hex, "bold": bool, "bg": hex}
```

## 5. Saving & Running QA
```python
write_pptx("output.pptx", slides)  # prints: Generated output.pptx (... slides) | Build-time warnings: 0
```
Then run:
```bash
python3 "$HOME/.gemini/skills/gemini-editorial-slides/scripts/render_pptx.py" output.pptx ./qa_render --scale 1.25
```
