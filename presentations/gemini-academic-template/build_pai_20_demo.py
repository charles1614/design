#!/usr/bin/env python3
"""
Apply 20 representative high-density slides from `阿里云_PAI_大规模训练容错体系.pptx`
onto the Google Editorial 2026 Academic PPTX Engine (`gemini_academic_engine.py`).

Tests every major layout archetype (Cover, TOC, Overview Table, Hybrid Table+Bars,
11-Bar Dense Chart, 5-Stage Architecture, 3-Col Timeline, 10x4 Dense Table, Dual Tables,
Stacked Breakdown, 2x4 KPI Grid, Math Formula + 6x6 Matrix, 100K Scaling Dual Tables,
Reverse-Engineering Decomposition, 3-Tier Budget Cards, 1,361-char Spec Table,
3-Col State Machine, 1,434-char Dual Code Roadmap, and Academic Paper Card).
"""

import os
from gemini_academic_engine import (
    SlideBuilder, FlowColumn, write_pptx,
    BG_HERO_SKY, WHITE, GRAY_SURFACE, GRAY_SUBTLE, ICE_TINT, ICE_ROW, MINT_ROW, CORAL_ROW,
    HOVER_MINT_SKY, HOVER_LAVENDER, HOVER_ICE, HOVER_CORAL, SKY_ACCENT_GRAD, SPARKLE_SKY,
    INK_PRIMARY, INK_BODY, INK_MUTED, INK_SUBTLE,
    BLUE_PRIMARY, BLUE_DEEP, BLUE_KICKER, GREEN_POS, GREEN_BG, CORAL_ALERT, CORAL_BAR, AMBER_WARN,
    RULE_HEADER, RULE_LIGHT, RULE_STRONG, COVER_STARDUST,
)

TOTAL = 20


