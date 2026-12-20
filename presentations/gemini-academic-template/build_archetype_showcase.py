#!/usr/bin/env python3
"""
Google Editorial 2026 — Diagram-Enhanced Multi-Archetype Showcase Deck (9 Slides)

Demonstrates all 4 slide archetypes and all 6 native OOXML vector diagram components:
  - Slide 01: 封面变体（带拓扑示意）         -> topology_grid + gradient keyword
  - Slide 02: 图解页型 · 分层架构            -> layer_diagram (control & data flow arrows)
  - Slide 03: 图解页型 · 纵向流程链          -> flow_chain_v (with bottleneck & feedback loop)
  - Slide 04: 图解页型 · 环形构成            -> donut (gradient center total + monochrome/rose slices)
  - Slide 05: 图解页型 · 嵌套层级            -> nested_hierarchy (Cluster -> Node -> Chip + callouts)
  - Slide 06: 图解页型 · 多通道链路          -> channel_diagram (multi-channel arrows + rose risk markers)
  - Slide 07: 学术高密度页型                 -> add_academic_table + FlowColumn + balance_columns
  - Slide 08: 对外布道版式 A（低密度大字+拓扑） -> add_evangelism_chrome + hero gradient stat + topology_grid
  - Slide 09: 对外布道版式 B（低密度大字+环形） -> add_evangelism_chrome + hero gradient stat + donut

Color & Citation Discipline enforced throughout:
  - Ink primary headings / dark gray body / light gray secondary
  - Brand gradient strictly on cover keyword & key hero numbers
  - Rose Red strictly on fault / risk / bottleneck points
  - Zero colored top bars, zero colored vertical strips, zero icon tiles, zero saturated AI palettes
  - Explicit provenance classification (同行评审 / 厂商自报 / 预印本 / 推算) + per-slide source footer
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from gemini_academic_engine import (
    BG_HERO_SKY, BORDER_MID, BORDER_SUBTLE, COVER_STARDUST, DONUT_MONOCHROME,
    FlowColumn, GRAY_SURFACE, INK_BODY, INK_MUTED, INK_PRIMARY, INK_SUBTLE,
    ROSE_ALERT, ROSE_BG, ROSE_BORDER, RULE_FOOTER, RULE_LIGHT, SURFACE_BAND,
    SURFACE_BAND_ALT, TEXT_GRAD_BRAND, WHITE, SlideBuilder, write_pptx,
)

TOTAL = 9
DECK_SHORT = "图解版式体系"


def build_showcase():
    slides = []

    # =========================================================================
    # SLIDE 01: 封面变体（带拓扑示意）— Cover Variant with Topology Visual
    # =========================================================================
    s1 = SlideBuilder("S01 封面变体·拓扑")
    s1.bg_gradient(*BG_HERO_SKY)
    s1.add_stardust(COVER_STARDUST)

    # Kicker
    s1.add_text(
        0.72, 0.78, 5.8, 0.26,
        "GOOGLE EDITORIAL 2026  ·  DIAGRAM-ENHANCED SYSTEM",
        size=9.8, color=INK_MUTED, bold=True, pad_lr=0, pad_tb=0, name="Cover Kicker"
    )

    # Title: ink primary + brand gradient STRICTLY on core keyword
    s1.add_text(
        0.72, 1.24, 5.65, 1.85,
        [
            {"text": "大规模训练容错", "size": 36.0, "color": INK_PRIMARY, "bold": True, "line_spacing": 1.15, "space_after": 4},
            {"runs": [
                {"text": "图解增强", "size": 36.0, "gradient": TEXT_GRAD_BRAND, "bold": True},
                {"text": "版式体系", "size": 36.0, "color": INK_PRIMARY, "bold": True},
            ], "line_spacing": 1.15},
        ],
        pad_lr=0, pad_tb=0, name="Cover Title"
    )

    s1.add_text(
        0.72, 3.22, 5.35, 0.96,
        "以原生 OOXML 矢量图解与克制编辑风重构技术叙事：\n覆盖学术高密度、图解主视觉、拓扑封面与对外布道四类页型。",
        size=12.2, color=INK_BODY, line_spacing=1.42, pad_lr=0, pad_tb=0, name="Cover Subtitle"
    )

    # Provenance tier pills (restrained monochrome)
    px = 0.72
    for tier, det in [("peer", "HPCA / NSDI / OSDI"), ("preprint", "arXiv"), ("vendor", "产品文档")]:
        pw = s1.add_provenance_tag(px, 4.42, tier, detail=det, size=8.6)
        px += pw + 0.12

    # Right hero visual: native vector topology_grid (32-node cluster with rose fault points)
    s1.topology_grid(
        6.50, 1.05, 6.18, 4.95,
        rows=4, cols=6,
        row_labels=["Rack 0", "Rack 1", "Rack 2", "Rack 3"],
        fault_nodes=[
            {"pos": (1, 3), "label": "XID 79 · 单卡故障"},
            {"pos": (2, 4), "label": "NIC 掉链"},
        ],
        isolated_nodes=[(1, 5), (2, 5)],
        highlight_nodes=[(0, 0)],
        title="10K GPU 训练集群拓扑示意",
        subtitle="单节点故障隔离 · 备机热替换",
        legend=True, framed=True, floating=True,
    )

    # Clean monochrome bottom strip (no heavy card, crisp editorial hairline)
    s1.add_hline(0.72, 6.38, 11.96, color=BORDER_SUBTLE, pt=0.85)
    s1.add_text(
        0.72, 6.52, 8.2, 0.32,
        "引擎版本 v2.1  ·  6 类原生矢量图解组件 · 零位图 · 跨 PowerPoint / Keynote / Google Slides 可编辑",
        size=9.2, color=INK_SUBTLE, valign="ctr", pad_lr=0, pad_tb=0, name="Cover Meta L"
    )
    s1.add_text(
        9.40, 6.52, 3.28, 0.32,
        "示例数据源：阿里云 PAI 容错研究（2020–2026）",
        size=9.2, color=INK_MUTED, align="r", valign="ctr", pad_lr=0, pad_tb=0, name="Cover Meta R"
    )
    slides.append(s1)

    # =========================================================================
    # SLIDE 02: 图解页型 · 分层架构 (layer_diagram)
    # =========================================================================
    s2 = SlideBuilder("S02 图解·分层架构")
    s2.add_academic_chrome(
        "图解页型 · 架构视图  |  layer_diagram",
        "四层容错架构：控制流下沉编排层，数据流留通信层",
        "实线 = 数据流 · 虚线 = 控制流\n玫瑰红 = 未产品化或高风险缺口",
        "来源：C4（HPCA'25，同行评审）· Aegis（NSDI'25，同行评审）· TrainMover（OSDI'26，预印本）· PAI 产品文档（厂商自报）",
        2, TOTAL, DECK_SHORT
    )

    diag_y0 = 1.44
    diag_h = 5.12
    s2.layer_diagram(
        0.64, diag_y0, 8.10, diag_h,
        layers=[
            {
                "name": "训练框架层", "sub": "Training Runtime", "tone": "white",
                "modules": [
                    {"title": "Megatron / DeepSpeed", "sub": "3D 并行与步级迭代"},
                    {"title": "EasyCkpt", "sub": "异步持久化（厂商自报）"},
                    {"title": "作业级无感恢复", "sub": "未产品化缺口", "tone": "rose"},
                ]
            },
            {
                "name": "作业编排层", "sub": "Control Plane", "tone": "surface",
                "modules": [
                    {"title": "AIMaster / JobMaster", "sub": "心跳监控与重启策略", "tone": "focus", "flex": 1.2},
                    {"title": "SanityCheck", "sub": "作业前预检（默认 6 min）", "flex": 1.0},
                    {"title": "Aegis 隔离与排空", "sub": "节点黑名单与备机替换", "flex": 1.1},
                ]
            },
            {
                "name": "集合通信层", "sub": "CCL & Fabric", "tone": "white",
                "modules": [
                    {"title": "ACCL / C4D 插桩", "sub": "180 s 通信 hang 判定", "flex": 1.1},
                    {"title": "C4P / HPN 选路", "sub": "源端口避开坏链路", "flex": 1.0},
                    {"title": "SkeletonHunter", "sub": "RoCE 探针与故障定位", "flex": 1.0},
                ]
            },
            {
                "name": "算力硬件层", "sub": "Compute & NIC", "tone": "surface",
                "modules": [
                    {"title": "GPU / HBM / NVLink", "sub": "XID / ECC 硬件遥测"},
                    {"title": "双平面 RDMA NIC", "sub": "光模块与 ToR 交换机"},
                    {"title": "NodeAgent 守护", "sub": "本地状态持久化"},
                ]
            },
        ],
        flows=[
            {"between": (0, 1), "x_frac": 0.22, "direction": "both", "label": "控制流 · 步级心跳 / 触发重启", "style": "dashed"},
            {"between": (0, 1), "x_frac": 0.72, "direction": "down", "label": "数据流 · 异步状态快照", "style": "solid"},
            {"between": (1, 2), "x_frac": 0.22, "direction": "both", "label": "控制流 · 隔离指令 / hang 上报", "style": "dashed"},
            {"between": (1, 2), "x_frac": 0.72, "direction": "up", "label": "故障信号 · 通信超时", "style": "rose"},
            {"between": (2, 3), "x_frac": 0.22, "direction": "both", "label": "控制流 · 链路探针 / 排空", "style": "dashed"},
            {"between": (2, 3), "x_frac": 0.72, "direction": "both", "label": "数据流 · All-Reduce / RDMA", "style": "solid"},
        ],
        label_col_w=1.42, band_gap=0.40
    )

    col2 = FlowColumn(s2, 9.04, diag_y0, 3.65, y_max=6.66)
    col2.section_head("层间解耦原则", color=INK_PRIMARY)
    col2.kv_rows([
        ("控制面下沉", "AIMaster 统一收口状态机与备机替换，避免训练脚本硬编码容错。"),
        ("通信层自检", "C4D 把 hang 检测从 1,800 s 日志静默压至 180 s 通信层判定（厂商自报）。"),
        ("数据面隔离", "RDMA 重路由与 NVLink 域内通信解耦，故障尽量收敛在单节点。"),
        ("核心缺口", "训练框架层仍缺少生产级弹性恢复，需依赖整作业重启。", ROSE_ALERT),
    ], key_w=0.92, key_size=9.5, val_size=9.6, key_color=INK_MUTED, val_color=INK_BODY)
    col2.gap(0.14)
    col2.callout(
        "图解与正文分工：左侧承担空间层级与双向流向表达，右侧仅保留 4 条架构边界决策，避免把架构拆碎成纯文字表。",
        label="版式用法提示", style="surface", size=9.6
    )
    s2.balance_columns([col2], divider_xs=[8.88], ref_y0=diag_y0, ref_y1=diag_y0 + diag_h, divider_color=BORDER_SUBTLE)
    s2.center_content_vertically()
    slides.append(s2)

    # =========================================================================
    # SLIDE 03: 图解页型 · 纵向流程链 (flow_chain_v)
    # =========================================================================
    s3 = SlideBuilder("S03 图解·纵向流程链")
    s3.add_academic_chrome(
        "图解页型 · 闭环流程  |  flow_chain_v",
        "故障四步闭环：诊断与隔离占 25 min 损失的 64%",
        "左侧主链 + 右侧回环验证\n玫瑰红仅标主瓶颈与失败回退路径",
        "来源：C4 Table III（HPCA'25，同行评审）· TrainMover Table 1（OSDI'26，预印本）· SanityCheck 文档（厂商自报）· 耗时拆解[推算]",
        3, TOTAL, DECK_SHORT
    )

    fc_y0 = 1.46
    fc_h = 5.06
    s3.flow_chain_v(
        0.64, fc_y0, 7.62, fc_h,
        steps=[
            {
                "num": "01", "title": "检测 Detection",
                "desc": "ACCL / C4D 捕获通信 hang（10 s × 18 次）；论文插桩可达数十秒级。",
                "metric": "180 s 阈值", "metric_sub": "厂商自报 · 论文数十秒",
                "transition": "判定超时，上报 JobMaster 冻结故障作业"
            },
            {
                "num": "02", "title": "诊断与隔离 Diagnosis & Isolation（主瓶颈）",
                "desc": "跨节点日志归因、硬件核查、拉黑故障节点并调拨集群备机替换。",
                "metric": "≈ 15.9 min", "metric_sub": "占单次损失 64% [推算]",
                "transition": "坏节点排空完成，新 Pod 就绪",
                "tone": "rose"
            },
            {
                "num": "03", "title": "重调度与恢复 Reschedule & Recovery",
                "desc": "作业重调度、EasyCkpt 加载权重（24.1%）、重建 NCCL 与冷启动预热。",
                "metric": "6.47 min", "metric_sub": "预印本 · 8K GPU 均值",
                "transition": "训练恢复前执行交付检查"
            },
            {
                "num": "04", "title": "交付前验证 Verification",
                "desc": "SanityCheck 校验 GEMM 与 All-Reduce；Aegis CBD 拦截 1–2% 问题节点。",
                "metric": "6 min 默认", "metric_sub": "厂商自报 · 全开 33 min",
                "tone": "ink"
            },
        ],
        loop_back=(3, 1, "验证未通过\n重新隔离"),
        spine_w=0.52, step_gap=0.28
    )

    col3 = FlowColumn(s3, 8.60, fc_y0, 4.08, y_max=6.66)
    col3.section_head("瓶颈量化与出处核对", color=INK_PRIMARY)
    col3.kv_rows([
        ("总损失均值", "约 25 min / 次（按 C4 2023-12 停机占比与故障率反推 [推算]）。"),
        ("诊断隔离", "占停机损失约 64%，远高于权重加载本身的 1.56 min。", ROSE_ALERT),
        ("重启组成", "TrainMover 8K GPU：重调度 23.2%、加载 24.1%、NCCL 16.8%、预热 27.8%（预印本）。"),
        ("预检收益", "Aegis CBD 上线次月作业重启下降 44.8%（同行评审 NSDI'25）。"),
    ], key_w=0.96, key_size=9.5, val_size=9.6, key_color=INK_MUTED, val_color=INK_BODY)
    col3.gap(0.14)
    col3.callout(
        "若要将 10K GPU 有效训练时长（ETTR）推升至 97% 以上，必须同步把 15.9 min 诊断隔离压至 3 min 内，并将检测阈值从 180 s 压至秒级。",
        label="核心工程结论", style="rose", size=9.6
    )
    s3.balance_columns([col3], divider_xs=[8.42], ref_y0=fc_y0, ref_y1=fc_y0 + fc_h, divider_color=BORDER_SUBTLE)
    s3.center_content_vertically()
    slides.append(s3)

    # =========================================================================
    # SLIDE 04: 图解页型 · 环形构成 (donut)
    # =========================================================================
    s4 = SlideBuilder("S04 图解·环形构成")
    s4.add_academic_chrome(
        "图解页型 · 占比构成  |  donut",
        "GPU 故障占 45.6%，其余 54.4% 分散在外围部件",
        "单色阶表达常规占比\n玫瑰红仅标核心风险构成 · 中心数字用品牌渐变",
        "来源：Aegis §2 Fig. 1–2（NSDI'25，同行评审）· C4 Table I（HPCA'25，同行评审）· 网络份额差异[推算]",
        4, TOTAL, DECK_SHORT
    )

    dn_y0 = 1.54
    dn_h = 4.78
    s4.donut(
        0.64, dn_y0, 7.60, dn_h,
        segments=[
            {"label": "GPU 核心故障", "sub": "Execution 13.1% · ECC 10.2% · 显存 8.6%", "value": 31.9, "val_text": "31.9%", "risk": True},
            {"label": "GPU 互联与驱动", "sub": "NVLink 9.2% · CUDA 3.3% · Driver 1.2%", "value": 13.7, "val_text": "13.7%"},
            {"label": "CPU 与 PCIe", "sub": "CPU 13.7% · PCIe 10.4%", "value": 24.1, "val_text": "24.1%"},
            {"label": "网络与光模块", "sub": "NIC 9.1% · 光模块/光纤 6.7%", "value": 15.8, "val_text": "15.8%"},
            {"label": "其他外围部件", "sub": "内存 9.1% · 电源 3.7% · 磁盘 1.6%", "value": 14.5, "val_text": "14.5%"},
        ],
        center_value="45.6%",
        center_label="GPU 相关合计",
        center_gradient=True,
        legend_pos="right",
        ring_ratio=0.66,
    )

    col4 = FlowColumn(s4, 8.62, dn_y0, 4.06, y_max=6.62)
    col4.section_head("出处与口径核对", color=INK_PRIMARY)
    col4.kv_rows([
        ("数据来源", "Aegis NSDI'25 §2 Fig. 2，面向 O(10K) GPU 集群 critical failure（同行评审）。"),
        ("用户侧表现", "C4 Table I 显示 87.5%（35/40）作业级 crash 在用户侧均表现为 NCCL Error（同行评审）。"),
        ("口径分歧", "Fig. 1 逐周计数网络仅占 7.8%（123/1,569），与 Fig. 2 的 15.8% 相差约 2 倍 [推算]。", ROSE_ALERT),
        ("治理启示", "只盯 GPU XID 会漏掉过半外围根因，需将 CPU、PCIe 与光模块纳入统一健康画像。"),
    ], key_w=0.92, key_size=9.5, val_size=9.6, key_color=INK_MUTED, val_color=INK_BODY)
    col4.gap(0.14)
    col4.callout(
        "图例控制在 5 项以内，长尾小项合并为“其他外围部件”，保证环形切片与图例一眼可读。",
        label="图解规范 · 构成类", style="surface", size=9.5
    )
    s4.balance_columns([col4], divider_xs=[8.44], ref_y0=dn_y0, ref_y1=dn_y0 + dn_h, divider_color=BORDER_SUBTLE)
    s4.center_content_vertically()
    slides.append(s4)

    # =========================================================================
    # SLIDE 05: 图解页型 · 嵌套层级 (nested_hierarchy)
    # =========================================================================
    s5 = SlideBuilder("S05 图解·嵌套层级")
    s5.add_academic_chrome(
        "图解页型 · 爆炸半径  |  nested_hierarchy",
        "三层包含关系：82.5% 作业崩溃收敛在单节点内",
        "同心容器表达物理包含与故障隔离边界\n玫瑰红仅标单卡故障源与失控溢出风险",
        "来源：C4 Table I（HPCA'25，同行评审）· Aegis §2（NSDI'25，同行评审）· 隔离策略综合整理",
        5, TOTAL, DECK_SHORT
    )

    nh_y0 = 1.50
    nh_h = 5.02
    s5.nested_hierarchy(
        0.64, nh_y0, 12.05, nh_h,
        levels=[
            {
                "title": "Level 0 · 训练集群 Cluster",
                "sub": "跨机 RoCE / IB 织网 + 备机池",
                "badge": "10,000+ GPU",
                "tone": "surface",
                "sibling_label": "其他健康节点\nNode 02 … 1,280\n（保持在线）",
            },
            {
                "title": "Level 1 · 计算节点 Node 01（隔离域）",
                "sub": "8×GPU · 8×NIC",
                "badge": "82.5% 止于此层",
                "tone": "white",
            },
            {
                "title": "Level 2 · 单卡芯片与片上互联",
                "sub": "HBM / NVLink / PCIe 根因点",
                "badge": "8×H800 拓扑",
                "tone": "surface",
                "leaf_grid": {
                    "rows": 2, "cols": 4,
                    "labels": ["GPU 0", "GPU 1", "GPU 2", "GPU 3", "GPU 4", "GPU 5 · ECC", "GPU 6", "GPU 7"],
                    "faults": [(1, 1)],
                }
            },
        ],
        callouts=[
            {
                "level": 0,
                "title": "集群层 · 仅 17.5% 跨节点扩散",
                "desc": "多由 ToR 交换机、光模块抖动或集体超时引发，需要整作业重排与网络绕行（同行评审 · C4）。",
            },
            {
                "level": 1,
                "title": "节点层 · 备机热替换的最小单元",
                "desc": "40 次 crash 中 33 次（82.5%）严格局限单节点；每 1,024 GPU 配 64 备卡即可就地替换（同行评审 · C4）。",
            },
            {
                "level": 2,
                "title": "芯片层 · 单卡故障触发整机隔离风险",
                "desc": "单颗 GPU 的 ECC / NVLink 错误若未在通信层快速定位，会拖死全集群 8,192 卡同步等待。",
                "risk": True,
            },
        ]
    )
    s5.center_content_vertically()
    slides.append(s5)

    # =========================================================================
    # SLIDE 06: 图解页型 · 多通道链路 (channel_diagram)
    # =========================================================================
    s6 = SlideBuilder("S06 图解·多通道链路")
    s6.add_academic_chrome(
        "图解页型 · 链路与风险  |  channel_diagram",
        "四条并行链路承载训练与容错，两处风险点决定超时抖动",
        "多通道矢量箭头标方向与规格\n玫瑰红节点直接锚定链路级故障风险",
        "来源：ACCL / C4（HPCA'25，同行评审）· HPN（SIGCOMM'24，同行评审）· EasyCkpt / C4D 文档（厂商自报）· 超时窗[推算]",
        6, TOTAL, DECK_SHORT
    )

    ch_y0 = 1.48
    ch_h = 4.30
    s6.channel_diagram(
        0.64, ch_y0, 12.05, ch_h,
        left_node={
            "title": "计算节点 A",
            "sub": "8×GPU · ACCL Runtime",
            "items": ["NVLink 交换矩阵", "RDMA NIC × 8", "C4D 底层插桩代理", "EasyCkpt 内存缓冲"],
        },
        right_node={
            "title": "远端节点 / 平台面",
            "sub": "Peer Rank · Control · OSS",
            "items": ["Peer GPU NVLink 域", "双平面 ToR / Spine", "JobMaster 仲裁中心", "分布式持久化存储"],
        },
        channels=[
            {
                "label": "通道 1 · 节点内 NVLink 集合通信",
                "spec": "900 GB/s · TP 域内高密同步",
                "direction": "both",
                "style": "primary",
            },
            {
                "label": "通道 2 · 跨机 RDMA / RoCE 训练网",
                "spec": "8×400 Gbps · All-Reduce / PP",
                "direction": "both",
                "style": "rose",
                "risk": {
                    "pos": 0.50,
                    "tag": "风险点 1",
                    "detail": "单链路丢包或光模块闪断易放大为全局 NCCL timeout（同行评审 · C4）"
                }
            },
            {
                "label": "通道 3 · 控制面心跳与 C4D 探测",
                "spec": "10 s × 18 次 = 180 s（厂商自报）",
                "direction": "both",
                "style": "dashed",
                "risk": {
                    "pos": 0.50,
                    "tag": "风险点 2",
                    "detail": "IB 重试窗约 137 s，与 180 s 隔离阈值仅留 ~43 s 缓冲 [推算]"
                }
            },
            {
                "label": "通道 4 · Checkpoint 异步落盘",
                "spec": "0.72–1.48 s 内存保存（预印本 · ETC）",
                "direction": "right",
                "style": "muted",
            },
        ],
        endpoint_w=2.12
    )

    # Bottom clean 3-item summary strip (zero colored bars)
    sy = ch_y0 + ch_h + 0.18
    s6.add_hline(0.64, sy, 12.05, color=BORDER_SUBTLE, pt=0.75)
    notes = [
        ("双平面绕行（同行评审 · HPN）", "非堆叠双 ToR 配合 C4P 源端口重选，单条链路降级不再阻断整机。"),
        ("传输超时对齐（推算）", "ACCL 建议 IB_TIMEOUT=22（8 次约 137 s），需与上层 180 s 策略协同调参。"),
        ("异步快照解耦（厂商自报 · EasyCkpt）", "训练步间写入主存仅 ~1 s，将慢速落盘移出关键计算路径。"),
    ]
    nw = (12.05 - 0.36) / 3.0
    for idx, (nt, nb) in enumerate(notes):
        nx = 0.64 + idx * (nw + 0.18)
        s6.add_text(
            nx, sy + 0.10, nw, 0.68,
            [
                {"text": nt, "size": 9.4, "color": INK_PRIMARY, "bold": True, "line_spacing": 1.15, "space_after": 2.0},
                {"text": nb, "size": 8.8, "color": INK_MUTED, "line_spacing": 1.22},
            ],
            pad_lr=0, pad_tb=0, name=f"ChanNote {idx}"
        )
    s6.center_content_vertically()
    slides.append(s6)

    # =========================================================================
    # SLIDE 07: 学术高密度页型（严格配色与出处规范示例）
    # =========================================================================
    s7 = SlideBuilder("S07 学术高密度页型")
    s7.add_academic_chrome(
        "学术高密度页型 · 参考矩阵  |  FlowColumn + balance_columns",
        "检测阈值与恢复延迟：产品偏保守，论文快一个量级",
        "无彩色顶条 · 纯黑白灰信息层级\n玫瑰红仅标未覆盖能力空白或高延迟风险",
        "来源：AIMaster / C4D 文档（厂商自报）· C4（HPCA'25，同行评审）· Unicron（NSDI'24，同行评审）· TrainMover（OSDI'26，预印本）",
        7, TOTAL, DECK_SHORT
    )

    y7 = 1.44
    col7_l = FlowColumn(s7, 0.64, y7, 7.65, y_max=6.68)
    col7_l.table(
        [1.70, 1.95, 1.45, 1.35, 1.20],
        [
            ["系统 / 组件", "判定或恢复机制", "延迟 / 阈值", "出处分级", "部署现状"],
            ["AIMaster 日志静默", "全实例日志停止更新", "1,800 s", "厂商自报", "产品默认"],
            ["C4D 通信检测", "ACCL 通信 hang 10 s × 18", "180 s 隔离", "厂商自报", "产品上线"],
            ["C4（论文实测）", "ACCL kernel 级时间戳插桩", "数十秒含定位", "同行评审", "生产验证"],
            ["Unicron", "异常传播 + 步长统计", "0.3–1.8 s", "同行评审", "论文系统"],
            ["TrainMover", "delta CCL + standby 预热", "16–30 s 重启", "预印本", "测试床"],
            [{"text": "SDC 静默损坏", "color": ROSE_ALERT, "bold": True}, "公开资料无阿里检测方案", {"text": "能力空白", "color": ROSE_ALERT, "bold": True}, "核对缺口", {"text": "未覆盖", "color": ROSE_ALERT, "bold": True}],
        ],
        font_size=9.8, header_size=9.8,
        highlight_rows=[6], highlight_row_colors={6: ROSE_BG},
        bold_cols=[0], col_aligns=["l", "l", "l", "ctr", "ctr"],
        header_rule_color=INK_PRIMARY,
        space_after=0.14
    )
    col7_l.callout(
        "学术高密度页型专用于“参数对照、接口规格、文献核对”等必须保留完整表格证据的页面；当页面要讲清空间结构、流程流向或占比时，应优先切到图解页型。",
        label="何时选用学术高密度页型", style="surface", size=9.6
    )

    col7_r = FlowColumn(s7, 8.62, y7, 4.06, y_max=6.68)
    col7_r.section_head("数字出处三级标注规范", color=INK_PRIMARY)
    col7_r.kv_rows([
        ("同行评审", "SIGCOMM / NSDI / OSDI / HPCA / SC 正式发表数据，可作为基准真值。"),
        ("预印本", "arXiv 论文（如 TrainMover），须注明版本与“测试床 / 无生产声明”边界。"),
        ("厂商自报", "官网产品文档、Release Notes 或演讲口径，须与论文实测分开列示。"),
        ("推算标注", "凡经公式反推或读图换算的数值，一律加注 [推算] 或 [inferred]。", ROSE_ALERT),
    ], key_w=0.90, key_size=9.5, val_size=9.6, key_color=INK_MUTED, val_color=INK_BODY)
    col7_r.gap(0.12)
    col7_r.callout(
        "严禁将“测试床 16 s 恢复”与“产品默认 180 s 检测”混写在同一口径下，避免误导读者对线上 SLA 的判断。",
        label="口径红线", style="rose", size=9.5
    )

    s7.balance_columns([col7_l, col7_r], divider_xs=[8.45], divider_color=BORDER_SUBTLE)
    s7.center_content_vertically()
    slides.append(s7)

    # =========================================================================
    # SLIDE 08: 对外布道版式 A（低密度大字 + 集群拓扑主角）
    # =========================================================================
    s8 = SlideBuilder("S08 布道版式·拓扑主角")
    s8.add_evangelism_chrome(
        "对外布道版式  ·  KEYNOTE STORYTELLING",
        "数据来源：C4 Table I（HPCA'25，同行评审）· 4,096 GPU 生产作业 1 个月 40 次 crash 观测",
        8, TOTAL, DECK_SHORT
    )

    # Left: giant gradient key number + crisp ink statement + concise takeaway
    s8.add_text(
        0.72, 1.38, 4.70, 1.24, "82.5%",
        size=58.0, text_gradient=TEXT_GRAD_BRAND, bold=True, line_spacing=1.02,
        pad_lr=0, pad_tb=0, name="Keynote Hero Stat 1"
    )
    s8.add_text(
        0.72, 2.74, 4.65, 1.25,
        "绝大多数万卡级崩溃，\n本质上只是一台机器的问题。",
        size=23.5, color=INK_PRIMARY, bold=True, line_spacing=1.26,
        pad_lr=0, pad_tb=0, name="Keynote Headline 1"
    )
    s8.add_text(
        0.72, 4.22, 4.55, 1.10,
        "40 次作业级故障中，有 33 次严格局限在单节点内。\n把检测与隔离锁死在节点边界，比全集群重排更治本。",
        size=12.4, color=INK_MUTED, line_spacing=1.45,
        pad_lr=0, pad_tb=0, name="Keynote Body 1"
    )
    s8.add_provenance_tag(0.72, 5.56, "peer", detail="C4 · HPCA'25 生产观测", size=8.8)

    # Right: hero topology_grid taking ~55% of the slide with generous calm whitespace
    s8.topology_grid(
        5.82, 1.26, 6.86, 5.04,
        rows=5, cols=8,
        fault_nodes=[{"pos": (2, 4), "label": "单节点故障 · 立即隔离"}],
        isolated_nodes=[(2, 7)],
        highlight_nodes=[],
        title="40 节点训练集群视图",
        subtitle="39 节点健康 · 1 节点隔离替换",
        legend=True, framed=True,
    )
    slides.append(s8)

    # =========================================================================
    # SLIDE 09: 对外布道版式 B（低密度大字 + 环形构成主角）
    # =========================================================================
    s9 = SlideBuilder("S09 布道版式·环形主角")
    s9.add_evangelism_chrome(
        "对外布道版式  ·  KEYNOTE STORYTELLING",
        "数据来源：C4 Table III（HPCA'25，同行评审）· TrainMover Table 1（OSDI'26，预印本）· 单次损失拆解[推算]",
        9, TOTAL, DECK_SHORT
    )

    # Left: giant gradient key number + bold ink narrative + 3 crisp lines
    s9.add_text(
        0.72, 1.38, 5.10, 1.24, "64%",
        size=58.0, text_gradient=TEXT_GRAD_BRAND, bold=True, line_spacing=1.02,
        pad_lr=0, pad_tb=0, name="Keynote Hero Stat 2"
    )
    s9.add_text(
        0.72, 2.74, 5.05, 1.25,
        "拖慢大模型恢复速度的，\n不是加载权重，而是找到坏卡。",
        size=23.5, color=INK_PRIMARY, bold=True, line_spacing=1.26,
        pad_lr=0, pad_tb=0, name="Keynote Headline 2"
    )
    s9.add_text(
        0.72, 4.18, 4.95, 1.24,
        [
            {"text": "·  单次 25 min 故障损失中，诊断与隔离占 15.9 min", "size": 11.8, "color": INK_BODY, "space_after": 6, "line_spacing": 1.35},
            {"text": "·  真正用于 Checkpoint 加载的时间仅约 1.6 min", "size": 11.8, "color": INK_MUTED, "space_after": 6, "line_spacing": 1.35},
            {"text": "·  迈向 97% 有效训练时长，核心战场在自动定位", "size": 11.8, "color": INK_MUTED, "line_spacing": 1.35},
        ],
        pad_lr=0, pad_tb=0, name="Keynote Bullets 2"
    )
    px9 = 0.72
    px9 += s9.add_provenance_tag(px9, 5.66, "peer", detail="C4 · HPCA'25", size=8.8) + 0.12
    s9.add_provenance_tag(px9, 5.66, "inferred", detail="单次损失反推", size=8.8)

    # Right: hero vector donut with bottom legend
    s9.donut(
        6.28, 1.20, 6.24, 5.18,
        segments=[
            {"label": "诊断与隔离", "value": 15.9, "val_text": "15.9 min (64%)", "risk": True},
            {"label": "重调度与预热", "value": 4.9, "val_text": "4.9 min (20%)"},
            {"label": "检测与回滚", "value": 2.6, "val_text": "2.6 min (10%)"},
            {"label": "权重加载", "value": 1.6, "val_text": "1.6 min (6%)"},
        ],
        center_value="25 min",
        center_label="单次故障平均损失",
        center_gradient=True,
        legend_pos="bottom",
        ring_ratio=0.64,
    )
    slides.append(s9)

    return slides


def main():
    slides = build_showcase()
    out_path = os.path.join(HERE, "Gemini_Diagram_Archetypes_Showcase.pptx")
    write_pptx(out_path, slides)
    total_warn = sum(len(s.warnings) for s in slides)
    size_b = os.path.getsize(out_path)
    print(f"Generated {out_path} ({len(slides)} slides, {size_b:,} bytes) | Build-time warnings: {total_warn}")
    for i, s in enumerate(slides, 1):
        for w in s.warnings:
            print(f"  [Slide {i:02d} {s.title_tag}] {w}")


if __name__ == "__main__":
    main()
