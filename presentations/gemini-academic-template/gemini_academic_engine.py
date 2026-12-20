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

# Ink & Semantic Palette
INK_PRIMARY = "1F242A"
INK_BODY = "2B333C"
INK_MUTED = "54606E"
INK_SUBTLE = "7A8694"
BLUE_PRIMARY = "1A73E8"
BLUE_DEEP = "174EA6"
BLUE_KICKER = "1E5BB8"
GREEN_POS = "137333"
GREEN_BG = "E6F4EA"
CORAL_ALERT = "C5221F"
CORAL_BAR = "D93025"
AMBER_WARN = "B06000"
AMBER_BG = "FEF7E0"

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

    def _line_xml(self, line_color=None, line_pt=1.0, line_alpha=None):
        if not line_color:
            return "<a:ln><a:noFill/></a:ln>"
        w = int(line_pt * 12700)
        if line_alpha is not None:
            clr = f'<a:srgbClr val="{line_color}"><a:alpha val="{int(line_alpha * 1000)}"/></a:srgbClr>'
        else:
            clr = f'<a:srgbClr val="{line_color}"/>'
        return f'<a:ln w="{w}"><a:solidFill>{clr}</a:solidFill></a:ln>'

    def add_rect(
        self, x, y, w, h, *,
        fill=None, fill_alpha=None, gradient=None,
        line_color=None, line_pt=1.0, line_alpha=None,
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
            f'{self._line_xml(line_color, line_pt, line_alpha)}'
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

    def add_oval(self, x, y, w, h, *, fill=None, fill_alpha=None, gradient=None, line_color=None, line_pt=1.0, name="Oval"):
        sid = self._id()
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'{self._line_xml(line_color, line_pt)}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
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
        size=11.0, color=INK_PRIMARY, bold=False, italic=False, align="l", valign="t",
        line_spacing=1.24, space_after=0, font="Helvetica Neue", ea_font="PingFang SC",
        fill=None, fill_alpha=None, gradient=None, radius=None,
        line_color=None, line_pt=1.0, pad_lr=0.015, pad_tb=0.008, name="Text"
    ):
        """
        Supports:
          - str (split on '\n')
          - list of paragraph dicts: {"text": ..., "runs": [...], "size": ..., "color": ..., "bold": ..., "align": ...}
          Each run in "runs" is a dict: {"text": str, "size"?, "color"?, "bold"?, "italic"?, "font"?, "baseline"?}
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
                        "bold": para.get("bold", bold),
                        "italic": para.get("italic", italic),
                        "font": para.get("font", font),
                        "ea_font": para.get("ea_font", ea_font),
                    }]
            else:
                p_align, p_after, p_ls = align, space_after, line_spacing
                runs = [{"text": str(para), "size": size, "color": color, "bold": bold, "italic": italic, "font": font, "ea_font": ea_font}]

            spc_pct = int(p_ls * 100000)
            spc_aft = f'<a:spcAft><a:spcPts val="{int(p_after * 100)}"/></a:spcAft>' if p_after else ""
            r_xmls = []
            for r in runs:
                r_sz = int(r.get("size", size) * 100)
                r_col = r.get("color", color)
                b_attr = ' b="1"' if r.get("bold", bold) else ""
                i_attr = ' i="1"' if r.get("italic", italic) else ""
                bl_attr = f' baseline="{int(r["baseline"])}"' if "baseline" in r else ""
                r_font = r.get("font", font)
                r_ea = r.get("ea_font", ea_font)
                r_xmls.append(
                    f'<a:r>'
                    f'<a:rPr lang="zh-CN" altLang="en-US" sz="{r_sz}"{b_attr}{i_attr}{bl_attr} dirty="0">'
                    f'<a:solidFill><a:srgbClr val="{r_col}"/></a:solidFill>'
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
            f'{self._line_xml(line_color, line_pt)}'
            f'</p:spPr>'
            f'<p:txBody>'
            f'<a:bodyPr wrap="square" lIns="{l_ins}" tIns="{t_ins}" rIns="{l_ins}" bIns="{t_ins}" anchor="{valign}"/>'
            f'<a:lstStyle/>'
            f'{"".join(p_xmls)}'
            f'</p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_pill(self, x, y, w, h, label, *, fill=GRAY_SURFACE, gradient=None, color=INK_PRIMARY, size=9.5, bold=False, line_color=None):
        self.add_text(
            x, y, w, h, label,
            size=size, color=color, bold=bold, align="ctr", valign="ctr",
            fill=fill, gradient=gradient, line_color=line_color, line_pt=0.75,
            radius=50000, pad_lr=0.05, pad_tb=0.01, name=f"Pill: {label}"
        )

    def add_action_arrow(self, x, y, size=0.34, *, fill=BLUE_PRIMARY, color=WHITE):
        self.add_oval(x, y, size, size, fill=fill, name="Action Circle")
        self.add_text(x, y, size, size, "→", size=13, color=color, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0, name="Action Arrow")

    # ==================== Academic High-Density Components ====================
    def add_academic_chrome(self, kicker, title, note_right, citation, page_num, total=20, deck_short="PAI 容错"):
        """
        Compact Google Editorial 2026 Academic Header & Citation Footer:
        - Pure crisp white canvas (#FFFFFF)
        - Compact header ends cleanly at y = 1.26" (body starts at y = 1.44", giving 5.28" usable height!)
        - Right-aligned caveat/context note sits beside the title (zero extra vertical row!)
        - Dedicated per-slide academic citation footer at y = 6.94"
        """
        self.bg_solid(WHITE)
        # Subtle top brand bar (2pt ice-to-blue gradient whisper at top edge)
        self.add_rect(0.0, 0.0, 13.333, 0.045, gradient=SKY_ACCENT_GRAD, name="Top Accent Bar")

        # Kicker + Title (left)
        self.add_text(0.64, 0.34, 7.8, 0.24, kicker, size=10.5, color=BLUE_KICKER, bold=True, pad_lr=0, pad_tb=0, name="Kicker")
        title_w = 7.90 if note_right else 12.05
        self.add_text(0.64, 0.62, title_w, 0.52, title, size=21.5, color=INK_PRIMARY, bold=True, line_spacing=1.14, pad_lr=0, pad_tb=0, name="Title")

        # Context / caveat note (top-right, aligned cleanly)
        if note_right:
            self.add_text(8.62, 0.52, 4.07, 0.66, note_right, size=9.6, color=INK_MUTED, align="r", valign="b", line_spacing=1.26, pad_lr=0, pad_tb=0, name="Header Note")

        # Crisp Google Editorial divider
        self.add_hline(0.64, 1.24, 12.05, color=RULE_HEADER, pt=1.0, name="Header Rule")

        # Footer rule + per-slide citation + page number
        self.add_hline(0.64, 6.86, 12.05, color=RULE_FOOTER, pt=0.75, name="Footer Rule")
        if citation:
            self.add_text(0.64, 6.93, 10.65, 0.38, citation, size=9.2, color=INK_SUBTLE, valign="t", line_spacing=1.18, pad_lr=0, pad_tb=0, name="Citation")
        self.add_text(11.35, 6.93, 1.34, 0.28, f"{deck_short}  ·  {page_num:02d} / {total:02d}", size=9.2, color=INK_MUTED, bold=True, align="r", valign="t", pad_lr=0, pad_tb=0, name="PageNum")
        self._chrome_count = len(self.shapes)

    def add_formula_banner(self, x, y, w, formula_text, sub_note=None, *, size=15.0, accent=BLUE_PRIMARY):
        """Crisp #F8F9FA rounded banner with a 3pt Google Blue left bar for equations / core rules."""
        fh = 0.56 if not sub_note else 0.78
        self.add_rect(x, y, w, fh, fill=GRAY_SURFACE, radius=14000, name="Formula Bg")
        self.add_rect(x, y + 0.08, 0.055, fh - 0.16, fill=accent, radius=50000, name="Formula Bar")
        if not sub_note:
            self.add_text(x + 0.18, y + 0.04, w - 0.28, fh - 0.08, formula_text, size=size, color=INK_PRIMARY, bold=True, valign="ctr", font="DejaVu Sans Mono", pad_lr=0, pad_tb=0, name="Formula")
        else:
            self.add_text(x + 0.18, y + 0.08, w - 0.28, 0.34, formula_text, size=size, color=INK_PRIMARY, bold=True, valign="ctr", font="DejaVu Sans Mono", pad_lr=0, pad_tb=0, name="Formula")
            self.add_text(x + 0.18, y + 0.44, w - 0.28, 0.26, sub_note, size=9.5, color=INK_MUTED, valign="ctr", pad_lr=0, pad_tb=0, name="Formula Sub")
        return fh

    def add_callout(self, x, y, w, text, *, label=None, style="mint", size=10.5, line_spacing=1.32, h=None):
        """
        Restrained Google Editorial focus callout (Mint-Sky / Lavender / Ice / Coral).
        Rendered as a single editable rounded shape with vertical centering (valign='ctr') so
        top and bottom margins stay perfectly balanced across iOS PingFang SC, macOS, and Windows.
        """
        grad_map = {
            "mint": (HOVER_MINT_SKY, BLUE_DEEP),
            "lavender": (HOVER_LAVENDER, BLUE_DEEP),
            "ice": (HOVER_ICE, BLUE_DEEP),
            "coral": (HOVER_CORAL, CORAL_ALERT),
            "gray": (None, INK_PRIMARY),
        }
        grad, label_col = grad_map.get(style, (HOVER_MINT_SKY, BLUE_DEEP))
        fill = GRAY_SURFACE if style == "gray" else None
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
            valign="ctr", fill=fill, gradient=grad, radius=14000,
            pad_lr=pad_x, pad_tb=pad_y, name=f"Callout ({style})"
        )
        return box_h

    def add_academic_table(
        self, x, y, w, col_widths, rows, *,
        max_h=None, font_size=10.2, header_size=10.2,
        highlight_rows=None, highlight_row_colors=None, highlight_col=None,
        col_aligns=None, bold_cols=None, col_colors=None,
        pad_lr=0.055, pad_tb=0.035, line_spacing=1.18, mono_cols=None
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
                    lnB = f'<a:lnB w="15875"><a:solidFill><a:srgbClr val="{BLUE_PRIMARY}"/></a:solidFill></a:lnB>'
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
