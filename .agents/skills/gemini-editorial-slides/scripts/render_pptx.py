#!/usr/bin/env python3
"""
Render any .pptx file's OOXML slides to crisp PNG images via headless Chrome (Playwright)
and run automated DOM overflow & bounding-box collision checks on every text box and table.
"""
import argparse
import html
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
}
EMU_PER_PX = 914400 / 96.0  # 1 inch = 96 CSS px -> 13.333in x 7.5in = 1280 x 720 px


def emu_px(val):
    return int(val) / EMU_PER_PX


def parse_color(el):
    if el is None:
        return None
    srgb = el.find('a:srgbClr', NS)
    if srgb is not None:
        hx = srgb.attrib['val']
        alpha_el = srgb.find('a:alpha', NS)
        if alpha_el is not None:
            a = int(alpha_el.attrib['val']) / 100000.0
            r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
            return f"rgba({r},{g},{b},{a:.3f})"
        return f"#{hx}"
    return None


def parse_fill_css(spPr):
    if spPr is None:
        return "transparent"
    if spPr.find('a:noFill', NS) is not None:
        return "transparent"
    solid = spPr.find('a:solidFill', NS)
    if solid is not None:
        c = parse_color(solid)
        return c or "transparent"
    grad = spPr.find('a:gradFill', NS)
    if grad is not None:
        lin = grad.find('a:lin', NS)
        # OOXML angle: 0 = left-to-right (CSS 90deg), 90 = top-to-bottom (CSS 180deg)
        ooxml_deg = (int(lin.attrib.get('ang', '0')) / 60000.0) if lin is not None else 0.0
        css_deg = (ooxml_deg + 90.0) % 360.0
        stops = []
        for gs in grad.findall('.//a:gs', NS):
            pos = int(gs.attrib.get('pos', '0')) / 1000.0
            col = parse_color(gs) or "#FFFFFF"
            stops.append(f"{col} {pos:.1f}%")
        if stops:
            return f"linear-gradient({css_deg:.1f}deg, {', '.join(stops)})"
    return "transparent"


def parse_line_css(ln):
    if ln is None or ln.find('a:noFill', NS) is not None:
        return None
    solid = ln.find('a:solidFill', NS)
    if solid is None:
        return None
    col = parse_color(solid)
    w_emu = int(ln.attrib.get('w', '12700'))
    w_px = max(0.75, w_emu / EMU_PER_PX)
    dash_el = ln.find('a:prstDash', NS)
    dash_val = dash_el.attrib.get('val', 'solid') if dash_el is not None else 'solid'
    css_style = 'dashed' if dash_val in ('dash', 'sysDash', 'lgDash', 'dashDot') else ('dotted' if dash_val in ('dot', 'sysDot') else 'solid')
    return (w_px, col, css_style)


