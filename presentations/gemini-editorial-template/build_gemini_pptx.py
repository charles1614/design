#!/usr/bin/env python3
"""
Generate a 12-slide Antigravity / Google Gemini 2026 Editorial PowerPoint template (.pptx):
- Ethereal micro-stardust particle constellations (inspired by Antigravity UI)
- Restraint & elegance: crisp jewel-like 4-color Gemini sparkle used sparingly only on key focal slides
- Hero / Section / Closing slides: airy Ice-Sky vertical gradient (#E2F1FF -> #ECF6FF -> #FFFFFF)
- Middle Content slides: pure crisp white (#FFFFFF)
- Quiet resting cards & tag pills: borderless soft gray (#F8F9FA)
- Static emphasis ("hover state") cards: Mint-Cream-Sky (#FFFCF2 -> #EBF6F0 -> #E2F1FF)
  and Lavender-Periwinkle-Sky (#F1F3FF -> #E1E6FF -> #D2DCFF)
- Antigravity signature circular blue action arrow badges & soft translucent blue halos
100% native OOXML vector gradients, shapes, and editable tables.
"""

import os
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape

EMU_PER_INCH = 914400
SLIDE_W = int(13.333333 * EMU_PER_INCH)  # 12192000 (16:9)
SLIDE_H = int(7.5 * EMU_PER_INCH)        # 6858000

def in_emu(inches):
    return int(round(inches * EMU_PER_INCH))

