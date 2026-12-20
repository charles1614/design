#!/usr/bin/env python3
"""
Google Editorial 2026 — Academic & Technical Reference PPTX Engine
Pure Python standard library, 100% native OpenXML vector shapes, gradients, and editable tables.

Preserves the Google Editorial 2026 visual identity (Ice-Sky hero gradient, crisp pure-white
content canvas, Google Blue accent, restrained Mint/Lavender focus washes, micro-stardust) while
adding a high-density hairline-grid & flow-layout engine capable of 900–1,400+ chars/slide.
"""

import math
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape

EMU_PER_INCH = 914400
SLIDE_W = int(13.333333 * EMU_PER_INCH)  # 12192000 (16:9)
SLIDE_H = int(7.5 * EMU_PER_INCH)        # 6858000


def in_emu(inches):
    return int(round(inches * EMU_PER_INCH))


# ==================== Google Editorial 2026 Academic Design Tokens ====================
BG_HERO_SKY = (90, [(0, "E2F1FF"), (38, "ECF6FF"), (75, "F7FBFF"), (100, "FFFFFF")])
BG_CLOSING_SKY = (90, [(0, "E5F3FF"), (45, "F1F8FF"), (100, "FFFFFF")])

WHITE = "FFFFFF"
GRAY_SURFACE = "F8F9FA"
GRAY_SUBTLE = "FAFBFD"
ICE_TINT = "F2F7FF"
ICE_ROW = "EDF4FF"
MINT_ROW = "EEF8F1"
CORAL_ROW = "FDF0EE"

HOVER_MINT_SKY = (135, [(0, "FFFCF2"), (48, "EBF6F0"), (100, "E2F1FF")])
HOVER_LAVENDER = (145, [(0, "F1F3FF"), (50, "E1E6FF"), (100, "D2DCFF")])
HOVER_ICE = (135, [(0, "F4F9FF"), (55, "E8F2FF"), (100, "DCEBFF")])
HOVER_CORAL = (135, [(0, "FFF7F6"), (100, "FDECE9")])
SKY_ACCENT_GRAD = (0, [(0, "1A73E8"), (55, "4285F4"), (100, "67B7FF")])
SPARKLE_SKY = (135, [(0, "5BB2FF"), (50, "1A73E8"), (100, "5B6DF8")])
SPARKLE_4C = (135, [(0, "4285F4"), (42, "34A853"), (72, "FBBC04"), (100, "EA4335")])

# Ink & Semantic Palette (Strict Editorial Discipline)
# 墨色标题 / 深灰正文 / 浅灰次要；渐变仅封面关键词与关键数字；玫瑰红仅故障与风险点
INK_PRIMARY = "1F242A"
INK_BODY = "2B333C"
INK_MUTED = "54606E"
INK_SUBTLE = "7A8694"
BLUE_PRIMARY = "1A73E8"
BLUE_DEEP = "174EA6"
BLUE_KICKER = "1E5BB8"
GREEN_POS = "137333"
GREEN_BG = "E6F4EA"

# Editorial Rose Red — reserved strictly for fault / risk / bottleneck highlights
ROSE_ALERT = "C8374D"
ROSE_BG = "FDF1F3"
ROSE_BORDER = "E8A4AF"
ROSE_SOFT = "F8D7DD"

# Backwards-compatible aliases
CORAL_ALERT = ROSE_ALERT
CORAL_BAR = ROSE_ALERT
AMBER_WARN = "B06000"
AMBER_BG = "FEF7E0"

# Brand Text Gradient — reserved strictly for cover keywords & key hero numbers
TEXT_GRAD_BRAND = (0, [(0, "174EA6"), (52, "1A73E8"), (100, "5B6DF8")])

# Diagram Neutral Surfaces & Monochrome Data Scale
SURFACE_BAND = "F6F7F9"
SURFACE_BAND_ALT = "FAFBFC"
BORDER_SUBTLE = "D8DEE6"
BORDER_MID = "BCC6D4"
DONUT_MONOCHROME = ["1F242A", "4A5564", "7E8B9B", "B5C0CE", "DCE2EA"]

# Hairlines
RULE_HEADER = "D0DFF0"
RULE_LIGHT = "E6EBF1"
RULE_STRONG = "C5D4E6"
RULE_FOOTER = "E2E8F0"

COVER_STARDUST = [
    (9.55, 0.56, 0.050, "5CA6FA", 50), (10.35, 0.44, 0.038, "8CC3FF", 42),
    (11.45, 0.52, 0.055, "4285F4", 36), (12.25, 0.78, 0.042, "7CC4FA", 50),
    (12.58, 1.48, 0.055, "67B7FF", 42), (8.95, 0.85, 0.034, "8CC3FF", 35),
    (11.88, 1.16, 0.044, "5CA6FA", 42), (10.88, 0.82, 0.034, "4285F4", 30),
]


# ==================== Text Measurement Helpers (CJK + Latin) ====================
def _char_width_em(ch):
    ea = unicodedata.east_asian_width(ch)
    if ea in ("W", "F"):
        return 1.00
    if ch in "ilIjft1.,;:'|!()[] ":
        return 0.34
    if ch in "mwMW@%#&":
        return 0.80
    if ch.isupper():
        return 0.64
    return 0.52


def estimate_lines(text, width_in, font_pt, bold=False, pad_lr=0.02):
    """Cross-platform line-count estimate calibrated to PingFang SC / Helvetica Neue & Noto Sans."""
    usable_pt = max(12.0, (width_in - 2 * pad_lr) * 72.0)
    scale = (1.06 if bold else 1.02) * font_pt
    total_lines = 0
    for para in str(text).split("\n"):
        if not para:
            total_lines += 1
            continue
        tokens = re.findall(r'[A-Za-z0-9_./:+→←−–—%-]+|\s+|.', para)
        cur_w = 0.0
        lines = 1
        for tok in tokens:
            tw = sum(_char_width_em(c) for c in tok) * scale
            if cur_w > 0 and cur_w + tw > usable_pt:
                lines += 1
                cur_w = 0.0 if tok.isspace() else tw
                while cur_w > usable_pt:
                    lines += 1
                    cur_w -= usable_pt
            else:
                cur_w += tw
        total_lines += lines
    return max(1, total_lines)


def estimate_text_h(text, width_in, font_pt, line_spacing=1.28, bold=False, pad_lr=0.02, pad_tb=0.01):
    n_lines = estimate_lines(text, width_in, font_pt, bold=bold, pad_lr=pad_lr)
    eff_line_pt = font_pt * max(line_spacing, 1.20) * 1.10
    return n_lines * (eff_line_pt / 72.0) + 2 * pad_tb + 0.032