def render_paragraphs_html(txBody, default_sz=12.0, default_color="#1F242A"):
    if txBody is None:
        return ""
    out = []
    for p in txBody.findall('a:p', NS):
        pPr = p.find('a:pPr', NS)
        algn = pPr.attrib.get('algn', 'l') if pPr is not None else 'l'
        align_css = {'l': 'left', 'ctr': 'center', 'r': 'right', 'just': 'justify'}.get(algn, 'left')
        lh_css = "1.25"
        mb_css = "0px"
        if pPr is not None:
            lnSpc = pPr.find('a:lnSpc/a:spcPct', NS)
            if lnSpc is not None:
                lh_css = f"{int(lnSpc.attrib['val']) / 100000.0:.3f}"
            spcAft = pPr.find('a:spcAft/a:spcPts', NS)
            if spcAft is not None:
                mb_css = f"{int(spcAft.attrib['val']) / 100.0 * (96/72):.2f}px"
        runs_html = []
        for child in p:
            tag = child.tag.split('}')[-1]
            if tag == 'r':
                rPr = child.find('a:rPr', NS)
                t = child.find('a:t', NS)
                txt = t.text if (t is not None and t.text is not None) else ""
                sz = default_sz
                fw = "400"
                fs = "normal"
                td = "none"
                col = default_color
                grad_text_css = ""
                ff = "'Liberation Sans', 'Noto Sans CJK SC', sans-serif"
                va = "baseline"
                if rPr is not None:
                    if 'sz' in rPr.attrib:
                        sz = int(rPr.attrib['sz']) / 100.0
                    if rPr.attrib.get('b') == '1':
                        fw = "700"
                    if rPr.attrib.get('i') == '1':
                        fs = "italic"
                    if rPr.attrib.get('u') in ('sng', 'dbl'):
                        td = "underline"
                    if 'baseline' in rPr.attrib:
                        bl = int(rPr.attrib['baseline'])
                        if bl > 0:
                            va = "super"; sz *= 0.72
                        elif bl < 0:
                            va = "sub"; sz *= 0.72
                    gf = rPr.find('a:gradFill', NS)
                    if gf is not None:
                        gcss = parse_fill_css(rPr)
                        if "gradient" in gcss:
                            grad_text_css = f"background:{gcss};-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;"
                    sf = rPr.find('a:solidFill', NS)
                    if sf is not None and not grad_text_css:
                        c = parse_color(sf)
                        if c:
                            col = c
                    lat = rPr.find('a:latin', NS)
                    if lat is not None and lat.attrib.get('typeface'):
                        tf = lat.attrib['typeface']
                        if 'Mono' in tf or 'Courier' in tf or 'Menlo' in tf or 'Consolas' in tf:
                            ff = "'DejaVu Sans Mono', 'Noto Sans Mono CJK SC', monospace"
                style = (
                    f"font-size:{sz:.2f}pt;font-weight:{fw};font-style:{fs};"
                    f"text-decoration:{td};color:{col};font-family:{ff};vertical-align:{va};{grad_text_css}"
                )
                runs_html.append(f'<span style="{style}">{html.escape(txt)}</span>')
            elif tag == 'br':
                runs_html.append("<br/>")
        inner = "".join(runs_html) if runs_html else "&nbsp;"
        out.append(f'<div style="text-align:{align_css};line-height:{lh_css};margin-bottom:{mb_css};">{inner}</div>')
    return "".join(out)


def _cust_geom_to_svg_paths(custGeom):
    paths = []
    for p_el in custGeom.findall('.//a:pathLst/a:path', NS):
        pw = float(p_el.attrib.get('w', '1000'))
        ph = float(p_el.attrib.get('h', '1000'))
        d = []
        for cmd in p_el:
            ctag = cmd.tag.split('}')[-1]
            if ctag == 'moveTo':
                pt = cmd.find('a:pt', NS)
                if pt is not None:
                    d.append(f"M{pt.attrib['x']},{pt.attrib['y']}")
            elif ctag == 'lnTo':
                pt = cmd.find('a:pt', NS)
                if pt is not None:
                    d.append(f"L{pt.attrib['x']},{pt.attrib['y']}")
            elif ctag == 'cubicBezTo':
                pts = cmd.findall('a:pt', NS)
                if len(pts) == 3:
                    d.append(
                        f"C{pts[0].attrib['x']},{pts[0].attrib['y']} "
                        f"{pts[1].attrib['x']},{pts[1].attrib['y']} "
                        f"{pts[2].attrib['x']},{pts[2].attrib['y']}"
                    )
            elif ctag == 'close':
                d.append("Z")
        paths.append((pw, ph, " ".join(d)))
    return paths


