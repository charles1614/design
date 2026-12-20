---
name: gemini-editorial-slides
description: Build or redesign technical, academic, architecture, or keynote presentations (.pptx and native editable Google Slides) in Google Editorial 2026 style using a zero-dependency native OOXML vector engine with 6 diagram components, strict editorial color/citation discipline, automated DOM overflow QA, and live Google Slides thumbnail verification. Use whenever creating a slide deck, upgrading an ugly PPTX/Google Slides deck, or converting technical research/architecture docs into polished slides.
---
# Gemini Editorial 2026 Slides Skill

Build crisp, airy, zero-"AI-slop" presentations (`13.333" × 7.5"` standard 16:9 native OOXML vectors) that edit cleanly across PowerPoint, Keynote, WPS, and **Google Slides**.

## How to Load Bundled Resources (CRITICAL — Avoid Truncation!)

1. **DO NOT call `get_skill_resources` on `scripts/gemini_academic_engine.py`** (it is ~107 KB and will be truncated!).
2. Instead, **read the compact API guide** via `get_skill_resources(name="gemini-editorial-slides", filenames=["references/api_quickstart.md"])` (~6 KB, zero truncation), and **import the scripts directly from disk** in Python / bash (check in order):
   - Workspace repo skill: `.agents/skills/gemini-editorial-slides/scripts/`
   - Installed user skill: `$HOME/.gemini/skills/gemini-editorial-slides/scripts/`
   - Repo template fallback: `presentations/gemini-academic-template/`
   - Design tokens reference: `references/google-editorial-2026.md` (small, safe for `get_skill_resources`).

---

## Golden Rule for Google Slides Delivery

**NEVER construct slides by calling raw Google Slides API `batchUpdate` coordinate primitives directly.** Raw Slides API coordinate building produces cramped `10" × 5.625"` canvases, unmeasured text wrapping, broken arrows, and box-in-box clutter.