# ==================== Native OOXML Slide Builder ====================
class SlideBuilder:
    def __init__(self, title_tag=""):
        self.shapes = []
        self.next_id = 2
        self._bg_xml = ""
        self.title_tag = title_tag
        self.warnings = []
        self._chrome_count = 0

    def _id(self):
        i = self.next_id
        self.next_id += 1
        return i

    def bg_solid(self, hex_color):
        self._bg_xml = (
            f'<p:bg><p:bgPr>'
            f'<a:solidFill><a:srgbClr val="{hex_color}"/></a:solidFill>'
            f'<a:effectLst/></p:bgPr></p:bg>'
        )

    def bg_gradient(self, angle_deg, stops):
        ang = int(angle_deg * 60000)
        gs = "".join(
            f'<a:gs pos="{int(pos * 1000)}"><a:srgbClr val="{col}"/></a:gs>'
            for pos, col in stops
        )
        self._bg_xml = (
            f'<p:bg><p:bgPr>'
            f'<a:gradFill flip="none" rotWithShape="1"><a:gsLst>{gs}</a:gsLst>'
            f'<a:lin ang="{ang}" scaled="1"/></a:gradFill>'
            f'<a:effectLst/></p:bgPr></p:bg>'
        )

    def _fill_xml(self, fill=None, fill_alpha=None, gradient=None):
        if gradient:
            angle_deg, stops = gradient
            ang = int(angle_deg * 60000)
            gs = "".join(
                f'<a:gs pos="{int(pos * 1000)}"><a:srgbClr val="{col}"/></a:gs>'
                for pos, col in stops
            )
            return (
                f'<a:gradFill flip="none" rotWithShape="1"><a:gsLst>{gs}</a:gsLst>'
                f'<a:lin ang="{ang}" scaled="1"/></a:gradFill>'
            )
        if fill is None:
            return "<a:noFill/>"
        if fill_alpha is not None:
            return (
                f'<a:solidFill><a:srgbClr val="{fill}">'
                f'<a:alpha val="{int(fill_alpha * 1000)}"/></a:srgbClr></a:solidFill>'
            )
        return f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'

    def _line_xml(self, line_color=None, line_pt=1.0, line_alpha=None, dash=None, head_arrow=False, tail_arrow=False):
        if not line_color:
            return "<a:ln><a:noFill/></a:ln>"
        w = int(line_pt * 12700)
        if line_alpha is not None:
            clr = f'<a:srgbClr val="{line_color}"><a:alpha val="{int(line_alpha * 1000)}"/></a:srgbClr>'
        else:
            clr = f'<a:srgbClr val="{line_color}"/>'
        dash_xml = f'<a:prstDash val="{dash}"/>' if dash else ""
        head_xml = '<a:headEnd type="triangle" w="med" len="med"/>' if head_arrow else ""
        tail_xml = '<a:tailEnd type="triangle" w="med" len="med"/>' if tail_arrow else ""
        return f'<a:ln w="{w}"><a:solidFill>{clr}</a:solidFill>{dash_xml}{head_xml}{tail_xml}</a:ln>'

    def add_rect(
        self, x, y, w, h, *,
        fill=None, fill_alpha=None, gradient=None,
        line_color=None, line_pt=1.0, line_alpha=None, dash=None,
        radius=None, shadow=False, name="Shape"
    ):
        sid = self._id()
        if radius is not None:
            adj = min(50000, max(0, int(radius)))
            prst = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {adj}"/></a:avLst></a:prstGeom>'
        else:
            prst = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        eff = ""
        if shadow:
            eff = (
                '<a:effectLst>'
                '<a:outerShdw blurRad="152400" dist="25400" dir="5400000" algn="ctr" rotWithShape="0">'
                '<a:srgbClr val="1A3B70"><a:alpha val="6500"/></a:srgbClr>'
                '</a:outerShdw></a:effectLst>'
            )
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
            f'{prst}'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'{self._line_xml(line_color, line_pt, line_alpha, dash=dash)}'
            f'{eff}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_hline(self, x, y, w, color=RULE_LIGHT, pt=0.85, name="HLine"):
        self.add_rect(x, y, w, max(0.010, pt / 72.0), fill=color, name=name)

    def add_vline(self, x, y, h, color=RULE_HEADER, pt=0.9, name="VLine"):
        self.add_rect(x, y, max(0.011, pt / 72.0), h, fill=color, name=name)

    def add_oval(self, x, y, w, h, *, fill=None, fill_alpha=None, gradient=None, line_color=None, line_pt=1.0, line_alpha=None, dash=None, name="Oval"):
        sid = self._id()
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'{self._line_xml(line_color, line_pt, line_alpha, dash=dash)}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_arrow(
        self, x1, y1, x2, y2, *,
        color=INK_MUTED, pt=1.15, dash=None,
        start_arrow=False, end_arrow=True,
        label=None, label_pos=0.5, label_dx=0.0, label_dy=0.0,
        label_w=None, label_bg=WHITE, label_size=8.6,
        label_color=None, label_bold=False, name="Arrow"
    ):
        """
        Native OOXML vector connector (<p:cxnSp>) supporting horizontal, vertical, and diagonal arrows,
        dashed control-plane strokes, bidirectional heads, and crisp inline labels.
        """
        sid = self._id()
        rx = min(x1, x2)
        ry = min(y1, y2)
        rw = max(0.001, abs(x2 - x1))
        rh = max(0.001, abs(y2 - y1))
        flip_h = ' flipH="1"' if x2 < x1 else ""
        flip_v = ' flipV="1"' if y2 < y1 else ""
        xml = (
            f'<p:cxnSp>'
            f'<p:nvCxnSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr>'
            f'<a:xfrm{flip_h}{flip_v}><a:off x="{in_emu(rx)}" y="{in_emu(ry)}"/><a:ext cx="{in_emu(rw)}" cy="{in_emu(rh)}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'{self._line_xml(color, pt, dash=dash, head_arrow=start_arrow, tail_arrow=end_arrow)}'
            f'</p:spPr>'
            f'</p:cxnSp>'
        )
        self.shapes.append(xml)

        if label:
            lx = x1 + (x2 - x1) * label_pos + label_dx
            ly = y1 + (y2 - y1) * label_pos + label_dy
            lw = label_w if label_w is not None else max(0.55, sum(_char_width_em(c) for c in str(label)) * (label_size / 72.0) * 1.18 + 0.16)
            lh = max(0.20, (label_size * 1.35) / 72.0 + 0.04)
            self.add_text(
                lx - lw / 2.0, ly - lh / 2.0, lw, lh, label,
                size=label_size, color=label_color or color, bold=label_bold,
                align="ctr", valign="ctr", fill=label_bg, radius=50000 if label_bg else None,
                pad_lr=0.04, pad_tb=0.01, name=f"ArrowLabel: {label}"
            )

    def add_ring_arc(self, cx, cy, r_outer, r_inner, start_deg, end_deg, *, fill, line_color=WHITE, line_pt=1.4, name="RingArc"):
        """
        100% native OOXML cubic-Bezier annular sector (<a:custGeom>) for razor-sharp donut segments
        across PowerPoint, Keynote, WPS, and Google Slides with zero rasterization.
        Angles in degrees: -90 = 12 o'clock, increasing clockwise.
        """
        span = end_deg - start_deg
        if span <= 0.1:
            return
        if span >= 359.9:
            span = 359.8
            end_deg = start_deg + span

        # Coordinate space [0..10000] mapped over bounding square [cx-r_outer, cy-r_outer, 2*r_outer]
        S = 10000.0
        half = S / 2.0
        scale_r = half / r_outer
        ro = half
        ri = r_inner * scale_r

        def _pt(rad, angle_rad):
            px = half + rad * math.cos(angle_rad)
            py = half + rad * math.sin(angle_rad)
            return (int(round(px)), int(round(py)))

        def _arc_beziers(rad, a0_deg, a1_deg):
            total = a1_deg - a0_deg
            n_seg = max(1, int(math.ceil(abs(total) / 80.0)))
            step = total / n_seg
            cmds = []
            for k in range(n_seg):
                t0 = math.radians(a0_deg + k * step)
                t1 = math.radians(a0_deg + (k + 1) * step)
                dt = t1 - t0
                alpha = (4.0 / 3.0) * math.tan(dt / 4.0)
                x0, y0 = half + rad * math.cos(t0), half + rad * math.sin(t0)
                x3, y3 = half + rad * math.cos(t1), half + rad * math.sin(t1)
                c1x = int(round(x0 - alpha * rad * math.sin(t0)))
                c1y = int(round(y0 + alpha * rad * math.cos(t0)))
                c2x = int(round(x3 + alpha * rad * math.sin(t1)))
                c2y = int(round(y3 - alpha * rad * math.cos(t1)))
                p3x, p3y = int(round(x3)), int(round(y3))
                cmds.append(
                    f'<a:cubicBezTo><a:pt x="{c1x}" y="{c1y}"/><a:pt x="{c2x}" y="{c2y}"/><a:pt x="{p3x}" y="{p3y}"/></a:cubicBezTo>'
                )
            return "".join(cmds)

        sx, sy = _pt(ro, math.radians(start_deg))
        ie_x, ie_y = _pt(ri, math.radians(end_deg))
        outer_bez = _arc_beziers(ro, start_deg, end_deg)
        inner_bez = _arc_beziers(ri, end_deg, start_deg)

        path_xml = (
            f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            f'<a:rect l="l" t="t" r="r" b="b"/>'
            f'<a:pathLst><a:path w="{int(S)}" h="{int(S)}">'
            f'<a:moveTo><a:pt x="{sx}" y="{sy}"/></a:moveTo>'
            f'{outer_bez}'
            f'<a:lnTo><a:pt x="{ie_x}" y="{ie_y}"/></a:lnTo>'
            f'{inner_bez}'
            f'<a:close/></a:path></a:pathLst></a:custGeom>'
        )
        sid = self._id()
        bx, by = cx - r_outer, cy - r_outer
        bw = 2.0 * r_outer
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(bx)}" y="{in_emu(by)}"/><a:ext cx="{in_emu(bw)}" cy="{in_emu(bw)}"/></a:xfrm>'
            f'{path_xml}'
            f'{self._fill_xml(fill=fill)}'
            f'{self._line_xml(line_color, line_pt)}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_sparkle(self, x, y, size, *, fill=None, fill_alpha=None, gradient=None, name="Sparkle"):
        sid = self._id()
        if fill is None and gradient is None:
            gradient = SPARKLE_SKY
        geom = (
            '<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            '<a:rect l="l" t="t" r="r" b="b"/>'
            '<a:pathLst><a:path w="1000" h="1000">'
            '<a:moveTo><a:pt x="500" y="0"/></a:moveTo>'
            '<a:cubicBezTo><a:pt x="500" y="385"/><a:pt x="615" y="500"/><a:pt x="1000" y="500"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="615" y="500"/><a:pt x="500" y="615"/><a:pt x="500" y="1000"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="500" y="615"/><a:pt x="385" y="500"/><a:pt x="0" y="500"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="385" y="500"/><a:pt x="500" y="385"/><a:pt x="500" y="0"/></a:cubicBezTo>'
            '<a:close/></a:path></a:pathLst></a:custGeom>'
        )
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(size)}" cy="{in_emu(size)}"/></a:xfrm>'
            f'{geom}'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'<a:ln><a:noFill/></a:ln>'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_stardust(self, dots):
        for idx, (dx, dy, dsz, col, alpha) in enumerate(dots):
            self.add_oval(dx, dy, dsz, dsz, fill=col, fill_alpha=alpha, name=f"Particle {idx+1}")

    def add_text(
        self, x, y, w, h, text, *,
        size=11.0, color=INK_PRIMARY, text_gradient=None, bold=False, italic=False, align="l", valign="t",
        line_spacing=1.24, space_after=0, font="Helvetica Neue", ea_font="PingFang SC",
        fill=None, fill_alpha=None, gradient=None, radius=None,
        line_color=None, line_pt=1.0, dash=None, pad_lr=0.015, pad_tb=0.008, name="Text"
    ):
        """
        Supports:
          - str (split on '\n')
          - list of paragraph dicts: {"text": ..., "runs": [...], "size": ..., "color": ..., "bold": ..., "align": ...}
          Each run in "runs" is a dict: {"text": str, "size"?, "color"?, "gradient"?, "bold"?, "italic"?, "font"?, "baseline"?}
          Use `text_gradient=TEXT_GRAD_BRAND` (or run-level `"gradient": TEXT_GRAD_BRAND`) strictly for cover keywords and hero key numbers.
        """
        sid = self._id()
        if radius is not None:
            prst = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {min(50000, max(0, int(radius)))}"/></a:avLst></a:prstGeom>'
        else:
            prst = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'

        paragraphs = text.split("\n") if isinstance(text, str) else text
        p_xmls = []
        for para in paragraphs:
            if isinstance(para, dict):
                p_align = para.get("align", align)
                p_after = para.get("space_after", space_after)
                p_ls = para.get("line_spacing", line_spacing)
                if "runs" in para:
                    runs = para["runs"]
                else:
                    runs = [{
                        "text": para.get("text", ""),
                        "size": para.get("size", size),
                        "color": para.get("color", color),
                        "gradient": para.get("gradient", text_gradient),
                        "bold": para.get("bold", bold),
                        "italic": para.get("italic", italic),
                        "font": para.get("font", font),
                        "ea_font": para.get("ea_font", ea_font),
                    }]
            else:
                p_align, p_after, p_ls = align, space_after, line_spacing
                runs = [{"text": str(para), "size": size, "color": color, "gradient": text_gradient, "bold": bold, "italic": italic, "font": font, "ea_font": ea_font}]

            spc_pct = int(p_ls * 100000)
            spc_aft = f'<a:spcAft><a:spcPts val="{int(p_after * 100)}"/></a:spcAft>' if p_after else ""
            r_xmls = []
            for r in runs:
                r_sz = int(r.get("size", size) * 100)
                r_col = r.get("color", color)
                r_grad = r.get("gradient", None)
                b_attr = ' b="1"' if r.get("bold", bold) else ""
                i_attr = ' i="1"' if r.get("italic", italic) else ""
                bl_attr = f' baseline="{int(r["baseline"])}"' if "baseline" in r else ""
                r_font = r.get("font", font)
                r_ea = r.get("ea_font", ea_font)
                fill_tag = self._fill_xml(gradient=r_grad) if r_grad else f'<a:solidFill><a:srgbClr val="{r_col}"/></a:solidFill>'
                r_xmls.append(
                    f'<a:r>'
                    f'<a:rPr lang="zh-CN" altLang="en-US" sz="{r_sz}"{b_attr}{i_attr}{bl_attr} dirty="0">'
                    f'{fill_tag}'
                    f'<a:latin typeface="{escape(r_font)}"/>'
                    f'<a:ea typeface="{escape(r_ea)}"/>'
                    f'</a:rPr>'
                    f'<a:t>{escape(str(r.get("text", "")))}</a:t>'
                    f'</a:r>'
                )
            p_xmls.append(
                f'<a:p><a:pPr algn="{p_align}"><a:lnSpc><a:spcPct val="{spc_pct}"/></a:lnSpc>{spc_aft}</a:pPr>'
                f'{"".join(r_xmls)}</a:p>'
            )

        l_ins = in_emu(pad_lr)
        t_ins = in_emu(pad_tb)
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
            f'{prst}'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'{self._line_xml(line_color, line_pt, dash=dash)}'
            f'</p:spPr>'
            f'<p:txBody>'
            f'<a:bodyPr wrap="square" lIns="{l_ins}" tIns="{t_ins}" rIns="{l_ins}" bIns="{t_ins}" anchor="{valign}"/>'
            f'<a:lstStyle/>'
            f'{"".join(p_xmls)}'
            f'</p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_pill(self, x, y, w, h, label, *, fill=GRAY_SURFACE, gradient=None, color=INK_PRIMARY, size=9.5, bold=False, line_color=None, dash=None):
        self.add_text(
            x, y, w, h, label,
            size=size, color=color, bold=bold, align="ctr", valign="ctr",
            fill=fill, gradient=gradient, line_color=line_color, line_pt=0.75, dash=dash,
            radius=50000, pad_lr=0.05, pad_tb=0.01, name=f"Pill: {label}"
        )

    def add_provenance_tag(self, x, y, tier, *, detail=None, size=8.6):
        """
        Standardized citation provenance badge (同行评审 / 厂商自报 / 预印本 / 推算).
        Uses strictly restrained monochrome hairlines (never saturated badges).
        Returns badge width in inches.
        """
        presets = {
            "peer": ("同行评审", SURFACE_BAND, BORDER_MID, INK_PRIMARY, None),
            "preprint": ("预印本", WHITE, BORDER_MID, INK_MUTED, None),
            "vendor": ("厂商自报", WHITE, BORDER_SUBTLE, INK_MUTED, "dash"),
            "inferred": ("推算", WHITE, BORDER_SUBTLE, INK_SUBTLE, "dot"),
        }
        base_lbl, bg, bdr, col, dsh = presets.get(tier, (str(tier), SURFACE_BAND, BORDER_SUBTLE, INK_MUTED, None))
        txt = f"{base_lbl} · {detail}" if detail else base_lbl
        w = max(0.72, sum(_char_width_em(c) for c in txt) * (size / 72.0) * 1.15 + 0.22)
        self.add_pill(x, y, w, 0.23, txt, fill=bg, color=col, size=size, bold=(tier == "peer"), line_color=bdr, dash=dsh)
        return w

    def add_action_arrow(self, x, y, size=0.34, *, fill=BLUE_PRIMARY, color=WHITE):
        self.add_oval(x, y, size, size, fill=fill, name="Action Circle")
        self.add_text(x, y, size, size, "→", size=13, color=color, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0, name="Action Arrow")

    # ==================== Academic & Evangelism Chrome ====================
    def add_academic_chrome(self, kicker, title, note_right, citation, page_num, total=20, deck_short="PAI 容错", *, top_bar=False):
        """
        Compact Google Editorial 2026 Academic Header & Citation Footer:
        - Pure crisp white canvas (#FFFFFF), NO colored top bar by default (strict editorial discipline)
        - Compact header ends cleanly at y = 1.24" (body starts at y = 1.44", giving 5.28" usable height)
        - Right-aligned caveat/context note sits beside the title (zero extra vertical row)
        - Dedicated per-slide academic citation footer at y = 6.93"
        """
        self.bg_solid(WHITE)
        if top_bar:
            self.add_rect(0.0, 0.0, 13.333, 0.045, gradient=SKY_ACCENT_GRAD, name="Top Accent Bar")

        # Kicker + Title (ink primary & muted slate — zero saturated top decoration)
        self.add_text(0.64, 0.34, 8.2, 0.24, kicker, size=10.2, color=INK_MUTED, bold=True, pad_lr=0, pad_tb=0, name="Kicker")
        title_w = 8.35 if note_right else 12.05
        self.add_text(0.64, 0.61, title_w, 0.54, title, size=21.5, color=INK_PRIMARY, bold=True, line_spacing=1.14, pad_lr=0, pad_tb=0, name="Title")

        # Context / caveat note (top-right, aligned cleanly)
        if note_right:
            self.add_text(9.10, 0.52, 3.59, 0.66, note_right, size=9.4, color=INK_MUTED, align="r", valign="b", line_spacing=1.26, pad_lr=0, pad_tb=0, name="Header Note")

        # Crisp monochrome editorial hairline
        self.add_hline(0.64, 1.24, 12.05, color=BORDER_SUBTLE, pt=0.95, name="Header Rule")

        # Footer rule + per-slide citation + page number
        self.add_hline(0.64, 6.86, 12.05, color=RULE_FOOTER, pt=0.75, name="Footer Rule")
        if citation:
            self.add_text(0.64, 6.93, 10.65, 0.38, citation, size=9.2, color=INK_SUBTLE, valign="t", line_spacing=1.18, pad_lr=0, pad_tb=0, name="Citation")
        self.add_text(11.35, 6.93, 1.34, 0.28, f"{deck_short}  ·  {page_num:02d} / {total:02d}", size=9.2, color=INK_MUTED, bold=True, align="r", valign="t", pad_lr=0, pad_tb=0, name="PageNum")
        self._chrome_count = len(self.shapes)

    def add_evangelism_chrome(self, kicker, citation, page_num, total=9, deck_short=""):
        """
        Low-density keynote / evangelism slide chrome:
        - Pure white canvas, zero top bar, zero heavy divider lines
        - Generous open whitespace so one giant key stat + one hero diagram own the slide
        """
        self.bg_solid(WHITE)
        if kicker:
            self.add_text(0.72, 0.44, 8.0, 0.24, kicker, size=10.2, color=INK_SUBTLE, bold=True, pad_lr=0, pad_tb=0, name="Keynote Kicker")
        if citation:
            self.add_text(0.72, 6.94, 10.2, 0.34, citation, size=9.0, color=INK_SUBTLE, valign="t", pad_lr=0, pad_tb=0, name="Keynote Citation")
        tag = f"{deck_short}  ·  {page_num:02d} / {total:02d}" if deck_short else f"{page_num:02d} / {total:02d}"
        self.add_text(11.20, 6.94, 1.42, 0.28, tag, size=9.0, color=INK_SUBTLE, bold=True, align="r", valign="t", pad_lr=0, pad_tb=0, name="Keynote PageNum")
        self._chrome_count = len(self.shapes)

    def add_formula_banner(self, x, y, w, formula_text, sub_note=None, *, size=15.0, accent=None):
        """Crisp #F6F7F9 rounded banner with a subtle hairline border (no colored vertical strip)."""
        fh = 0.56 if not sub_note else 0.78
        self.add_rect(x, y, w, fh, fill=SURFACE_BAND, line_color=BORDER_SUBTLE, line_pt=0.85, radius=14000, name="Formula Bg")
        if not sub_note:
            self.add_text(x + 0.18, y + 0.04, w - 0.32, fh - 0.08, formula_text, size=size, color=INK_PRIMARY, bold=True, valign="ctr", font="DejaVu Sans Mono", pad_lr=0, pad_tb=0, name="Formula")
        else:
            self.add_text(x + 0.18, y + 0.08, w - 0.32, 0.34, formula_text, size=size, color=INK_PRIMARY, bold=True, valign="ctr", font="DejaVu Sans Mono", pad_lr=0, pad_tb=0, name="Formula")
            self.add_text(x + 0.18, y + 0.44, w - 0.32, 0.26, sub_note, size=9.5, color=INK_MUTED, valign="ctr", pad_lr=0, pad_tb=0, name="Formula Sub")
        return fh

    def add_callout(self, x, y, w, text, *, label=None, style="surface", size=10.5, line_spacing=1.32, h=None):
        """
        Restrained editorial focus callout:
        - 'surface' / 'gray': clean #F6F7F9 monochrome card with subtle hairline border (default)
        - 'rose' / 'coral': restrained Rose Red tint — strictly for fault / risk / gap warnings
        - 'mint' / 'lavender' / 'ice': legacy soft Google Editorial washes
        Rendered as a single editable rounded shape with vertical centering (valign='ctr') so
        top and bottom margins stay perfectly balanced across iOS PingFang SC, macOS, and Windows.
        """
        style_map = {
            "surface": (SURFACE_BAND, None, BORDER_SUBTLE, INK_PRIMARY),
            "gray": (GRAY_SURFACE, None, BORDER_SUBTLE, INK_PRIMARY),
            "rose": (ROSE_BG, None, ROSE_BORDER, ROSE_ALERT),
            "coral": (ROSE_BG, None, ROSE_BORDER, ROSE_ALERT),
            "mint": (None, HOVER_MINT_SKY, None, BLUE_DEEP),
            "lavender": (None, HOVER_LAVENDER, None, BLUE_DEEP),
            "ice": (None, HOVER_ICE, None, BLUE_DEEP),
        }
        fill, grad, bdr, label_col = style_map.get(style, (SURFACE_BAND, None, BORDER_SUBTLE, INK_PRIMARY))
        pad_x = 0.16
        pad_y = 0.10
        inner_w = w - 2 * pad_x

        body_paras = text.split("\n") if isinstance(text, str) else list(text)
        body_h = sum(
            estimate_text_h(p, inner_w, size, line_spacing=line_spacing, pad_lr=0, pad_tb=0)
            for p in body_paras
        )
        if label:
            est_h = 0.22 + body_h + 2 * pad_y + 0.03
        else:
            est_h = body_h + 2 * pad_y + 0.02
        box_h = max(est_h, h) if h else est_h

        paras = []
        if label:
            paras.append({"text": label, "size": 9.8, "color": label_col, "bold": True, "line_spacing": 1.15, "space_after": 3.5})
        for idx, bp in enumerate(body_paras):
            paras.append({
                "text": bp, "size": size, "color": INK_BODY, "bold": False,
                "line_spacing": line_spacing,
                "space_after": 2.0 if idx < len(body_paras) - 1 else 0
            })

        self.add_text(
            x, y, w, box_h, paras,
            valign="ctr", fill=fill, gradient=grad, line_color=bdr, line_pt=0.8, radius=14000,
            pad_lr=pad_x, pad_tb=pad_y, name=f"Callout ({style})"
        )
        return box_h

    def add_academic_table(
        self, x, y, w, col_widths, rows, *,
        max_h=None, font_size=10.2, header_size=10.2,
        highlight_rows=None, highlight_row_colors=None, highlight_col=None,
        col_aligns=None, bold_cols=None, col_colors=None,
        pad_lr=0.055, pad_tb=0.035, line_spacing=1.18, mono_cols=None,
        header_rule_color=BLUE_PRIMARY
    ):
        """
        High-density academic native OOXML table with:
        - Auto-weighted minimum row heights calibrated for PingFang SC / Helvetica Neue & Noto Sans
        - Crisp Google Editorial styling: #F8F9FA header, #1A73E8 header rule, #E6EBF1 hairlines
        - Row-level highlight (default Ice #EDF4FF, or per-row custom fill like Coral #FDF0EE / Mint #EEF8F1)
        Returns estimated total table height in inches.
        """
        sid = self._id()
        highlight_rows = set(highlight_rows or [])
        highlight_row_colors = highlight_row_colors or {}
        bold_cols = set(bold_cols if bold_cols is not None else [0])
        mono_cols = set(mono_cols or [])
        col_colors = col_colors or {}
        n_cols = len(col_widths)
        cw_sum = sum(col_widths)
        col_widths = [cw * (w / cw_sum) for cw in col_widths]
        if not col_aligns:
            col_aligns = ["l"] * n_cols

        # Estimate tight minimum height per row (PowerPoint/WPS auto-expands if wrapped more, never shrinks)
        row_heights = []
        for r_idx, row in enumerate(rows):
            is_hdr = (r_idx == 0)
            sz = header_size if is_hdr else font_size
            max_lines = 1
            for c_idx, cell in enumerate(row):
                txt = cell["text"] if isinstance(cell, dict) else str(cell)
                is_b = is_hdr or (c_idx in bold_cols) or (isinstance(cell, dict) and cell.get("bold", False))
                eff_sz = sz * (1.10 if (not is_hdr and c_idx in mono_cols) else 1.0)
                nl = estimate_lines(txt, col_widths[c_idx], eff_sz, bold=is_b, pad_lr=pad_lr)
                if nl > max_lines:
                    max_lines = nl
            lh_in = (sz * max(line_spacing, 1.20) * 1.10) / 72.0
            rh = max_lines * lh_in + 2 * pad_tb + (0.085 if is_hdr else 0.065)
            row_heights.append(rh)

        total_h = sum(row_heights)
        if max_h and total_h > max_h + 0.02:
            self.warnings.append(f"AcademicTable natural height {total_h:.2f}\" exceeds max_h {max_h:.2f}\"")

        grid_cols = "".join(f'<a:gridCol w="{in_emu(cw)}"/>' for cw in col_widths)
        tr_xmls = []
        mar_lr = in_emu(pad_lr)
        mar_tb = in_emu(pad_tb)

        for r_idx, row in enumerate(rows):
            is_hdr = (r_idx == 0)
            is_hl_row = r_idx in highlight_rows
            tcs = []
            for c_idx, cell in enumerate(row):
                if isinstance(cell, dict):
                    cell_text = cell.get("text", "")
                    c_bold = cell.get("bold", None)
                    c_color = cell.get("color", None)
                    c_bg = cell.get("bg", None)
                else:
                    cell_text = str(cell)
                    c_bold = None
                    c_color = None
                    c_bg = None

                if is_hdr:
                    bg = BLUE_PRIMARY if c_idx == highlight_col else GRAY_SURFACE
                    fg = WHITE if c_idx == highlight_col else INK_PRIMARY
                    is_b = True
                    sz = int(header_size * 100)
                else:
                    if c_bg:
                        bg = c_bg
                    elif is_hl_row:
                        bg = highlight_row_colors.get(r_idx, ICE_ROW)
                    elif c_idx == highlight_col:
                        bg = ICE_TINT
                    else:
                        bg = WHITE if r_idx % 2 == 1 else GRAY_SUBTLE

                    if c_color:
                        fg = c_color
                    elif is_hl_row and c_idx == 0:
                        fg = BLUE_DEEP if bg != CORAL_ROW else CORAL_ALERT
                    elif c_idx in col_colors:
                        fg = col_colors[c_idx]
                    else:
                        fg = INK_PRIMARY if c_idx == 0 else INK_BODY
                    is_b = c_bold if c_bold is not None else (c_idx in bold_cols or (is_hl_row and c_idx == 0))
                    sz = int(font_size * 100)

                b_attr = ' b="1"' if is_b else ""
                algn = col_aligns[c_idx] if c_idx < len(col_aligns) else "l"
                lat_font = "DejaVu Sans Mono" if (not is_hdr and c_idx in mono_cols) else "Helvetica Neue"

                # Top / bottom borders
                if is_hdr:
                    lnT = f'<a:lnT w="9525"><a:solidFill><a:srgbClr val="{RULE_HEADER}"/></a:solidFill></a:lnT>'
                    lnB = f'<a:lnB w="15875"><a:solidFill><a:srgbClr val="{header_rule_color}"/></a:solidFill></a:lnB>'
                else:
                    bdr = RULE_STRONG if r_idx == len(rows) - 1 else RULE_LIGHT
                    lnT = '<a:lnT w="0"><a:noFill/></a:lnT>'
                    lnB = f'<a:lnB w="9525"><a:solidFill><a:srgbClr val="{bdr}"/></a:solidFill></a:lnB>'

                # Split paragraphs on \n
                spc_pct = int(line_spacing * 100000)
                p_xml = "".join(
                    f'<a:p><a:pPr algn="{algn}"><a:lnSpc><a:spcPct val="{spc_pct}"/></a:lnSpc></a:pPr>'
                    f'<a:r><a:rPr lang="zh-CN" altLang="en-US" sz="{sz}"{b_attr} dirty="0">'
                    f'<a:solidFill><a:srgbClr val="{fg}"/></a:solidFill>'
                    f'<a:latin typeface="{lat_font}"/><a:ea typeface="PingFang SC"/>'
                    f'</a:rPr><a:t>{escape(line)}</a:t></a:r></a:p>'
                    for line in cell_text.split("\n")
                )

                tc = (
                    f'<a:tc>'
                    f'<a:txBody><a:bodyPr wrap="square"/><a:lstStyle/>{p_xml}</a:txBody>'
                    f'<a:tcPr marL="{mar_lr}" marR="{mar_lr}" marT="{mar_tb}" marB="{mar_tb}" anchor="ctr">'
                    f'<a:lnL w="0"><a:noFill/></a:lnL><a:lnR w="0"><a:noFill/></a:lnR>'
                    f'{lnT}{lnB}'
                    f'<a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>'
                    f'</a:tcPr></a:tc>'
                )
                tcs.append(tc)
            tr_xmls.append(f'<a:tr h="{in_emu(row_heights[r_idx])}">{"".join(tcs)}</a:tr>')

        xml = (
            f'<p:graphicFrame>'
            f'<p:nvGraphicFramePr><p:cNvPr id="{sid}" name="Academic Table"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(total_h)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1"/><a:tblGrid>{grid_cols}</a:tblGrid>{"".join(tr_xmls)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )
        self.shapes.append(xml)
        return total_h

    def add_compact_bars(
        self, x, y, w, items, *,
        max_val=None, row_h=0.355, label_w=1.55, val_w=0.72,
        bar_h=0.115, font_size=10.5, show_track=True
    ):
        """
        Dense academic horizontal bar chart supporting 5–15 items cleanly.
        Each item is a dict:
          {"label": str, "val": float, "val_text": str, "color": hex,
           "sub_val"?: float (overlaid portion bar), "sub_color"?: hex}
        Returns total height.
        """
        if max_val is None:
            max_val = max(it["val"] for it in items) * 1.05
        bar_x = x + label_w + 0.08
        bar_max_w = w - label_w - val_w - 0.16
        cur_y = y
        for idx, it in enumerate(items):
            if idx > 0:
                self.add_hline(x, cur_y, w, color=RULE_LIGHT, pt=0.65)
            ry = cur_y + 0.02
            self.add_text(x, ry, label_w, row_h - 0.04, it["label"], size=font_size, color=INK_PRIMARY, bold=it.get("bold", True), valign="ctr", pad_lr=0, pad_tb=0, name=f"BarLabel {idx}")
            by = cur_y + (row_h - bar_h) / 2.0
            if show_track:
                self.add_rect(bar_x, by, bar_max_w, bar_h, fill="F1F5F9", radius=50000, name=f"BarTrack {idx}")
            bw = max(0.06, bar_max_w * (it["val"] / max_val))
            self.add_rect(bar_x, by, bw, bar_h, fill=it.get("color", BLUE_PRIMARY), radius=50000, name=f"BarFill {idx}")
            if "sub_val" in it and it["sub_val"] is not None:
                sw = max(0.05, bar_max_w * (it["sub_val"] / max_val))
                self.add_rect(bar_x, by, sw, bar_h, fill=it.get("sub_color", BLUE_PRIMARY), radius=50000, name=f"BarSub {idx}")
            self.add_text(
                x + w - val_w, ry, val_w, row_h - 0.04, it["val_text"],
                size=font_size, color=it.get("val_color", INK_MUTED), bold=it.get("val_bold", False),
                align="r", valign="ctr", pad_lr=0, pad_tb=0, name=f"BarVal {idx}"
            )
            cur_y += row_h
        self.add_hline(x, cur_y, w, color=RULE_STRONG, pt=0.75)
        return cur_y - y

    def add_stacked_bar(self, x, y, w, h, segments):
        """
        Horizontal proportional breakdown bar with inline or under-bar labels.
        segments: list of (label, sublabel, fraction, fill_hex, text_hex)
        """
        cur_x = x
        for idx, (lbl, sub, frac, fill_c, txt_c) in enumerate(segments):
            sw = w * frac
            gap = 0.03 if idx < len(segments) - 1 else 0.0
            seg_w = max(0.25, sw - gap)
            self.add_rect(cur_x, y, seg_w, h, fill=fill_c, radius=14000, name=f"Seg {idx}")
            if seg_w >= 0.68:
                self.add_text(cur_x + 0.04, y, seg_w - 0.08, h, lbl, size=9.6, color=txt_c, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0, name=f"SegTxt {idx}")
            self.add_text(cur_x, y + h + 0.06, seg_w + 0.06, 0.46, sub, size=9.2, color=INK_MUTED, align="l", line_spacing=1.22, pad_lr=0, pad_tb=0, name=f"SegSub {idx}")
            cur_x += sw
        return h + 0.54

    @staticmethod
    def _rad(w, h, r_in=0.14):
        """Convert desired corner radius in inches to OOXML roundRect adj value (0..50000)."""
        return min(50000, max(0, int(round((r_in / max(0.05, min(w, h))) * 100000))))

    # ==================== Native OOXML Vector Diagram Components (Zero Bitmaps) ====================
    def topology_grid(
        self, x, y, w, h, *,
        rows=4, cols=8, fault_nodes=None, isolated_nodes=None, highlight_nodes=None,
        row_labels=None, show_links=True, node_shape="roundRect",
        title=None, subtitle=None, legend=True, framed=True
    ):
        """
        集群拓扑网格 (Cluster Topology Grid):
        - Vector node matrix connected by subtle fabric hairlines
        - Normal nodes: crisp monochrome white + subtle border
        - Isolated / standby nodes: muted surface + dashed hairline
        - Fault nodes: restrained Rose Red (ROSE_ALERT) with concentric halo ring & optional callout tag
        fault_nodes: list/set of (r, c) or dicts {"pos": (r, c), "label": "XID 79"}
        """
        if framed:
            self.add_rect(x, y, w, h, fill=SURFACE_BAND_ALT, line_color=BORDER_SUBTLE, line_pt=0.85, radius=self._rad(w, h, 0.14), name="Topo Frame")

        pad_x = 0.22 if framed else 0.04
        pad_y = 0.18 if framed else 0.04
        cur_y = y + pad_y
        inner_w = w - 2 * pad_x

        if title or subtitle:
            if title:
                self.add_text(x + pad_x, cur_y, inner_w * 0.62, 0.24, title, size=10.4, color=INK_PRIMARY, bold=True, pad_lr=0, pad_tb=0, name="Topo Title")
            if subtitle:
                self.add_text(x + pad_x + inner_w * 0.60, cur_y, inner_w * 0.40, 0.24, subtitle, size=8.8, color=INK_SUBTLE, align="r", valign="ctr", pad_lr=0, pad_tb=0, name="Topo Sub")
            cur_y += 0.30

        legend_h = 0.28 if legend else 0.0
        lbl_w = 0.68 if row_labels else 0.0
        gx0 = x + pad_x + lbl_w
        gw = inner_w - lbl_w
        gh = (y + h - pad_y - legend_h) - cur_y

        # Normalize node status maps
        fault_map = {}
        for fn in (fault_nodes or []):
            if isinstance(fn, dict):
                fault_map[tuple(fn["pos"])] = fn.get("label", "")
            elif isinstance(fn, (list, tuple)) and len(fn) == 3:
                fault_map[(fn[0], fn[1])] = fn[2]
            else:
                fault_map[tuple(fn)] = ""
        iso_set = {tuple(n) for n in (isolated_nodes or [])}
        hl_set = {tuple(n) for n in (highlight_nodes or [])}

        dx = gw / max(1, cols)
        dy = gh / max(1, rows)
        ns = min(dx * 0.56, dy * 0.58, 0.44)

        centers = {}
        for r in range(rows):
            cy = cur_y + (r + 0.5) * dy
            if row_labels and r < len(row_labels):
                self.add_text(x + pad_x, cy - 0.13, lbl_w - 0.08, 0.26, row_labels[r], size=8.6, color=INK_SUBTLE, bold=True, align="l", valign="ctr", pad_lr=0, pad_tb=0, name=f"TopoRow {r}")
            for c in range(cols):
                cx = gx0 + (c + 0.5) * dx
                centers[(r, c)] = (cx, cy)

        # Subtle fabric links (horizontal row bus + vertical spine links)
        if show_links:
            for r in range(rows):
                x_l = centers[(r, 0)][0]
                x_r = centers[(r, cols - 1)][0]
                cy = centers[(r, 0)][1]
                self.add_hline(x_l, cy - 0.005, x_r - x_l, color="E2E7EE", pt=0.75, name=f"TopoBusH {r}")
            for c in range(cols):
                y_t = centers[(0, c)][1]
                y_b = centers[(rows - 1, c)][1]
                cx = centers[(0, c)][0]
                self.add_vline(cx - 0.005, y_t, y_b - y_t, color="ECEFF4", pt=0.65, name=f"TopoBusV {c}")

        # Draw nodes (normal / isolated / highlight first, fault nodes on top)
        def _draw_node(r, c, fill, bdr, bdr_pt=0.9, dash=None, inner_dot=None):
            cx, cy = centers[(r, c)]
            nx, ny = cx - ns / 2.0, cy - ns / 2.0
            if node_shape == "circle":
                self.add_oval(nx, ny, ns, ns, fill=fill, line_color=bdr, line_pt=bdr_pt, dash=dash, name=f"Node {r}-{c}")
            else:
                self.add_rect(nx, ny, ns, ns, fill=fill, line_color=bdr, line_pt=bdr_pt, dash=dash, radius=24000, name=f"Node {r}-{c}")
            if inner_dot:
                ds = ns * 0.24
                self.add_oval(cx - ds / 2.0, cy - ds / 2.0, ds, ds, fill=inner_dot, name=f"NodeDot {r}-{c}")

        for r in range(rows):
            for c in range(cols):
                pos = (r, c)
                if pos in fault_map:
                    continue
                if pos in iso_set:
                    _draw_node(r, c, SURFACE_BAND, BORDER_MID, bdr_pt=0.95, dash="dash")
                elif pos in hl_set:
                    _draw_node(r, c, INK_PRIMARY, INK_PRIMARY, bdr_pt=0.9, inner_dot=WHITE)
                else:
                    _draw_node(r, c, WHITE, BORDER_MID, bdr_pt=0.9, inner_dot="D8DEE6")

        # Fault nodes on top with concentric Rose Red halo + optional crisp tag
        for (r, c), flabel in fault_map.items():
            if (r, c) not in centers:
                continue
            cx, cy = centers[(r, c)]
            halo_d = ns * 1.62
            ring_d = ns * 1.28
            self.add_oval(cx - halo_d / 2.0, cy - halo_d / 2.0, halo_d, halo_d, fill=ROSE_ALERT, fill_alpha=14, name=f"FaultHalo {r}-{c}")
            self.add_oval(cx - ring_d / 2.0, cy - ring_d / 2.0, ring_d, ring_d, fill=None, line_color=ROSE_ALERT, line_pt=1.0, dash="dash", name=f"FaultRing {r}-{c}")
            _draw_node(r, c, ROSE_ALERT, ROSE_ALERT, bdr_pt=1.0, inner_dot=WHITE)
            if flabel:
                tw = max(0.76, sum(_char_width_em(ch) for ch in flabel) * (8.4 / 72.0) * 1.18 + 0.18)
                th = 0.22
                tx = min(max(x + pad_x, cx - tw / 2.0), x + w - pad_x - tw)
                ty = (cy + ring_d / 2.0 + 0.05) if r == 0 else (cy - ring_d / 2.0 - th - 0.05)
                self.add_text(
                    tx, ty, tw, th, flabel,
                    size=8.4, color=ROSE_ALERT, bold=True, align="ctr", valign="ctr",
                    fill=ROSE_BG, line_color=ROSE_BORDER, line_pt=0.8, radius=50000,
                    pad_lr=0.05, pad_tb=0.01, name=f"FaultTag {r}-{c}"
                )

        # Compact monochrome + rose legend at bottom
        if legend:
            ly = y + h - pad_y - 0.20
            lx = x + pad_x
            leg_items = [("正常节点", WHITE, BORDER_MID, None)]
            if hl_set:
                leg_items.append(("主控 / 活跃节点", INK_PRIMARY, INK_PRIMARY, None))
            if iso_set:
                leg_items.append(("隔离 / 备机", SURFACE_BAND, BORDER_MID, "dash"))
            if fault_map:
                leg_items.append(("故障点", ROSE_ALERT, ROSE_ALERT, None))
            for lbl, fcol, bcol, dsh in leg_items:
                self.add_rect(lx, ly + 0.04, 0.12, 0.12, fill=fcol, line_color=bcol, line_pt=0.9, dash=dsh, radius=24000, name=f"LegDot {lbl}")
                lw = sum(_char_width_em(ch) for ch in lbl) * (8.6 / 72.0) * 1.15 + 0.14
                self.add_text(lx + 0.17, ly, lw, 0.20, lbl, size=8.6, color=INK_MUTED, valign="ctr", pad_lr=0, pad_tb=0, name=f"LegTxt {lbl}")
                lx += 0.17 + lw + 0.16
        return h

    def layer_diagram(
        self, x, y, w, h, layers, *,
        flows=None, label_col_w=1.48, band_gap=0.40
    ):
        """
        分层架构图 (Layered Architecture Diagram):
        - Horizontal neutral band containers with left layer label + flex-sized module boxes
        - Bidirectional / unidirectional inter-layer vector arrows labeled with Data Flow / Control Flow
        layers: list of dicts:
          {"name": str, "sub"?: str, "tone"?: "surface"|"white",
           "modules": [{"title": str, "sub"?: str, "tone"?: "default"|"ink"|"rose"|"muted", "flex"?: float}]}
        flows: list of dicts:
          {"between": (top_layer_idx, bot_layer_idx), "x_frac": 0..1, "direction": "both"|"down"|"up",
           "label": str, "style"?: "solid"|"dashed"|"rose"}
        """
        n = len(layers)
        if n == 0:
            return 0.0
        band_h = (h - band_gap * (n - 1)) / n
        mx0 = x + label_col_w + 0.14
        mw = w - label_col_w - 0.26

        band_ys = []
        for i, layer in enumerate(layers):
            by = y + i * (band_h + band_gap)
            band_ys.append((by, by + band_h))
            b_fill = WHITE if layer.get("tone") == "white" else SURFACE_BAND
            self.add_rect(x, by, w, band_h, fill=b_fill, line_color=BORDER_SUBTLE, line_pt=0.85, radius=11000, name=f"LayerBand {i}")

            # Left layer title + subtitle
            lbl_paras = [{"text": layer["name"], "size": 10.2, "color": INK_PRIMARY, "bold": True, "line_spacing": 1.15}]
            if layer.get("sub"):
                lbl_paras.append({"text": layer["sub"], "size": 8.6, "color": INK_SUBTLE, "bold": False, "line_spacing": 1.15})
            self.add_text(x + 0.14, by + 0.06, label_col_w - 0.22, band_h - 0.12, lbl_paras, valign="ctr", pad_lr=0, pad_tb=0, name=f"LayerLbl {i}")
            self.add_vline(x + label_col_w, by + 0.12, band_h - 0.24, color=BORDER_SUBTLE, pt=0.75, name=f"LayerSep {i}")

            # Modules inside band
            mods = layer.get("modules", [])
            if mods:
                mod_gap = 0.12
                total_flex = sum(m.get("flex", 1.0) for m in mods)
                avail_w = mw - mod_gap * (len(mods) - 1)
                cx = mx0
                mod_pad_y = min(0.11, band_h * 0.14)
                mh = band_h - 2 * mod_pad_y
                for mi, m in enumerate(mods):
                    bw = avail_w * (m.get("flex", 1.0) / total_flex)
                    tone = m.get("tone", "default")
                    if tone == "ink":
                        mfill, mbdr, m_dash, t_col, s_col = INK_PRIMARY, INK_PRIMARY, None, WHITE, "CBD5E1"
                    elif tone == "rose":
                        mfill, mbdr, m_dash, t_col, s_col = ROSE_BG, ROSE_BORDER, None, ROSE_ALERT, INK_BODY
                    elif tone == "muted":
                        mfill, mbdr, m_dash, t_col, s_col = SURFACE_BAND_ALT, BORDER_MID, "dash", INK_MUTED, INK_SUBTLE
                    else:
                        mfill, mbdr, m_dash, t_col, s_col = WHITE, BORDER_SUBTLE, None, INK_PRIMARY, INK_MUTED

                    m_paras = [{"text": m["title"], "size": 9.8, "color": t_col, "bold": True, "align": "ctr", "line_spacing": 1.16, "space_after": 1.5 if m.get("sub") else 0}]
                    if m.get("sub"):
                        m_paras.append({"text": m["sub"], "size": 8.4, "color": s_col, "bold": False, "align": "ctr", "line_spacing": 1.16})
                    self.add_text(
                        cx, by + mod_pad_y, bw, mh, m_paras,
                        valign="ctr", fill=mfill, line_color=mbdr, line_pt=0.85, dash=m_dash,
                        radius=10000, pad_lr=0.07, pad_tb=0.04, name=f"Mod {i}-{mi}"
                    )
                    cx += bw + mod_gap

        # Inter-layer Data Flow / Control Flow vector arrows
        for fi, fl in enumerate(flows or []):
            i_top, i_bot = fl["between"]
            if i_top >= len(band_ys) or i_bot >= len(band_ys):
                continue
            y_t = band_ys[i_top][1] + 0.025
            y_b = band_ys[i_bot][0] - 0.025
            fx = mx0 + mw * fl.get("x_frac", 0.5)
            d = fl.get("direction", "both")
            st = fl.get("style", "solid")
            col = ROSE_ALERT if st == "rose" else (INK_MUTED if st == "dashed" else INK_PRIMARY)
            dsh = "dash" if st == "dashed" else None
            self.add_arrow(
                fx, y_t, fx, y_b,
                color=col, pt=1.2, dash=dsh,
                start_arrow=(d in ("both", "up")),
                end_arrow=(d in ("both", "down")),
                name=f"LayerFlow {fi}"
            )
            if fl.get("label"):
                lbl = fl["label"]
                ly = (y_t + y_b) / 2.0 - 0.11
                lw = max(1.10, sum(_char_width_em(c) for c in lbl) * (8.4 / 72.0) * 1.15 + 0.10)
                side = fl.get("label_side", "right")
                lx = (fx - lw - 0.08) if side == "left" else (fx + 0.09)
                algn = "r" if side == "left" else "l"
                self.add_text(
                    lx, ly, lw, 0.22, lbl,
                    size=8.4, color=col, bold=(st == "rose"), align=algn, valign="ctr",
                    pad_lr=0, pad_tb=0, name=f"LayerFlowLbl {fi}"
                )
        return h

    def flow_chain_v(
        self, x, y, w, h, steps, *,
        loop_back=None, spine_w=0.52, step_gap=0.28
    ):
        """
        纵向流程链 (Vertical Process Chain: e.g. 检测 → 隔离 → 恢复 → 验证):
        - Left numbered step spine connected by downward vector arrows
        - Right structured step cards with optional SLA/timing metric column
        - Rose Red tone reserved strictly for bottleneck / risk stage
        - Optional right-side orthogonal dashed feedback return path `loop_back=(from_idx, to_idx, label)`
        steps: list of dicts {"num": "01", "title": str, "desc": str, "metric"?: str, "metric_sub"?: str,
                              "transition"?: str, "tone"?: "default"|"ink"|"rose"}
        """
        n = len(steps)
        if n == 0:
            return 0.0
        loop_w = 0.86 if loop_back else 0.0
        card_w = w - spine_w - loop_w
        sh = (h - step_gap * (n - 1)) / n
        cx = x + spine_w / 2.0
        badge_d = min(0.38, sh * 0.50)

        centers_y = []
        for i, st in enumerate(steps):
            sy = y + i * (sh + step_gap)
            cy = sy + sh / 2.0
            centers_y.append(cy)
            tone = st.get("tone", "default")
            if tone == "rose":
                bfill, bbdr, btxt = ROSE_ALERT, ROSE_ALERT, WHITE
                cfill, cbdr, tcol, mcol = ROSE_BG, ROSE_BORDER, ROSE_ALERT, ROSE_ALERT
            elif tone == "ink":
                bfill, bbdr, btxt = INK_PRIMARY, INK_PRIMARY, WHITE
                cfill, cbdr, tcol, mcol = SURFACE_BAND, BORDER_MID, INK_PRIMARY, INK_PRIMARY
            else:
                bfill, bbdr, btxt = WHITE, INK_PRIMARY, INK_PRIMARY
                cfill, cbdr, tcol, mcol = WHITE, BORDER_SUBTLE, INK_PRIMARY, INK_PRIMARY

            # Spine step badge
            self.add_oval(cx - badge_d / 2.0, cy - badge_d / 2.0, badge_d, badge_d, fill=bfill, line_color=bbdr, line_pt=1.1, name=f"FlowBadge {i}")
            self.add_text(cx - badge_d / 2.0, cy - badge_d / 2.0, badge_d, badge_d, st.get("num", f"{i+1:02d}"), size=9.8, color=btxt, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0, name=f"FlowNum {i}")

            # Step card background
            card_x = x + spine_w
            self.add_rect(card_x, sy, card_w, sh, fill=cfill, line_color=cbdr, line_pt=0.9, radius=10000, name=f"FlowCard {i}")

            has_metric = bool(st.get("metric"))
            text_w = (card_w * 0.68 - 0.16) if has_metric else (card_w - 0.28)
            paras = [{"text": st["title"], "size": 10.6, "color": tcol, "bold": True, "line_spacing": 1.16, "space_after": 2.0}]
            if st.get("desc"):
                paras.append({"text": st["desc"], "size": 9.2, "color": INK_BODY, "bold": False, "line_spacing": 1.22})
            self.add_text(card_x + 0.14, sy + 0.05, text_w, sh - 0.10, paras, valign="ctr", pad_lr=0, pad_tb=0, name=f"FlowText {i}")

            if has_metric:
                mx = card_x + card_w * 0.69
                mw_box = card_w * 0.31 - 0.14
                self.add_vline(mx - 0.06, sy + 0.14, sh - 0.28, color=cbdr, pt=0.7, name=f"FlowMetricSep {i}")
                m_paras = [{"text": st["metric"], "size": 10.4, "color": mcol, "bold": True, "align": "r", "line_spacing": 1.15}]
                if st.get("metric_sub"):
                    m_paras.append({"text": st["metric_sub"], "size": 8.2, "color": INK_SUBTLE, "bold": False, "align": "r", "line_spacing": 1.15})
                self.add_text(mx, sy + 0.05, mw_box, sh - 0.10, m_paras, valign="ctr", pad_lr=0, pad_tb=0, name=f"FlowMetric {i}")

            # Connector arrow to next step
            if i < n - 1:
                next_cy = y + (i + 1) * (sh + step_gap) + sh / 2.0
                self.add_arrow(
                    cx, cy + badge_d / 2.0 + 0.03,
                    cx, next_cy - badge_d / 2.0 - 0.03,
                    color=INK_MUTED, pt=1.15, end_arrow=True, name=f"FlowArrow {i}"
                )
                if st.get("transition"):
                    gy = sy + sh + (step_gap - 0.20) / 2.0
                    self.add_text(card_x + 0.12, gy, card_w - 0.24, 0.20, f"↳  {st['transition']}", size=8.4, color=INK_SUBTLE, valign="ctr", pad_lr=0, pad_tb=0, name=f"FlowTrans {i}")

        # Optional right-side orthogonal return loop (e.g. 验证失败 → 重新隔离)
        if loop_back:
            f_idx, t_idx, l_text = loop_back
            if 0 <= f_idx < n and 0 <= t_idx < n:
                rx = x + spine_w + card_w
                lx = rx + 0.42
                y_from = centers_y[f_idx]
                y_to = centers_y[t_idx]
                self.add_arrow(rx + 0.04, y_from, lx, y_from, color=ROSE_ALERT, pt=1.05, dash="dash", end_arrow=False, name="LoopOut")
                self.add_arrow(lx, y_from, lx, y_to, color=ROSE_ALERT, pt=1.05, dash="dash", end_arrow=False, name="LoopUp")
                self.add_arrow(lx, y_to, rx + 0.05, y_to, color=ROSE_ALERT, pt=1.05, dash="dash", end_arrow=True, name="LoopIn")
                if l_text:
                    mid_y = (y_from + y_to) / 2.0
                    self.add_text(
                        rx + 0.06, mid_y - 0.28, loop_w - 0.08, 0.56, l_text,
                        size=8.2, color=ROSE_ALERT, bold=True, align="ctr", valign="ctr",
                        fill=WHITE, line_spacing=1.18, pad_lr=0.02, pad_tb=0.02, name="LoopLabel"
                    )
        return h

    def donut(
        self, x, y, w, h, segments, *,
        center_value="", center_label="", center_gradient=True,
        legend_pos="right", ring_ratio=0.66, start_deg=-90.0
    ):
        """
        环形构成图 (Native Vector Donut Chart):
        - 100% native cubic-Bezier ring arcs (<a:custGeom>) — zero bitmaps
        - Center displays hero total (optional brand gradient on key number) + muted label
        - Monochrome ink-to-mist palette; Rose Red (ROSE_ALERT) strictly for `risk=True` slices
        segments: list of dicts {"label": str, "value": float, "val_text"?: str, "sub"?: str, "color"?: hex, "risk"?: bool}
        """
        total = sum(max(0.0, s["value"]) for s in segments) or 1.0
        mono_idx = 0
        resolved = []
        for s in segments:
            if s.get("color"):
                col = s["color"]
            elif s.get("risk"):
                col = ROSE_ALERT
            else:
                col = DONUT_MONOCHROME[mono_idx % len(DONUT_MONOCHROME)]
                mono_idx += 1
            pct = (s["value"] / total) * 100.0
            vtxt = s.get("val_text") or f"{pct:.1f}%"
            resolved.append({**s, "_color": col, "_pct": pct, "_vtxt": vtxt})

        if legend_pos == "right":
            dia = min(h * 0.92, w * 0.48)
            cx = x + dia / 2.0 + 0.06
            cy = y + h / 2.0
            leg_x = x + dia + 0.34
            leg_w = max(1.6, w - dia - 0.38)
            leg_y = y + 0.08
            leg_h = h - 0.16
        else:
            dia = min(w * 0.72, h * 0.64)
            cx = x + w / 2.0
            cy = y + dia / 2.0 + 0.08
            leg_w = min(w, max(dia * 1.38, 4.4))
            leg_x = cx - leg_w / 2.0
            leg_y = y + dia + 0.34
            leg_h = max(0.8, h - dia - 0.38)

        r_out = dia / 2.0
        r_in = r_out * ring_ratio
        cur_deg = start_deg
        for idx, s in enumerate(resolved):
            span = (s["value"] / total) * 360.0
            self.add_ring_arc(cx, cy, r_out, r_in, cur_deg, cur_deg + span, fill=s["_color"], line_color=WHITE, line_pt=1.8, name=f"DonutArc {idx}")
            cur_deg += span

        # Center total + label
        if center_value or center_label:
            cw = r_in * 1.76
            ch = r_in * 1.32
            val_sz = min(28.0, max(16.0, r_in * 24.0))
            c_paras = []
            if center_value:
                c_paras.append({
                    "text": center_value, "size": val_sz,
                    "color": INK_PRIMARY,
                    "gradient": TEXT_GRAD_BRAND if center_gradient else None,
                    "bold": True, "align": "ctr", "line_spacing": 1.08, "space_after": 2.0
                })
            if center_label:
                c_paras.append({"text": center_label, "size": 9.2, "color": INK_MUTED, "bold": False, "align": "ctr", "line_spacing": 1.15})
            self.add_text(cx - cw / 2.0, cy - ch / 2.0, cw, ch, c_paras, valign="ctr", pad_lr=0, pad_tb=0, name="DonutCenter")

        # Structured hairline legend
        n_seg = len(resolved)
        if legend_pos == "right":
            row_h = min(0.58, leg_h / max(1, n_seg))
            start_ly = cy - (row_h * n_seg) / 2.0
            for idx, s in enumerate(resolved):
                ry = start_ly + idx * row_h
                if idx > 0:
                    self.add_hline(leg_x, ry, leg_w, color=RULE_LIGHT, pt=0.65, name=f"DonutLegRule {idx}")
                dot_s = 0.11
                self.add_oval(leg_x, ry + (row_h - dot_s) / 2.0, dot_s, dot_s, fill=s["_color"], name=f"DonutDot {idx}")
                val_col = ROSE_ALERT if s.get("risk") else INK_PRIMARY
                lbl_w = leg_w - 1.05
                l_paras = [{"text": s["label"], "size": 9.8, "color": val_col if s.get("risk") else INK_PRIMARY, "bold": True, "line_spacing": 1.15}]
                if s.get("sub"):
                    l_paras.append({"text": s["sub"], "size": 8.4, "color": INK_SUBTLE, "bold": False, "line_spacing": 1.15})
                self.add_text(leg_x + 0.19, ry + 0.02, lbl_w, row_h - 0.04, l_paras, valign="ctr", pad_lr=0, pad_tb=0, name=f"DonutLegLbl {idx}")
                self.add_text(leg_x + leg_w - 0.84, ry + 0.02, 0.84, row_h - 0.04, s["_vtxt"], size=10.2, color=val_col, bold=True, align="r", valign="ctr", pad_lr=0, pad_tb=0, name=f"DonutLegVal {idx}")
        else:
            cols_l = 2 if n_seg >= 4 else n_seg
            cw_l = leg_w / max(1, cols_l)
            rh_l = 0.36
            for idx, s in enumerate(resolved):
                r_i, c_i = divmod(idx, cols_l)
                lx = leg_x + c_i * cw_l
                ly = leg_y + r_i * rh_l
                self.add_oval(lx, ly + 0.12, 0.11, 0.11, fill=s["_color"], name=f"DonutDotB {idx}")
                val_col = ROSE_ALERT if s.get("risk") else INK_PRIMARY
                self.add_text(lx + 0.18, ly, cw_l - 0.28, rh_l, f"{s['label']}  {s['_vtxt']}", size=9.4, color=val_col, bold=bool(s.get("risk")), valign="ctr", pad_lr=0, pad_tb=0, name=f"DonutLegB {idx}")
        return h

    def nested_hierarchy(self, x, y, w, h, levels, *, callouts=None):
        """
        嵌套层级图 (Nested Hierarchy Diagram: e.g. 集群 → 节点 → 芯片):
        - Concentric architectural containment boxes showing physical/logical blast radius
        - Optional ghost sibling outlines to convey cluster scale
        - Optional innermost `leaf_grid` (e.g. 2×4 GPUs inside a node with Rose Red fault chip)
        - Optional right-side `callouts` linked by crisp horizontal leader arrows
        levels: list of dicts from outermost to innermost:
          {"title": str, "sub"?: str, "badge"?: str, "tone"?: "surface"|"white"|"muted"|"rose",
           "sibling_label"?: str, "leaf_grid"?: {"rows": int, "cols": int, "labels"?: [...], "faults": [(r,c)]}}
        callouts: optional list of dicts {"level": idx, "title": str, "desc": str, "risk"?: bool}
        """
        has_callouts = bool(callouts)
        diag_w = (w * 0.66) if has_callouts else w
        box_rects = []
        bx, by, bw, bh = x, y, diag_w, h

        for i, lv in enumerate(levels):
            tone = lv.get("tone", "surface" if i % 2 == 0 else "white")
            if tone == "rose":
                fill_c, bdr_c, dsh = ROSE_BG, ROSE_BORDER, None
            elif tone == "white":
                fill_c, bdr_c, dsh = WHITE, BORDER_MID, None
            elif tone == "muted":
                fill_c, bdr_c, dsh = SURFACE_BAND_ALT, BORDER_MID, "dash"
            else:
                fill_c, bdr_c, dsh = SURFACE_BAND, BORDER_SUBTLE, None

            self.add_rect(bx, by, bw, bh, fill=fill_c, line_color=bdr_c, line_pt=0.95, dash=dsh, radius=self._rad(bw, bh, 0.14), name=f"NestBox {i}")
            box_rects.append((bx, by, bw, bh))

            # Level header strip
            hdr_h = 0.42
            badge = lv.get("badge")
            title_w = (bw - 1.62) if badge else (bw - 0.32)
            t_col = ROSE_ALERT if tone == "rose" else INK_PRIMARY
            h_paras = [{"text": lv["title"], "size": 10.0, "color": t_col, "bold": True, "line_spacing": 1.12}]
            if lv.get("sub"):
                h_paras = [{
                    "runs": [
                        {"text": lv["title"], "size": 10.0, "color": t_col, "bold": True},
                        {"text": f"   {lv['sub']}", "size": 8.6, "color": INK_SUBTLE, "bold": False},
                    ],
                    "line_spacing": 1.14
                }]
            self.add_text(bx + 0.16, by + 0.06, title_w, 0.32, h_paras, valign="ctr", pad_lr=0, pad_tb=0, name=f"NestHdr {i}")
            if badge:
                self.add_text(bx + bw - 1.48, by + 0.06, 1.32, 0.32, badge, size=8.5, color=INK_MUTED, bold=True, align="r", valign="ctr", pad_lr=0, pad_tb=0, name=f"NestBadge {i}")

            # Optional innermost leaf grid (e.g. 8 GPUs inside one Node)
            if lv.get("leaf_grid"):
                lg = lv["leaf_grid"]
                gr, gc = lg.get("rows", 2), lg.get("cols", 4)
                faults = {tuple(p) for p in lg.get("faults", [])}
                labels = lg.get("labels", [])
                gx0, gy0 = bx + 0.16, by + hdr_h + 0.04
                gw, gh = bw - 0.32, bh - hdr_h - 0.20
                gap_x, gap_y = 0.10, 0.10
                cw_g = (gw - gap_x * (gc - 1)) / gc
                ch_g = (gh - gap_y * (gr - 1)) / gr
                idx_l = 0
                for r in range(gr):
                    for c in range(gc):
                        is_f = (r, c) in faults
                        lbl = labels[idx_l] if idx_l < len(labels) else f"GPU {idx_l}"
                        idx_l += 1
                        ux = gx0 + c * (cw_g + gap_x)
                        uy = gy0 + r * (ch_g + gap_y)
                        uf = ROSE_BG if is_f else WHITE
                        ub = ROSE_ALERT if is_f else BORDER_MID
                        uc = ROSE_ALERT if is_f else INK_PRIMARY
                        self.add_text(
                            ux, uy, cw_g, ch_g, lbl,
                            size=8.8, color=uc, bold=True, align="ctr", valign="ctr",
                            fill=uf, line_color=ub, line_pt=1.1 if is_f else 0.8,
                            radius=self._rad(cw_g, ch_g, 0.10), pad_lr=0.04, pad_tb=0.02, name=f"NestLeaf {r}-{c}"
                        )
                        if is_f:
                            self.add_oval(ux + cw_g - 0.16, uy + 0.07, 0.09, 0.09, fill=ROSE_ALERT, name=f"NestLeafFaultDot {r}-{c}")
                break

            # Prepare inner bounding box for next level (with optional right ghost sibling)
            pad_l, pad_r, pad_b = 0.18, 0.18, 0.16
            inner_x = bx + pad_l
            inner_y = by + hdr_h + 0.04
            inner_w = bw - pad_l - pad_r
            inner_h = bh - hdr_h - 0.04 - pad_b

            if lv.get("sibling_label") and i + 1 < len(levels):
                sib_w = min(1.38, inner_w * 0.23)
                sib_x = inner_x + inner_w - sib_w
                self.add_text(
                    sib_x, inner_y, sib_w, inner_h, lv["sibling_label"],
                    size=8.6, color=INK_SUBTLE, align="ctr", valign="t",
                    fill=WHITE if fill_c != WHITE else SURFACE_BAND_ALT,
                    line_color=BORDER_MID, line_pt=0.85, dash="dash", radius=self._rad(sib_w, inner_h, 0.12),
                    line_spacing=1.28, pad_lr=0.08, pad_tb=0.18, name=f"NestSibling {i}"
                )
                inner_w = inner_w - sib_w - 0.14

            bx, by, bw, bh = inner_x, inner_y, inner_w, inner_h

        # Optional right-side boundary callouts with horizontal leader arrows + crisp boundary anchor dot
        if has_callouts:
            col_x = x + diag_w + 0.42
            col_w = w - diag_w - 0.42
            n_c = len(callouts)
            c_gap = 0.16
            c_h = (h - c_gap * (n_c - 1)) / max(1, n_c)
            for ci, co in enumerate(callouts):
                cy0 = y + ci * (c_h + c_gap)
                is_r = bool(co.get("risk"))
                cf = ROSE_BG if is_r else SURFACE_BAND
                cb = ROSE_BORDER if is_r else BORDER_SUBTLE
                ct = ROSE_ALERT if is_r else INK_PRIMARY
                paras = [{"text": co["title"], "size": 9.8, "color": ct, "bold": True, "line_spacing": 1.16, "space_after": 2.5}]
                if co.get("desc"):
                    paras.append({"text": co["desc"], "size": 9.0, "color": INK_BODY, "bold": False, "line_spacing": 1.24})
                self.add_text(
                    col_x, cy0, col_w, c_h, paras,
                    valign="ctr", fill=cf, line_color=cb, line_pt=0.85, radius=self._rad(col_w, c_h, 0.11),
                    pad_lr=0.14, pad_tb=0.08, name=f"NestCallout {ci}"
                )
                lv_idx = min(co.get("level", ci), len(box_rects) - 1)
                rx0, ry0, rw0, rh0 = box_rects[lv_idx]
                arrow_y = cy0 + c_h / 2.0
                ax0 = rx0 + rw0
                acol = ROSE_ALERT if is_r else INK_MUTED
                self.add_oval(ax0 - 0.04, arrow_y - 0.04, 0.08, 0.08, fill=acol, name=f"NestAnchor {ci}")
                self.add_arrow(
                    ax0 + 0.04, arrow_y, col_x - 0.04, arrow_y,
                    color=acol, pt=1.0, dash="dash" if not is_r else None,
                    end_arrow=True, name=f"NestLeader {ci}"
                )
        return h

    def channel_diagram(
        self, x, y, w, h, *,
        left_node, right_node, channels, endpoint_w=2.15
    ):
        """
        多通道链路图 (Multi-Channel Link Diagram with Risk Markers):
        - Left & right structured endpoint cards connected by parallel horizontal vector channels
        - Supports bidirectional / unidirectional arrows, dashed control channels, specs
        - Rose Red alert dot + callout badge strictly on channels with `risk` annotations
        left_node / right_node: {"title": str, "sub"?: str, "items"?: [str]}
        channels: list of dicts:
          {"label": str, "spec"?: str, "direction"?: "both"|"right"|"left",
           "style"?: "primary"|"muted"|"dashed"|"rose",
           "risk"?: {"pos": 0.55, "tag": "风险点", "detail": str}}
        """
        def _draw_endpoint(ex, ey, ew, eh, node, tag):
            self.add_rect(ex, ey, ew, eh, fill=SURFACE_BAND, line_color=BORDER_MID, line_pt=0.95, radius=self._rad(ew, eh, 0.14), name=f"ChanEnd {tag}")
            self.add_text(ex + 0.14, ey + 0.16, ew - 0.28, 0.26, node["title"], size=10.8, color=INK_PRIMARY, bold=True, align="ctr", pad_lr=0, pad_tb=0, name=f"ChanEndT {tag}")
            cur_ey = ey + 0.44
            if node.get("sub"):
                self.add_text(ex + 0.14, cur_ey, ew - 0.28, 0.22, node["sub"], size=8.6, color=INK_SUBTLE, align="ctr", pad_lr=0, pad_tb=0, name=f"ChanEndS {tag}")
                cur_ey += 0.28
            self.add_hline(ex + 0.16, cur_ey, ew - 0.32, color=BORDER_SUBTLE, pt=0.75)
            cur_ey += 0.16
            items = node.get("items", [])
            if items:
                avail_ih = (ey + eh - 0.16) - cur_ey
                igap = 0.12
                ih = min(0.56, (avail_ih - igap * (len(items) - 1)) / max(1, len(items)))
                start_iy = cur_ey + max(0.0, (avail_ih - (ih * len(items) + igap * (len(items) - 1))) / 2.0)
                for ii, it in enumerate(items):
                    self.add_text(
                        ex + 0.16, start_iy + ii * (ih + igap), ew - 0.32, ih, it,
                        size=9.0, color=INK_BODY, bold=False, align="ctr", valign="ctr",
                        fill=WHITE, line_color=BORDER_SUBTLE, line_pt=0.75, radius=9000,
                        pad_lr=0.06, pad_tb=0.03, name=f"ChanItem {tag}-{ii}"
                    )

        _draw_endpoint(x, y, endpoint_w, h, left_node, "L")
        _draw_endpoint(x + w - endpoint_w, y, endpoint_w, h, right_node, "R")

        cx0 = x + endpoint_w + 0.16
        cw = w - 2 * endpoint_w - 0.32
        n = len(channels)
        lane_h = h / max(1, n)

        for i, ch in enumerate(channels):
            lane_top = y + i * lane_h
            has_risk = bool(ch.get("risk"))
            # Shift arrow slightly up when a risk callout sits below it so lane stays balanced
            cy = lane_top + (lane_h * 0.40 if has_risk else lane_h * 0.54)
            st = ch.get("style", "primary")
            d = ch.get("direction", "both")
            col = ROSE_ALERT if st == "rose" else (INK_MUTED if st in ("muted", "dashed") else INK_PRIMARY)
            dsh = "dash" if st == "dashed" else None
            lw_pt = 1.65 if st in ("primary", "rose") else 1.2

            # Subtle horizontal lane divider between channels
            if i > 0:
                self.add_hline(cx0 + 0.10, lane_top, cw - 0.20, color=RULE_LIGHT, pt=0.6, name=f"ChanLaneRule {i}")

            # Channel label (left) & spec (right) cleanly above the arrow
            self.add_text(cx0 + 0.04, cy - 0.30, cw * 0.62, 0.24, ch["label"], size=9.6, color=col if st == "rose" else INK_PRIMARY, bold=True, valign="b", pad_lr=0, pad_tb=0, name=f"ChanLbl {i}")
            if ch.get("spec"):
                self.add_text(cx0 + cw * 0.58, cy - 0.30, cw * 0.38, 0.24, ch["spec"], size=8.6, color=INK_SUBTLE, align="r", valign="b", pad_lr=0, pad_tb=0, name=f"ChanSpec {i}")

            self.add_arrow(
                cx0, cy, cx0 + cw, cy,
                color=col, pt=lw_pt, dash=dsh,
                start_arrow=(d in ("both", "left")),
                end_arrow=(d in ("both", "right")),
                name=f"ChanArrow {i}"
            )

            # Rose Red risk point marker + compact callout below channel
            if has_risk:
                rk = ch["risk"]
                pos = rk.get("pos", 0.55)
                rx = cx0 + cw * pos
                self.add_oval(rx - 0.13, cy - 0.13, 0.26, 0.26, fill=ROSE_ALERT, fill_alpha=18, name=f"RiskHalo {i}")
                self.add_oval(rx - 0.065, cy - 0.065, 0.13, 0.13, fill=ROSE_ALERT, line_color=WHITE, line_pt=1.2, name=f"RiskDot {i}")
                rtag = rk.get("tag", "风险点")
                rdet = rk.get("detail", "")
                full_r = f"{rtag}：{rdet}" if rdet else rtag
                rw = min(cw - 0.12, max(2.10, sum(_char_width_em(c) for c in full_r) * (8.5 / 72.0) * 1.15 + 0.26))
                rh = 0.27
                bx_r = min(max(cx0 + 0.04, rx - rw / 2.0), cx0 + cw - rw - 0.04)
                by_r = cy + 0.15
                self.add_text(
                    bx_r, by_r, rw, rh,
                    [{"runs": [
                        {"text": f"{rtag}  ", "size": 8.5, "color": ROSE_ALERT, "bold": True},
                        {"text": rdet, "size": 8.5, "color": INK_BODY, "bold": False},
                    ], "align": "ctr"}],
                    valign="ctr", fill=ROSE_BG, line_color=ROSE_BORDER, line_pt=0.8, radius=50000,
                    pad_lr=0.08, pad_tb=0.01, name=f"RiskBadge {i}"
                )
        return h

    def center_content_vertically(self, y_top=1.24, y_bot=6.86, bias=0.45, max_top_gap=0.78):
        """
        Optically centers all body shapes & tables between the header rule (y_top) and
        footer rule (y_bot), avoiding top-heavy slides with excess bottom whitespace.
        bias=0.45 places slightly more breathing room at the bottom than the top (classic optical center).
        """
        body_shapes = self.shapes[self._chrome_count:]
        if not body_shapes:
            return 0.0

        off_re = re.compile(r'<a:off x="(-?\d+)" y="(-?\d+)"/>')
        ext_re = re.compile(r'<a:ext cx="(\d+)" cy="(\d+)"/>')
        min_y, max_y = None, None
        for xml in body_shapes:
            mo = off_re.search(xml)
            me = ext_re.search(xml)
            if not mo or not me:
                continue
            y_in = int(mo.group(2)) / EMU_PER_INCH
            h_in = int(me.group(2)) / EMU_PER_INCH
            if min_y is None or y_in < min_y:
                min_y = y_in
            if max_y is None or (y_in + h_in) > max_y:
                max_y = y_in + h_in

        if min_y is None or max_y is None:
            return 0.0

        content_h = max_y - min_y
        avail_h = y_bot - y_top
        slack = avail_h - content_h
        if slack <= 0.34:
            return 0.0

        target_top = y_top + min(max_top_gap, slack * bias)
        dy = target_top - min_y
        # Clamp so bottom always keeps at least 0.16" above footer rule
        if max_y + dy > y_bot - 0.16:
            dy = (y_bot - 0.16) - max_y
        if dy <= 0.04:
            return 0.0

        dy_emu = in_emu(dy)
        shifted = []
        for xml in body_shapes:
            shifted.append(
                off_re.sub(lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) + dy_emu}"/>', xml, count=1)
            )
        self.shapes[self._chrome_count:] = shifted
        return dy

    def balance_columns(self, cols, *, divider_xs=None, ref_y0=None, ref_y1=None, divider_color=RULE_HEADER):
        """
        Universal multi-column editorial grid balancer:
        1. Finds the shared top/bottom span across all FlowColumns (and optional fixed visual region ref_y0/ref_y1).
        2. Smoothly balances every shorter FlowColumn to the target bottom (expanding centered KV/table/callout
           breathing room first, then distributing inter-section gaps, then optically centering any residual).
        3. Draws crisp matched vertical dividers at `divider_xs` spanning the exact balanced column height.
        Returns the unified bottom y coordinate.
        """
        valid_cols = [c for c in cols if c is not None and c._blocks]
        if not valid_cols and ref_y1 is None:
            return 0.0
        y0 = min([c.y_start for c in valid_cols] + ([ref_y0] if ref_y0 is not None else []))
        target_bottom = max([c.actual_bottom for c in valid_cols] + ([ref_y1] if ref_y1 is not None else []))
        for c in valid_cols:
            c.balance_to(target_bottom, ref_top=y0)
        final_bottom = max([c.actual_bottom for c in valid_cols] + ([ref_y1] if ref_y1 is not None else []))
        if divider_xs:
            for dx in divider_xs:
                self.add_vline(dx, y0, final_bottom - y0, color=divider_color)
        return final_bottom

    # ==================== OOXML Serialization ====================
    def render_slide_xml(self):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<p:cSld>'
            f'{self._bg_xml}'
            '<p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{"".join(self.shapes)}'
            '</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
            '</p:sld>'
        )

    def render_rels_xml(self):
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            '</Relationships>'
        )