def slide_to_html(root, slide_w_px, slide_h_px, slide_num):
    bgPr = root.find('.//p:bg/p:bgPr', NS)
    bg_css = parse_fill_css(bgPr) if bgPr is not None else "#FFFFFF"
    if bg_css == "transparent":
        bg_css = "#FFFFFF"

    elements = []
    spTree = root.find('.//p:cSld/p:spTree', NS)
    if spTree is None:
        return ""

    elem_idx = 0
    for child in spTree:
        tag = child.tag.split('}')[-1]
        elem_idx += 1
        if tag == 'cxnSp':
            spPr = child.find('p:spPr', NS)
            if spPr is None:
                continue
            xfrm = spPr.find('a:xfrm', NS)
            if xfrm is None:
                continue
            off = xfrm.find('a:off', NS)
            ext = xfrm.find('a:ext', NS)
            if off is None or ext is None:
                continue
            x, y = emu_px(off.attrib['x']), emu_px(off.attrib['y'])
            w, h = emu_px(ext.attrib['cx']), emu_px(ext.attrib['cy'])
            flip_h = xfrm.attrib.get('flipH') == '1'
            flip_v = xfrm.attrib.get('flipV') == '1'
            ln_el = spPr.find('a:ln', NS)
            ln = parse_line_css(ln_el)
            col = ln[1] if ln else "#5F6B7A"
            lw = ln[0] if ln else 1.2
            dash_attr = 'stroke-dasharray="5,4"' if (ln and ln[2] == 'dashed') else ('stroke-dasharray="2,3"' if (ln and ln[2] == 'dotted') else '')
            head_end = ln_el.find('a:headEnd', NS) if ln_el is not None else None
            tail_end = ln_el.find('a:tailEnd', NS) if ln_el is not None else None
            has_head = head_end is not None and head_end.attrib.get('type', 'none') != 'none'
            has_tail = tail_end is not None and tail_end.attrib.get('type', 'none') != 'none'

            pad = 10.0
            sx, sy = x - pad, y - pad
            sw, sh = max(1.0, w) + 2 * pad, max(1.0, h) + 2 * pad
            x1 = (w + pad) if flip_h else pad
            x2 = pad if flip_h else (w + pad)
            y1 = (h + pad) if flip_v else pad
            y2 = pad if flip_v else (h + pad)
            mid_h = f"ah_{slide_num}_{elem_idx}"
            mid_t = f"at_{slide_num}_{elem_idx}"
            defs = ""
            m_attrs = ""
            if has_head:
                defs += f'<marker id="{mid_h}" markerWidth="8" markerHeight="8" refX="2.5" refY="4" orient="auto"><path d="M7.5,1 L1.5,4 L7.5,7 Z" fill="{col}"/></marker>'
                m_attrs += f' marker-start="url(#{mid_h})"'
            if has_tail:
                defs += f'<marker id="{mid_t}" markerWidth="8" markerHeight="8" refX="6.5" refY="4" orient="auto"><path d="M1,1 L7,4 L1,7 Z" fill="{col}"/></marker>'
                m_attrs += f' marker-end="url(#{mid_t})"'
            elements.append(
                f'<svg style="position:absolute;left:{sx:.2f}px;top:{sy:.2f}px;width:{sw:.2f}px;height:{sh:.2f}px;overflow:visible;pointer-events:none;">'
                f'<defs>{defs}</defs>'
                f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{lw:.2f}" {dash_attr}{m_attrs} stroke-linecap="round"/>'
                f'</svg>'
            )
            continue

        if tag == 'sp':
            spPr = child.find('p:spPr', NS)
            if spPr is None:
                continue
            xfrm = spPr.find('a:xfrm', NS)
            if xfrm is None:
                continue
            off = xfrm.find('a:off', NS)
            ext = xfrm.find('a:ext', NS)
            if off is None or ext is None:
                continue
            x, y = emu_px(off.attrib['x']), emu_px(off.attrib['y'])
            w, h = emu_px(ext.attrib['cx']), emu_px(ext.attrib['cy'])

            prst_el = spPr.find('a:prstGeom', NS)
            prst = prst_el.attrib['prst'] if prst_el is not None else 'cust'
            bg = parse_fill_css(spPr)
            ln = parse_line_css(spPr.find('a:ln', NS))

            # Handle line shapes
            if prst == 'line':
                col = ln[1] if ln else "#201E1D"
                lw = ln[0] if ln else 1.0
                if h < 1.5:
                    elements.append(
                        f'<div style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;'
                        f'width:{w:.2f}px;height:{max(1.0, lw):.2f}px;background:{col};"></div>'
                    )
                else:
                    elements.append(
                        f'<div style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;'
                        f'width:{max(1.0, lw):.2f}px;height:{h:.2f}px;background:{col};"></div>'
                    )
                continue

            # Generic custom geometry (donut arcs, sparkles, vector polygons)
            if prst == 'cust':
                cust_el = spPr.find('a:custGeom', NS)
                cpaths = _cust_geom_to_svg_paths(cust_el) if cust_el is not None else []
                if cpaths:
                    pw, ph, d_str = cpaths[0]
                    gid = f"cg_{slide_num}_{elem_idx}"
                    defs_svg = ""
                    if "gradient" in bg:
                        grad_el = spPr.find('a:gradFill', NS)
                        stops_svg = []
                        if grad_el is not None:
                            for gs in grad_el.findall('.//a:gs', NS):
                                pos = int(gs.attrib.get('pos', '0')) / 1000.0
                                scol = parse_color(gs) or "#4285F4"
                                stops_svg.append(f'<stop offset="{pos:.1f}%" stop-color="{scol}"/>')
                        defs_svg = f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="100%">{"".join(stops_svg)}</linearGradient></defs>'
                        fill_svg = f"url(#{gid})"
                    else:
                        fill_svg = "none" if bg == "transparent" else bg
                    stroke_svg = f'stroke="{ln[1]}" stroke-width="{ln[0] * (pw / max(1.0, w)):.2f}" stroke-linejoin="round"' if ln else 'stroke="none"'
                    elements.append(
                        f'<svg style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;overflow:visible;" viewBox="0 0 {pw:.0f} {ph:.0f}" preserveAspectRatio="none">'
                        f'{defs_svg}<path d="{d_str}" fill="{fill_svg}" {stroke_svg}/></svg>'
                    )
                continue

            br_css = "0px"
            if prst == 'ellipse':
                br_css = "50%"
            elif prst == 'roundRect':
                gd = prst_el.find('.//a:gd[@name="adj"]', NS)
                adj = 16667
                if gd is not None and 'val ' in gd.attrib.get('fmla', ''):
                    adj = int(gd.attrib['fmla'].split('val ')[1])
                r_px = min(w, h) * (adj / 100000.0)
                br_css = f"{r_px:.2f}px"

            bdr_css = f"border:{ln[0]:.2f}px {ln[2]} {ln[1]};" if ln else ""
            shdw_css = ""
            if spPr.find('.//a:outerShdw', NS) is not None:
                shdw_css = "box-shadow:0 4px 16px rgba(26,59,112,0.08);"

            txBody = child.find('p:txBody', NS)
            bodyPr = txBody.find('a:bodyPr', NS) if txBody is not None else None
            lIns = emu_px(bodyPr.attrib['lIns']) if (bodyPr is not None and 'lIns' in bodyPr.attrib) else 4.0
            rIns = emu_px(bodyPr.attrib['rIns']) if (bodyPr is not None and 'rIns' in bodyPr.attrib) else 4.0
            tIns = emu_px(bodyPr.attrib['tIns']) if (bodyPr is not None and 'tIns' in bodyPr.attrib) else 2.0
            bIns = emu_px(bodyPr.attrib['bIns']) if (bodyPr is not None and 'bIns' in bodyPr.attrib) else 2.0
            anchor = bodyPr.attrib.get('anchor', 't') if bodyPr is not None else 't'
            jc = {'t': 'flex-start', 'ctr': 'center', 'b': 'flex-end'}.get(anchor, 'flex-start')

            txt_html = render_paragraphs_html(txBody)
            has_text = bool(child.findall('.//a:t', NS) and any((t.text or "").strip() for t in child.findall('.//a:t', NS)))
            cls = "tb-check" if has_text else "shape-only"
            name_el = child.find('p:nvSpPr/p:cNvPr', NS)
            sname = name_el.attrib.get('name', f'sp{elem_idx}') if name_el is not None else f'sp{elem_idx}'
            pad_css = f"padding:{tIns:.1f}px {rIns:.1f}px {bIns:.1f}px {lIns:.1f}px;" if has_text else "padding:0;"

            elements.append(
                f'<div class="{cls}" data-name="{html.escape(sname)}" '
                f'style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;'
                f'background:{bg};border-radius:{br_css};{bdr_css}{shdw_css}'
                f'box-sizing:border-box;{pad_css}'
                f'display:flex;flex-direction:column;justify-content:{jc};overflow:visible;">'
                f'{txt_html if has_text else ""}'
                f'</div>'
            )

        elif tag == 'graphicFrame':
            xfrm = child.find('p:xfrm', NS)
            tbl = child.find('.//a:tbl', NS)
            if xfrm is None or tbl is None:
                continue
            off = xfrm.find('a:off', NS)
            ext = xfrm.find('a:ext', NS)
            x, y = emu_px(off.attrib['x']), emu_px(off.attrib['y'])
            w, h = emu_px(ext.attrib['cx']), emu_px(ext.attrib['cy'])
            grid_cols = [emu_px(c.attrib['w']) for c in tbl.findall('.//a:gridCol', NS)]
            trs_html = []
            for tr in tbl.findall('a:tr', NS):
                tr_h = emu_px(tr.attrib.get('h', '200000'))
                tds_html = []
                for ci, tc in enumerate(tr.findall('a:tc', NS)):
                    tcPr = tc.find('a:tcPr', NS)
                    cbg = parse_fill_css(tcPr) if tcPr is not None else "transparent"
                    ml = emu_px(tcPr.attrib['marL']) if (tcPr is not None and 'marL' in tcPr.attrib) else 4.0
                    mr = emu_px(tcPr.attrib['marR']) if (tcPr is not None and 'marR' in tcPr.attrib) else 4.0
                    mt = emu_px(tcPr.attrib['marT']) if (tcPr is not None and 'marT' in tcPr.attrib) else 3.0
                    mb = emu_px(tcPr.attrib['marB']) if (tcPr is not None and 'marB' in tcPr.attrib) else 3.0
                    va = {'t': 'top', 'ctr': 'middle', 'b': 'bottom'}.get(
                        tcPr.attrib.get('anchor', 'ctr') if tcPr is not None else 'ctr', 'middle'
                    )
                    bdr_parts = []
                    if tcPr is not None:
                        for side, css_side in [('lnT', 'border-top'), ('lnB', 'border-bottom'), ('lnL', 'border-left'), ('lnR', 'border-right')]:
                            linfo = parse_line_css(tcPr.find(f'a:{side}', NS))
                            if linfo:
                                bdr_parts.append(f"{css_side}:{linfo[0]:.2f}px solid {linfo[1]};")
                    cw = grid_cols[ci] if ci < len(grid_cols) else (w / max(1, len(grid_cols)))
                    chtml = render_paragraphs_html(tc.find('a:txBody', NS), default_sz=11.0)
                    tds_html.append(
                        f'<td class="tbl-cell" style="width:{cw:.2f}px;height:{tr_h:.2f}px;background:{cbg};'
                        f'padding:{mt:.1f}px {mr:.1f}px {mb:.1f}px {ml:.1f}px;vertical-align:{va};'
                        f'{"".join(bdr_parts)}box-sizing:border-box;word-break:break-word;">{chtml}</td>'
                    )
                trs_html.append(f'<tr>{"".join(tds_html)}</tr>')
            elements.append(
                f'<div class="tbl-wrap" data-maxh="{h:.2f}" '
                f'style="position:absolute;left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px;">'
                f'<table style="width:100%;border-collapse:collapse;table-layout:fixed;">{"".join(trs_html)}</table>'
                f'</div>'
            )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