# ==================== Native OOXML Slide Builder ====================
class SlideBuilder:
    def __init__(self):
        self.shapes = []
        self.next_id = 2
        self._bg_xml = ""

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
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_oval(self, x, y, w, h, *, fill=None, fill_alpha=None, gradient=None, line_color=None, line_pt=1.0, line_alpha=None, name="Oval"):
        sid = self._id()
        xml = (
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr>'
            f'<a:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>'
            f'{self._fill_xml(fill, fill_alpha, gradient)}'
            f'{self._line_xml(line_color, line_pt, line_alpha)}'
            f'</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody>'
            f'</p:sp>'
        )
        self.shapes.append(xml)

    def add_sparkle(self, x, y, size, *, fill=None, fill_alpha=None, gradient=None, name="Sparkle"):
        """Refined 4-pointed star used sparingly as a subtle jewel accent."""
        sid = self._id()
        if fill is None and gradient is None:
            gradient = (135, [(0, "4285F4"), (45, "34A853"), (75, "FBBC04"), (100, "EA4335")])
        geom = (
            '<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/>'
            '<a:rect l="l" t="t" r="r" b="b"/>'
            '<a:pathLst><a:path w="1000" h="1000">'
            '<a:moveTo><a:pt x="500" y="0"/></a:moveTo>'
            '<a:cubicBezTo><a:pt x="500" y="385"/><a:pt x="615" y="500"/><a:pt x="1000" y="500"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="615" y="500"/><a:pt x="500" y="615"/><a:pt x="500" y="1000"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="500" y="615"/><a:pt x="385" y="500"/><a:pt x="0" y="500"/></a:cubicBezTo>'
            '<a:cubicBezTo><a:pt x="385" y="500"/><a:pt x="500" y="385"/><a:pt x="500" y="0"/></a:cubicBezTo>'
            '<a:close/>'
            '</a:path></a:pathLst></a:custGeom>'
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
        """Antigravity-style drifting micro-particle constellation: list of (x, y, size_in, hex, alpha)."""
        for idx, (dx, dy, dsz, col, alpha) in enumerate(dots):
            self.add_oval(dx, dy, dsz, dsz, fill=col, fill_alpha=alpha, name=f"Particle {idx+1}")

    def add_clover_placeholder(self, x, y, w, h, *, fill="E8EEF5", gradient=None, label="", label_color="54606E"):
        r = min(w, h) * 0.56
        dx = w - r
        dy = h - r
        self.add_oval(x, y, r, r, fill=fill, gradient=gradient, name="Clover TL")
        self.add_oval(x + dx, y, r, r, fill=fill, gradient=gradient, name="Clover TR")
        self.add_oval(x, y + dy, r, r, fill=fill, gradient=gradient, name="Clover BL")
        self.add_oval(x + dx, y + dy, r, r, fill=fill, gradient=gradient, name="Clover BR")
        if label:
            self.add_text(x, y, w, h, label, size=11, color=label_color, bold=False, align="ctr", valign="ctr")

    def add_text(
        self, x, y, w, h, text, *,
        size=14, color="1F242A", bold=False, align="l", valign="t",
        line_spacing=1.24, space_after=0, font="Helvetica Neue", ea_font="PingFang SC",
        fill=None, fill_alpha=None, gradient=None, radius=None,
        line_color=None, line_pt=1.0, pad_lr=0.04, pad_tb=0.02, name="Text"
    ):
        sid = self._id()
        if radius is not None:
            prst = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {min(50000, max(0, int(radius)))}"/></a:avLst></a:prstGeom>'
        else:
            prst = '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'

        paragraphs = text.split("\n") if isinstance(text, str) else text
        p_xmls = []
        for para in paragraphs:
            if isinstance(para, dict):
                txt = para["text"]
                p_size = para.get("size", size)
                p_color = para.get("color", color)
                p_bold = para.get("bold", bold)
                p_align = para.get("align", align)
                p_after = para.get("space_after", space_after)
                p_ls = para.get("line_spacing", line_spacing)
            else:
                txt, p_size, p_color, p_bold, p_align, p_after, p_ls = (
                    para, size, color, bold, align, space_after, line_spacing
                )
            sz_val = int(p_size * 100)
            b_attr = ' b="1"' if p_bold else ""
            spc_pct = int(p_ls * 100000)
            spc_aft = f'<a:spcAft><a:spcPts val="{int(p_after * 100)}"/></a:spcAft>' if p_after else ""
            p_xmls.append(
                f'<a:p>'
                f'<a:pPr algn="{p_align}"><a:lnSpc><a:spcPct val="{spc_pct}"/></a:lnSpc>{spc_aft}</a:pPr>'
                f'<a:r>'
                f'<a:rPr lang="zh-CN" altLang="en-US" sz="{sz_val}"{b_attr} dirty="0">'
                f'<a:solidFill><a:srgbClr val="{p_color}"/></a:solidFill>'
                f'<a:latin typeface="{escape(font)}"/>'
                f'<a:ea typeface="{escape(ea_font)}"/>'
                f'</a:rPr>'
                f'<a:t>{escape(txt)}</a:t>'
                f'</a:r>'
                f'</a:p>'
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

    def add_pill(self, x, y, w, h, label, *, fill="F8F9FA", gradient=None, color="1F242A", size=10.5, bold=False, line_color=None, fill_alpha=None):
        self.add_text(
            x, y, w, h, label,
            size=size, color=color, bold=bold, align="ctr", valign="ctr",
            fill=fill, fill_alpha=fill_alpha, gradient=gradient,
            line_color=line_color, line_pt=0.75, radius=50000,
            pad_lr=0.06, pad_tb=0.01, name=f"Pill: {label}"
        )

    def add_action_arrow(self, x, y, size=0.38, *, fill="1A73E8", color="FFFFFF"):
        """Signature Antigravity circular blue arrow button."""
        self.add_oval(x, y, size, size, fill=fill, name="Action Circle")
        self.add_text(x, y, size, size, "→", size=14, color=color, bold=True, align="ctr", valign="ctr", pad_lr=0, pad_tb=0)

    def add_table(self, x, y, w, h, col_widths, rows, *, highlight_col=None):
        sid = self._id()
        grid_cols = "".join(f'<a:gridCol w="{in_emu(cw)}"/>' for cw in col_widths)
        row_h = in_emu(h / len(rows))
        tr_xmls = []
        for r_idx, row in enumerate(rows):
            is_header = r_idx == 0
            tcs = []
            for c_idx, cell_text in enumerate(row):
                if is_header:
                    bg = "1A73E8" if c_idx == highlight_col else "F8F9FA"
                    fg = "FFFFFF" if c_idx == highlight_col else "1F242A"
                    is_bold = True
                    sz = 1200
                else:
                    if c_idx == highlight_col:
                        bg = "F4F9FF"
                        fg = "1F242A"
                        is_bold = True
                    else:
                        bg = "FFFFFF" if r_idx % 2 == 1 else "FAFBFD"
                        fg = "1F242A" if c_idx == 0 else "4A5568"
                        is_bold = c_idx == 0
                    sz = 1150

                b_attr = ' b="1"' if is_bold else ""
                algn = "l" if c_idx == 0 else "ctr"
                bdr_color = "DCEBFC" if c_idx == highlight_col else "ECEFF3"
                tc = (
                    f'<a:tc>'
                    f'<a:txBody><a:bodyPr/><a:lstStyle/>'
                    f'<a:p><a:pPr algn="{algn}"/>'
                    f'<a:r><a:rPr lang="zh-CN" sz="{sz}"{b_attr} dirty="0">'
                    f'<a:solidFill><a:srgbClr val="{fg}"/></a:solidFill>'
                    f'<a:latin typeface="Helvetica Neue"/><a:ea typeface="PingFang SC"/>'
                    f'</a:rPr><a:t>{escape(cell_text)}</a:t></a:r>'
                    f'</a:p></a:txBody>'
                    f'<a:tcPr marL="114300" marR="114300" marT="68580" marB="68580" anchor="ctr">'
                    f'<a:lnL w="0"><a:noFill/></a:lnL>'
                    f'<a:lnR w="0"><a:noFill/></a:lnR>'
                    f'<a:lnT w="6350"><a:solidFill><a:srgbClr val="{bdr_color}"/></a:solidFill></a:lnT>'
                    f'<a:lnB w="9525"><a:solidFill><a:srgbClr val="{bdr_color}"/></a:solidFill></a:lnB>'
                    f'<a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>'
                    f'</a:tcPr></a:tc>'
                )
                tcs.append(tc)
            tr_xmls.append(f'<a:tr h="{row_h}">{"".join(tcs)}</a:tr>')

        xml = (
            f'<p:graphicFrame>'
            f'<p:nvGraphicFramePr><p:cNvPr id="{sid}" name="Comparison Table"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{in_emu(x)}" y="{in_emu(y)}"/><a:ext cx="{in_emu(w)}" cy="{in_emu(h)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid_cols}</a:tblGrid>{"".join(tr_xmls)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )
        self.shapes.append(xml)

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

# ==================== Design Tokens ====================
BG_HERO_SKY = (90, [(0, "E2F1FF"), (38, "ECF6FF"), (75, "F7FBFF"), (100, "FFFFFF")])
BG_CLOSING_SKY = (90, [(0, "E5F3FF"), (45, "F1F8FF"), (100, "FFFFFF")])

GRAY_SURFACE = "F8F9FA"

HOVER_MINT_SKY = (135, [(0, "FFFCF2"), (48, "EBF6F0"), (100, "E2F1FF")])
HOVER_LAVENDER = (145, [(0, "F1F3FF"), (50, "E1E6FF"), (100, "D2DCFF")])
DEEP_SAPPHIRE = (135, [(0, "081332"), (52, "102B8A"), (100, "1B52E6")])

SKY_ACCENT_GRAD = (0, [(0, "1A73E8"), (55, "4285F4"), (100, "67B7FF")])
SPARKLE_4C = (135, [(0, "4285F4"), (42, "34A853"), (72, "FBBC04"), (100, "EA4335")])
SPARKLE_SKY = (135, [(0, "5BB2FF"), (50, "1A73E8"), (100, "5B6DF8")])

# Ethereal Antigravity-style micro-stardust constellations
COVER_STARDUST = [
    (9.40, 0.72, 0.055, "5CA6FA", 55), (10.12, 0.58, 0.04, "8CC3FF", 45),
    (11.35, 0.65, 0.06, "4285F4", 40), (12.18, 0.92, 0.045, "7CC4FA", 55),
    (9.78, 1.48, 0.04, "4285F4", 35),  (12.42, 1.75, 0.065, "67B7FF", 50),
    (10.05, 2.55, 0.05, "7CC4FA", 45), (11.95, 2.68, 0.045, "4285F4", 42),
    (12.55, 2.95, 0.04, "8CC3FF", 35), (9.22, 3.18, 0.055, "67B7FF", 40),
    (10.65, 3.45, 0.04, "4285F4", 30), (11.52, 3.68, 0.06, "7CC4FA", 48),
    (12.28, 3.92, 0.045, "5CA6FA", 38), (8.85, 1.05, 0.035, "8CC3FF", 35),
    (10.95, 0.95, 0.035, "4285F4", 30), (11.75, 1.38, 0.05, "5CA6FA", 45),
]

SECTION_STARDUST = [
    (9.20, 0.85, 0.05, "5CA6FA", 45), (10.35, 0.68, 0.04, "8CC3FF", 40),
    (11.40, 0.92, 0.06, "4285F4", 38), (12.25, 1.35, 0.045, "7CC4FA", 50),
    (9.85, 1.75, 0.04, "4285F4", 32), (11.95, 2.25, 0.055, "67B7FF", 45),
    (10.55, 2.85, 0.045, "8CC3FF", 36), (12.40, 3.10, 0.04, "4285F4", 30),
    (9.45, 3.35, 0.05, "7CC4FA", 38), (11.20, 3.72, 0.045, "5CA6FA", 42),
]

CLOSING_STARDUST = [
    (2.35, 1.12, 0.05, "5CA6FA", 42), (3.40, 0.82, 0.04, "8CC3FF", 38),
    (4.65, 1.35, 0.045, "4285F4", 32), (8.45, 1.08, 0.055, "7CC4FA", 45),
    (9.65, 0.78, 0.04, "5CA6FA", 40), (10.85, 1.28, 0.05, "4285F4", 38),
    (2.85, 2.45, 0.045, "7CC4FA", 35), (10.35, 2.38, 0.045, "67B7FF", 36),
    (3.65, 3.85, 0.04, "8CC3FF", 32), (9.55, 3.92, 0.05, "5CA6FA", 35),
    (5.25, 0.95, 0.035, "4285F4", 28), (7.85, 1.48, 0.035, "7CC4FA", 34),
]

def add_white_content_chrome(s, breadcrumb, title, subtitle, page_num, total=12):
    s.bg_solid("FFFFFF")
    s.add_text(0.76, 0.36, 9.8, 0.28, breadcrumb, size=10.5, color="1E5BB8", bold=False)
    s.add_text(0.76, 0.70, 11.4, 0.56, title, size=27, color="1F242A", bold=False)
    if subtitle:
        s.add_text(0.76, 1.28, 11.0, 0.34, subtitle, size=12.5, color="5F6368")
    # Ultra-clean editorial footer
    s.add_rect(0.76, 6.92, 11.81, 0.01, fill="E8EAED")
    s.add_text(0.76, 7.00, 6.0, 0.24, "Presentation Title  ·  2026 Editorial Deck", size=9.5, color="80868B", valign="ctr")
    s.add_text(11.3, 7.00, 1.27, 0.24, f"{page_num:02d} / {total:02d}", size=9.5, color="80868B", align="r", valign="ctr")

# ==================== Build All 12 Ethereal Minimalist Slides ====================
def build_slides():
    slides = []

    # ---------- SLIDE 1: Hero Cover (Ice-Sky + Antigravity Stardust + 1 Jewel Sparkle) ----------
    s1 = SlideBuilder()
    s1.bg_gradient(*BG_HERO_SKY)
    # Ethereal Antigravity micro-stardust drifting in top-right sky
    s1.add_stardust(COVER_STARDUST)
    # ONE restrained, jewel-like Gemini sparkle + tiny companion glint
    s1.add_sparkle(10.85, 1.45, 0.88, gradient=SPARKLE_SKY, name="Primary Jewel Sparkle")
    s1.add_sparkle(11.88, 1.18, 0.22, fill="67B7FF", fill_alpha=70, name="Mini Glint")

    s1.add_text(0.92, 1.12, 8.2, 0.32, "Home   ›   Category   ›   2026 Annual Presentation", size=11.5, color="1E5BB8")
    s1.add_text(
        0.92, 1.66, 8.8, 1.72,
        "演示文稿主标题\nModern Editorial Deck",
        size=48, color="1F242A", bold=False, line_spacing=1.14
    )
    s1.add_text(0.92, 3.74, 1.78, 0.62, "2026 年 12 月\n12 页通用母版", size=11.5, color="54606E", line_spacing=1.45)
    s1.add_text(
        2.85, 3.72, 7.4, 0.86,
        "以极简清爽的冰蓝渐白画布、星尘微粒与克制的柔灰/淡彩卡片，打造清晰通透的现代汇报体验。",
        size=15, color="2B333C", line_spacing=1.48
    )
    # Antigravity-inspired clean bottom white bar floating gently with soft sky rim
    s1.add_rect(0.92, 5.14, 11.49, 1.06, fill="FFFFFF", line_color="DCE8F5", line_pt=1.0, radius=24000, shadow=True)
    s1.add_text(1.28, 5.36, 4.6, 0.32, "汇报人姓名 · Your Name", size=13, color="1F242A", bold=True)
    s1.add_text(1.28, 5.68, 5.0, 0.28, "Department / Team  ·  Organization", size=11, color="5F6368")
    s1.add_pill(7.32, 5.47, 1.38, 0.38, "Strategy", fill=GRAY_SURFACE, color="1F242A", size=10)
    s1.add_pill(8.82, 5.47, 1.38, 0.38, "Product", fill=GRAY_SURFACE, color="1F242A", size=10)
    s1.add_pill(10.32, 5.47, 1.34, 0.38, "2026", fill=GRAY_SURFACE, color="1F242A", size=10)
    s1.add_action_arrow(11.82, 5.47, 0.38)
    slides.append(s1)

    # ---------- SLIDE 2: Agenda (Pure White + #F8F9FA + Mint Highlight, zero extra icons) ----------
    s2 = SlideBuilder()
    add_white_content_chrome(s2, "Home  ›  Agenda  ›  议程目录", "本次汇报核心议程", "纯白画布 + 无边框柔灰块（#F8F9FA），用薄荷天蓝渐变静态高亮当前重点章节", 2)
    s2.add_rect(0.76, 1.88, 3.62, 4.76, fill=GRAY_SURFACE, radius=9500)
    s2.add_rect(1.08, 2.24, 0.42, 0.055, gradient=SKY_ACCENT_GRAD, radius=50000)
    s2.add_text(1.08, 2.58, 2.98, 0.88, "清晰聚焦的\n四段式叙事", size=22, color="1F242A", bold=False, line_spacing=1.28)
    s2.add_text(1.08, 3.66, 2.98, 1.65, "克制使用淡彩渐变作为「聚焦色」，只高亮最关键的 1 个模块，其余保持安静的 #F8F9FA 柔灰，画面呼吸感十足。", size=12.5, color="5F6368", line_spacing=1.55)
    s2.add_pill(1.08, 6.00, 1.48, 0.36, "04 个核心章节", fill="FFFFFF", color="1F242A", size=10)

    agenda = [
        ("01", True,  "背景洞察与核心机会", "行业趋势变化、关键痛点拆解与破局方向（当前聚焦）"),
        ("02", False, "核心方案与能力亮点", "产品与服务的关键升级路径、交互体验与价值闭环"),
        ("03", False, "量化成果与方案对比", "关键业务指标增长、实测基准表现与投入产出分析"),
        ("04", False, "实施计划与下步行动", "Q1–Q4 里程碑排期、资源配置与落地保障机制"),
    ]
    for idx, (num, is_focus, h, d) in enumerate(agenda):
        ry = 1.88 + idx * 1.23
        if is_focus:
            s2.add_rect(4.66, ry, 7.91, 1.05, gradient=HOVER_MINT_SKY, radius=16000)
            s2.add_pill(4.92, ry + 0.27, 0.66, 0.50, num, fill="FFFFFF", color="1A73E8", size=14.5, bold=True)
        else:
            s2.add_rect(4.66, ry, 7.91, 1.05, fill=GRAY_SURFACE, radius=16000)
            s2.add_pill(4.92, ry + 0.27, 0.66, 0.50, num, fill="FFFFFF", color="5F6368", size=14.5, bold=True)
        s2.add_text(5.80, ry + 0.18, 6.45, 0.34, h, size=16, color="1F242A", bold=True)
        s2.add_text(5.80, ry + 0.55, 6.45, 0.34, d, size=12, color="5F6368")
    slides.append(s2)

    # ---------- SLIDE 3: Section Divider (Ice-Sky + Ethereal Stardust only, no extra star) ----------
    s3 = SlideBuilder()
    s3.bg_gradient(*BG_HERO_SKY)
    s3.add_stardust(SECTION_STARDUST)

    s3.add_text(0.92, 1.38, 5.0, 0.30, "Home   ›   Section 01   ›   战略背景", size=11, color="1E5BB8")
    s3.add_text(0.88, 1.84, 2.8, 1.26, "01", size=82, color="1A73E8", bold=False)
    s3.add_text(0.92, 3.26, 9.2, 0.88, "背景洞察与核心愿景", size=42, color="1F242A", bold=False)
    s3.add_text(0.92, 4.24, 8.4, 0.72, "用一句简洁有力的话概括本章节的核心观点，引导听众进入接下来的数据与案例展开。", size=15, color="54606E", line_spacing=1.5)
    s3.add_pill(0.92, 5.18, 1.52, 0.40, "Market Trends", fill="FFFFFF", color="1F242A", size=10.5)
    s3.add_pill(2.58, 5.18, 1.54, 0.40, "User Insights", fill="FFFFFF", color="1F242A", size=10.5)
    s3.add_pill(4.26, 5.18, 1.48, 0.40, "Key Goals", fill="FFFFFF", color="1F242A", size=10.5)
    s3.add_rect(0.92, 6.08, 11.49, 0.03, fill="D6E5F5", radius=50000)
    s3.add_rect(0.92, 6.08, 2.87, 0.03, gradient=SKY_ACCENT_GRAD, radius=50000)
    s3.add_text(0.92, 6.92, 5.5, 0.24, "Presentation Title  ·  2026 Editorial Deck", size=9.5, color="6E7B8A", valign="ctr")
    s3.add_text(11.1, 6.92, 1.31, 0.24, "03 / 12", size=9.5, color="6E7B8A", align="r", valign="ctr")
    slides.append(s3)

    # ---------- SLIDE 4: Clean 3-Card Showcase (Unified Rounded Visual Frames, No Clover / No Extra Stars) ----------
    s4 = SlideBuilder()
    add_white_content_chrome(s4, "Home  ›  Featured Pillars  ›  核心支柱", "三大核心方向与前沿落地案例", "左右静谧柔灰 #F8F9FA + 中间薰衣草渐变聚焦，上方为极简圆角配图占位区", 4)
    cw = 3.74
    gap = 0.295

    # Card 1: Quiet Gray + Clean Rounded Image Frame
    c1x = 0.76
    s4.add_rect(c1x, 1.88, cw, 4.78, fill=GRAY_SURFACE, radius=9500)
    s4.add_rect(c1x + 0.30, 2.18, cw - 0.60, 1.86, fill="EEF3F8", radius=16000)
    s4.add_text(c1x + 0.30, 2.18, cw - 0.60, 1.86, "配图 / 图形占位区", size=11.5, color="6E7B8A", align="ctr", valign="ctr")
    s4.add_text(c1x + 0.30, 4.30, cw - 0.60, 0.28, "Research & Insights", size=11, color="1F242A", bold=True)
    s4.add_text(c1x + 0.30, 4.62, cw - 0.60, 1.05, "面向长期探索与方法验证的专项研究计划", size=16.5, color="1F242A", bold=False, line_spacing=1.34)
    s4.add_text(c1x + 0.30, 6.08, cw - 0.60, 0.32, "核心成效  ·  周期缩短 48%", size=11, color="5F6368", bold=True)

    # Card 2: HIGHLIGHTED Lavender-Periwinkle Hover + Clean Floating White Frame (no star!)
    c2x = 0.76 + (cw + gap)
    s4.add_rect(c2x, 1.88, cw, 4.78, gradient=HOVER_LAVENDER, radius=9500)
    s4.add_rect(c2x + 0.30, 2.18, cw - 0.60, 1.86, fill="FFFFFF", fill_alpha=82, radius=16000)
    s4.add_text(c2x + 0.30, 2.66, cw - 0.60, 0.56, "02", size=34, color="1A73E8", bold=False, align="ctr", valign="ctr")
    s4.add_text(c2x + 0.30, 3.28, cw - 0.60, 0.36, "核心重点推荐 · 配图占位区", size=11, color="174EA6", bold=True, align="ctr")
    s4.add_text(c2x + 0.30, 4.30, cw - 0.60, 0.28, "Core Strategy  ·  重点聚焦", size=11, color="174EA6", bold=True)
    s4.add_text(c2x + 0.30, 4.62, cw - 0.60, 1.05, "以端到端体验升级重构核心业务工作流", size=16.5, color="1F242A", bold=False, line_spacing=1.34)
    s4.add_text(c2x + 0.30, 6.08, cw - 0.60, 0.32, "实测准确率  96.8%  ·  留存 +2.4×", size=11, color="174EA6", bold=True)

    # Card 3: Quiet Gray + Clean Deep Sapphire Editorial Visual Card (no star!)
    c3x = 0.76 + 2 * (cw + gap)
    s4.add_rect(c3x, 1.88, cw, 4.78, fill=GRAY_SURFACE, radius=9500)
    s4.add_rect(c3x + 0.30, 2.18, cw - 0.60, 1.86, gradient=DEEP_SAPPHIRE, radius=16000)
    s4.add_text(c3x + 0.42, 2.56, cw - 0.84, 0.26, "2026 Flagship", size=10, color="C4D7FF", align="ctr")
    s4.add_text(c3x + 0.42, 2.86, cw - 0.84, 0.72, "Next-Gen\nExperience", size=18, color="FFFFFF", bold=False, align="ctr", line_spacing=1.22)
    s4.add_text(c3x + 0.30, 4.30, cw - 0.60, 0.28, "Product Launch", size=11, color="1F242A", bold=True)
    s4.add_text(c3x + 0.30, 4.62, cw - 0.60, 1.05, "推动实时交互与跨端协作体验迈向全新高度", size=16.5, color="1F242A", bold=False, line_spacing=1.34)
    s4.add_text(c3x + 0.30, 6.08, cw - 0.60, 0.32, "响应延迟 < 0.8s  ·  全端覆盖", size=11, color="5F6368", bold=True)
    slides.append(s4)

    # ---------- SLIDE 5: KPI Metrics (Clean Pure Typography Hero, No Doodle Bars!) ----------
    s5 = SlideBuilder()
    add_white_content_chrome(s5, "Home  ›  Key Metrics  ›  核心指标", "上线 90 天核心业务指标全面跃升", "薄荷天蓝与薰衣草淡彩突出核心成果，柔灰卡承载辅助指标，极简纯粹无多余装饰", 5)
    s5.add_rect(0.76, 1.88, 4.50, 4.76, gradient=HOVER_MINT_SKY, radius=9500)
    s5.add_pill(1.08, 2.22, 1.56, 0.34, "核心增长指标", fill="FFFFFF", color="1F242A", size=10)
    s5.add_text(1.08, 2.98, 3.85, 1.25, "3.8×", size=66, color="1F242A", bold=False)
    s5.add_text(1.08, 4.34, 3.85, 0.42, "高频任务综合交付效率提升", size=16.5, color="1F242A", bold=True)
    s5.add_text(1.08, 4.86, 3.80, 1.20, "对比传统人工流程，覆盖研发、运营与研究三大核心团队的真实业务数据统计。", size=12.5, color="4A5568", line_spacing=1.52)

    s5.add_rect(5.54, 1.88, 3.37, 2.24, fill=GRAY_SURFACE, radius=11000)
    s5.add_pill(5.82, 2.16, 1.18, 0.30, "▲ +14.2%", fill="FFFFFF", color="137333", size=10, bold=True)
    s5.add_text(5.82, 2.58, 2.82, 0.76, "99.4%", size=38, color="1F242A", bold=False)
    s5.add_text(5.82, 3.40, 2.82, 0.54, "系统可用性与 SLA 达标率\n全年零 P0 级故障", size=11.5, color="5F6368", line_spacing=1.38)

    s5.add_rect(9.20, 1.88, 3.37, 2.24, fill=GRAY_SURFACE, radius=11000)
    s5.add_pill(9.48, 2.16, 1.22, 0.30, "▼ 成本下降", fill="FFFFFF", color="1A73E8", size=10, bold=True)
    s5.add_text(9.48, 2.58, 2.82, 0.76, "-62%", size=38, color="1F242A", bold=False)
    s5.add_text(9.48, 3.40, 2.82, 0.54, "单次业务处理综合成本\n通过流程自动化与缓存优化", size=11.5, color="5F6368", line_spacing=1.38)

    s5.add_rect(5.54, 4.40, 7.03, 2.24, gradient=HOVER_LAVENDER, radius=11000)
    s5.add_text(5.88, 4.68, 2.55, 0.88, "1.2M+", size=44, color="174EA6", bold=False)
    s5.add_pill(5.88, 5.72, 1.72, 0.32, "月活专业用户 MAU", fill="FFFFFF", color="1F242A", size=10)
    s5.add_rect(8.62, 4.76, 0.012, 1.48, fill="C5D2F5")
    s5.add_text(8.92, 4.76, 3.35, 0.36, "留存与口碑同步创新高", size=15, color="1F242A", bold=True)
    s5.add_text(8.92, 5.18, 3.35, 1.15, "• 30 日核心功能留存率达到 74%\n• 净推荐值 NPS 提升至 +61\n• 企业团队周均使用量环比增长 2.4×", size=12, color="3B4656", line_spacing=1.52)
    slides.append(s5)

    # ---------- SLIDE 6: Solution Showcase (Antigravity Luminous Card + Active Step) ----------
    s6 = SlideBuilder()
    add_white_content_chrome(s6, "Home  ›  Showcase  ›  方案展示", "以清晰与效率为核心的工作区体验", "左侧薄荷高亮聚焦特性、柔灰展示补充说明；右侧融入 Antigravity 风格星尘与蓝晕交互卡片", 6)
    steps = [
        ("01", True,  "信息结构一眼直达", "将最关键的数据与上下文自然串联，减少跨页面查找与切换成本。"),
        ("02", False, "实时可视化交互预览", "关键结果以模块化卡片即时呈现，支持直观微调参数与筛选维度。"),
        ("03", False, "多端协同与一键分享", "无缝兼容桌面与移动办公场景，快速导出标准报告或同步团队。"),
    ]
    for idx, (num, active, tf, df) in enumerate(steps):
        fy = 1.90 + idx * 1.42
        if active:
            s6.add_rect(0.76, fy, 5.56, 1.24, gradient=HOVER_MINT_SKY, radius=15000)
        else:
            s6.add_rect(0.76, fy, 5.56, 1.24, fill=GRAY_SURFACE, radius=15000)
        s6.add_pill(1.00, fy + 0.38, 0.56, 0.44, num, fill="FFFFFF", color="1A73E8" if active else "5F6368", size=12.5, bold=True)
        s6.add_text(1.74, fy + 0.20, 4.35, 0.32, tf, size=15.5, color="1F242A", bold=True)
        s6.add_text(1.74, fy + 0.56, 4.35, 0.56, df, size=11.8, color="4A5568", line_spacing=1.42)

    s6.add_pill(0.76, 6.24, 1.44, 0.38, "Overview", fill=GRAY_SURFACE, color="1F242A", size=10)
    s6.add_pill(2.32, 6.24, 1.50, 0.38, "Highlights", fill=GRAY_SURFACE, color="1F242A", size=10)
    s6.add_pill(3.94, 6.24, 1.50, 0.38, "Case Study", fill=GRAY_SURFACE, color="1F242A", size=10)

    # Right Antigravity-inspired Ethereal Showcase Frame (Sky wash + stardust + crisp white card + blue arrow!)
    s6.add_rect(6.62, 1.90, 5.95, 4.74, gradient=(180, [(0, "E8F4FF"), (55, "F5FAFF"), (100, "FFFFFF")]), line_color="DCE8F5", line_pt=0.75, radius=10000)
    s6.add_stardust([
        (7.10, 2.25, 0.045, "5CA6FA", 50), (8.25, 2.15, 0.04, "8CC3FF", 45),
        (9.65, 2.28, 0.05, "4285F4", 40),  (11.45, 2.18, 0.045, "67B7FF", 50),
        (12.10, 2.55, 0.04, "4285F4", 38), (7.45, 2.68, 0.035, "7CC4FA", 42),
        (10.65, 2.62, 0.04, "8CC3FF", 40), (8.95, 2.52, 0.035, "5CA6FA", 35),
    ])
    # Soft blue wave-halo peeking behind the floating white preview card (exact Antigravity detail!)
    s6.add_rect(7.12, 2.94, 4.95, 0.56, fill="B8DAFF", fill_alpha=55, radius=32000)
    # Floating pure white double-rimmed Antigravity card
    s6.add_rect(6.96, 3.06, 5.27, 2.86, fill="FFFFFF", line_color="D5E3F3", line_pt=1.25, radius=16000, shadow=True)
    s6.add_text(7.28, 3.30, 4.65, 0.36, "产品界面 / 交互方案展示区", size=15.5, color="1F242A", bold=True)
    s6.add_text(7.28, 3.74, 4.65, 0.85, "这里还原了 Antigravity 标志性的星尘微粒 + 柔蓝光晕 + 悬浮纯白卡片，你也可以直接拖入真实产品截图替换。", size=12, color="54606E", line_spacing=1.52)
    # Bottom toolbar inside the white card (sparkle + label + blue circular arrow!)
    s6.add_rect(7.28, 4.92, 4.65, 0.01, fill="ECEFF3")
    s6.add_sparkle(7.30, 5.22, 0.24, gradient=SPARKLE_4C)
    s6.add_text(7.64, 5.18, 2.8, 0.32, "Interactive Preview  ·  High", size=11.5, color="4A5568", valign="ctr")
    s6.add_action_arrow(11.46, 5.15, 0.40)
    s6.add_text(6.96, 6.14, 5.27, 0.28, "可替换为产品截图、原型预览或核心数据视图", size=10, color="7A8694", align="ctr")
    slides.append(s6)

    # ---------- SLIDE 7: Native Editable Comparison Table ----------
    s7 = SlideBuilder()
    add_white_content_chrome(s7, "Home  ›  Comparison  ›  方案对比", "多维度能力与投入产出对比", "原生可编辑 PowerPoint 表格，柔灰基准列 + 薰衣草蓝高亮推荐列 + 底部薄荷渐变结论条", 7)
    rows = [
        ["评估维度", "方案 A（现状）", "方案 B（行业基准）", "推荐方案  ↗"],
        ["核心场景覆盖度", "仅覆盖单一基础环节", "覆盖主要常规场景", "端到端全链路打通"],
        ["部署与上线周期", "4 – 6 周", "2 – 3 周", "3 天快速上线"],
        ["综合质量评分（实测）", "78.5%", "86.2%", "96.8%（显著领先）"],
        ["月度综合成本", "高（人力密集）", "中（固定席位费）", "低（弹性按量 -62%）"],
    ]
    s7.add_table(0.76, 1.92, 11.81, 3.70, [2.75, 2.94, 2.94, 3.18], rows, highlight_col=3)
    s7.add_rect(0.76, 5.92, 11.81, 0.74, gradient=HOVER_MINT_SKY, radius=18000)
    s7.add_pill(1.00, 6.10, 0.92, 0.38, "结论", fill="FFFFFF", color="1A73E8", size=10.5, bold=True)
    s7.add_text(2.10, 6.07, 9.5, 0.44, "推荐方案在质量提升 +10.6 个百分点的同时，将交付周期缩短 80% 以上，具备最优投入产出比。", size=13, color="1F242A", bold=True, valign="ctr")
    s7.add_action_arrow(11.96, 6.10, 0.38)
    slides.append(s7)

    # ---------- SLIDE 8: Visual Benchmark Bar Chart ----------
    s8 = SlideBuilder()
    add_white_content_chrome(s8, "Home  ›  Benchmark  ›  数据对比", "五大核心维度实测表现全面领先", "左侧柔和灰卡呈现清爽柱状对比，右侧薰衣草蓝卡用极简竖条引导阅读重点", 8)
    s8.add_rect(0.76, 1.88, 7.58, 4.76, fill=GRAY_SURFACE, radius=9500)
    s8.add_text(1.08, 2.18, 4.6, 0.34, "综合任务完成质量评分（满分 100）", size=14.5, color="1F242A", bold=True)
    bars = [
        ("核心业务维度 A", 94, SKY_ACCENT_GRAD, None),
        ("核心业务维度 B", 91, None, "1A73E8"),
        ("核心业务维度 C", 88, None, "4285F4"),
        ("核心业务维度 D", 85, None, "6BA5FA"),
        ("核心业务维度 E", 82, None, "96C2FC"),
    ]
    bar_max_w = 4.58
    for idx, (label, val, grad, solid) in enumerate(bars):
        by = 2.78 + idx * 0.74
        s8.add_text(1.08, by, 1.72, 0.38, label, size=12, color="3C4043", bold=True, valign="ctr")
        s8.add_rect(2.88, by + 0.06, bar_max_w, 0.26, fill="FFFFFF", radius=50000)
        s8.add_rect(2.88, by + 0.06, bar_max_w * (val / 100.0), 0.26, fill=solid, gradient=grad, radius=50000)
        s8.add_text(7.58, by, 0.54, 0.38, f"{val}", size=13.5, color="1F242A", bold=True, align="r", valign="ctr")

    s8.add_rect(8.62, 1.88, 3.95, 4.76, gradient=HOVER_LAVENDER, radius=9500)
    s8.add_pill(8.92, 2.20, 1.32, 0.32, "关键洞察", fill="FFFFFF", color="174EA6", size=10, bold=True)
    insights = [
        ("1A73E8", "头部维度优势显著", "在复杂决策与高价值场景中领先次优方案 +8.4 分。"),
        ("4285F4", "规模扩展稳定可控", "面对 10 倍数据量级增长，核心指标仍保持 91% 以上表现。"),
        ("6BA5FA", "响应体验流畅轻快", "95 分位响应时间稳定在 0.8 秒内，适合高频日常使用。"),
    ]
    for idx, (barc, it, idsc) in enumerate(insights):
        iy = 2.78 + idx * 1.24
        s8.add_rect(8.92, iy + 0.04, 0.055, 0.84, fill=barc, radius=50000)
        s8.add_text(9.10, iy, 3.18, 0.32, it, size=14, color="1F242A", bold=True)
        s8.add_text(9.10, iy + 0.34, 3.18, 0.72, idsc, size=11.5, color="3B4656", line_spacing=1.48)
    slides.append(s8)

    # ---------- SLIDE 9: 4-Phase Roadmap ----------
    s9 = SlideBuilder()
    add_white_content_chrome(s9, "Home  ›  Roadmap  ›  实施路线图", "2026 年度四阶段演进规划", "4 张无边框柔灰阶段卡，当前进行中的 Q2 卡片采用薄荷天蓝渐变自然聚焦", 9)
    s9.add_rect(1.18, 2.42, 10.95, 0.05, fill="E8EAED", radius=50000)
    s9.add_rect(1.18, 2.42, 4.85, 0.05, gradient=SKY_ACCENT_GRAD, radius=50000)
    phases = [
        ("Q1", False, "174EA6", "已完成", "E6F4EA", "137333", "调研与方案验证", "• 完成核心场景调研\n• 明确关键评估指标\n• 跑通最小可行闭环"),
        ("Q2", True,  "1A73E8", "进行中", "FFFFFF", "1A73E8", "试点上线与打磨", "• 覆盖 3 个种子团队\n• 打通核心数据接入\n• 建立周度迭代机制"),
        ("Q3", False, "9AA0A6", "规划中", "FFFFFF", "5F6368", "规模化能力扩展", "• 开放多端协同体验\n• 完善权限与治理体系\n• 综合成本再降 30%"),
        ("Q4", False, "BDC1C6", "目标",   "FFFFFF", "5F6368", "全面推广与复盘", "• 沉淀标准最佳实践\n• 形成自动化闭环\n• 完成年度 ROI 复盘"),
    ]
    pw = 2.76
    pgap = 0.256
    for idx, (q, is_active, col, status, sbg, sfg, pt, bullets) in enumerate(phases):
        px = 0.76 + idx * (pw + pgap)
        s9.add_oval(px + pw / 2 - 0.30, 2.14, 0.60, 0.60, fill=col, line_color="FFFFFF", line_pt=3.0)
        s9.add_text(px + pw / 2 - 0.30, 2.14, 0.60, 0.60, q, size=13.5, color="FFFFFF", bold=True, align="ctr", valign="ctr")
        if is_active:
            s9.add_rect(px, 3.04, pw, 3.58, gradient=HOVER_MINT_SKY, radius=10000)
        else:
            s9.add_rect(px, 3.04, pw, 3.58, fill=GRAY_SURFACE, radius=10000)
        s9.add_pill(px + 0.22, 3.28, 0.90, 0.28, status, fill=sbg, color=sfg, size=9.5, bold=True)
        s9.add_text(px + 0.22, 3.70, pw - 0.44, 0.38, pt, size=15.5, color="1F242A", bold=True)
        s9.add_rect(px + 0.22, 4.16, pw - 0.44, 0.01, fill="DCE6F0" if is_active else "E8EAED")
        s9.add_text(px + 0.22, 4.32, pw - 0.44, 2.05, bullets, size=11.8, color="4A5568", line_spacing=1.65)
    slides.append(s9)

    # ---------- SLIDE 10: General 4-Stage Workflow ----------
    s10 = SlideBuilder()
    add_white_content_chrome(s10, "Home  ›  Workflow  ›  流程与架构", "端到端业务流程与系统架构全景", "通用四段式流程版式，柔灰模块 + 薰衣草淡彩高亮核心环节，适配各类汇报", 10)
    nodes = [
        ("STEP 01", "需求与数据输入", "多渠道业务信号采集\n结构化与非结构化素材接入", False),
        ("STEP 02", "清洗与上下文整合", "规则校验 · 知识关联\n权限隔离与优先级排序", False),
        ("STEP 03", "核心处理与决策", "关键逻辑计算 · 策略匹配\n质量校验与最优方案生成", True),
        ("STEP 04", "多端交付与反馈", "结果呈现 · 自动通知\n指标回流与持续迭代优化", False),
    ]
    nw = 2.64
    ngap = 0.415
    for idx, (tag, nt, nd, is_core) in enumerate(nodes):
        nx = 0.76 + idx * (nw + ngap)
        if is_core:
            s10.add_rect(nx, 2.04, nw, 3.16, gradient=HOVER_LAVENDER, radius=10500)
            s10.add_pill(nx + 0.22, 2.26, 1.08, 0.28, tag, fill="FFFFFF", color="174EA6", size=9, bold=True)
            s10.add_text(nx + 0.22, 2.80, nw - 0.44, 0.42, nt, size=16, color="1F242A", bold=True)
            s10.add_text(nx + 0.22, 3.34, nw - 0.44, 1.55, nd, size=11.8, color="3B4656", line_spacing=1.55)
        else:
            s10.add_rect(nx, 2.04, nw, 3.16, fill=GRAY_SURFACE, radius=10500)
            s10.add_pill(nx + 0.22, 2.26, 1.02, 0.28, tag, fill="FFFFFF", color="5F6368", size=9, bold=True)
            s10.add_text(nx + 0.22, 2.80, nw - 0.44, 0.42, nt, size=16, color="1F242A", bold=True)
            s10.add_text(nx + 0.22, 3.34, nw - 0.44, 1.55, nd, size=11.8, color="5F6368", line_spacing=1.55)
        if idx < 3:
            s10.add_text(nx + nw, 3.40, ngap, 0.44, "→", size=20, color="80868B", bold=False, align="ctr", valign="ctr")

    s10.add_rect(0.76, 5.56, 11.81, 1.04, fill=GRAY_SURFACE, radius=18000)
    infra = [
        ("1A73E8", "安全与合规保障", "端到端传输加密 · 细粒度权限管控与审计"),
        ("137333", "可观测与质量监控", "全链路指标追踪 · 自动化回归检测机制"),
        ("5B6DF8", "高可用弹性底座", "多活容灾部署 · 智能限流与低延迟缓存"),
    ]
    for idx, (dotc, it, idsc) in enumerate(infra):
        ix = 1.04 + idx * 3.88
        s10.add_oval(ix, 5.82, 0.11, 0.11, fill=dotc)
        s10.add_text(ix + 0.18, 5.73, 3.45, 0.28, it, size=11.5, color="1F242A", bold=True)
        s10.add_text(ix + 0.18, 6.06, 3.45, 0.38, idsc, size=10.5, color="5F6368")
    slides.append(s10)

    # ---------- SLIDE 11: Spotlight Quote (Pure White + Mint-Sky Card + Corner Stardust) ----------
    s11 = SlideBuilder()
    s11.bg_solid("FFFFFF")
    s11.add_rect(1.05, 1.15, 11.23, 5.20, gradient=HOVER_MINT_SKY, radius=10000)
    s11.add_stardust([
        (1.65, 1.68, 0.045, "5CA6FA", 45), (2.15, 1.52, 0.035, "8CC3FF", 40),
        (11.35, 1.72, 0.045, "4285F4", 40), (11.72, 2.15, 0.035, "7CC4FA", 45),
        (1.82, 5.65, 0.04, "67B7FF", 38),  (11.45, 5.58, 0.045, "5CA6FA", 42),
    ])
    s11.add_text(5.86, 1.38, 1.60, 0.95, "“", size=78, color="4285F4", bold=False, align="ctr")
    s11.add_text(
        1.75, 2.46, 9.83, 2.00,
        "最好的设计不是增加元素的复杂度，\n而是让每一次沟通与决策都清晰、自然、直达重点。",
        size=29, color="1F242A", bold=False, align="ctr", valign="ctr", line_spacing=1.46
    )
    s11.add_rect(6.06, 4.74, 1.20, 0.04, gradient=SKY_ACCENT_GRAD, radius=50000)
    s11.add_text(3.0, 5.04, 7.33, 0.36, "核心金句 / 客户证言 / 章节总结", size=14, color="1F242A", bold=True, align="ctr")
    s11.add_text(3.0, 5.40, 7.33, 0.32, "Name & Title  ·  Organization", size=11.5, color="54606E", align="ctr")
    s11.add_text(11.3, 7.00, 1.27, 0.24, "11 / 12", size=9.5, color="80868B", align="r", valign="ctr")
    slides.append(s11)

    # ---------- SLIDE 12: Closing (Ice-Sky + Ethereal Stardust + 1 Jewel 4-Color Sparkle + Antigravity Pill Bar) ----------
    s12 = SlideBuilder()
    s12.bg_gradient(*BG_CLOSING_SKY)
    s12.add_stardust(CLOSING_STARDUST)
    s12.add_sparkle(6.34, 1.56, 0.65, gradient=SPARKLE_4C)
    s12.add_text(1.5, 2.52, 10.33, 0.95, "Thank You · 感谢聆听", size=46, color="1F242A", bold=False, align="ctr")
    s12.add_text(2.5, 3.60, 8.33, 0.52, "欢迎提问与交流  ·  Questions & Discussion", size=17, color="54606E", align="ctr")
    # Soft blue halo peeking behind a clean white contact bar (Antigravity signature!)
    s12.add_rect(3.08, 4.52, 7.17, 0.42, fill="B8DAFF", fill_alpha=52, radius=50000)
    s12.add_rect(2.86, 4.62, 7.61, 0.72, fill="FFFFFF", line_color="D5E3F3", line_pt=1.0, radius=50000, shadow=True)
    s12.add_text(3.26, 4.80, 2.25, 0.36, "name@company.com", size=11.5, color="1F242A", valign="ctr")
    s12.add_text(5.65, 4.80, 0.30, 0.36, "·", size=13, color="B0BAC5", align="ctr", valign="ctr")
    s12.add_text(6.05, 4.80, 1.95, 0.36, "your-website.com", size=11.5, color="1F242A", valign="ctr")
    s12.add_text(8.10, 4.80, 0.30, 0.36, "·", size=13, color="B0BAC5", align="ctr", valign="ctr")
    s12.add_text(8.46, 4.80, 1.35, 0.36, "Q&A Session", size=11.5, color="54606E", valign="ctr")
    s12.add_action_arrow(9.92, 4.78, 0.40)

    s12.add_rect(0.92, 6.62, 11.49, 0.01, fill="DCE7F2")
    s12.add_text(0.92, 6.79, 5.5, 0.24, "Presentation Title  ·  2026 Editorial Deck", size=9.5, color="6E7B8A", valign="ctr")
    s12.add_text(11.1, 6.79, 1.31, 0.24, "12 / 12", size=9.5, color="6E7B8A", align="r", valign="ctr")
    slides.append(s12)

    return slides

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
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>',
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>',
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
        f'{"".join(content_types_overrides)}'
        '</Types>'
    )
    root_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        '</Relationships>'
    )
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>Gemini &amp; Antigravity Editorial Presentation Template</dc:title>'
        '<dc:creator>Antigravity</dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">2026-12-19T14:42:00Z</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-12-19T14:42:00Z</dcterms:modified>'
        '</cp:coreProperties>'
    )
    app_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        '<Application>Microsoft Office PowerPoint</Application>'
        f'<Slides>{n_slides}</Slides>'
        '<PresentationFormat>Widescreen</PresentationFormat>'
        '</Properties>'
    )
    sld_id_lst = "".join(f'<p:sldId id="{255 + i}" r:id="rId{i + 1}"/>' for i in range(1, n_slides + 1))
    presentation_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" saveSubsetFonts="1">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        f'<p:sldIdLst>{sld_id_lst}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>'
        '<p:notesSz cx="6858000" cy="9144000"/>'
        '</p:presentation>'
    )
    pres_rels = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>']
    for i in range(1, n_slides + 1):
        pres_rels.append(f'<Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
    b = n_slides + 2
    pres_rels.append(f'<Relationship Id="rId{b}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>')
    pres_rels.append(f'<Relationship Id="rId{b + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>')
    pres_rels.append(f'<Relationship Id="rId{b + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>')
    pres_rels.append(f'<Relationship Id="rId{b + 3}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>')
    pres_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'{"".join(pres_rels)}'
        '</Relationships>'
    )
    pres_props_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentationPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>'
    view_props_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:normalViewPr><p:restoredLeft sz="15620"/><p:restoredTop sz="94660"/></p:normalViewPr><p:slideViewPr><p:cSldViewPr><p:cViewPr varScale="1"><p:scale><a:sx n="100" d="100"/><a:sy n="100" d="100"/></p:scale><p:origin x="0" y="0"/></p:cViewPr></p:cSldViewPr></p:slideViewPr></p:viewPr>'
    table_styles_xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>'
    theme_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Gemini Antigravity Editorial">'
        '<a:themeElements><a:clrScheme name="Editorial Sky">'
        '<a:dk1><a:srgbClr val="1F242A"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
        '<a:dk2><a:srgbClr val="174EA6"/></a:dk2><a:lt2><a:srgbClr val="F8F9FA"/></a:lt2>'
        '<a:accent1><a:srgbClr val="1A73E8"/></a:accent1><a:accent2><a:srgbClr val="D2DCFF"/></a:accent2>'
        '<a:accent3><a:srgbClr val="EBF6F0"/></a:accent3><a:accent4><a:srgbClr val="E5F3FF"/></a:accent4>'
        '<a:accent5><a:srgbClr val="137333"/></a:accent5><a:accent6><a:srgbClr val="102B8A"/></a:accent6>'
        '<a:hlink><a:srgbClr val="1E5BB8"/></a:hlink><a:folHlink><a:srgbClr val="3C558D"/></a:folHlink>'
        '</a:clrScheme>'
        '<a:fontScheme name="Editorial Sans">'
        '<a:majorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface="PingFang SC"/><a:cs typeface=""/></a:majorFont>'
        '<a:minorFont><a:latin typeface="Helvetica Neue"/><a:ea typeface="PingFang SC"/><a:cs typeface=""/></a:minorFont>'
        '</a:fontScheme>'
        '<a:fmtScheme name="Editorial Format">'
        '<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="28575"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        '</a:fmtScheme></a:themeElements></a:theme>'
    )
    slide_master_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        '<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '<p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles>'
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
        '<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1">'
        '<p:cSld name="Editorial Pure White"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld>'
        '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    )
    slide_layout_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        '</Relationships>'
    )

    xml_files = {
        "[Content_Types].xml": content_types_xml,
        "_rels/.rels": root_rels_xml,
        "docProps/core.xml": core_xml,
        "docProps/app.xml": app_xml,
        "ppt/presentation.xml": presentation_xml,
        "ppt/_rels/presentation.xml.rels": pres_rels_xml,
        "ppt/presProps.xml": pres_props_xml,
        "ppt/viewProps.xml": view_props_xml,
        "ppt/tableStyles.xml": table_styles_xml,
        "ppt/theme/theme1.xml": theme_xml,
        "ppt/slideMasters/slideMaster1.xml": slide_master_xml,
        "ppt/slideMasters/_rels/slideMaster1.xml.rels": slide_master_rels_xml,
        "ppt/slideLayouts/slideLayout1.xml": slide_layout_xml,
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels": slide_layout_rels_xml,
    }
    for i, s in enumerate(slides, start=1):
        xml_files[f"ppt/slides/slide{i}.xml"] = s.render_slide_xml()
        xml_files[f"ppt/slides/_rels/slide{i}.xml.rels"] = s.render_rels_xml()

    for fname, content in xml_files.items():
        ET.fromstring(content.encode("utf-8"))

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname, content in xml_files.items():
            zf.writestr(fname, content.encode("utf-8"))

    print(f"Generated {output_path} ({os.path.getsize(output_path):,} bytes, {n_slides} slides, all XML validated!)")

def main():
    slides = build_slides()
    out_pptx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Gemini_Design_Template.pptx")
    write_pptx(out_pptx, slides)

if __name__ == "__main__":
    main()