# ==================== FlowColumn: Auto-Advancing High-Density Layout Cursor ====================
class FlowColumn:
    """
    Auto-advancing vertical layout column with built-in block tracking and editorial balancing.
    Tracks every added block so `balance_to(target_bottom)` (or `slide.balance_columns(...)`)
    can organically align multi-column layouts without manual pixel tuning.
    """
    def __init__(self, slide: SlideBuilder, x: float, y: float, w: float, y_max: float = 6.72):
        self.s = slide
        self.x = x
        self.y = y
        self.y_start = y
        self.w = w
        self.y_max = y_max
        self._blocks = []

    @property
    def actual_bottom(self):
        return max((b["y1"] for b in self._blocks), default=self.y)

    def _record(self, kind, start_idx, y0, y1, **meta):
        b = {"kind": kind, "start": start_idx, "end": len(self.s.shapes), "y0": y0, "y1": y1}
        b.update(meta)
        self._blocks.append(b)

    def _check(self, label=""):
        if self.y > self.y_max + 0.02:
            self.s.warnings.append(f"FlowColumn overflow at '{label}': y={self.y:.2f} > y_max={self.y_max:.2f}")

    def gap(self, dy):
        self.y += dy
        return self

    def divider(self, color=RULE_HEADER, pt=0.85, space_before=0.06, space_after=0.09):
        self.y += space_before
        idx0 = len(self.s.shapes)
        y0 = self.y
        self.s.add_hline(self.x, self.y, self.w, color=color, pt=pt)
        self._record("divider", idx0, y0, y0 + 0.015)
        self.y += space_after
        return self

    def section_head(self, title, *, color=BLUE_KICKER, size=10.8, sub_right=None, space_after=0.07):
        idx0 = len(self.s.shapes)
        y0 = self.y
        h = 0.24
        if sub_right:
            self.s.add_text(self.x, self.y, self.w * 0.68, h, title, size=size, color=color, bold=True, pad_lr=0, pad_tb=0, name=f"SecHead: {title}")
            self.s.add_text(self.x + self.w * 0.68, self.y, self.w * 0.32, h, sub_right, size=9.2, color=INK_SUBTLE, align="r", valign="ctr", pad_lr=0, pad_tb=0)
        else:
            self.s.add_text(self.x, self.y, self.w, h, title, size=size, color=color, bold=True, pad_lr=0, pad_tb=0, name=f"SecHead: {title}")
        self._record("head", idx0, y0, y0 + h)
        self.y += h + space_after
        self._check(title)
        return self

    def body(self, text, *, size=10.4, color=INK_BODY, bold=False, line_spacing=1.30, space_after=0.08):
        idx0 = len(self.s.shapes)
        y0 = self.y
        h = estimate_text_h(text, self.w, size, line_spacing=line_spacing, bold=bold, pad_lr=0, pad_tb=0)
        self.s.add_text(self.x, self.y, self.w, h, text, size=size, color=color, bold=bold, line_spacing=line_spacing, pad_lr=0, pad_tb=0, name="FlowBody")
        self._record("body", idx0, y0, y0 + h)
        self.y += h + space_after
        self._check("body")
        return self

    def bullets(self, items, *, size=10.2, color=INK_BODY, bullet="· ", line_spacing=1.28, item_gap=0.06):
        idx0 = len(self.s.shapes)
        y0 = self.y
        last_y1 = y0
        for it in items:
            txt = f"{bullet}{it}"
            h = estimate_text_h(txt, self.w, size, line_spacing=line_spacing, pad_lr=0, pad_tb=0)
            self.s.add_text(self.x, self.y, self.w, h, txt, size=size, color=color, line_spacing=line_spacing, pad_lr=0, pad_tb=0, name="Bullet")
            last_y1 = self.y + h
            self.y += h + item_gap
        self._record("bullets", idx0, y0, last_y1)
        self._check("bullets")
        return self

    def kv_rows(
        self, pairs, *, key_w=1.18, key_size=10.0, val_size=10.2,
        key_color=INK_MUTED, val_color=INK_PRIMARY, key_bold=True, val_bold=False,
        line_spacing=1.22, row_pad=0.048, top_rule=True, bottom_rule=True, key_mono=False
    ):
        """
        Native OOXML transparent hairline Key | Value table.
        Uses anchor='ctr' and auto-expanding table rows so spacing stays uniform and vertically
        centered across PowerPoint, Keynote, Google Slides, and iOS/WPS PingFang SC.
        """
        idx0 = len(self.s.shapes)
        y0 = self.y
        sid = self.s._id()
        val_w = self.w - key_w
        grid_cols = f'<a:gridCol w="{in_emu(key_w)}"/><a:gridCol w="{in_emu(val_w)}"/>'
        k_font = "DejaVu Sans Mono" if key_mono else "Helvetica Neue"
        spc_pct = int(line_spacing * 100000)
        mar_tb = in_emu(row_pad)
        mar_val_l = in_emu(0.06)

        row_heights = []
        tr_xmls = []
        n = len(pairs)
        for idx, item in enumerate(pairs):
            if len(item) == 3:
                k, v, row_accent = item
            else:
                k, v, row_accent = item[0], item[1], None

            k_eff = key_size * (1.08 if key_mono else 1.0)
            kl = estimate_lines(k, key_w, k_eff, bold=key_bold, pad_lr=0.01)
            vl = estimate_lines(v, val_w, val_size, bold=val_bold, pad_lr=0.035)
            lh_k = (key_size * max(line_spacing, 1.20) * 1.11) / 72.0
            lh_v = (val_size * max(line_spacing, 1.20) * 1.11) / 72.0
            rh = max(kl * lh_k, vl * lh_v) + 2 * row_pad + 0.052
            row_heights.append(rh)

            kc = row_accent or key_color
            kb_attr = ' b="1"' if key_bold else ""
            vb_attr = ' b="1"' if val_bold else ""

            if idx == 0 and top_rule:
                lnT = f'<a:lnT w="9525"><a:solidFill><a:srgbClr val="{RULE_HEADER}"/></a:solidFill></a:lnT>'
            else:
                lnT = '<a:lnT w="0"><a:noFill/></a:lnT>'

            if idx == n - 1:
                lnB = f'<a:lnB w="9525"><a:solidFill><a:srgbClr val="{RULE_STRONG}"/></a:solidFill></a:lnB>' if bottom_rule else '<a:lnB w="0"><a:noFill/></a:lnB>'
            else:
                lnB = f'<a:lnB w="8255"><a:solidFill><a:srgbClr val="{RULE_LIGHT}"/></a:solidFill></a:lnB>'

            def _cell_xml(txt, sz_pt, col, b_attr, lat_font, mar_l, mar_r):
                p_xml = "".join(
                    f'<a:p><a:pPr algn="l"><a:lnSpc><a:spcPct val="{spc_pct}"/></a:lnSpc></a:pPr>'
                    f'<a:r><a:rPr lang="zh-CN" altLang="en-US" sz="{int(sz_pt * 100)}"{b_attr} dirty="0">'
                    f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                    f'<a:latin typeface="{lat_font}"/><a:ea typeface="PingFang SC"/>'
                    f'</a:rPr><a:t>{escape(line)}</a:t></a:r></a:p>'
                    for line in str(txt).split("\n")
                )
                return (
                    f'<a:tc><a:txBody><a:bodyPr wrap="square"/><a:lstStyle/>{p_xml}</a:txBody>'
                    f'<a:tcPr marL="{mar_l}" marR="{mar_r}" marT="{mar_tb}" marB="{mar_tb}" anchor="ctr">'
                    f'<a:lnL w="0"><a:noFill/></a:lnL><a:lnR w="0"><a:noFill/></a:lnR>'
                    f'{lnT}{lnB}<a:noFill/></a:tcPr></a:tc>'
                )

            tc_k = _cell_xml(k, key_size, kc, kb_attr, k_font, 0, in_emu(0.03))
            tc_v = _cell_xml(v, val_size, val_color, vb_attr, "Helvetica Neue", mar_val_l, 0)
            tr_xmls.append(f'<a:tr h="{in_emu(rh)}">{tc_k}{tc_v}</a:tr>')

        total_h = sum(row_heights)
        xml = (
            f'<p:graphicFrame>'
            f'<p:nvGraphicFramePr><p:cNvPr id="{sid}" name="KV Table"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{in_emu(self.x)}" y="{in_emu(self.y)}"/><a:ext cx="{in_emu(self.w)}" cy="{in_emu(total_h)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr/><a:tblGrid>{grid_cols}</a:tblGrid>{"".join(tr_xmls)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )
        self.s.shapes.append(xml)
        self._record("kv", idx0, y0, y0 + total_h, n_rows=n)
        self.y += total_h + 0.04
        self._check("kv_rows")
        return self

    def callout(self, text, *, label=None, style="mint", size=10.2, line_spacing=1.30, space_after=0.08):
        idx0 = len(self.s.shapes)
        y0 = self.y
        ch = self.s.add_callout(self.x, self.y, self.w, text, label=label, style=style, size=size, line_spacing=line_spacing)
        self._record("callout", idx0, y0, y0 + ch)
        self.y += ch + space_after
        self._check("callout")
        return self

    def formula(self, formula_text, sub_note=None, *, size=14.0, accent=BLUE_PRIMARY, space_after=0.10):
        idx0 = len(self.s.shapes)
        y0 = self.y
        fh = self.s.add_formula_banner(self.x, self.y, self.w, formula_text, sub_note=sub_note, size=size, accent=accent)
        self._record("formula", idx0, y0, y0 + fh)
        self.y += fh + space_after
        self._check("formula")
        return self

    def table(self, col_widths, rows, *, space_after=0.10, **kwargs):
        idx0 = len(self.s.shapes)
        y0 = self.y
        th = self.s.add_academic_table(self.x, self.y, self.w, col_widths, rows, **kwargs)
        self._record("table", idx0, y0, y0 + th, n_rows=len(rows))
        self.y += th + space_after
        self._check("table")
        return self

    def track_bars(self, start_idx, y0, height, space_after=0.14):
        """Register an external add_compact_bars block inside this FlowColumn so balance_to aligns it cleanly."""
        self._record("bars", start_idx, y0, y0 + height)
        self.y = y0 + height + space_after
        return self

    def balance_to(self, target_bottom, *, ref_top=None, max_kv_row_add=0.09, max_tbl_row_add=0.065, max_callout_add=0.36, max_gap_add=0.30):
        """
        Smoothly expands and distributes this column to visually align with `target_bottom`:
        1. Organic internal breathing in centered blocks (KV rows, table rows, callout boxes) — capped tightly.
        2. Proportional gap distribution between atomic sections (a section_head stays glued to its content).
        3. Residual optical vertical centering ONLY if slack still remains (e.g., 1-block short sidebar).
        """
        if not self._blocks:
            return 0.0
        slack = target_bottom - self.actual_bottom
        if slack <= 0.06:
            return 0.0

        off_re = re.compile(r'<a:off x="(-?\d+)" y="(-?\d+)"/>')
        ext_re = re.compile(r'<a:ext cx="(\d+)" cy="(\d+)"/>')
        tr_re = re.compile(r'<a:tr h="(\d+)">')

        def _shift_block(blk, dy_in):
            if abs(dy_in) < 1e-4:
                return
            dy_emu = in_emu(dy_in)
            for si in range(blk["start"], blk["end"]):
                self.s.shapes[si] = off_re.sub(
                    lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) + dy_emu}"/>',
                    self.s.shapes[si], count=1
                )
            blk["y0"] += dy_in
            blk["y1"] += dy_in

        def _expand_block(blk, dh_in):
            if dh_in <= 1e-4:
                return
            dh_emu = in_emu(dh_in)
            si = blk["start"]
            xml = self.s.shapes[si]
            if blk["kind"] in ("kv", "table"):
                n_rows = max(1, blk.get("n_rows", 1))
                # For academic tables keep header row crisp, expand body rows; for KV expand all rows evenly
                start_row = 1 if (blk["kind"] == "table" and n_rows > 1) else 0
                expand_rows = max(1, n_rows - start_row)
                per_row_emu = int(round(dh_emu / expand_rows))
                actual_added_emu = per_row_emu * expand_rows
                row_counter = [0]

                def _grow_tr(m):
                    ridx = row_counter[0]
                    row_counter[0] += 1
                    if ridx >= start_row:
                        return f'<a:tr h="{int(m.group(1)) + per_row_emu}">'
                    return m.group(0)

                xml = tr_re.sub(_grow_tr, xml)
                xml = ext_re.sub(lambda m: f'<a:ext cx="{m.group(1)}" cy="{int(m.group(2)) + actual_added_emu}"/>', xml, count=1)
                self.s.shapes[si] = xml
                blk["y1"] += actual_added_emu / EMU_PER_INCH
            elif blk["kind"] == "callout":
                xml = ext_re.sub(lambda m: f'<a:ext cx="{m.group(1)}" cy="{int(m.group(2)) + dh_emu}"/>', xml, count=1)
                self.s.shapes[si] = xml
                blk["y1"] += dh_in

        # Step 1: Organic internal expansion in centered blocks (up to 72% of slack, within strict caps)
        caps = []
        for blk in self._blocks:
            if blk["kind"] == "kv":
                caps.append(blk.get("n_rows", 1) * max_kv_row_add)
            elif blk["kind"] == "table":
                body_r = max(1, blk.get("n_rows", 1) - 1)
                caps.append(body_r * max_tbl_row_add)
            elif blk["kind"] == "callout":
                caps.append(max_callout_add)
            else:
                caps.append(0.0)

        total_cap = sum(caps)
        if total_cap > 0.01:
            # Prefer filling up to 75% of slack internally so gaps stay calm and balanced
            grow_budget = min(slack * 0.75, total_cap)
            cum_shift = 0.0
            for blk, cap in zip(self._blocks, caps):
                _shift_block(blk, cum_shift)
                if cap > 0:
                    dh = grow_budget * (cap / total_cap)
                    _expand_block(blk, dh)
                    cum_shift += dh
            slack = target_bottom - self.actual_bottom

        # Step 2: Group blocks into atomic sections (keep section_head attached to following block)
        sections = []
        i = 0
        while i < len(self._blocks):
            grp = [self._blocks[i]]
            if self._blocks[i]["kind"] == "head" and i + 1 < len(self._blocks):
                grp.append(self._blocks[i + 1])
                i += 2
            else:
                i += 1
            sections.append(grp)

        if slack > 0.04 and len(sections) > 1:
            n_gaps = len(sections) - 1
            per_gap = min(max_gap_add, slack / n_gaps)
            for s_idx in range(1, len(sections)):
                shift = per_gap * s_idx
                for blk in sections[s_idx]:
                    _shift_block(blk, shift)
            slack = target_bottom - self.actual_bottom

        # Step 3: Residual optical centering only if notable slack remains
        if slack > 0.08:
            top_shift = slack * 0.45
            if ref_top is not None:
                # Keep top reasonably close to adjacent column top
                top_shift = min(top_shift, 0.35)
            for blk in self._blocks:
                _shift_block(blk, top_shift)

        self.y = self.actual_bottom + 0.04
        return self.actual_bottom