* {{ margin:0; padding:0; }}
body {{ width:{slide_w_px:.0f}px; height:{slide_h_px:.0f}px; overflow:hidden; background:{bg_css};
        font-family:'Liberation Sans','Noto Sans CJK SC',sans-serif; -webkit-font-smoothing:antialiased; }}
.slide {{ position:relative; width:{slide_w_px:.0f}px; height:{slide_h_px:.0f}px; background:{bg_css}; overflow:hidden; }}
</style></head>
<body><div class="slide">{"".join(elements)}</div></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx", help="Path to .pptx")
    ap.add_argument("outdir", help="Directory for rendered PNGs")
    ap.add_argument("--slides", default="", help="Comma-separated 1-based slide numbers (empty = all)")
    ap.add_argument("--scale", type=float, default=1.5, help="Device scale factor")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    wanted = set(int(x) for x in args.slides.split(",") if x.strip()) if args.slides else None

    with zipfile.ZipFile(args.pptx) as z:
        pres = ET.fromstring(z.read('ppt/presentation.xml'))
        sldSz = pres.find('.//p:sldSz', NS)
        w_px = round(emu_px(sldSz.attrib['cx']))
        h_px = round(emu_px(sldSz.attrib['cy']))
        slide_files = sorted(
            [n for n in z.namelist() if re.match(r'^ppt/slides/slide\d+\.xml$', n)],
            key=lambda s: int(re.search(r'slide(\d+)\.xml', s).group(1))
        )

        report = {}
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            page = browser.new_page(viewport={"width": w_px, "height": h_px}, device_scale_factor=args.scale)

            for idx, sf in enumerate(slide_files, 1):
                if wanted and idx not in wanted:
                    continue
                root = ET.fromstring(z.read(sf))
                doc = slide_to_html(root, w_px, h_px, idx)
                page.set_content(doc, wait_until="load")
                # Check overflows
                issues = page.evaluate("""() => {
                    const out = [];
                    document.querySelectorAll('.tb-check').forEach(el => {
                        const r = el.getBoundingClientRect();
                        const ch = el.clientHeight;
                        const sh = el.scrollHeight;
                        const sw = el.scrollWidth;
                        const cw = el.clientWidth;
                        if (sh > ch + 4) {
                            out.push({type: 'text_v_overflow', name: el.dataset.name, overPx: Math.round(sh - ch), boxH: Math.round(ch), text: el.innerText.slice(0, 60)});
                        }
                        if (sw > cw + 4) {
                            out.push({type: 'text_h_overflow', name: el.dataset.name, overPx: Math.round(sw - cw), boxW: Math.round(cw), text: el.innerText.slice(0, 60)});
                        }
                        if (r.bottom > 722) {
                            out.push({type: 'off_canvas_bottom', name: el.dataset.name, bottom: Math.round(r.bottom), text: el.innerText.slice(0, 50)});
                        }
                    });
                    document.querySelectorAll('.tbl-wrap').forEach(el => {
                        const tbl = el.querySelector('table');
                        const maxH = parseFloat(el.dataset.maxh);
                        const actH = tbl.getBoundingClientRect().height;
                        const bottom = tbl.getBoundingClientRect().bottom;
                        if (actH > maxH + 6) {
                            out.push({type: 'table_v_overflow', overPx: Math.round(actH - maxH), actualH: Math.round(actH), boxH: Math.round(maxH), bottom: Math.round(bottom)});
                        }
                        if (bottom > 682) {
                            out.push({type: 'table_hits_footer', bottom: Math.round(bottom)});
                        }
                    });
                    return out;
                }""")
                png_path = os.path.join(args.outdir, f"slide_{idx:02d}.png")
                page.screenshot(path=png_path)
                report[idx] = issues
            browser.close()

    total_issues = sum(len(v) for v in report.values())
    print(f"Rendered {len(report)} slides to {args.outdir} | Total audit warnings: {total_issues}")
    for snum, iss in sorted(report.items()):
        if iss:
            print(f"  Slide {snum:02d}: {len(iss)} warning(s)")
            for it in iss[:8]:
                print(f"    - {it}")


if __name__ == "__main__":
    main()