def build_20_slides():
    slides = []

    # =========================================================================
    # SLIDE 01 (PAI S01): Hero Cover — Ice-Sky + Stardust + 2x2 Metric Cards + Pill Bar
    # =========================================================================
    s1 = SlideBuilder("Cover")
    s1.bg_gradient(*BG_HERO_SKY)
    s1.add_stardust(COVER_STARDUST)
    s1.add_sparkle(12.12, 0.34, 0.50, gradient=SPARKLE_SKY, name="Jewel Sparkle")
    s1.add_sparkle(12.68, 0.24, 0.15, fill="67B7FF", fill_alpha=70, name="Mini Glint")

    s1.add_text(0.68, 0.96, 6.8, 0.28, "REFERENCE DECK  ·  2026-12-19  ·  20 页高密度样张", size=10.5, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    s1.add_text(0.68, 1.38, 6.7, 1.48, "阿里云 PAI\n大规模训练容错体系", size=40, color=INK_PRIMARY, bold=True, line_spacing=1.14, pad_lr=0, pad_tb=0)
    s1.add_rect(0.68, 3.04, 1.15, 0.045, gradient=SKY_ACCENT_GRAD, radius=50000)
    s1.add_text(0.68, 3.24, 6.6, 0.34, "检测 → 诊断 → 隔离 → 恢复 → 网络  ·  2020 → 2026", size=13.0, color=BLUE_DEEP, bold=True, pad_lr=0, pad_tb=0)
    s1.add_text(
        0.68, 3.70, 6.5, 1.05,
        "所有数字取自论文正文与 help.aliyun.com 产品文档，每页底部给出来源；本文推算值标 [inferred]。完整依据见 PAI 容错实现级参考（rev 210）。",
        size=11.0, color=INK_MUTED, line_spacing=1.45, pad_lr=0, pad_tb=0
    )

    # Right 2x2 luminous metric cards
    cover_kpis = [
        (7.52, 1.38, "0.33 F/kGd", "C4 Table I：4,096 GPU 作业一个月 40 次 crash，40 / (4,096 × 30) × 1,000", False),
        (10.16, 1.38, "25 min", "2023-12 每次故障总损失，由 C4 Table III 反推；区间 12–34 min [inferred]", True),
        (7.52, 3.30, "180 s", "C4D Error 自动隔离阈值，C4D_HANG_TIMEOUT 10 s × 18", False),
        (10.16, 3.30, "6.47 min", "8,192 GPU 作业平均重启（TrainMover 表 1，未具名云厂商）", False),
    ]
    for kx, ky, kval, kdesc, is_focus in cover_kpis:
        if is_focus:
            s1.add_rect(kx, ky, 2.48, 1.72, gradient=HOVER_MINT_SKY, line_color="C8DFEE", line_pt=0.85, radius=12000, shadow=True)
        else:
            s1.add_rect(kx, ky, 2.48, 1.72, fill=WHITE, fill_alpha=88, line_color="DCE8F5", line_pt=0.85, radius=12000, shadow=True)
        s1.add_text(kx + 0.18, ky + 0.18, 2.12, 0.50, kval, size=24, color=BLUE_DEEP if is_focus else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s1.add_hline(kx + 0.18, ky + 0.74, 2.12, color="DCE8F5", pt=0.75)
        s1.add_text(kx + 0.18, ky + 0.84, 2.12, 0.76, kdesc, size=9.6, color=INK_MUTED, line_spacing=1.32, pad_lr=0, pad_tb=0)

    # Bottom floating Antigravity bar with 13 component tags + right summary block
    s1.add_rect(0.68, 5.42, 11.97, 1.12, fill=WHITE, line_color="D5E3F3", line_pt=1.0, radius=18000, shadow=True)
    tags_r1 = ["AIMaster", "C4D / ACCL", "SanityCheck", "Aegis", "GREYHOUND", "EROICA", "EasyCkpt"]
    tags_r2 = ["TrainMover", "HPN", "C4P", "Stellar", "SkeletonHunter", "PAI-EAS"]
    tx = 0.90
    for tg in tags_r1:
        tw = max(0.88, len(tg) * 0.092 + 0.34)
        s1.add_pill(tx, 5.56, tw, 0.32, tg, fill=GRAY_SURFACE, color=INK_PRIMARY, size=9.2, bold=True)
        tx += tw + 0.10
    tx = 0.90
    for tg in tags_r2:
        tw = max(0.86, len(tg) * 0.092 + 0.34)
        s1.add_pill(tx, 5.98, tw, 0.32, tg, fill=ICE_TINT, color=BLUE_DEEP, size=9.2, bold=True)
        tx += tw + 0.10
    s1.add_vline(9.28, 5.60, 0.76, color=RULE_HEADER, pt=0.85)
    s1.add_text(9.48, 5.62, 2.40, 0.30, "13 个核心组件 · 17 篇顶会论文", size=10.2, color=INK_PRIMARY, bold=True, valign="ctr", pad_lr=0, pad_tb=0)
    s1.add_text(9.48, 5.96, 2.40, 0.28, "覆盖 2020–2026 全栈容错演进", size=9.4, color=INK_MUTED, valign="ctr", pad_lr=0, pad_tb=0)
    s1.add_action_arrow(12.06, 5.80, 0.38)

    s1.add_text(0.68, 6.88, 9.5, 0.26, "来源：C4 HPCA'25 · AIMaster 文档 · TrainMover OSDI'26", size=9.2, color=INK_SUBTLE, pad_lr=0, pad_tb=0)
    s1.add_text(11.30, 6.88, 1.35, 0.26, f"PAI 容错  ·  01 / {TOTAL:02d}", size=9.2, color=INK_MUTED, bold=True, align="r", pad_lr=0, pad_tb=0)
    slides.append(s1)

    # =========================================================================
    # SLIDE 02 (PAI S02): Contents — 6-Part Index + Core Thesis & Evidence Tiers
    # =========================================================================
    s2 = SlideBuilder("Contents")
    s2.add_academic_chrome(
        "CONTENTS  ·  20 页精选导览",
        "六个部分，原版 74 页（本样张抽取 20 页典型版式）",
        "时间跨度 2020（EFLOPS）至 2026-12（EasyCkpt 文档最后修改）",
        "完整文档：PAI 容错实现级参考（15 节，章节号在各页注明）",
        2, TOTAL
    )
    sections = [
        ("01", "原 p.03–09", "背景与全景", "故障画像、类型与代价、组件地图、演进与宣传口径", True),
        ("02", "原 p.10–39", "容错链路逐层", "检测、诊断、隔离与自愈、恢复、网络、推理", False),
        ("03", "原 p.40–45", "量化与同行对比", "ETTR 模型、规模外推、C4 反推、同行对比", False),
        ("04", "原 p.46–49", "复刻目标与缺口", "三档参数、设计约束与参考设计、未公开数据", False),
        ("05", "原 p.50–58", "从零实现规格", "四个组件与 CCL 层：复核、接口、状态机、代码路线", False),
        ("附录", "原 p.59–74", "论文卡片", "查阅指南与 15 张卡片，按正文首次引用排序", False),
    ]
    cw, ch, gx, gy = 2.46, 2.18, 0.18, 0.22
    for idx, (num, pages, title_s, desc_s, is_focus) in enumerate(sections):
        col = idx % 3
        row = idx // 3
        cx = 0.64 + col * (cw + gx)
        cy = 1.50 + row * (ch + gy)
        if is_focus:
            s2.add_rect(cx, cy, cw, ch, gradient=HOVER_MINT_SKY, radius=12000)
        else:
            s2.add_rect(cx, cy, cw, ch, fill=GRAY_SURFACE, radius=12000)
        s2.add_pill(cx + 0.16, cy + 0.18, 0.64, 0.30, num, fill=WHITE, color=BLUE_PRIMARY if is_focus else INK_MUTED, size=9.8, bold=True)
        s2.add_text(cx + 0.88, cy + 0.18, cw - 1.04, 0.30, pages, size=9.2, color=INK_SUBTLE, align="r", valign="ctr", pad_lr=0, pad_tb=0)
        s2.add_text(cx + 0.16, cy + 0.62, cw - 0.32, 0.34, title_s, size=14.0, color=INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s2.add_hline(cx + 0.16, cy + 1.04, cw - 0.32, color="DCE6F0" if is_focus else RULE_LIGHT, pt=0.75)
        s2.add_text(cx + 0.16, cy + 1.16, cw - 0.32, 0.86, desc_s, size=10.2, color=INK_BODY, line_spacing=1.38, pad_lr=0, pad_tb=0)

    r2 = FlowColumn(s2, 8.86, 1.50, 3.83, y_max=6.70)
    r2.callout(
        "PAI 的公开组件覆盖五层链路。按 C4 2023-12 数据反推，每次故障损失约 25 min，其中诊断与隔离约 16 min。97% 以上 ETTR 需要同时压缩这一项与 180 s 的检测阈值，并缩短作业级重启 [inferred]。",
        label="主要论点", style="lavender", size=10.4, line_spacing=1.38, space_after=0.18
    )
    r2.section_head("来源等级（证据权重）", color=BLUE_KICKER, size=10.8)
    r2.kv_rows([
        ("T1", "同行评审论文（SIGCOMM / NSDI / OSDI / HPCA / ATC / SC）", BLUE_PRIMARY),
        ("T2", "arXiv 预印本（标注版本与核对差异）", BLUE_KICKER),
        ("T3", "阿里云产品文档（help.aliyun.com，标 meta-date）", INK_MUTED),
        ("T4", "官方博客与演讲 · 媒体转载（仅用于确定宣传口径与日期）", INK_SUBTLE),
    ], key_w=0.44, key_size=9.8, val_size=9.8, row_pad=0.06, line_spacing=1.24)
    s2.balance_columns([r2], divider_xs=[8.62], ref_y0=1.50, ref_y1=1.50 + 2 * ch + gy)
    slides.append(s2)

    # =========================================================================
    # SLIDE 03 (PAI S03): Section 01 Guide — Framing + 6x4 Overview Table
    # =========================================================================
    s3 = SlideBuilder("S03 Guide")
    s3.add_academic_chrome(
        "01 · 本部分导引",
        "PAI 容错面对 0.33 F/kGd 故障率，组件覆盖五个阶段",
        "每部分先读导引页；卡片按需查阅",
        "来源：本部分各页（数字出处见各页底部）· PAI 容错实现级参考 第 3、4 节",
        3, TOTAL
    )
    c3 = FlowColumn(s3, 0.64, 1.42, 12.05, y_max=6.72)
    c3.callout(
        "本 deck 的目的是复刻并改进 PAI 式的大规模训练容错体系。第 1 部分界定问题（故障多频繁、代价多大）与 PAI 现有的答案（组件、演进、宣传数字）；第 2–5 部分依次逐层拆机制、建量化模型、定复刻目标、写实现规格。",
        style="ice", size=10.6, line_spacing=1.36, space_after=0.22
    )
    c3.table(
        [0.92, 2.58, 6.25, 2.30],
        [
            ["页", "这一组页回答的问题", "结论（一句，带关键数字）", "对应论文卡片"],
            ["p.4–p.5", "故障多频繁，由什么构成？", "C4 作业级 0.33 F/kGd，82.5% 的 crash 局限于单节点；Aegis 中 GPU 相关占 45.6%", "C4 p.60、Aegis p.62"],
            ["p.6", "一次故障的代价有多大？", "10K GPU 接入链路约 2.63 天故障一次，约为 ToR 的 140 倍；一次故障约损失 1.5 h [inferred]", "HPN p.61"],
            ["p.7", "PAI 用哪些组件，谁有隔离权？", "预检、检测、诊断、隔离与调度、恢复五个阶段；产品中的自动隔离只有三条路径", "9 张，见 p.59"],
            ["p.8", "2020–2026 如何演进？", "检测内移至 CCL、诊断扩至 fail-slow、检查前移已有产品；恢复路径的研究（TrainMover）未产品化", "TrainMover p.67、ACCL p.64、EFLOPS p.69"],
            ["p.9", "宣传的 93% 与 99% 有无口径？", "只有 2025-04 的 “>93%” 给出时间窗口；没有一个指标给出计算方法或“有效训练时长”定义", "C4 p.60、Aegis p.62"],
        ],
        font_size=10.5, header_size=10.5, highlight_rows={1},
        col_aligns=["l", "l", "l", "l"], bold_cols={0, 1}, col_colors={3: INK_MUTED},
        pad_lr=0.07, pad_tb=0.068, line_spacing=1.26
    )
    slides.append(s3)

    # =========================================================================
    # SLIDE 04 (PAI S04): Hybrid Left Table (6x3) + Right Overlaid Bars & Callout
    # =========================================================================
    s4 = SlideBuilder("S04 Fault Profile")
    s4.add_academic_chrome(
        "01 · 故障画像",
        "作业级 0.33 F/kGd，82.5% 的 crash 局限于单节点",
        "F/kGd = 故障数 / (GPU × 天) × 1,000；MTBF_10K = 2.4 / r 小时",
        "来源：C4 §II-C · Aegis NSDI'25 · Unicron · HPN · GREYHOUND · 文档第 3 节",
        4, TOTAL
    )
    l4 = FlowColumn(s4, 0.64, 1.44, 6.45, y_max=6.72)
    l4.table(
        [1.45, 2.55, 2.45],
        [
            ["来源", "原始数据", "归一化 [inferred]"],
            ["C4 Table I", "4,096 GPU 作业，1 个月 40 次 crash", {"text": "0.33 F/kGd；作业 MTBF 18 h", "bold": True, "color": BLUE_DEEP}],
            ["Aegis Fig. 1", "O(10K) GPU，逐周 113–230 次 critical", "均值 2.24（1.61–3.29），假设 10K GPU"],
            ["Unicron §2.2", "128 GPU 集合每周 1–7 次", "1.12–7.8；73% 为 transient"],
            ["HPN §2.3", "NIC–ToR 链路每月 0.057% 故障", "10K GPU 每 2.63 天一次"],
            ["GREYHOUND", "27 个 512–1,024 GPU 作业中 16 个 fail-slow", "59.3%；平均 JCT +34.59%"],
        ],
        font_size=10.2, header_size=10.3, highlight_rows={1},
        pad_lr=0.06, pad_tb=0.055, line_spacing=1.24, space_after=0.18
    )
    l4.callout(
        "分母不同是相差一个数量级的主要原因：单作业 crash、集群级 critical failure、128 GPU 小集合。C4（0.33）与 ByteRobust 0.20、Llama 3 0.47 处在同一量级。",
        label="口径提示", style="gray", size=10.1, line_spacing=1.34
    )

    r4 = FlowColumn(s4, 7.56, 1.44, 5.13, y_max=6.72)
    r4.section_head("C4 Table I：40 次 crash 的根因", sub_right="灰 = 占比 · 蓝 = 单节点部分", size=10.6, space_after=0.10)
    b4_idx, b4_y0 = len(s4.shapes), r4.y
    bar_h4 = s4.add_compact_bars(
        7.56, r4.y, 5.13,
        [
            {"label": "CUDA Error", "val": 12.5, "sub_val": 12.5, "color": "CBD5E1", "sub_color": BLUE_PRIMARY, "val_text": "12.5% · 单节点 100%", "val_color": INK_BODY},
            {"label": "ECC / NVLink", "val": 27.5, "sub_val": 27.5, "color": "CBD5E1", "sub_color": BLUE_PRIMARY, "val_text": "27.5% · 单节点 100%", "val_color": INK_BODY},
            {"label": "NCCL timeout", "val": 20.0, "sub_val": 15.0, "color": "CBD5E1", "sub_color": BLUE_PRIMARY, "val_text": "20.0% · 单节点 75%", "val_color": INK_BODY},
            {"label": "ACK timeout", "val": 27.5, "sub_val": 22.5, "color": "CBD5E1", "sub_color": BLUE_PRIMARY, "val_text": "27.5% · 单节点 81.8%", "val_color": INK_BODY},
            {"label": "Network / Others", "val": 12.5, "sub_val": 5.0, "color": "CBD5E1", "sub_color": BLUE_PRIMARY, "val_text": "12.5% · 单节点 40%", "val_color": INK_BODY},
        ],
        max_val=30.0, row_h=0.45, label_w=1.35, val_w=1.68, bar_h=0.14, font_size=9.9
    )
    r4.track_bars(b4_idx, b4_y0, bar_h4, space_after=0.18)
    r4.callout(
        "5 + 11 + 6 + 9 + 2 = 33，即 33 / 40 = 82.5% 是“局限于单节点”的比例，而非定位成功率。另据 Aegis：73% 的失败发生在启动后前 10 min。",
        label="核心结论 · 82.5% 单节点局限", style="mint", size=10.2, line_spacing=1.34
    )
    s4.balance_columns([l4, r4], divider_xs=[7.32])
    slides.append(s4)

    # =========================================================================
    # SLIDE 05 (PAI S05): 11-Bar Dense Fault Chart + Right Reconciliation Column
    # =========================================================================
    s5 = SlideBuilder("S05 11-Bar Chart")
    s5.add_academic_chrome(
        "01 · 故障画像",
        "GPU 相关占 45.6%，Aegis 两张图的网络份额不一致",
        "上页给频度，本页给构成：Aegis §2 Fig. 1 计数与 Fig. 2 占比，图注未说明是否同一集群",
        "来源：Aegis NSDI'25 §2 Fig. 1–2 · C4 HPCA'25 §II-C Table I, p. 1248 · Unicron §2.2 · 文档第 3.2 节",
        5, TOTAL
    )
    s5.add_text(0.64, 1.44, 6.28, 0.24, "Aegis Fig. 2：critical failure 类型（蓝 = GPU 相关 45.6%，灰 = 其他）", size=10.5, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    s5.add_hline(0.64, 1.74, 6.28, color=RULE_HEADER, pt=0.85)
    bh5 = s5.add_compact_bars(
        0.64, 1.76, 6.28,
        [
            {"label": "CPU", "val": 13.7, "color": "475569", "val_text": "13.7%"},
            {"label": "GPU execution", "val": 13.1, "color": BLUE_PRIMARY, "val_text": "13.1%", "val_color": BLUE_DEEP, "val_bold": True},
            {"label": "PCIe", "val": 10.4, "color": "475569", "val_text": "10.4%"},
            {"label": "GPU ECC", "val": 10.2, "color": BLUE_PRIMARY, "val_text": "10.2%", "val_color": BLUE_DEEP, "val_bold": True},
            {"label": "NVLink", "val": 9.2, "color": BLUE_PRIMARY, "val_text": "9.2%", "val_color": BLUE_DEEP, "val_bold": True},
            {"label": "NIC", "val": 9.1, "color": "475569", "val_text": "9.1%"},
            {"label": "内存", "val": 9.1, "color": "475569", "val_text": "9.1%"},
            {"label": "GPU 显存", "val": 8.6, "color": BLUE_PRIMARY, "val_text": "8.6%", "val_color": BLUE_DEEP, "val_bold": True},
            {"label": "光模块 / 光纤", "val": 6.7, "color": "475569", "val_text": "6.7%"},
            {"label": "电源 / 风扇", "val": 3.7, "color": "64748B", "val_text": "3.7%"},
            {"label": "CUDA", "val": 3.3, "color": BLUE_PRIMARY, "val_text": "3.3%", "val_color": BLUE_DEEP, "val_bold": True},
            {"label": "磁盘", "val": 1.6, "color": "64748B", "val_text": "1.6%"},
            {"label": "GPU driver", "val": 1.2, "color": BLUE_PRIMARY, "val_text": "1.2%", "val_color": BLUE_DEEP, "val_bold": True},
        ],
        max_val=14.8, row_h=0.348, label_w=1.42, val_w=0.68, bar_h=0.11, font_size=10.2
    )

    r5 = FlowColumn(s5, 7.42, 1.44, 5.27, y_max=6.72)
    r5.section_head("GPU 相关汇总与口径核对", sub_right="与 Aegis 原文一致", size=10.5, space_after=0.08)
    r5.callout(
        "execution 13.1 + ECC 10.2 + NVLink 9.2 + 显存 8.6 + CUDA 3.3 + driver 1.2 = 45.6%",
        label="GPU 相关合计 = 45.6%", style="mint", size=10.2, space_after=0.20
    )
    r5.section_head("网络份额核对：Fig. 1 对 Fig. 2", sub_right="[inferred, 读图]", size=10.5, space_after=0.08)
    r5.kv_rows([
        ("Fig. 1 逐周合计", "硬件 1,430 · 网络 123 · 软件 16 = 1,569"),
        ("Fig. 1 网络", "123 / 1,569 = 7.8%"),
        ("Fig. 2 网络", "NIC + 光模块/光纤 = 9.1 + 6.7 = 15.8%"),
        ("差异比值", "15.8 / 7.8 ≈ 2.0 倍；两图数据集或分类口径可能不同 [inferred]", CORAL_ALERT),
    ], key_w=1.32, key_size=10.0, val_size=10.1, val_bold=True, row_pad=0.068, line_spacing=1.24)
    r5.gap(0.18)
    r5.section_head("其他来源的构成", size=10.5, space_after=0.08)
    r5.bullets([
        "C4 Table I：用户侧表现为 NCCL Error 的 crash 占 12.5 + 27.5 + 20 + 27.5 = 87.5%（35 / 40）。",
        "Unicron §2.2：约 73% 为 transient；硬件故障中 37% 需 drain 节点；资源消耗 top 5% 的任务失败率 43.4%。",
    ], size=10.1, line_spacing=1.32, item_gap=0.10)
    s5.balance_columns([r5], divider_xs=[7.16], ref_y0=1.44, ref_y1=1.76 + bh5)
    slides.append(s5)

    # =========================================================================
    # SLIDE 06 (PAI S07): 5-Stage Component Architecture Map
    # =========================================================================
    s6 = SlideBuilder("S07 Component Map")
    s6.add_academic_chrome(
        "01 · 组件地图",
        "五个阶段，三个组件各自掌握隔离权",
        "频度与代价之后看 PAI 的应对组件；日期为文档首发（meta-date），读于 2026-10 至 12 月",
        "来源：DLC 弹性与容错目录 · PAI 发布记录 · 各组件文档见参考文档第 4.1 节",
        6, TOTAL
    )
    stages = [
        ("01", "预检", "SanityCheck\n(2024-01-04)", "论文：Aegis CBD，功能相近 [inferred]", False),
        ("02", "检测", "AIMaster (2022-11-10)\nC4D (RN 2024-06-19)", "论文：EasyScale SC'23 · C4 HPCA'25", True),
        ("03", "诊断", "PerfTracker\n(2025-01-09)", "论文：Aegis NSDI'25 · GREYHOUND ATC'25 · EROICA NSDI'26", False),
        ("04", "隔离与调度", "灵骏节点自愈 (2024-11)\nACK 自愈 (2026-07-10)", "论文：C4 job steering · SpotGPU", False),
        ("05", "恢复", "EasyCkpt\n(2023-09-08)", "论文：TrainMover OSDI'26（无生产声明）· GoCkpt", False),
    ]
    sw, sgap = 2.21, 0.25
    for idx, (num, stitle, prod, paper, is_focus) in enumerate(stages):
        sx = 0.64 + idx * (sw + sgap)
        if is_focus:
            s6.add_rect(sx, 1.46, sw, 2.52, gradient=HOVER_LAVENDER, radius=12000)
        else:
            s6.add_rect(sx, 1.46, sw, 2.52, fill=GRAY_SURFACE, radius=12000)
        s6.add_pill(sx + 0.14, 1.60, 0.48, 0.26, num, fill=WHITE, color=BLUE_PRIMARY if is_focus else INK_MUTED, size=9.2, bold=True)
        s6.add_text(sx + 0.70, 1.60, sw - 0.84, 0.28, stitle, size=12.5, color=INK_PRIMARY, bold=True, valign="ctr", pad_lr=0, pad_tb=0)
        s6.add_hline(sx + 0.14, 1.98, sw - 0.28, color="D0DAF5" if is_focus else RULE_LIGHT, pt=0.75)
        s6.add_text(sx + 0.14, 2.08, sw - 0.28, 0.72, prod, size=10.0, color=INK_PRIMARY, bold=True, line_spacing=1.30, pad_lr=0, pad_tb=0)
        s6.add_text(sx + 0.14, 2.86, sw - 0.28, 0.98, paper, size=9.4, color=INK_MUTED, line_spacing=1.32, pad_lr=0, pad_tb=0)
        if idx < 4:
            s6.add_text(sx + sw, 2.52, sgap, 0.34, "→", size=14, color=BLUE_PRIMARY, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0)

    # Cross-cutting Network & Inference rows
    s6.add_hline(0.64, 4.18, 12.05, color=RULE_HEADER, pt=0.85)
    s6.add_pill(0.64, 4.30, 0.96, 0.30, "网络底座", fill=ICE_TINT, color=BLUE_DEEP, size=9.5, bold=True)
    s6.add_text(1.76, 4.30, 10.93, 0.32, "ACCL（文档 2024-06-11）· HPN 双 ToR（SIGCOMM'24）· C4P · Stellar 128 路喷洒 · SkeletonHunter（SIGCOMM'25）", size=10.3, color=INK_PRIMARY, valign="ctr", pad_lr=0, pad_tb=0)
    s6.add_hline(0.64, 4.72, 12.05, color=RULE_LIGHT, pt=0.75)
    s6.add_pill(0.64, 4.84, 0.96, 0.30, "推理服务", fill=GRAY_SURFACE, color=INK_MUTED, size=9.5, bold=True)
    s6.add_text(1.76, 4.84, 10.93, 0.32, "EAS 健康检查（2024-07-16）· 算力检测与容错（2025-11-11）· Unit 重启 · LLM 智能路由 · Llumnix（OSDI'24）", size=10.3, color=INK_BODY, valign="ctr", pad_lr=0, pad_tb=0)
    s6.add_hline(0.64, 5.26, 12.05, color=RULE_HEADER, pt=0.85)

    # Key governance gap callout
    s6.add_callout(
        0.64, 5.46, 12.05,
        "产品中的自动隔离只有三条路径：C4D Error（180 s）、SanityCheck 拉黑重跑（最多 10 次）、资源层自愈（cordon / taint / 维修）。公开文档中没有统一的故障对象或状态机把三层串起来 [inferred]。",
        label="核心架构缺口 · 隔离权分散在三层", style="mint", size=10.6, line_spacing=1.35, h=1.16
    )
    slides.append(s6)

    # =========================================================================
    # SLIDE 07 (PAI S08): 2020-2026 Timeline + 5-Track Synthesis
    # =========================================================================
    s7 = SlideBuilder("S08 Timeline")
    s7.add_academic_chrome(
        "01 · 演进时间线",
        "检测进入 CCL，诊断扩展到 fail-slow，恢复研究未产品化",
        "按论文发表与产品文档首发时间对齐（2020 → 2027）",
        "来源：PAI 发布记录 · C4 · Aegis §7 · SkeletonHunter §7 · EROICA · TrainMover · 文档第 4.2–4.3 节",
        7, TOTAL
    )
    cols_t = [
        ("2020–2023", BLUE_KICKER, [
            ("2020–21", "EFLOPS（HPCA'20）· ACCL（IEEE Micro'21）：无容错处理"),
            ("2022-11", "AIMaster 文档首发（作业级监控与重启）"),
            ("2023-06→12", "C4 部署于 2,400 GPU 作业：停机 31.19% → 1.16%"),
            ("2023-09", "Aegis Phase-1 上线；EasyCkpt 文档首发"),
            ("2023-12", "Aegis CBD 交付前检查（< 10 min）"),
        ]),
        ("2024", BLUE_PRIMARY, [
            ("2024-01", "SanityCheck 文档；AIAST 节点自愈 1.0.1"),
            ("2024-03", "SkeletonHunter 部署（容器 RoCE / VXLAN）"),
            ("2024-06", "C4D 产品化（RN 06-19）；Aegis Phase-2 CCL 计数器"),
            ("2024-08", "HPN 发表：非堆叠双 ToR、双平面"),
            ("2024-10–12", "网络月故障率 −99.1%；TrainMover arXiv v1"),
        ]),
        ("2025–2026+", BLUE_DEEP, [
            ("2025-01", "PerfTracker 文档首发"),
            ("2025-09", "Stellar、SkeletonHunter（SIGCOMM'25）；EAS 算力检测"),
            ("2026-05", "EROICA（NSDI'26）：约 100K GPU，1.5 年"),
            ("2026-07", "TrainMover（OSDI'26）；ACK 自定义自愈流程"),
            ("NSDI'27", "Machaon、Aletheia 已列出，全文未公开"),
        ]),
    ]
    tw3, tg3 = 3.82, 0.295
    t7_cols = []
    for idx, (yr, ycol, items) in enumerate(cols_t):
        tx = 0.64 + idx * (tw3 + tg3)
        fc = FlowColumn(s7, tx, 1.44, tw3, y_max=4.95)
        fc.section_head(yr, color=ycol, size=13.5, space_after=0.08)
        fc.kv_rows(items, key_w=0.92, key_size=9.5, val_size=9.8, key_color=ycol, val_color=INK_BODY, row_pad=0.062, line_spacing=1.22)
        t7_cols.append(fc)

    t7_end = s7.balance_columns(
        t7_cols,
        divider_xs=[0.64 + tw3 + tg3 / 2.0, 0.64 + 2 * tw3 + 1.5 * tg3],
        divider_color=RULE_LIGHT
    )

    # Bottom 5-track synthesis band positioned cleanly below balanced timeline bottom
    y7_rule = t7_end + 0.24
    s7.add_hline(0.64, y7_rule, 12.05, color=RULE_HEADER, pt=1.0)
    s7.add_text(0.64, y7_rule + 0.12, 12.05, 0.24, "各路线现状 [inferred]：作者归纳，阿里未发表路线图", size=10.3, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    tracks = [
        ("① 检测进入 CCL", "已产品化", GREEN_POS, GREEN_BG, "C4D 2024-06-19，阈值 180 s"),
        ("② 诊断至 fail-slow", "已产品化", GREEN_POS, GREEN_BG, "PerfTracker 2025-01"),
        ("③ 检查前移", "已产品化", GREEN_POS, GREEN_BG, "SanityCheck，2024-12 起支持自定义"),
        ("④ 恢复路径", "未产品化", CORAL_ALERT, CORAL_ROW, "检测 → 杀作业 → 重调度 → EasyCkpt"),
        ("网络演进脉络", "多代并行", BLUE_DEEP, ICE_ROW, "EFLOPS→ACCL→C4→HPN→Stellar；无证据 C4P 被取代"),
    ]
    tk_widths = [2.14, 1.98, 2.38, 2.46, 2.61]
    tx = 0.64
    cy7 = y7_rule + 0.44
    for (tname, badge, bfg, bbg, tdesc), bw in zip(tracks, tk_widths):
        is_gap = (badge == "未产品化")
        s7.add_rect(tx, cy7, bw, 1.12, fill=CORAL_ROW if is_gap else GRAY_SURFACE, radius=10000)
        s7.add_text(tx + 0.12, cy7 + 0.10, bw - 0.24, 0.24, tname, size=10.0, color=CORAL_ALERT if is_gap else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s7.add_pill(tx + 0.12, cy7 + 0.39, 0.84, 0.22, badge, fill=WHITE if is_gap else bbg, color=bfg, size=8.4, bold=True)
        s7.add_text(tx + 0.12, cy7 + 0.67, bw - 0.24, 0.42, tdesc, size=9.2, color=INK_BODY, line_spacing=1.24, pad_lr=0, pad_tb=0)
        tx += bw + 0.12
    slides.append(s7)

    # =========================================================================
    # SLIDE 08 (PAI S11): 10x4 Dense Detection Table + Right Technical Notes
    # =========================================================================
    s8 = SlideBuilder("S11 Detection 10x4")
    s8.add_academic_chrome(
        "02 · 检测",
        "产品阈值 180–1,800 s，论文报告秒级至数十秒",
        "C4 Table III：检测占作业时间 3.41% → 0.05%（68.2×）",
        "来源：AIMaster · C4 · Unicron · GREYHOUND · NCCL env · 文档第 5.7、9.2 节",
        8, TOTAL
    )
    l8 = FlowColumn(s8, 0.64, 1.44, 7.62, y_max=6.70)
    l8.table(
        [1.62, 2.18, 2.52, 1.30],
        [
            ["系统", "判据", "判定延迟", "性质"],
            ["AIMaster 日志静默", "全实例日志不更新", "1,800 s", "产品默认"],
            ["AIMaster 退出 hang", "首实例退出后", "600 s", "产品默认"],
            ["C4D Error", "通信 hang 10 s × 18", {"text": "180 s 后自动隔离", "bold": True, "color": BLUE_DEEP}, "产品文档"],
            ["C4D（论文）", "ACCL kernel 时间戳", "tens of seconds（含定位）", "论文自述"],
            ["Unicron", "退出 / 异常传播 / 统计", "1.8 s / 0.3 s / 3 × D_iter", "论文测量"],
            ["GREYHOUND", "BOCD", "典型 < 5 s；反应 10.56 s", "论文测量"],
            ["EROICA", "50 迭代均值 > 5%", "≥ 50 次迭代 [inferred]", "论文"],
            ["Aegis 性能检测", "λ + 2δ 持续 10 min", "≥ 10 min", "论文"],
            ["SkeletonHunter", "探测 + LOF", "平均 8 s", "论文测量"],
        ],
        max_h=5.22, font_size=10.1, header_size=10.2, highlight_rows={3},
        col_colors={3: INK_MUTED}, pad_lr=0.055, pad_tb=0.052, line_spacing=1.20
    )

    r8 = FlowColumn(s8, 8.72, 1.44, 3.97, y_max=6.70)
    r8.section_head("同行生产值", size=10.8)
    r8.kv_rows([
        ("ByteRobust", "2–30 s"),
        ("Mycroft", "90% ≤ 15 s"),
        ("FlashRecovery", "≤ 10 s"),
    ], key_w=1.22, key_size=9.8, val_size=10.0, val_bold=True, row_pad=0.05)
    r8.gap(0.16)
    r8.callout(
        "ACCL 推荐 NCCL_IB_TIMEOUT = 22：4.096 µs × 2²² = 17.18 s，8 次尝试约 137 s [inferred]。与 C4D 180 s 之间约 40 s 的间隔是否有意，文档未说明。",
        label="传输层重试窗", style="lavender", size=10.0, line_spacing=1.32, space_after=0.16
    )
    r8.callout(
        "公开资料中没有阿里的 SDC（静默数据损坏）检测系统；AEGIS SDC 论文是清华与字节跳动的工作。",
        label="能力空白 · SDC", style="coral", size=10.0, line_spacing=1.32
    )
    s8.balance_columns([l8, r8], divider_xs=[8.48])
    slides.append(s8)

    # =========================================================================
    # SLIDE 09 (PAI S16): 6x5 Full-Width Diagnosis Table + 3-Col Takeaway Strip
    # =========================================================================
    s9 = SlideBuilder("S16 Diagnosis")
    s9.add_academic_chrome(
        "02 · 诊断",
        "诊断与隔离是最大停机项：19.65% → 0.73%",
        "检测项已降到 0.05%，最大停机项是诊断与隔离：C4 Table III，2,400 GPU，175B",
        "来源：C4 Table III · Aegis §4、§7 · GREYHOUND · EROICA v4 · 文档第 6.6 节",
        9, TOTAL
    )
    th9 = s9.add_academic_table(
        0.64, 1.44, 12.05, [1.75, 2.25, 2.40, 2.15, 3.50],
        [
            ["系统", "定位对象", "数据来源", "自动化程度", "量化效果"],
            ["C4D", "rank / 连接 / 源或目的端", "ACCL kernel 时间戳", "Error 级自动隔离", {"text": "无精确率；停机 19.65% → 0.73%", "bold": True, "color": BLUE_DEEP}],
            ["Aegis Phase-1/2", "主机 / GPU / 网络", "日志规则 + CCL 计数器", "≤ 2 台主机自动隔离", "空闲 −97%；重启 −84.6%（归因于 CBD）"],
            ["Aegis 性能", "主机 / GPU", "20+ 指标 + CCL 时长", "需人工", "退化 −71%"],
            ["GREYHOUND", "通信组 / 节点", "NCCL 钩子 + CUDA event", "研究原型闭环", "498 / 499（探测作业）"],
            ["EROICA", "函数 / worker", "Torch Profiler + nsys", "报告，人工修复", "78 / 80（表格合计 70）"],
        ],
        max_h=3.60, font_size=10.4, header_size=10.5, highlight_rows={1},
        pad_lr=0.07, pad_tb=0.075, line_spacing=1.24
    )
    # Bottom 3 editorial synthesis cards (proportioned cleanly, no excess vertical air)
    y9 = 1.44 + th9 + 0.28
    h9 = min(1.76, 6.64 - y9)
    notes9 = [
        ("没有同数据集比较", "已发表数字没有消融，无法区分检测改进与硬件加固；C4 的 26.9× 中约 3.33× 来自故障率下降。", False),
        ("依赖专有 CCL", "C4D 依赖 ACCL，Aegis 依赖定制 CCL；GREYHOUND 以 LD_PRELOAD 钩住原生 NCCL，论文称也适用于 ACCL 与 MSCCL。", False),
        ("71% 与网络无关", "Aegis：71% 的分布式故障（如 NCCL error）最终与网络无关。EROICA 全部性能问题中硬件占 44.4%。", True),
    ]
    nw9, ng9 = 3.84, 0.265
    for idx, (nt, nd, is_focus) in enumerate(notes9):
        nx = 0.64 + idx * (nw9 + ng9)
        if is_focus:
            s9.add_rect(nx, y9, nw9, h9, gradient=HOVER_MINT_SKY, radius=12000)
        else:
            s9.add_rect(nx, y9, nw9, h9, fill=GRAY_SURFACE, radius=12000)
        s9.add_rect(nx + 0.18, y9 + 0.18, 0.36, 0.045, fill=BLUE_PRIMARY if is_focus else "94A3B8", radius=50000)
        s9.add_text(nx + 0.18, y9 + 0.32, nw9 - 0.36, 0.28, nt, size=11.5, color=BLUE_DEEP if is_focus else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s9.add_text(nx + 0.18, y9 + 0.66, nw9 - 0.36, h9 - 0.78, nd, size=10.2, color=INK_BODY, line_spacing=1.36, pad_lr=0, pad_tb=0)
    slides.append(s9)

    # =========================================================================
    # SLIDE 10 (PAI S23): Dual Tables (SanityCheck 6x3 + Aegis CBD 5x3)
    # =========================================================================
    s10 = SlideBuilder("S23 Dual Tables")
    s10.add_academic_chrome(
        "02 · 隔离与自愈",
        "SanityCheck 全开 18–33 min，默认 6 min",
        "展开作业层预检；时间为文档每 2 台机器的估计\nCBD 见 Aegis §6–7",
        "来源：SanityCheck · Aegis NSDI'25 §6–7，Table 1 · TrainMover 表 1 · 文档第 7.3 节",
        10, TOTAL
    )
    l10 = FlowColumn(s10, 0.64, 1.42, 6.48, y_max=6.72)
    l10.section_head("SanityCheck 作业级预检（11 项，每 2 台机器估计）", size=10.6, space_after=0.08)
    l10.table(
        [1.36, 3.92, 1.20],
        [
            ["类别", "检测项", "估计时间"],
            ["计算性能", "GPU GEMM（默认开）/ GPU Kernel Launch", "1 / 1 min"],
            ["节点通信", "All-Reduce（默认开）/ All-to-All / All-Gather / Multi-All-Reduce", "各 5 min"],
            ["节点通信", "Network Connectivity", "2 min"],
            ["计算通信交叉", "MatMul/All-Reduce Overlap", "1 min"],
            ["模型模拟", "Mini GPT / Megatron GPT / ResNet", "1 / 5 / 2 min"],
        ],
        font_size=9.7, header_size=9.8, col_aligns=["l", "l", "r"],
        pad_lr=0.055, pad_tb=0.042, line_spacing=1.18, space_after=0.16
    )
    l10.section_head("默认 / 全开耗时与重启叠加策略", size=10.2, space_after=0.06)
    l10.kv_rows([
        ("默认", "1 + 5 = 6 min，占全开的 6 / 33 = 18.2%"),
        ("全开", "1 + 1 + 4 × 5 + 2 + 1 + 1 + 5 + 2 = 33 min；英文页读法 18 min [inferred]"),
        ("叠加一次重启", "(6.47 + 6) / 6.47 = 1.93× [inferred]（6.47 min 为 TrainMover 表 1 的 8K GPU 重启）", CORAL_ALERT),
        ("时限", "总时长控制台默认 60 min；单项 6 min；超时 MarkJobFail（默认）或 KeepJobHang"),
        ("失败策略", "结束任务，或拉黑节点并重跑（控制台默认 ≤ 10 次）"),
    ], key_w=1.18, key_size=9.5, val_size=9.6, row_pad=0.046, line_spacing=1.20)

    r10 = FlowColumn(s10, 7.60, 1.42, 5.09, y_max=6.72)
    r10.section_head("Aegis Check Before Delivery（2023-12）", size=10.6, space_after=0.08)
    r10.table(
        [1.06, 2.95, 1.08],
        [
            ["阶段", "内容", "时间"],
            ["配置检查", "host / GPU / NIC 配置", "< 1 min"],
            ["单机测试", "GPU kernel、NVLink、HBM、PCIe、CPU；数据、模型、checkpoint 加载", "3 min"],
            ["多机测试", "集合通信、计算通信重叠", "6 min"],
            ["合计", {"text": "完整 / 轻量 PaaS 版", "bold": True}, {"text": "< 10 / < 1 min", "bold": True, "color": BLUE_DEEP}],
        ],
        font_size=9.7, header_size=9.8, highlight_rows={4}, col_aligns=["l", "l", "r"],
        pad_lr=0.055, pad_tb=0.042, line_spacing=1.20, space_after=0.18
    )
    r10.callout(
        "拦截 1–2% 的问题 host；上线次月作业重启 −44.8%；未通过的机器数超过阈值则回滚近期更新（阈值未给出）。",
        label="生产收益", style="mint", size=9.9, line_spacing=1.30, space_after=0.14
    )
    r10.callout(
        "CBD 在交付给训练团队之前运行；SanityCheck 由用户在作业级开启，可在每次重启后再跑。Aegis 未提及 SanityCheck，二者关系 [inferred]。",
        label="与 SanityCheck 差异", style="gray", size=9.8, line_spacing=1.30
    )
    s10.balance_columns([l10, r10], divider_xs=[7.36])
    slides.append(s10)

    # =========================================================================
    # SLIDE 11 (PAI S26): Restart Stacked Breakdown + 3-Col Evidence
    # =========================================================================
    s11 = SlideBuilder("S26 Checkpoint")
    s11.add_academic_chrome(
        "02 · 恢复与 CHECKPOINT",
        "checkpoint 加载只占一次重启的 24.1%",
        "隔离与重调度之后的重启：TrainMover 表 1，8,192 GPU 作业平均 6.47 min",
        "来源：TrainMover §2.3、§5–§8 · C4 §IV-B · EasyCkpt · ETC Table II · 文档第 8 节",
        11, TOTAL
    )
    s11.add_text(0.64, 1.42, 12.05, 0.24, "8,192 GPU 作业一次完整重启耗时拆解（总计 6.47 min）", size=10.4, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    s11.add_stacked_bar(0.64, 1.72, 12.05, 0.44, [
        ("8.0%", "stop\n0.52 min", 0.52 / 6.47, "CBD5E1", INK_PRIMARY),
        ("reschedule · 23.2%", "reschedule\n1.50 min · 23.2%", 1.50 / 6.47, "93C5FD", BLUE_DEEP),
        ("ckpt load · 24.1%", "ckpt load\n1.56 min · 24.1%", 1.56 / 6.47, BLUE_PRIMARY, WHITE),
        ("NCCL · 16.8%", "NCCL init\n1.09 min · 16.8%", 1.09 / 6.47, "60A5FA", WHITE),
        ("cold warm-up · 27.8%", "cold warm-up\n1.80 min · 27.8%", 1.80 / 6.47, "174EA6", WHITE),
    ])

    s11.add_hline(0.64, 2.74, 12.05, color=RULE_HEADER, pt=0.85)
    cols11 = [
        ("C4 Table III（2023-06 → 12）", False, [
            ("回滚 Post-ckpt", "7.53% → 0.23%（32.7×）"),
            ("重初始化", "0.60% → 0.15%（4×）"),
        ], "回滚下降来自改为每 10 min checkpoint；单次重启耗时 “has remained constant”，占比下降来自故障率下降 3.33×。"),
        ("EasyCkpt（产品，2023-09）", False, [
            ("保存（ETC 测）", "0.72–1.48 s，比 Megatron 快 11.24×"),
            ("重配置总时长", "132.7–489.8 s，99.5% 在 reshard + load"),
        ], "文档未写 peer 副本放置、稳态开销；Megatron 版本锁定 2304–2306。"),
        ("TrainMover（OSDI'26，测试床）", True, [
            ("1,024 GPU 停机", "计划 < 20 s · 非计划 < 30 s"),
            ("5.12T MoE 重启", "221 s → 16 s（13.8×）"),
        ], "delta CCL 51 s → 7 s；sandbox warm-up；1–2 台 general standby；无生产部署声明。"),
    ]
    cw11, cg11 = 3.84, 0.265
    c11_cols = []
    for idx, (ctitle, is_focus, kvs, foot_txt) in enumerate(cols11):
        cx = 0.64 + idx * (cw11 + cg11)
        fc = FlowColumn(s11, cx, 2.94, cw11, y_max=6.72)
        fc.section_head(ctitle, color=BLUE_PRIMARY if is_focus else INK_PRIMARY, size=11.0, space_after=0.08)
        fc.kv_rows(kvs, key_w=1.28, key_size=9.9, val_size=10.2, val_bold=True, row_pad=0.07, line_spacing=1.26)
        fc.gap(0.14)
        fc.callout(foot_txt, style="mint" if is_focus else "gray", size=10.1, line_spacing=1.34)
        c11_cols.append(fc)
    s11.balance_columns(
        c11_cols,
        divider_xs=[0.64 + cw11 + cg11 / 2.0, 0.64 + 2 * cw11 + 1.5 * cg11],
        divider_color=RULE_LIGHT
    )
    slides.append(s11)

    # =========================================================================
    # SLIDE 12 (PAI S30): Network & Collective KPI 2x4 Grid
    # =========================================================================
    s12 = SlideBuilder("S30 Network KPIs")
    s12.add_academic_chrome(
        "02 · 网络与集合通信",
        "链路故障最频繁：10K GPU 约 2.6 天一次",
        "前述各层之外单列网络：HPN §2.3，NIC–ToR 链路每月 0.057%（2023-02 至 2024-01）",
        "来源：HPN SIGCOMM'24 · C4 §IV-B2 · Stellar · SkeletonHunter · 文档第 3.3、9 节",
        12, TOTAL
    )
    s12.add_text(0.64, 1.40, 12.05, 0.24, "故障频度与单链路影响（HPN 生产统计）", size=10.2, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    top_kpis = [
        ("2.63 天", "10K GPU 接入链路 MTBF", "20,000 条后端链路 × 0.00057 = 11.4 次/月 [inferred]", "mint"),
        ("41 h", "单 HPN Pod MTBF", "一个 HPN Pod（15,360 GPU）30,720 条链路 [inferred]", "gray"),
        ("≈140×", "链路 vs ToR 故障比", "接入链路故障对 ToR 故障（156 台 × 0.051%）[inferred]", "gray"),
        ("6.25%", "HPN 双 ToR 降速幅度", "单链路故障时训练吞吐降 6.25%（256 GPU，LLaMa-7B）", "gray"),
    ]
    kw, kg = 2.86, 0.203
    for idx, (num, sub, desc, sty) in enumerate(top_kpis):
        kx = 0.64 + idx * (kw + kg)
        if sty == "mint":
            s12.add_rect(kx, 1.70, kw, 2.18, gradient=HOVER_MINT_SKY, radius=12000)
        else:
            s12.add_rect(kx, 1.70, kw, 2.18, fill=GRAY_SURFACE, radius=12000)
        s12.add_text(kx + 0.18, 1.84, kw - 0.36, 0.56, num, size=29, color=BLUE_DEEP if sty == "mint" else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s12.add_text(kx + 0.18, 2.46, kw - 0.36, 0.26, sub, size=10.2, color=BLUE_KICKER if sty == "mint" else INK_MUTED, bold=True, pad_lr=0, pad_tb=0)
        s12.add_hline(kx + 0.18, 2.80, kw - 0.36, color="DCE6F0" if sty == "mint" else RULE_LIGHT, pt=0.75)
        s12.add_text(kx + 0.18, 2.90, kw - 0.36, 0.86, desc, size=9.8, color=INK_BODY, line_spacing=1.34, pad_lr=0, pad_tb=0)

    s12.add_text(0.64, 4.10, 12.05, 0.24, "绕行、喷洒、探测与硬件加固效果", size=10.2, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    bot_kpis = [
        ("95.7%", "C4P 断链带宽保持率", "8 条上行断 1 条时达到理想 7/8 × 360 Gbps 的比例；无 C4P 为 59.0%", "lavender"),
        ("128 路 · 250 µs", "Stellar 包喷洒与 RTO", "逐包喷洒，短 RTO 绕开故障路径；整链路恢复时间无数值", "gray"),
        ("8 s · 98.2/99.3%", "SkeletonHunter 探测", "平均检测时间，precision / recall；定位准确率 95.7%", "gray"),
        ("−99.1%", "网络月故障率降幅", "2024-09 修复 98% 问题组件后，10–12 月网络月故障率", "gray"),
    ]
    for idx, (num, sub, desc, sty) in enumerate(bot_kpis):
        kx = 0.64 + idx * (kw + kg)
        if sty == "lavender":
            s12.add_rect(kx, 4.40, kw, 2.24, gradient=HOVER_LAVENDER, radius=12000)
        else:
            s12.add_rect(kx, 4.40, kw, 2.24, fill=GRAY_SURFACE, radius=12000)
        nsz = 21 if len(num) > 8 else 26
        s12.add_text(kx + 0.18, 4.54, kw - 0.36, 0.50, num, size=nsz, color=BLUE_DEEP if sty == "lavender" else (GREEN_POS if "99.1" in num else INK_PRIMARY), bold=True, valign="ctr", pad_lr=0, pad_tb=0)
        s12.add_text(kx + 0.18, 5.10, kw - 0.36, 0.26, sub, size=10.2, color=BLUE_KICKER if sty == "lavender" else INK_MUTED, bold=True, pad_lr=0, pad_tb=0)
        s12.add_hline(kx + 0.18, 5.44, kw - 0.36, color="D0DAF5" if sty == "lavender" else RULE_LIGHT, pt=0.75)
        s12.add_text(kx + 0.18, 5.54, kw - 0.36, 0.98, desc, size=9.8, color=INK_BODY, line_spacing=1.34, pad_lr=0, pad_tb=0)
    slides.append(s12)

    # =========================================================================
    # SLIDE 13 (PAI S41): Goodput Math Model — Formula + 6x6 Table + Glossary + Callout
    # =========================================================================
    s13 = SlideBuilder("S41 Goodput Model")
    s13.add_academic_chrome(
        "03 · GOODPUT 模型",
        "10K GPU、0.47 F/kGd：w 决定 Δt，u0 决定上限",
        "Meta HPCA'25 Eq. 2；所有数值为本文推算 [inferred]",
        "来源：Meta “Revisiting Reliability…” HPCA'25 §II-D、App. A · r = 0.47 取自 Llama 3 405B · 脚本 pai-ft-research/scripts/ettr.py · 文档第 11.1–11.4 节",
        13, TOTAL
    )
    l13 = FlowColumn(s13, 0.64, 1.46, 7.62, y_max=6.70)
    l13.formula("E[ETTR] ≈ (1 − λ (u0 + Δt/2)) / (1 + w / Δt)", size=14.5, accent=BLUE_PRIMARY, space_after=0.18)
    l13.table(
        [0.64, 1.82, 1.18, 1.24, 1.37, 1.37],
        [
            ["组合", "w · u0", "Δt*", "@ Δt*", "@ 10 min", "@ 60 min"],
            ["A", "5 min · 20 min", "55.4 min", "77.4%", "61.2%", "77.2%"],
            ["B", "5 min · 5 min", "55.4 min", "81.9%", "64.5%", "81.8%"],
            ["C", "10 s · 5 min", "10.1 min", {"text": "95.2%", "bold": True, "color": BLUE_DEEP}, "95.2%", "88.3%"],
            ["D", "10 s · 1 min", "10.1 min", "96.4%", "96.4%", "89.6%"],
            ["E", "1 s · 10 s", "3.2 min", {"text": "98.9%", "bold": True, "color": GREEN_POS}, "98.2%", "90.1%"],
        ],
        font_size=10.5, header_size=10.5, highlight_rows={3},
        col_aligns=["ctr", "l", "r", "r", "r", "r"], pad_lr=0.06, pad_tb=0.065, line_spacing=1.22
    )

    r13 = FlowColumn(s13, 8.74, 1.46, 3.95, y_max=6.70)
    r13.section_head("模型参数定义", size=11.0, space_after=0.06)
    r13.kv_rows([
        ("λ", "N × r / 1,000 = 10,000 × 0.47 / 1,000 = 4.7 次/天", BLUE_DEEP),
        ("u0", "检测 + 诊断 + 隔离 + 重调度 + 重初始化", BLUE_DEEP),
        ("w", "每次 checkpoint 的阻塞时长", BLUE_DEEP),
        ("Δt*", "√(2w / λ)（Daly–Young 最优间隔）", BLUE_DEEP),
    ], key_w=0.68, key_size=10.6, val_size=10.3, key_mono=True, row_pad=0.07, line_spacing=1.28)
    r13.gap(0.18)
    r13.callout(
        "97% 要求 u0 + Δt/2 ≤ 0.03 / 4.7 天 = 9.2 min；99% 要求 ≤ 3.1 min。Δt = 60 min 时 ETTR 上限约 90%。100K GPU 下即使 u0 = 1 min，作业级回滚也只有 87.0%。",
        label="核心阈值边界", style="mint", size=10.5, line_spacing=1.40
    )
    s13.balance_columns([l13, r13], divider_xs=[8.50])
    slides.append(s13)

    # =========================================================================
    # SLIDE 14 (PAI S42): 100K GPU Scaling Limit (Dual Tables + Derivation)
    # =========================================================================
    s14 = SlideBuilder("S42 100K Scaling")
    s14.add_academic_chrome(
        "03 · GOODPUT 模型",
        "100K GPU：λ = 47 次/天，u0 = 1 min 也只有 87.0%",
        "扩展到十万卡规模的解析极限；所有外推值 [inferred]",
        "来源：Meta HPCA'25 §II-D · ByteRobust · Minder · C4 · Llama 3 §3.3.4 · 文档第 11.2–11.4 节",
        14, TOTAL
    )
    l14 = FlowColumn(s14, 0.64, 1.42, 6.56, y_max=6.72)
    l14.section_head("故障率输入：r (F/kGd) = 故障数 / (GPU × 天) × 1,000", size=10.4, space_after=0.06)
    l14.table(
        [1.72, 2.94, 0.95, 0.95],
        [
            ["来源 · 窗口", "r 的算式", "λ @ 10K", "MTBF 10K"],
            ["ByteRobust 稠密\n9,600 GPU · 90 天", "175 / (9,600 × 90) × 1,000 = 0.20（含代码回滚）", "2.0 /天", "11.9 h"],
            ["Minder\n> 1,024 台 · 7 个月", "2 / (1,024 × 8) × 1,000 ≤ 0.24（上界，每机 8 GPU 假设）", "≤ 2.4 /天", "≥ 9.8 h"],
            ["C4 Table I\n4,096 GPU · 30 天", "40 / (4,096 × 30) × 1,000 = 0.33", "3.3 /天", "7.4 h"],
            ["Llama 3 405B\n16,384 GPU · 54 天", "419 / (16,384 × 54) × 1,000 = 0.47（非计划中断）", {"text": "4.7 /天", "bold": True, "color": BLUE_DEEP}, {"text": "5.1 h", "bold": True, "color": BLUE_DEEP}],
            ["Meta RSC-1\n11 个月", "6.50 / 1,000 node-days ÷ 8 = 0.81（节点故障口径）", "8.1 /天", "3.0 h"],
        ],
        font_size=9.7, header_size=9.8, highlight_rows={4},
        col_aligns=["l", "l", "r", "r"], pad_lr=0.05, pad_tb=0.045, line_spacing=1.20, space_after=0.14
    )
    l14.callout(
        "λ = N × r / 1,000；MTBF_10K [h] = 24 / (10 × r) = 2.4 / r。计数口径不同（作业事件、作业中断、节点故障），只能比较量级。",
        style="gray", size=9.8, line_spacing=1.30
    )

    r14 = FlowColumn(s14, 7.66, 1.42, 5.03, y_max=6.72)
    r14.section_head("100K GPU 外推（w = 10 s，Δt = Δt*）", size=10.5, space_after=0.06)
    r14.table(
        [0.64, 1.48, 0.82, 1.04, 1.05],
        [
            ["r", "λ · MTBF", "Δt*", "u0 = 5m", "u0 = 1m"],
            ["0.20", "20 /天 · 72 min", "4.9 min", "86.7%", "92.1%"],
            ["0.47", "47 /天 · 30.6 min", "3.2 min", {"text": "74.6%", "color": CORAL_ALERT, "bold": True}, {"text": "87.0%", "color": CORAL_ALERT, "bold": True}],
        ],
        font_size=9.8, header_size=9.8, highlight_rows={2}, highlight_row_colors={2: CORAL_ROW},
        col_aligns=["ctr", "l", "r", "r", "r"], pad_lr=0.045, pad_tb=0.046, line_spacing=1.20, space_after=0.16
    )
    r14.section_head("r = 0.47、u0 = 1 min 的推导算式", size=10.5, space_after=0.05)
    r14.kv_rows([
        ("λ", "100,000 × 0.47 / 1,000 = 47 次/天", BLUE_DEEP),
        ("Δt*", "√(2 × 10 × 86,400 / 47) = 192 s", BLUE_DEEP),
        ("损失", "47 / 1,440 × 2.6 = 8.5%；checkpoint 开销 10 / 192 = 5.2%"),
        ("ETTR", "(1 − 0.085) / 1.052 = 87.0%", CORAL_ALERT),
        ("上限", "u0 = 0 时 (1 − x)/(1 + x)，x = √(λw/2) = 0.052，得 90.1% [inferred]"),
        ("97% 条件", "需 x ≤ 0.03 / 1.97，即 w ≤ 0.85 s（r = 0.20 时 ≤ 2.0 s）[inferred]", BLUE_PRIMARY),
    ], key_w=0.84, key_size=9.8, val_size=9.8, row_pad=0.052, line_spacing=1.24)
    s14.balance_columns([l14, r14], divider_xs=[7.42])
    slides.append(s14)

    # =========================================================================
    # SLIDE 15 (PAI S43): Reverse-Engineering C4 Table III
    # =========================================================================
    s15 = SlideBuilder("S43 Reverse C4")
    s15.add_academic_chrome(
        "03 · 反推 C4 TABLE III",
        "每次故障约 25 min，其中诊断与隔离约 16 min",
        "模型反向使用：由 C4 Table III（2,400 GPU、175B，2023-12）求 λ、u0 与 Δt；全部为推算 [inferred]",
        "来源：C4 HPCA'25 Table III、§IV-B1 · 文档第 11.5 节",
        15, TOTAL
    )
    s15.add_text(0.64, 1.40, 12.05, 0.24, "四步反推过程（对比 2023-06 基线 → 2023-12 优化后）", size=10.2, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    steps15 = [
        ("① 由回滚 0.23% · Δt=10m", "0.66 /天", "λ = 0.0023 / (5 / 1,440)；即 0.28 F/kGd", False),
        ("② 2023-06 故障率高 3.33×", "1.6 h", "λ = 2.2 /天；7.53% → Δt/2 = 0.82 h", False),
        ("③ 非 checkpoint 损失 u0", "154 → 20 m", "23.66% / 2.2 = 154 min；0.93% / 0.66 = 20.2 min", False),
        ("④ 每次故障总损失", "204 → 25 m", "31.19% × 24h / 2.2；1.16% × 24h / 0.66", True),
    ]
    w15, g15 = 2.86, 0.203
    for idx, (st, val, eq, is_focus) in enumerate(steps15):
        sx = 0.64 + idx * (w15 + g15)
        if is_focus:
            s15.add_rect(sx, 1.70, w15, 1.66, gradient=HOVER_MINT_SKY, radius=12000)
        else:
            s15.add_rect(sx, 1.70, w15, 1.66, fill=GRAY_SURFACE, radius=12000)
        s15.add_text(sx + 0.16, 1.82, w15 - 0.32, 0.26, st, size=9.6, color=BLUE_DEEP if is_focus else INK_MUTED, bold=True, pad_lr=0, pad_tb=0)
        s15.add_text(sx + 0.16, 2.12, w15 - 0.32, 0.48, val, size=24, color=BLUE_DEEP if is_focus else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s15.add_text(sx + 0.16, 2.66, w15 - 0.32, 0.62, eq, size=9.4, color=INK_BODY, line_spacing=1.28, pad_lr=0, pad_tb=0)

    # Middle 4-part downtime decomposition (~25 min)
    s15.add_text(0.64, 3.56, 12.05, 0.24, "2023-12 单次故障 ~25 min 构成拆解（诊断与隔离占比 63%）", size=10.2, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    parts15 = [
        ("1.09 min", "检测（占比 0.05%）", "gray", INK_PRIMARY),
        ("15.9 min", "诊断与隔离（占比 0.73%）· 最大瓶颈", "coral", CORAL_ALERT),
        ("3.27 min", "重初始化（占比 0.15%）", "gray", INK_PRIMARY),
        ("5.00 min", "回滚 Δt/2（占比 0.23%）", "gray", INK_PRIMARY),
    ]
    for idx, (pv, pl, psty, pcol) in enumerate(parts15):
        px = 0.64 + idx * (w15 + g15)
        if psty == "coral":
            s15.add_rect(px, 3.86, w15, 1.04, gradient=HOVER_CORAL, line_color="F5C2BC", line_pt=0.9, radius=12000)
        else:
            s15.add_rect(px, 3.86, w15, 1.04, fill=WHITE, line_color=RULE_HEADER, line_pt=0.85, radius=12000)
        s15.add_text(px + 0.18, 3.98, w15 - 0.36, 0.42, pv, size=21, color=pcol, bold=True, pad_lr=0, pad_tb=0)
        s15.add_text(px + 0.18, 4.46, w15 - 0.36, 0.36, pl, size=9.6, color=CORAL_ALERT if psty == "coral" else INK_MUTED, bold=(psty == "coral"), pad_lr=0, pad_tb=0)

    # Bottom synthesis callout (auto-sized cleanly)
    s15.add_callout(
        0.64, 5.14, 12.05,
        "26.9× 总改进拆开：约 3.33× 来自故障率下降（硬件加固），其余来自 u0 下降 7.6× 与 Δt 从约 1.6 h 降到 10 min。“3.33×” 与 “每 10 min”（§IV-B1，p. 1253）均见于出版版本；§II-C 的 “every 10 iterations” 描述机制能力。Δt 只能约束在 4.7–13.5 min，对应每次故障 12–34 min。",
        label="归因与不确定性区间", style="lavender", size=10.3, line_spacing=1.38
    )
    slides.append(s15)

    # =========================================================================
    # SLIDE 16 (PAI S47): 3-Tier Replication Parameter Budgets
    # =========================================================================
    s16 = SlideBuilder("S47 3-Tier Budgets")
    s16.add_academic_chrome(
        "04 · 复刻的参数目标",
        "10K GPU、r = 0.3–0.5 F/kGd 下的三档预算",
        "总损失 ≈ λ(u0 + Δt/2) + w/Δt ≤ 1 − 目标 [inferred]",
        "相对 PAI 反推状态：诊断与隔离需从约 16 min 压到约 5 min，检测从 180 s 阈值压到约 1 min · 来源：文档第 11.7 节、Meta HPCA'25",
        16, TOTAL
    )
    tiers = [
        ("95%", "工程达标档", "每次故障 u0 + Δt/2 ≤ 14–24 min", "gray", [
            ("检测", "1 min"),
            ("隔离与重调度", "5 min（热备池）"),
            ("重初始化", "3 min（u0 = 9 min）"),
            ("checkpoint", "Δt = 10 min，w ≤ 1 s"),
        ], "完整模型：96.9% / 95.0%（r = 0.3 / 0.5）"),
        ("97%", "主力推荐档", "每次故障 u0 + Δt/2 ≤ 9–14 min", "mint", [
            ("检测", "30 s"),
            ("替换", "2 min（热备）"),
            ("重初始化", "1 min（u0 = 3.5 min）"),
            ("checkpoint", "Δt = 10 min，w/Δt ≤ 0.17%"),
        ], "完整模型：98.1% / 96.9%（r = 0.3 / 0.5）"),
        ("99%", "前沿极限档", "每次故障 u0 + Δt/2 ≤ 3–5 min", "lavender", [
            ("检测", "≤ 10 s"),
            ("恢复", "原地 ≤ 1 min，无整作业重启"),
            ("u0", "≈ 1.17 min"),
            ("checkpoint", "Δt = 1 min，w ≤ 0.05 s"),
        ], "完整模型：99.6% / 99.3%（r = 0.3 / 0.5）"),
    ]
    tw16, tg16 = 3.84, 0.265
    for idx, (pct, badge, eq, sty, kvs, model_txt) in enumerate(tiers):
        tx = 0.64 + idx * (tw16 + tg16)
        if sty == "mint":
            s16.add_rect(tx, 1.48, tw16, 5.14, gradient=HOVER_MINT_SKY, radius=12000)
        elif sty == "lavender":
            s16.add_rect(tx, 1.48, tw16, 5.14, gradient=HOVER_LAVENDER, radius=12000)
        else:
            s16.add_rect(tx, 1.48, tw16, 5.14, fill=GRAY_SURFACE, radius=12000)

        s16.add_pill(tx + 0.22, 1.70, 1.12, 0.30, badge, fill=WHITE, color=BLUE_DEEP if sty != "gray" else INK_MUTED, size=9.6, bold=True)
        s16.add_text(tx + 0.22, 2.10, tw16 - 0.44, 0.72, pct, size=40, color=BLUE_DEEP if sty != "gray" else INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)
        s16.add_text(tx + 0.22, 2.86, tw16 - 0.44, 0.28, eq, size=10.2, color=INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0)

        fc = FlowColumn(s16, tx + 0.22, 3.24, tw16 - 0.44, y_max=5.80)
        fc.kv_rows(kvs, key_w=1.18, key_size=9.8, val_size=10.1, val_bold=True, row_pad=0.085, line_spacing=1.24)

        s16.add_rect(tx + 0.22, 5.88, tw16 - 0.44, 0.52, fill=WHITE, fill_alpha=88, radius=12000)
        s16.add_text(tx + 0.32, 5.88, tw16 - 0.64, 0.52, model_txt, size=9.8, color=BLUE_DEEP if sty != "gray" else INK_BODY, bold=True, valign="ctr", align="ctr", pad_lr=0, pad_tb=0)
    slides.append(s16)

    # =========================================================================
    # SLIDE 17 (PAI S51): Ultra-Dense 6x4 Spec Table (1,361 chars!)
    # =========================================================================
    s17 = SlideBuilder("S51 Component Spec")
    s17.add_academic_chrome(
        "05 · 从零实现 · 组件与接口",
        "五个组件分三层放置，故障事件汇聚到 JobMaster",
        "三层 = rank 进程内 / 每节点守护进程 / 每作业控制面；改进项均为本文设计 [inferred]",
        "来源：AIMaster · SanityCheck · EasyCkpt · PerfTracker · 文档 A 章 §5.2 · B 章 §5.8–5.11 · C 章 §5.2 · D 章 §5.10 · E 章 §5.1",
        17, TOTAL
    )
    th17 = s17.add_academic_table(
        0.64, 1.40, 12.05, [1.65, 2.75, 4.15, 3.50],
        [
            ["PAI → 实现", "进程放置", "接口：谁调用谁、哪些事件流动", "相对 PAI 的一项改进"],
            ["AIMaster\n→ JobMaster", "JobMaster 2 副本（K8s Lease）；NodeAgent 每节点 1 个，为 rank 父进程", "agent → master：Register、Heartbeat（5 s）、ReportExit、ReportStacks；响应捎带 Command", "日志静默 1,800 s → 进度、CCL seq、RDMA 三信号，120 s 定位"],
            ["SanityCheck\n→ sc 服务", "coordinator 每集群主备；sc-agent 为 DaemonSet；测试在作业 Pod 内", "master → StartRun(PREFLIGHT / POST_RESTART, new_nodes)；verdict → NodeHealth.Report", "重启后只测新节点并与 checkpoint 加载重叠：叠加 1.93× → 1.20×"],
            ["EasyCkpt\n→ FastSnap", "snap-client 在 rank 内；snap-agent 每节点持 shm；controller 作业级", "client → agent：Staged(v)；JobMaster 故障时向 controller 请求 Persist 与恢复计划", "补上提交协议与副本放置：两级提交 + 故障域分组副本"],
            ["PerfTracker\n→ PTX", "hook 与 NCCL 插件在 rank 内；nodeagent 每节点；master 为插件", "nodeagent → master：RankSummary（30 s）；→ JobMaster：perf.degraded / diagnosis / stall", "手动 --trigger-on 改为 BOCD 自动触发，另加 ≤ 1% 常开层"],
            ["CCL 层\n→ FTCL", "ftcl-core 与 profiler 插件在 rank 内；agent 每节点；master 每作业", "agent → master：RankHeartbeat、FaultEvent；master → Directive：REVOKE / SHRINK / GROW", "IB_TIMEOUT 22 → 16 + port failover：静默约 2 s（原 120–137 s）"],
        ],
        max_h=4.45, font_size=9.9, header_size=10.1, highlight_rows={1},
        pad_lr=0.06, pad_tb=0.048, line_spacing=1.22
    )
    s17.add_callout(
        0.64, 1.40 + th17 + 0.20, 12.05,
        "SanityCheck 结论、FTCL 的 Error 级事件与节点自愈都经 NodeHealth.Report 进入同一个节点状态机（HEALTHY → SUSPECT → QUARANTINED → CHECKING → PROBATION）；PTX 只产出建议，隔离决策统一留给 JobMaster [inferred]。",
        label="统一故障对象与状态机收敛", style="lavender", size=10.2, line_spacing=1.34
    )
    slides.append(s17)

    # =========================================================================
    # SLIDE 18 (PAI S53): 3-Column Engineering Deep-Dive (1,316 chars!)
    # =========================================================================
    s18 = SlideBuilder("S53 JobMaster FSM")
    s18.add_academic_chrome(
        "05 · 从零实现 · AIMASTER",
        "120 s 定位 hang、五层重启、WAL 加选主",
        "针对上页日志静默判据的三个盲区：JobMaster + NodeAgent；取值为本文设计 [inferred]",
        "来源：AIMaster · DLRover master · PyTorch v2.15.0 · ByteRobust §8.2 · 文档 A 章 §5.1、§5.6、§5.8–5.11、§5.14",
        18, TOTAL
    )
    # Col 1: Job State Machine + Persistence
    c18_1 = FlowColumn(s18, 0.64, 1.40, 3.74, y_max=6.72)
    c18_1.section_head("作业状态机：状态 → 超时转移", size=10.5, space_after=0.05)
    c18_1.kv_rows([
        ("PENDING", "900 s → FAILED / 缩容"),
        ("RENDEZVOUS", "600 s → RECOVERING"),
        ("RUNNING", "主故障 → RECOVERING"),
        ("SUSPECT", "30 s 确认 → LOCALIZING"),
        ("LOCALIZING", "30 s → RECOVERING"),
        ("DRAINING", "600 s → 按 HANG 恢复"),
        ("STOPPING", "SIGTERM 30 s → SIGKILL"),
        ("ISOLATING", "60 s → RESCHEDULING"),
        ("RESCHEDULING", "900 s → FAILED / 缩容"),
    ], key_w=1.24, key_size=9.3, val_size=9.6, key_mono=True, key_color=BLUE_DEEP, row_pad=0.038, line_spacing=1.18)
    c18_1.gap(0.12)
    c18_1.callout(
        "2 副本 K8s Lease（15 / 10 / 2 s），主崩溃后 ≤ 17 s 接管；当选即 epoch + 1 写入 WAL。",
        label="状态持久化与选主", style="gray", size=9.6, line_spacing=1.28
    )

    # Col 2: 5-Level Restart + 13 Fault Classes
    c18_2 = FlowColumn(s18, 4.78, 1.40, 3.78, y_max=6.72)
    c18_2.section_head("重启层级（按代价递增）", size=10.5, space_after=0.05)
    c18_2.kv_rows([
        ("L0", "不重启：CCL abort + 重建 communicator，保留进程与显存", GREEN_POS),
        ("L1", "原地重启全部 rank 进程，Pod 与内存 checkpoint 保留", BLUE_PRIMARY),
        ("L2", "同节点删除并重建 Pod（GPU 进程残留、D 状态）", BLUE_DEEP),
        ("L3", "隔离嫌疑节点，备机替换其 Pod，其余 Pod 走 L1", AMBER_WARN),
        ("L4", "整作业释放并重新排队（PREEMPTED，不计预算）", CORAL_ALERT),
    ], key_w=0.44, key_size=9.8, val_size=9.7, key_mono=True, row_pad=0.055, line_spacing=1.22)
    c18_2.gap(0.14)
    c18_2.callout(
        "不重启：USER_CODE、CUDA_OOM、HOST_OOM；L3：GPU_HW（XID 48、94/95、79）、NODE_LOST（15 s）；NET_TRANSIENT 5 min 内同节点 2 次 → 隔离；COLLECTIVE_TIMEOUT 记为次生。",
        label="故障分类 → 默认动作（13 类）", style="ice", size=9.6, line_spacing=1.28
    )

    # Col 3: Staged Hang Pipeline + Timing Gain
    c18_3 = FlowColumn(s18, 8.96, 1.40, 3.73, y_max=6.72)
    c18_3.section_head("分阶段 hang 管线：60 + 30 + 30 s", size=10.5, space_after=0.05)
    c18_3.kv_rows([
        ("S1", "无进度 > max(5 × p99_step, 60 s)，或 CCL 最老在途 > 10 s 连续 3 个心跳", BLUE_PRIMARY),
        ("S2", "30 s 第二信号：CCL completed 不变，且 RDMA 增量 < 1 MiB 或 SM 活跃 < 5%", BLUE_PRIMARY),
        ("S3", "30 s：FR dump + 栈；completed 最小者 ∩ 按 PP stage 分组的离群栈", BLUE_DEEP),
        ("S4", "≤ 2 节点且置信 ≥ 0.5 → L3；24 h 内同节点集合再现 → L3；否则 L1", BLUE_DEEP),
    ], key_w=0.44, key_size=9.8, val_size=9.7, key_mono=True, row_pad=0.055, line_spacing=1.22)
    c18_3.gap(0.14)
    c18_3.callout(
        "60 + 30 + 30 = 120 s，NCCL timeout 600 s 时余量 480 s。hang 占 9.9%：3.38 × 0.099 = 0.335 次/天，1,800 s 检测损失 0.70%，120 s 降至 0.047%。",
        label="时序约束与收益 [inferred]", style="mint", size=9.7, line_spacing=1.30
    )
    s18.balance_columns([c18_1, c18_2, c18_3], divider_xs=[4.58, 8.76])
    slides.append(s18)

    # =========================================================================
    # SLIDE 19 (PAI S58): Side-by-Side Dual Code Roadmap Tables (1,434 chars!)
    # =========================================================================
    s19 = SlideBuilder("S58 Code Roadmap")
    s19.add_academic_chrome(
        "05 · 从零实现 · 代码路线",
        "先读 c10d 与 NCCL 的超时路径，再读各组件对应物",
        "按前七页顺序读源码：PyTorch v2.15.0、DLRover、NCCL 2.32.7、SuperBench",
        "来源：PyTorch v2.15.0 · DLRover · NCCL · SuperBench · 文档 A 章 §4.1–4.2 · B 章 §4 · C 章 §4.1、§4.4 · D 章 §4.1–4.2 · E 章 §4.1",
        19, TOTAL
    )
    # Left table: Reading order 1-6 (comfortable 9.4pt + generous row padding -> balanced)
    s19.add_text(0.64, 1.40, 5.88, 0.24, "读序 1–6：作业控制面与 CCL", size=10.6, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    s19.add_academic_table(
        0.64, 1.70, 5.88, [3.68, 2.20],
        [
            ["文件 · 函数 / 类（行号）", "看什么"],
            ["1 · …/c10d/ProcessGroupNCCL.cpp\ncheckTimeout 715 · Watchdog::runLoop 2266", "PyTorch：计时起点；60 s dump"],
            ["2 · …/elastic/agent/server/api.py\n_invoke_run 905 · _restart_workers 729", "PyTorch：原地重启；成员变化不计重试"],
            ["3 · …/master/node/dist_job_manager.py\n_should_relaunch 1433", "DLRover：按退出码决定是否重拉"],
            ["4 · …/diagnostician/training_hang.py\nis_hang_by_xpu_timer_metric 223", "DLRover：全 worker hang > 300 s"],
            ["5 · src/init.cc\nncclCommRevoke 3512 · ncclCommShrink 3804", "NCCL：revoke → shrink → grow"],
            ["6 · src/transport/net_ib/p2p_resiliency.cc\nCheckErrorNotFatal 23 · ProbePost 460", "NCCL：单端口 failover，探测后重放"],
        ],
        max_h=5.00, font_size=9.3, header_size=9.8, highlight_rows={1, 5},
        bold_cols=set(), mono_cols={0}, pad_lr=0.055, pad_tb=0.055, line_spacing=1.22
    )

    # Right table: Reading order 7-12
    s19.add_text(6.81, 1.40, 5.88, 0.24, "读序 7–12：剖析、checkpoint 与检测", size=10.6, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0)
    s19.add_academic_table(
        6.81, 1.70, 5.88, [3.68, 2.20],
        [
            ["文件 · 函数 / 类（行号）", "看什么"],
            ["7 · src/ras/ras_internal.h\n超时常量 205–249 · rasCollComms 312", "NCCL：keep-alive 1 s，判死 60 s"],
            ["8 · plugins/profiler/example/plugin.cc\nexampleProfilerStartEvent · ncclTsToLocal", "NCCL：插件骨架与 v8 CPU 时钟"],
            ["9 · xpu_timer/xpu_timer/common/manager.cc\nGpuTimerManager::doWork", "DLRover：CUDA event，100 µs 轮询"],
            ["10 · …/checkpoint/state_dict_saver.py\nasync_save 221 · staging.py DefaultStager", "PyTorch main：异步保存与 staging"],
            ["11 · …/elastic_agent/torch/ckpt_saver.py\nsave_shm_to_storage · commit_checkpoint", "DLRover：故障时落盘；done 文件提交"],
            ["12 · …/utils/gen_traffic_pattern_config.py\ngen_pair_wise_config · RuleOp.variance", "SuperBench：配对生成与 −5% 规则"],
        ],
        max_h=5.00, font_size=9.3, header_size=9.8, highlight_rows={4},
        bold_cols=set(), mono_cols={0}, pad_lr=0.055, pad_tb=0.055, line_spacing=1.22
    )
    slides.append(s19)

    # =========================================================================
    # SLIDE 20 (PAI S60): Appendix · Academic Paper Card (C4 HPCA'25)
    # =========================================================================
    s20 = SlideBuilder("S60 Paper Card")
    s20.add_academic_chrome(
        "附录 · 论文卡片",
        "C4：CCL 内插桩定位故障，源端口选路避开坏链路",
        "印刷页 = PDF 页 + 1245",
        "来源：C4 HPCA'25 pp. 1248–1256 · arXiv v2 · AIMaster §C4D · 文档第 3、5.3、8、9.3、11.5 节",
        20, TOTAL
    )
    # Left metadata KV column
    l20 = FlowColumn(s20, 0.64, 1.42, 4.46, y_max=6.72)
    l20.kv_rows([
        ("会议 / 年", "IEEE HPCA 2025，pp. 1246–1258；arXiv v1 2024-06"),
        ("DOI", "10.1109/HPCA61900.2025.00095", BLUE_PRIMARY),
        ("单位", "25 位作者，均为 Alibaba Group（Yuan Xie 另属 HKUST）"),
        ("组件", "C4D：ACCL 底三层插桩 + C4a agent + 每作业 master；C4P：跨作业 master 分配 RDMA 源端口（p. 1250–1252）"),
        ("生产数据", "Table I：4,096 GPU，1 个月 40 次 crash；Table III：2,400 GPU、175B GPT，2023-06 与 12"),
        ("测试床", "C4P：16 节点 / 128 GPU，8 台专用 leaf；8 × H800 + 8 × BlueField-3 每节点（p. 1252）"),
        ("部署声明", "C4D 用于生产作业（Table III）；每 1,024 GPU 配 64 张备用（p. 1250）"),
        ("正文引用", "p.4、p.13、p.17、p.26、p.33、p.43 等"),
    ], key_w=0.84, key_size=9.7, val_size=9.9, row_pad=0.06, line_spacing=1.24)

    r20 = FlowColumn(s20, 5.58, 1.42, 7.11, y_max=6.72)
    r20.section_head("关键数字", size=11.0, space_after=0.06)
    r20.table(
        [1.56, 4.75, 0.80],
        [
            ["数值", "测量对象", "页"],
            [{"text": "31.19 → 1.16%", "bold": True, "color": BLUE_DEEP}, "Table III 故障停机占比（26.9×；正文写 30x）", "p. 1252"],
            ["19.65 → 0.73%", "Diagnosis & Isolation（正文 “approximately 27x”）", "p. 1252"],
            ["3.41 → 0.05%", "Detection，68.2× [inferred]", "p. 1252"],
            ["3.33×", "平均错误率下降，归因于加固最脆弱部件，非 C4D", "p. 1253"],
            ["33 / 40", "Table I crash 局限于单节点（82.5%），非定位率", "p. 1248"],
            [{"text": "+15.95%", "bold": True, "color": GREEN_POS}, "C4P：22B GPT（TP8 DP16）74.82 → 86.76 samples/s", "p. 1255"],
        ],
        font_size=10.2, header_size=10.3, highlight_rows={1},
        col_aligns=["l", "l", "r"], col_colors={2: INK_SUBTLE},
        pad_lr=0.06, pad_tb=0.055, line_spacing=1.22, space_after=0.18
    )
    r20.callout(
        "· “tens of seconds” 为检测与定位合计，无分布与阈值；产品隔离阈值 180 s。\n"
        "· checkpoint 间隔两种表述：“every 10 iterations”（p. 1248），“every 10 minutes”（p. 1253）。\n"
        "· Table I 与 III 是两个作业，故障率不能合并；Job2 Llama 正文 7B、Table II 13B。",
        label="局限与核对", style="mint", size=10.1, line_spacing=1.36
    )
    s20.balance_columns([l20, r20], divider_xs=[5.34])
    slides.append(s20)

    # Optically center every content slide (Slides 02–20) so whitespace feels balanced & intentional
    for s in slides[1:]:
        s.center_content_vertically(y_top=1.24, y_bot=6.86, bias=0.45, max_top_gap=0.78)

    return slides


def main():
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PAI_20_Academic_Gemini_Editorial.pptx")
    slides = build_20_slides()
    write_pptx(out_path, slides)


if __name__ == "__main__":
    main()