# ==================== Package Full Spec-Compliant OOXML .pptx ====================
def write_pptx(output_path, slides):
    n_slides = len(slides)
    content_types_overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
        '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>',
        '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>',
        '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>',
    ]
    for i in range(1, n_slides + 1):
        content_types_overrides.append(
            f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        )

    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        + "".join(content_types_overrides)
        + '</Types>'
    )
    root_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        '</Relationships>'
    )
    pres_rels_entries = [
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>',
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>',
        '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
        '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>',
    ]
    sld_id_entries = []
    for i in range(1, n_slides + 1):
        rid = f"rId{5 + i}"
        pres_rels_entries.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        )
        sld_id_entries.append(f'<p:sldId id="{255 + i}" r:id="{rid}"/>')

    pres_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(pres_rels_entries)
        + '</Relationships>'
    )
    presentation_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" saveSubsetFonts="1">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f'<p:sldIdLst>{"".join(sld_id_entries)}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>'
        '<p:notesSz cx="6858000" cy="9144000"/>'
        '</p:presentation>'
    )
    slide_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '</p:sldMaster>'
    )
    slide_master_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        '</Relationships>'
    )
    slide_layout_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree>'
        '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    )
    slide_layout_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        '</Relationships>'
    )
    theme_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Google Editorial 2026 Academic">'
        '<a:themeElements>'
        '<a:clrScheme name="GoogleEditorialAcademic">'
        '<a:dk1><a:srgbClr val="1F242A"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
        '<a:dk2><a:srgbClr val="174EA6"/></a:dk2><a:lt2><a:srgbClr val="F8F9FA"/></a:lt2>'
        '<a:accent1><a:srgbClr val="1A73E8"/></a:accent1><a:accent2><a:srgbClr val="4285F4"/></a:accent2>'
        '<a:accent3><a:srgbClr val="137333"/></a:accent3><a:accent4><a:srgbClr val="C5221F"/></a:accent4>'
        '<a:accent5><a:srgbClr val="5B6DF8"/></a:accent5><a:accent6><a:srgbClr val="54606E"/></a:accent6>'
        '<a:hlink><a:srgbClr val="1A73E8"/></a:hlink><a:folHlink><a:srgbClr val="174EA6"/></a:folHlink>'
        '</a:clrScheme>'
        '<a:fontScheme name="GoogleEditorialSans">'
        '<a:majorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface="PingFang SC"/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface="PingFang SC"/><a:cs typeface=""/></a:minorFont>'
        '</a:fontScheme>'
        '<a:fmtScheme name="Minimal"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
        '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        '<a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>'
        '<a:ln w="25400"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        '</a:fmtScheme></a:themeElements></a:theme>'
    )
    pres_props_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>'
    view_props_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>'
    table_styles_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>'

    files = {
        "[Content_Types].xml": content_types_xml,
        "_rels/.rels": root_rels_xml,
        "ppt/presentation.xml": presentation_xml,
        "ppt/_rels/presentation.xml.rels": pres_rels_xml,
        "ppt/slideMasters/slideMaster1.xml": slide_master_xml,
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": slide_master_rels_xml,
        "ppt/slideLayouts/slideLayout1.xml": slide_layout_xml,
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": slide_layout_rels_xml,
        "ppt/theme/theme1.xml": theme_xml,
        "ppt/presProps.xml": pres_props_xml,
        "ppt/viewProps.xml": view_props_xml,
        "ppt/tableStyles.xml": table_styles_xml,
    }
    for i, s in enumerate(slides, 1):
        files[f"ppt/slides/slide{i}.xml"] = s.render_slide_xml()
        files[f"ppt/slides/_rels/slide{i}.xml.rels"] = s.render_rels_xml()

    for path, xml_str in files.items():
        ET.fromstring(xml_str.encode("utf-8"))

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path, xml_str in files.items():
            zf.writestr(path, xml_str.encode("utf-8"))

    # Report any build-time flow warnings
    warn_count = sum(len(s.warnings) for s in slides)
    print(f"Generated {output_path} ({n_slides} slides, {os.path.getsize(output_path):,} bytes) | Build-time warnings: {warn_count}")
    for idx, s in enumerate(slides, 1):
        for w in s.warnings:
            print(f"  [Slide {idx:02d}] {w}")