Always follow this pipeline:
1. Author a Python build script importing `gemini_academic_engine.py` directly from disk (`13.333" × 7.5"` native OOXML, 100% vector, zero bitmaps).
2. Verify **0 build-time warnings** and **0 Playwright DOM overflow warnings** via `render_pptx.py`.
3. If delivering to Google Slides:
   - Check `<plugins>` first. Only run `gdrive` / `gslides` if those plugins are connected! If they are NOT connected, emit `<plugin-card catalog-id="gdrive"></plugin-card>` / `<plugin-card catalog-id="gslides"></plugin-card>` (or deliver the verified `.pptx` locally if the user didn't ask to upload).
   - When connected, upload & convert via `gdrive mutate upload ... --mime-type "application/vnd.google-apps.presentation"`, export **live Google Slides thumbnails**, visually inspect them for `Noto Sans SC` line-wrap differences, and patch in-place with `gdrive mutate update`.
4. **Never modify or overwrite a user's original Google Slides deck** unless explicitly instructed; create a new presentation in the same Drive folder.

---

## 1. Google Editorial 2026 Visual & Color Discipline

| Role | Token / Hex | Allowed Scope |
| :--- | :--- | :--- |
| **Title Ink** | `INK_PRIMARY` `#1F242A` | Slide titles, table headers, primary diagram headings |
| **Body Ink** | `INK_BODY` `#2B333C` | Body paragraphs, table data cells, diagram descriptions |
| **Muted / Subtle** | `INK_MUTED` `#54606E` / `INK_SUBTLE` `#7A8694` | Kickers, subtitles, specs, secondary arrows, footers |
| **Airy Neutral Surface** | `SURFACE_BAND` `#F8F9FA` | **Borderless** soft gray cards, callouts, alternating diagram bands |
| **Cool-Ice Focus Mist** | `ICE_FOCUS` `#EDF3FA` (`ICE_FOCUS_BORDER` `#CBD9EC`) | Highlighted focal modules, breakthrough steps, P0 focal cards (replaces harsh solid-black slabs) |
| **Whisper Hairlines** | `BORDER_SUBTLE` `#E2E8F0` / `BORDER_MID` `#C8D2DE` | Table rules, column dividers, crisp white cards |
| **Monochrome Data Ramp** | `DONUT_MONOCHROME` `["334155", "5B6B7F", "8A99AC", "BDC7D4", "E2E8F0"]` | Ranked bar charts & non-risk donut slices (warm charcoal-slate progression) |
| **Brand Gradient** | `TEXT_GRAD_BRAND` (`#174EA6 → #1A73E8 → #5B6DF8`) | **ONLY two places**: (1) 2–4 core keywords in cover title; (2) hero metrics (evangelism big numbers, donut center total). *(Google Slides falls back cleanly to `#174EA6` editorial blue on text runs while preserving `BG_HERO_SKY` slide gradients.)* |
| **Rose Red Alert** | `ROSE_ALERT` `#C8374D` / `ROSE_BG` `#FDF1F3` / `ROSE_BORDER` `#E8A4AF` | **STRICTLY ONLY** faults, risks, bottlenecks, blindspots, failure loops, and redlines. **NEVER** use Rose Red for positive breakthroughs, milestones, or decorative accents! |

### Hard Bans (Zero Exceptions)
1. **No solid pure-black slabs or thick (`≥1pt`) black borders** on cards/modules — use borderless `SURFACE_BAND` (`#F8F9FA`) or `ICE_FOCUS` (`#EDF3FA`), or floating white cards (`floating=True`).
2. **No colored top strips** (`add_academic_chrome(..., top_bar=False)`).
3. **No 3–4px colored vertical left accent bars** on cards, callouts, or headers.
4. **No decorative icon tiles or emoji badges** — communicate structure with real native vector diagrams.
5. **No box-in-box nesting clutter** — let whitespace, whisper hairlines, and borderless `#F8F9FA` zones do the grouping.
6. **No embedded bitmaps** — every topology, chart, donut, hierarchy, and arrow must be native editable OOXML vector shapes.

---

## 2. Slide Archetypes & Pacing Matrix

In a 10–20 slide technical deck, **≥50% should be Diagram or Evangelism slides**; never place more than 3 dense table slides back-to-back.

| Archetype | When to Use | Engine Skeleton |
| :--- | :--- | :--- |
| **Cover (Topology Variant)** | Opening / executive brief | `BG_HERO_SKY` gradient + `TEXT_GRAD_BRAND` keyword title + Antigravity floating white `s.topology_grid(..., floating=True)` + provenance pills |
| **Diagram Slides** | Architecture, workflows, breakdown, blast radius, multi-channel links | `add_academic_chrome` + 1 primary diagram (60–70% width) + `FlowColumn` summary (≤4 bullets) + `balance_columns` + `center_content_vertically` |
| **Academic High-Density** | Vendor comparison matrices, spec sheets, literature audits, action plans | `add_academic_chrome` + `FlowColumn.table(...)` + `FlowColumn.kv_rows(...)` + `callout(..., style="surface"|"focus"|"rose")` + `balance_columns` + `center_content_vertically` |
| **Evangelism / Keynote** | Executive takeaway, single shocking metric, section thesis (3-second comprehension) | `add_evangelism_chrome` + 48–58pt `TEXT_GRAD_BRAND` hero stat + ≤120 chars left copy + 55% hero diagram right |

Always read `references/api_quickstart.md` for exact method signatures, dict keys, and required style overrides (`write_pptx(output_path, slides)`, `section_head(..., color=INK_PRIMARY)`, `callout(..., style="surface")`, `table(..., header_rule_color=INK_PRIMARY)`).

---

## 3. Data Provenance & Citation Discipline

Every quantitative claim must carry explicit evidence tiering (inline + slide footer):
- **同行评审** (`tier="peer"`): Peer-reviewed venue papers (SOSP / OSDI / NSDI / HPCA / SIGCOMM / ASPLOS / SC), noting venue & year.
- **预印本** (`tier="preprint"`): arXiv preprints, flagging testbed or non-production caveats.
- **厂商自报** (`tier="vendor"`): Official product docs, tech blogs, release notes.
- **开源实测**: Public open-source benchmark / audit logs.
- **`[推算]` / `[inferred]`** (`tier="inferred"`): Modeled, extrapolated, or back-calculated figures.

Never mix incomparable denominators without explicit labels. Every slide footer `citation` must enumerate all sources on that slide.

---

## 4. Typography & Layout Guardrails

- **Single-line Chinese titles**: Keep `add_academic_chrome` titles ≤22–24 CJK chars when `note_right` is set (title box width `8.35"`).
- **Short footer deck label**: Keep `deck_short` ≤8 CJK chars (or ≤16 ASCII chars) so `PageNum` (`2.15"` wide) stays strictly single-line.
- **Always balance multi-column slides**: End every 2/3-column or diagram+sidebar slide with `s.balance_columns(..., divider_xs=[...], divider_color=BORDER_SUBTLE)` and `s.center_content_vertically()` (except custom-composed covers and evangelism slides).

---

## 5. Mandatory Build + Visual QA Closed Loop

### Step A — Local Build & Automated DOM Overflow Audit
```bash
python3 build_deck.py
# Must print: Build-time warnings: 0

python3 "$HOME/.gemini/skills/gemini-editorial-slides/scripts/render_pptx.py" output.pptx ./qa_render --scale 1.25
# Must print: Total audit warnings: 0
```
Inspect rendered PNGs in `./qa_render/` with `view_file` to verify alignment, arrow clearance, balanced column bottoms, and airiness.
*(Fallback if Playwright/Chromium is unavailable in a custom environment: validate all `ppt/slides/slide*.xml` with `xml.etree.ElementTree`, confirm `Build-time warnings: 0`, and inspect via Google Slides thumbnail export or LibreOffice PDF conversion.)*

### Step B — Google Slides Conversion & Live Thumbnail Verification (when delivering to Google Slides)
```bash
# 1. Upload & convert to native editable Google Slides (optionally pass --parent <FOLDER_ID>)
gdrive mutate upload output.pptx \
  --mime-type "application/vnd.google-apps.presentation" --json
# Record <PRES_ID>

# 2. Export live Google Slides thumbnails for visual QA
gslides readonly list-slides "<PRES_ID>" --json > slides.json
gslides readonly export-thumbnail "<PRES_ID>" slide_01.png --slide "<SLIDE_OBJECT_ID>"
```
Inspect the exported live Google Slides thumbnails via `view_file`. Pay special attention to **Google Slides `Noto Sans SC` font width** (slightly wider than `PingFang SC`), checking every slide for:
- Leading punctuation at the start of a wrapped line (`，` / `；` / `。`).
- Single-character orphans on the final line of a table cell or callout.
- Split tags across lines (e.g., `[推` / `算]`).
- Semantic color discipline (no Rose Red on positive metrics, no stray black slabs/borders).

If any slide shows a live Google Slides wrap issue, tighten phrasing by 2–6 chars in `build_deck.py`, rebuild (confirming 0 warnings), and **update the existing Google Slides deck in-place** to avoid Drive clutter:
```bash
gdrive mutate update "<PRES_ID>" output.pptx \
  --mime-type "application/vnd.google-apps.presentation" --json
```
Re-export and visually verify the modified slides until spotless.