#!/usr/bin/env python3
"""
build_pptx.py — Native Editable .pptx Builder with OOXML 3D Perspective Illusion & Morph Transitions.

Part of Villainy Perspective PPT Skill v3.2 (by AIGCVillainy / grey7213, MIT License).
Generates 100% native, editable 16:9 PowerPoint / WPS (.pptx) decks featuring:
  - True OOXML <a:scene3d> 3D perspective camera rotation & <a:sp3d> physical extrusion thickness
  - True PowerPoint / WPS Morph (<p159:morph option="byObject"/>) transitions with !! object matching
    so Slide 4 (Flat 2D Poster) smoothly morphs into Slide 5 (4-Layer Exploded 3D Perspective Poster)
  - 6 OKLCH-calibrated Anti-Slop world palettes
  - Zero-distortion smart aspect cropping via Pillow (with upper-third portrait focus)
  - --mode motif: an aligned 4-6 image series composited inside concentric rings / a sector
    wheel (picture + blockArc geometry), arcs that sweep to full screen through Morph,
    stamp-perforated frame and vignette (references/motif-morph-deck.md)
"""

import argparse
import io
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageEnhance, ImageOps
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# 1. Six Curated Anti-Slop World Palettes
# ---------------------------------------------------------------------------
THEMES: Dict[str, Dict[str, str]] = {
    "gallery-obsidian": {
        "label": "曜石暖光 / GALLERY-OBSIDIAN",
        "bg": "0C0E12",
        "surface": "151922",
        "elevated": "1E2430",
        "edge": "06080B",
        "ink": "F3EFE8",
        "ink2": "9EA7B5",
        "muted": "646F80",
        "line": "2E3440",
        "accent": "E8552E",
        "accent_ink": "FFF8F5",
        "dark": True,
    },
    "swiss-concrete": {
        "label": "清水混凝土 / SWISS-CONCRETE",
        "bg": "E7E5DF",
        "surface": "F3F1EC",
        "elevated": "FFFFFF",
        "edge": "C3C0B7",
        "ink": "141413",
        "ink2": "4E4D49",
        "muted": "84827B",
        "line": "C9C6BD",
        "accent": "D7261E",
        "accent_ink": "FFFFFF",
        "dark": False,
    },
    "blueprint-studio": {
        "label": "测绘蓝图 / BLUEPRINT-STUDIO",
        "bg": "081729",
        "surface": "0F233D",
        "elevated": "173459",
        "edge": "040C17",
        "ink": "EEF4FA",
        "ink2": "9BB4D0",
        "muted": "5E7FA3",
        "line": "25446B",
        "accent": "F4C430",
        "accent_ink": "081729",
        "dark": True,
    },
    "editorial-vermilion": {
        "label": "宣纸朱砂 / EDITORIAL-VERMILION",
        "bg": "EFECE4",
        "surface": "F7F5EE",
        "elevated": "FDFCF9",
        "edge": "CEC8BC",
        "ink": "1B1917",
        "ink2": "59544C",
        "muted": "8D867B",
        "line": "D5CFC3",
        "accent": "B8292F",
        "accent_ink": "FFFFFF",
        "dark": False,
    },
    "brutalist-signal": {
        "label": "粗野信号 / BRUTALIST-SIGNAL",
        "bg": "101010",
        "surface": "181818",
        "elevated": "232323",
        "edge": "040404",
        "ink": "F5F5F0",
        "ink2": "A3A39E",
        "muted": "696963",
        "line": "32322F",
        "accent": "D4FF00",
        "accent_ink": "101010",
        "dark": True,
    },
    "atelier-sage": {
        "label": "博朗灰绿 / ATELIER-SAGE",
        "bg": "DFE3DE",
        "surface": "ECEFE9",
        "elevated": "F8F9F6",
        "edge": "B5BEB4",
        "ink": "17211C",
        "ink2": "495851",
        "muted": "798981",
        "line": "C1C9C0",
        "accent": "1B6B4F",
        "accent_ink": "F4FBF8",
        "dark": False,
    },
}

FONT_SERIF = "Noto Serif SC"
FONT_SANS = "Noto Sans SC"
FONT_MONO = "Consolas"


def rgb(hex_str: str) -> RGBColor:
    return RGBColor.from_string(hex_str.lstrip("#"))


# ---------------------------------------------------------------------------
# 2. OOXML Native 3D Perspective, Extrusion Thickness & Morph Transitions
# ---------------------------------------------------------------------------
def add_morph_transition(slide, speed: str = "med", duration_ms: Optional[int] = None):
    """Insert ECMA-376 / MS-PPTX compliant Morph transition (<p159:morph/>) with fade fallback.

    duration_ms sets an exact transition length (PowerPoint 2010+ p14:dur); without it the
    speed preset decides (PowerPoint plays fast/med/slow as roughly 0.5/0.75/1.0 s).
    """
    sld = slide._element
    # Remove existing transition/AlternateContent transitions if any
    for child in list(sld):
        if child.tag in (qn("p:transition"), "{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
            sld.remove(child)

    dur_attr = ""
    if duration_ms:
        dur_attr = f' xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="{int(duration_ms)}"'
    trans_xml = (
        f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        f'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        f'  <mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
        f'    <p:transition spd="{speed}"{dur_attr} advClick="1">'
        f'      <p159:morph option="byObject"/>'
        f'    </p:transition>'
        f'  </mc:Choice>'
        f'  <mc:Fallback>'
        f'    <p:transition spd="{speed}" advClick="1">'
        f'      <p:fade/>'
        f'    </p:transition>'
        f'  </mc:Fallback>'
        f'</mc:AlternateContent>'
    )
    trans_el = parse_xml(trans_xml)

    # Exact CT_Slide sequence: cSld, clrMapOvr, transition, timing, extLst
    clr = sld.find(qn("p:clrMapOvr"))
    csld = sld.find(qn("p:cSld"))
    anchor = clr if clr is not None else csld
    if anchor is not None:
        anchor.addnext(trans_el)
    else:
        sld.append(trans_el)


def apply_3d_perspective(
    shape,
    lat_deg: float = 18.0,
    lon_deg: float = 335.0,
    rev_deg: float = 6.0,
    fov_deg: float = 48.0,
    extrusion_pt: float = 14.0,
    edge_hex: str = "06080B",
    camera_preset: str = "perspectiveContrastingLeftFacing",
):
    """
    Apply true native OOXML 3D perspective camera (<a:scene3d>) and physical slab
    extrusion thickness (<a:sp3d>) to any PowerPoint / WPS shape or picture.
    """
    sp_pr = shape._element.find(qn("p:spPr"))
    if sp_pr is None:
        return

    for tag in ("a:scene3d", "a:sp3d"):
        old = sp_pr.find(qn(tag))
        if old is not None:
            sp_pr.remove(old)

    lat = int(round((lat_deg % 360) * 60000))
    lon = int(round((lon_deg % 360) * 60000))
    rev = int(round((rev_deg % 360) * 60000))
    fov = int(round(fov_deg * 60000))
    ext_emu = int(round(extrusion_pt * 12700))

    scene_el = parse_xml(
        f'<a:scene3d {nsdecls("a")}>'
        f'  <a:camera prst="{camera_preset}" fov="{fov}">'
        f'    <a:rot lat="{lat}" lon="{lon}" rev="{rev}"/>'
        f'  </a:camera>'
        f'  <a:lightRig rig="threePt" dir="tl"/>'
        f'</a:scene3d>'
    )
    sp3d_el = parse_xml(
        f'<a:sp3d {nsdecls("a")} extrusionH="{ext_emu}" prstMaterial="matte">'
        f'  <a:bevelT w="25400" h="25400" prst="angle"/>'
        f'  <a:extrusionClr><a:srgbClr val="{edge_hex.lstrip("#")}"/></a:extrusionClr>'
        f'</a:sp3d>'
    )

    ext_lst = sp_pr.find(qn("a:extLst"))
    if ext_lst is not None:
        ext_lst.addprevious(scene_el)
        ext_lst.addprevious(sp3d_el)
    else:
        sp_pr.append(scene_el)
        sp_pr.append(sp3d_el)


def apply_drop_shadow(shape, blur_pt: float = 14.0, dist_pt: float = 10.0, dir_deg: float = 135.0, alpha_pct: int = 58):
    """Add crisp directional offset shadow via OOXML <a:effectLst>."""
    sp_pr = shape._element.find(qn("p:spPr"))
    if sp_pr is None:
        return
    old = sp_pr.find(qn("a:effectLst"))
    if old is not None:
        sp_pr.remove(old)

    blur = int(round(blur_pt * 12700))
    dist = int(round(dist_pt * 12700))
    direction = int(round((dir_deg % 360) * 60000))
    alpha = int(alpha_pct * 1000)

    eff = parse_xml(
        f'<a:effectLst {nsdecls("a")}>'
        f'  <a:outerShdw blurRad="{blur}" dist="{dist}" dir="{direction}" algn="ctr" rotWithShape="0">'
        f'    <a:srgbClr val="000000"><a:alpha val="{alpha}"/></a:srgbClr>'
        f'  </a:outerShdw>'
        f'</a:effectLst>'
    )

    # Insert before scene3d/sp3d/extLst to preserve exact CT_ShapeProperties schema order
    for next_tag in ("a:scene3d", "a:sp3d", "a:extLst"):
        anchor = sp_pr.find(qn(next_tag))
        if anchor is not None:
            anchor.addprevious(eff)
            return
    sp_pr.append(eff)


def set_shape_alpha(shape, alpha_pct: int):
    """Set solidFill alpha transparency (0..100) on a rectangle/shape."""
    sp_pr = shape._element.find(qn("p:spPr"))
    if sp_pr is None:
        return
    sf = sp_pr.find(qn("a:solidFill"))
    if sf is None:
        return
    clr = sf.find(qn("a:srgbClr"))
    if clr is None:
        return
    for old in list(clr):
        if old.tag == qn("a:alpha"):
            clr.remove(old)
    clr.append(parse_xml(f'<a:alpha {nsdecls("a")} val="{alpha_pct * 1000}"/>'))


# ---------------------------------------------------------------------------
# 3. Smart Zero-Distortion Image Helpers (Pillow)
# ---------------------------------------------------------------------------
def fit_image_stream(
    img_path: Path,
    target_w_in: float,
    target_h_in: float,
    dpi: int = 160,
    center: Tuple[float, float] = (0.5, 0.28),
    monochrome_blueprint: bool = False,
) -> io.BytesIO:
    """Crop-fit artwork cleanly to exact box aspect ratio without any stretching."""
    px_w = max(120, int(round(target_w_in * dpi)))
    px_h = max(120, int(round(target_h_in * dpi)))
    with Image.open(img_path) as im:
        im = im.convert("RGB")
        fitted = ImageOps.fit(im, (px_w, px_h), method=Image.Resampling.LANCZOS, centering=center)
        if monochrome_blueprint:
            gray = ImageOps.grayscale(fitted)
            gray = ImageEnhance.Contrast(gray).enhance(1.42)
            gray = ImageEnhance.Brightness(gray).enhance(0.55)
            fitted = gray.convert("RGB")
        buf = io.BytesIO()
        fitted.save(buf, format="JPEG", quality=90, optimize=True)
        buf.seek(0)
        return buf


# ---------------------------------------------------------------------------
# 4. Native Shape & Typography Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, hex_color: str):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = rgb(hex_color)


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_hex: Optional[str] = None,
    line_hex: Optional[str] = None,
    line_pt: float = 0.75,
    alpha_pct: Optional[int] = None,
    name: Optional[str] = None,
):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        sh.name = name
    if fill_hex:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill_hex)
        if alpha_pct is not None:
            set_shape_alpha(sh, alpha_pct)
    else:
        sh.fill.background()
    if line_hex:
        sh.line.color.rgb = rgb(line_hex)
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def add_text(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    size_pt: float = 18,
    color_hex: str = "F3EFE8",
    font_name: str = FONT_SANS,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
    name: Optional[str] = None,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(size_pt)
        run.font.bold = bold
        run.font.color.rgb = rgb(color_hex)
    return tb


def add_chrome(slide, theme: Dict[str, str], page_num: int, total_pages: int, section_tag: str, over_dark_image: bool = False):
    """Minimal gallery page number & clean section label — ZERO Skill attribution or engine watermarks."""
    muted_c = "C6C2BA" if over_dark_image else theme["muted"]
    add_rect(slide, 0.68, 0.38, 0.07, 0.07, fill_hex=theme["accent"])
    add_text(slide, 0.84, 0.31, 6.2, 0.24, section_tag, size_pt=9.5, color_hex=muted_c, font_name=FONT_SANS, bold=False)
    add_text(
        slide, 10.6, 0.31, 2.05, 0.24,
        f"{page_num:02d} / {total_pages:02d}",
        size_pt=9.5, color_hex=muted_c, font_name=FONT_MONO, bold=True, align=PP_ALIGN.RIGHT,
    )


def pick_img(assets_dir: Path, preferred: List[str], fallback_kind: str = "any") -> Optional[Path]:
    for name in preferred:
        p = assets_dir / name
        if p.exists():
            return p
    # Fallback scan
    imgs = sorted([p for p in assets_dir.iterdir() if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
    if not imgs:
        return None
    if fallback_kind != "any":
        for p in imgs:
            if fallback_kind in p.stem.lower():
                return p
    return imgs[0]


# ---------------------------------------------------------------------------
# 5. Build Complete 9-Slide Native .pptx Deck (Fused Absolute Art + 3D Morph)
# ---------------------------------------------------------------------------
def build_deck(assets_dir: Path, out_path: Path, theme_id: str = "gallery-obsidian", spec: Optional[dict] = None):
    theme = THEMES.get(theme_id, THEMES["gallery-obsidian"])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    spec = spec or {}
    title_main = spec.get("title", "光影与秩序")
    subtitle_main = spec.get(
        "subtitle",
        "2026 风格化视觉创意与空间美术指导提案",
    )
    author = spec.get("author", "创意视觉部")
    footer_note = spec.get("footer_note", "2026 年度视觉创意提案 · 仅供内部评审")

    img_cover = pick_img(assets_dir, ["cover_aether.jpg", "cover_wide.jpg", "poster_silk.jpg"], "landscape")
    img_spread = pick_img(assets_dir, ["spread_lady.jpg", "spread_fashion.jpg", "wall_armor.jpg"], "portrait")
    img_curtain = pick_img(assets_dir, ["curtain_ink.jpg", "curtain_wide.jpg", "wall_robe.jpg"], "landscape")
    img_poster = pick_img(assets_dir, ["poster_silk.jpg", "poster_3d.jpg", "cover_wide.jpg"], "landscape")
    img_g1 = pick_img(assets_dir, ["wall_robe.jpg", "gal_guofeng.jpg"], "landscape")
    img_g2 = pick_img(assets_dir, ["wall_armor.jpg", "gal_liminal.jpg"], "portrait")
    img_g3 = pick_img(assets_dir, ["wall_aether.jpg", "gal_cyber.jpg"], "landscape")
    img_g4 = pick_img(assets_dir, ["wall_closeup.jpg", "gal_silhouette.jpg"], "portrait")
    img_sheet1 = pick_img(assets_dir, ["wall_sheet.jpg", "gal_ethereal.jpg"], "landscape")
    img_sheet2 = pick_img(assets_dir, ["wall_sheet_m.jpg", "wall_aether.jpg"], "landscape")
    img_finale = pick_img(assets_dir, ["finale_robe.jpg", "gal_ethereal.jpg", "cover_aether.jpg"], "landscape")

    total = 9

    # =========================================================================
    # SLIDE 1 — Full-Bleed Cinema Art Cover
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, theme["bg"])
    if img_cover:
        s1.shapes.add_picture(fit_image_stream(img_cover, 13.333, 7.5, center=(0.5, 0.35)), Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        # Darkroom directional scrim (left & bottom dark for ultra-crisp white typography)
        add_rect(s1, 0, 0, 13.333, 7.5, fill_hex="090B0E", alpha_pct=46)
        add_rect(s1, 0, 4.15, 13.333, 3.35, fill_hex="090B0E", alpha_pct=62)

    add_chrome(s1, theme, 1, total, "封面 · 视觉提案", over_dark_image=True)
    add_text(s1, 0.68, 3.55, 8.2, 1.45, title_main, size_pt=64, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, line_spacing=1.04)
    add_text(s1, 0.72, 5.15, 7.4, 0.90, subtitle_main, size_pt=16, color_hex="D6D2CA", font_name=FONT_SANS, line_spacing=1.55)

    # Clean Exhibition Spec Card (No Skill/Engine Attribution)
    p_card = add_rect(s1, 9.15, 4.78, 3.50, 1.86, fill_hex="0E1117", line_hex="3C4350", line_pt=0.8, alpha_pct=84)
    apply_drop_shadow(p_card, blur_pt=16, dist_pt=10, alpha_pct=60)
    specs = [
        ("提案团队", author),
        ("交付规格", "16:9 宽银幕"),
        ("提案周期", "2026 Q4"),
    ]
    for i, (k, v) in enumerate(specs):
        yy = 4.98 + i * 0.52
        add_text(s1, 9.38, yy, 1.2, 0.30, k, size_pt=10.5, color_hex="8E96A4", font_name=FONT_SANS)
        add_text(
            s1, 10.55, yy, 1.88, 0.30, v,
            size_pt=11, color_hex=theme["accent"] if i == 2 else "F5F1EA",
            font_name=FONT_SANS, bold=True, align=PP_ALIGN.RIGHT,
        )
        if i < 2:
            add_rect(s1, 9.38, yy + 0.38, 3.04, 0.01, fill_hex="2A303B")

    # =========================================================================
    # SLIDE 2 — Asymmetric High-Fashion Editorial Spread (9:16 Portrait Bleed)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, theme["bg"])
    add_morph_transition(s2)
    add_chrome(s2, theme, 2, total, "02 · 美学原则")

    if img_spread:
        pic2 = s2.shapes.add_picture(fit_image_stream(img_spread, 4.75, 6.20, center=(0.5, 0.22)), Inches(0.68), Inches(0.68), Inches(4.75), Inches(6.20))
        apply_drop_shadow(pic2, blur_pt=18, dist_pt=12, alpha_pct=52)
        add_rect(s2, 0.68, 0.68, 4.75, 6.20, fill_hex=None, line_hex=theme["line"], line_pt=0.8)
        add_rect(s2, 0.86, 6.26, 3.20, 0.42, fill_hex="0B0D10", line_hex="3B4250", line_pt=0.6, alpha_pct=84)
        add_text(s2, 1.00, 6.34, 2.95, 0.26, "图 01 · 竖幅原生比例出血排版", size_pt=9.5, color_hex="EAE6DE", font_name=FONT_SANS)

    add_text(s2, 5.95, 0.92, 6.6, 0.28, "视觉定调", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True)
    add_text(s2, 5.95, 1.28, 6.7, 1.30, "摆脱千篇一律，\n建立作者级视觉语法", size_pt=34, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14)

    rules = [
        ("01", "定向强光源，取代平均打亮", "用 60% 克制暗部衬托唯一视觉焦点，把高光留给轮廓与材质边界。"),
        ("02", "顺应原生画幅，绝不强行裁切", "竖幅走杂志满高跨页，横幅走电影全出血银幕，彻底告别杂乱小方框。"),
        ("03", "空间层次驱动节奏起伏", "安静页留足呼吸感，在核心拆解页通过立体分层让结构一眼读懂。"),
    ]
    for i, (num, h, desc) in enumerate(rules):
        ry = 2.95 + i * 1.28
        add_rect(s2, 5.95, ry, 6.58, 0.012, fill_hex=theme["line"])
        add_text(s2, 5.95, ry + 0.16, 0.72, 0.48, num, size_pt=22, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
        add_text(s2, 6.76, ry + 0.15, 5.75, 0.34, h, size_pt=17, color_hex=theme["ink"], font_name=FONT_SANS, bold=True)
        add_text(s2, 6.76, ry + 0.54, 5.75, 0.62, desc, size_pt=13, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.55)

    # =========================================================================
    # SLIDE 3 — Composition Perspective Blueprint vs Full-Color Art Split
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, theme["bg"])
    add_morph_transition(s3)
    add_chrome(s3, theme, 3, total, "03 · 构图与光影解构")

    add_text(s3, 0.68, 0.74, 6.0, 0.28, "骨架与成图对照", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True)
    add_text(s3, 0.68, 1.06, 9.8, 0.64, "高级视觉不是玄学，是可拆解的构图与灭点秩序", size_pt=30, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

    box_x, box_y, box_w, box_h = 0.68, 1.92, 11.96, 4.78
    half_w = box_w / 2.0
    if img_curtain:
        # Left: Monochrome high-contrast analysis blueprint
        s3.shapes.add_picture(
            fit_image_stream(img_curtain, half_w, box_h, center=(0.35, 0.4), monochrome_blueprint=True),
            Inches(box_x), Inches(box_y), Inches(half_w), Inches(box_h),
        )
        # Right: Full-color stylized masterpiece
        s3.shapes.add_picture(
            fit_image_stream(img_curtain, half_w, box_h, center=(0.65, 0.4), monochrome_blueprint=False),
            Inches(box_x + half_w), Inches(box_y), Inches(half_w), Inches(box_h),
        )

    # Native Editable Vector Blueprint Guides over Left Half
    for gx in (box_x + half_w * 0.33, box_x + half_w * 0.66):
        add_rect(s3, gx, box_y, 0.012, box_h, fill_hex="EAE6DE", alpha_pct=42)
    for gy in (box_y + box_h * 0.33, box_y + box_h * 0.66):
        add_rect(s3, box_x, gy, half_w, 0.012, fill_hex="EAE6DE", alpha_pct=42)

    # Focal Anchor Reticle
    cx, cy = box_x + half_w * 0.56, box_y + box_h * 0.42
    ring = s3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.38), Inches(cy - 0.38), Inches(0.76), Inches(0.76))
    ring.fill.background()
    ring.line.color.rgb = rgb(theme["accent"])
    ring.line.width = Pt(1.8)
    dot = s3.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.07), Inches(cy - 0.07), Inches(0.14), Inches(0.14))
    dot.fill.solid()
    dot.fill.fore_color.rgb = rgb(theme["accent"])
    dot.line.fill.background()

    # Center Split Seam + Badge
    add_rect(s3, box_x + half_w - 0.02, box_y, 0.04, box_h, fill_hex=theme["accent"])
    add_rect(s3, box_x + half_w - 0.58, box_y + box_h / 2 - 0.22, 1.16, 0.44, fill_hex=theme["accent"])
    add_text(s3, box_x + half_w - 0.58, box_y + box_h / 2 - 0.14, 1.16, 0.28, "对比", size_pt=11, color_hex=theme["accent_ink"], font_name=FONT_SANS, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s3, box_x, box_y, box_w, box_h, fill_hex=None, line_hex=theme["line"], line_pt=1.0)

    add_rect(s3, box_x + 0.22, box_y + 0.22, 2.15, 0.36, fill_hex="0B0D10", line_hex="454C59", alpha_pct=84)
    add_text(s3, box_x + 0.34, box_y + 0.27, 1.95, 0.26, "三分线与主光骨架", size_pt=10, color_hex="EAE6DE", font_name=FONT_SANS, bold=True)
    add_rect(s3, box_x + box_w - 2.15, box_y + 0.22, 1.93, 0.36, fill_hex="0B0D10", line_hex=theme["accent"], alpha_pct=84)
    add_text(s3, box_x + box_w - 2.08, box_y + 0.27, 1.75, 0.26, "最终成图效果", size_pt=10, color_hex=theme["accent"], font_name=FONT_SANS, bold=True, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 4 — 2D FLAT POSTER (MORPH PRE-STATE FOR 2D -> 3D PEEL!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, theme["bg"])
    add_morph_transition(s4)
    add_chrome(s4, theme, 4, total, "04 · 平面海报原态")

    add_text(s4, 0.70, 1.18, 4.6, 0.28, "二维平面原态", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True, name="!!morph_kicker")
    add_text(s4, 0.70, 1.54, 4.7, 1.35, "一张严丝合缝的\n视觉主海报", size_pt=34, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14, name="!!morph_heading")
    add_text(
        s4, 0.70, 3.08, 4.4, 1.45,
        "画作、暗角、网格与标题四重视觉元素此刻收束在同一平面内，保持极致克制的呼吸感。",
        size_pt=13.5, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.6, name="!!morph_desc",
    )
    add_rect(s4, 0.70, 4.88, 3.10, 0.52, fill_hex=theme["accent"], name="!!morph_cta")
    add_text(s4, 0.70, 4.99, 3.10, 0.32, "翻至下一页展开空间分层 ▸", size_pt=12, color_hex=theme["accent_ink"], font_name=FONT_SANS, bold=True, align=PP_ALIGN.CENTER, name="!!morph_cta_txt")

    # Right: Stacked 2D Flat Poster Layers (EXACT !! names matched on Slide 5!)
    px, py, pw, ph = 5.95, 1.05, 6.45, 5.45
    if img_poster:
        p1 = s4.shapes.add_picture(fit_image_stream(img_poster, pw, ph, center=(0.5, 0.35)), Inches(px), Inches(py), Inches(pw), Inches(ph))
        p1.name = "!!poster_art"
        apply_drop_shadow(p1, blur_pt=16, dist_pt=10, alpha_pct=55)

    p2 = add_rect(s4, px, py + ph - 1.10, pw, 1.10, fill_hex="0C0E12", line_hex="3F4756", line_pt=0.8, alpha_pct=78, name="!!poster_swatch")
    p3 = add_rect(s4, px + 0.16, py + 0.16, pw - 0.32, ph - 0.32, fill_hex=None, line_hex="E6E2DA", line_pt=1.0, name="!!poster_grid")
    p4 = add_text(s4, px + 0.34, py + ph - 1.04, 4.6, 0.92, "破界", size_pt=46, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, name="!!poster_title")

    # =========================================================================
    # SLIDE 5 — SIGNATURE CLIMAX: NATIVE OOXML 3D PERSPECTIVE 4-LAYER PEEL!
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, theme["bg"])
    add_morph_transition(s5, speed="med")
    add_chrome(s5, theme, 5, total, "05 · 空间透视四层解构")

    add_text(s5, 0.70, 0.96, 4.6, 0.28, "空间分层解构", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True, name="!!morph_kicker")
    add_text(s5, 0.70, 1.32, 4.6, 1.30, "四层立体剥离，\n层次一眼分明", size_pt=34, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14, name="!!morph_heading")
    add_text(
        s5, 0.70, 2.78, 4.3, 0.85,
        "将平面视觉拆解为画作、氛围、网格与排版四重独立空间，每一层均可按需独立微调。",
        size_pt=13, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.55, name="!!morph_desc",
    )

    layer_notes = [
        ("04 · 标题排版层", "高对比粗衬线视觉锚点"),
        ("03 · 构图网格层", "留白安全区与对齐基准"),
        ("02 · 光影暗角层", "压暗底噪，提升文字对比"),
        ("01 · 视觉底图层", "零拉伸高解析主画幅"),
    ]
    for i, (lt, ld) in enumerate(layer_notes):
        ly = 3.92 + i * 0.72
        add_rect(s5, 0.70, ly, 4.10, 0.58, fill_hex=theme["surface"], line_hex=theme["accent"] if i == 0 else theme["line"], line_pt=0.9)
        add_text(s5, 0.86, ly + 0.06, 3.80, 0.24, lt, size_pt=11, color_hex=theme["accent"] if i == 0 else theme["ink"], font_name=FONT_SANS, bold=True)
        add_text(s5, 0.86, ly + 0.30, 3.80, 0.22, ld, size_pt=10.5, color_hex=theme["ink2"], font_name=FONT_SANS)

    # Right: THE SAME 4 !!-named objects tilted in TRUE OOXML 3D PERSPECTIVE + Diagonal Z-Stack Separation!
    bx, by, bw, bh = 5.45, 2.15, 5.30, 3.95
    if img_poster:
        e1 = s5.shapes.add_picture(fit_image_stream(img_poster, bw, bh, center=(0.5, 0.35)), Inches(bx), Inches(by), Inches(bw), Inches(bh))
        e1.name = "!!poster_art"
        apply_drop_shadow(e1, blur_pt=18, dist_pt=14, alpha_pct=65)
        apply_3d_perspective(e1, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=16, edge_hex=theme["edge"])

    e2 = add_rect(s5, bx + 0.62, by - 0.52, bw, bh, fill_hex="141820", line_hex="4A5364", line_pt=1.1, alpha_pct=70, name="!!poster_swatch")
    apply_drop_shadow(e2, blur_pt=16, dist_pt=12, alpha_pct=52)
    apply_3d_perspective(e2, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=10, edge_hex=theme["edge"])

    e3 = add_rect(s5, bx + 1.24, by - 1.04, bw, bh, fill_hex=theme["surface"], line_hex=theme["line"], line_pt=1.5, alpha_pct=34, name="!!poster_grid")
    apply_3d_perspective(e3, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=8, edge_hex=theme["accent"])

    e4_box = add_rect(s5, bx + 1.86, by - 1.56, bw, bh, fill_hex=theme["elevated"], line_hex=theme["accent"], line_pt=2.0, alpha_pct=88)
    apply_drop_shadow(e4_box, blur_pt=20, dist_pt=14, alpha_pct=62)
    apply_3d_perspective(e4_box, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=12, edge_hex=theme["accent"])
    e4_txt = add_text(s5, bx + 2.18, by - 0.45, 4.60, 1.15, "破界", size_pt=46, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, name="!!poster_title")
    apply_3d_perspective(e4_txt, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=0, edge_hex=theme["edge"])

    # =========================================================================
    # SLIDE 6 — 3D SPATIAL MUSEUM GALLERY WALL (Perspectively Angled Boards)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, theme["bg"])
    add_morph_transition(s6)
    add_chrome(s6, theme, 6, total, "06 · 空间画廊展陈")

    add_text(s6, 0.68, 0.74, 6.0, 0.28, "风格矩阵", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True)
    add_text(s6, 0.68, 1.06, 10.5, 0.64, "多风格资产错落展陈，一眼建立美术馆级辨识度", size_pt=30, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

    gallery_specs = [
        (img_g1, 0.72, 2.02, 3.65, 2.35, 10, 344, 2, "01 · 东方电影国风", "perspectiveContrastingLeftFacing"),
        (img_g2, 4.62, 1.92, 2.60, 4.30, 8, 352, 0, "02 · 战甲冷调人像", "perspectiveRelaxedModerately"),
        (img_g3, 7.46, 2.02, 5.15, 2.40, 10, 16, 358, "03 · 空灵白纱宽幅", "perspectiveContrastingRightFacing"),
        (img_g4, 0.72, 4.58, 3.65, 2.05, 8, 346, 1, "04 · 细节微距氛围", "perspectiveContrastingLeftFacing"),
        (img_sheet1, 7.46, 4.62, 5.15, 2.00, 8, 14, 359, "05 · 三视图角色资产", "perspectiveContrastingRightFacing"),
    ]
    for img_p, gx, gy, gw, gh, lat, lon, rev, cap, cam in gallery_specs:
        if img_p:
            pic = s6.shapes.add_picture(fit_image_stream(img_p, gw, gh, center=(0.5, 0.26)), Inches(gx), Inches(gy), Inches(gw), Inches(gh))
            apply_drop_shadow(pic, blur_pt=16, dist_pt=10, alpha_pct=58)
            apply_3d_perspective(pic, lat_deg=lat, lon_deg=lon, rev_deg=rev, fov_deg=44, extrusion_pt=11, edge_hex=theme["edge"], camera_preset=cam)
        add_rect(s6, gx + 0.14, gy + gh - 0.38, 2.35, 0.30, fill_hex="0B0D10", line_hex="444C5A", alpha_pct=84)
        add_text(s6, gx + 0.22, gy + gh - 0.35, 2.20, 0.24, cap, size_pt=9.5, color_hex="F3EFE8", font_name=FONT_SANS, bold=True)

    # =========================================================================
    # SLIDE 7 — ASSET PIPELINE & COMMERCIAL GROWTH PROOF
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, theme["bg"])
    add_morph_transition(s7)
    add_chrome(s7, theme, 7, total, "07 · 商业验证与资产沉淀")

    add_text(s7, 0.68, 0.78, 5.8, 0.28, "视觉增长实测", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True)
    add_text(s7, 0.68, 1.12, 5.8, 1.15, "审美不是炫技，\n是最高杠杆的增长引擎", size_pt=32, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14)
    add_text(s7, 0.68, 2.44, 5.5, 1.32, "123.1W", size_pt=78, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s7, 0.68, 3.82, 5.4, 0.90, "单条高辨识度内容自然触达峰值，转发点赞比逼近 1:1，彻底脱离纯买量内卷。", size_pt=13.5, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.55)

    kpis = [
        ("60×", "交付提速", "高定版式与角色设定流水线化复用"),
        ("100%", "可编辑率", "文字、图形与图层全量支持自由二次精修"),
        ("4 类", "风格母题", "国风电影 / 战甲人像 / 空灵白纱 / 三视图"),
    ]
    for i, (kv, kt, kd) in enumerate(kpis):
        ky = 4.90 + i * 0.66
        add_rect(s7, 0.68, ky, 5.35, 0.54, fill_hex=theme["surface"], line_hex=theme["line"], line_pt=0.8)
        add_text(s7, 0.84, ky + 0.09, 1.10, 0.36, kv, size_pt=17, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
        add_text(s7, 2.02, ky + 0.09, 1.25, 0.34, kt, size_pt=12.5, color_hex=theme["ink"], font_name=FONT_SANS, bold=True)
        add_text(s7, 3.28, ky + 0.12, 2.65, 0.32, kd, size_pt=10.5, color_hex=theme["ink2"], font_name=FONT_SANS)

    # Right: Two Industrial Character Reference Sheets with Subtle 3D Lift
    if img_sheet1:
        sh1 = s7.shapes.add_picture(fit_image_stream(img_sheet1, 5.95, 2.72, center=(0.5, 0.35)), Inches(6.62), Inches(1.05), Inches(5.95), Inches(2.72))
        apply_drop_shadow(sh1, blur_pt=16, dist_pt=10, alpha_pct=55)
        apply_3d_perspective(sh1, lat_deg=6, lon_deg=10, rev_deg=0, fov_deg=42, extrusion_pt=10, edge_hex=theme["edge"], camera_preset="perspectiveContrastingRightFacing")
    if img_sheet2:
        sh2 = s7.shapes.add_picture(fit_image_stream(img_sheet2, 5.95, 2.72, center=(0.5, 0.35)), Inches(6.62), Inches(4.02), Inches(5.95), Inches(2.72))
        apply_drop_shadow(sh2, blur_pt=16, dist_pt=10, alpha_pct=55)
        apply_3d_perspective(sh2, lat_deg=6, lon_deg=10, rev_deg=0, fov_deg=42, extrusion_pt=10, edge_hex=theme["edge"], camera_preset="perspectiveContrastingRightFacing")

    # =========================================================================
    # SLIDE 8 — SIX ANTI-SLOP WORLD PALETTES SPECIMEN BOARD
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, theme["bg"])
    add_morph_transition(s8)
    add_chrome(s8, theme, 8, total, "08 · 色彩与材质体系")

    add_text(s8, 0.68, 0.74, 6.0, 0.28, "视觉色彩规范", size_pt=11, color_hex=theme["accent"], font_name=FONT_SANS, bold=True)
    add_text(s8, 0.68, 1.06, 10.6, 0.64, "六套克制配色方案，适配不同叙事语境", size_pt=30, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

    palette_notes = {
        "gallery-obsidian": "深底暖光高对比 · 适用电影感与科技提案",
        "swiss-concrete": "纸墨高反差 · 适用商业策略与学术答辩",
        "blueprint-studio": "工程测绘蓝 · 适用架构拆解与产品规划",
        "editorial-vermilion": "东方生宣朱砂 · 适用文化与品牌画册",
        "brutalist-signal": "工业碳黑信号黄 · 适用先锋创意发布",
        "atelier-sage": "哑光灰绿 · 适用工业设计与生活方式",
    }
    theme_keys = list(THEMES.keys())
    for idx, tk in enumerate(theme_keys):
        t = THEMES[tk]
        col = idx % 3
        row = idx // 3
        cx = 0.68 + col * 4.08
        cy = 1.98 + row * 2.42
        cw, ch = 3.84, 2.18
        is_cur = tk == theme_id
        card = add_rect(s8, cx, cy, cw, ch, fill_hex=theme["surface"], line_hex=theme["accent"] if is_cur else theme["line"], line_pt=1.8 if is_cur else 0.9)
        apply_drop_shadow(card, blur_pt=12, dist_pt=8, alpha_pct=42)
        for ci, chex in enumerate((t["bg"], t["elevated"], t["accent"])):
            add_rect(s8, cx + 0.22 + ci * 1.15, cy + 0.22, 1.04, 0.44, fill_hex=chex, line_hex=theme["line"], line_pt=0.6)
        name_cn, _ = t["label"].split(" / ")
        add_text(s8, cx + 0.22, cy + 0.84, cw - 0.44, 0.40, name_cn, size_pt=19, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)
        add_text(s8, cx + 0.22, cy + 1.30, cw - 0.44, 0.56, palette_notes[tk], size_pt=11.5, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.45)

    # =========================================================================
    # SLIDE 9 — FULL-BLEED CINEMATIC FINALE
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, theme["bg"])
    add_morph_transition(s9)
    if img_finale:
        s9.shapes.add_picture(fit_image_stream(img_finale, 13.333, 7.5, center=(0.55, 0.3)), Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        add_rect(s9, 0, 0, 13.333, 7.5, fill_hex="090B0E", alpha_pct=56)

    add_chrome(s9, theme, 9, total, "09 · 终章致谢", over_dark_image=True)
    add_text(s9, 0.72, 2.48, 9.8, 1.85, "让每一次表达，\n都拥有值得停留的视觉秩序", size_pt=52, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, line_spacing=1.14)
    add_rect(s9, 0.76, 4.78, 5.40, 0.56, fill_hex="0D1016", line_hex=theme["accent"], line_pt=1.0, alpha_pct=86)
    add_text(s9, 0.96, 4.91, 5.00, 0.34, footer_note, size_pt=12.5, color_hex="EAE6DE", font_name=FONT_SANS)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"OK: Generated native 3D+Morph PPTX ({len(prs.slides)} slides) -> {out_path}")


# ---------------------------------------------------------------------------
# 6. Motif-Morph Deck: one aligned image series + one ring motif (see references/motif-morph-deck.md)
# ---------------------------------------------------------------------------
# All motif geometry is written on a 1920 x 1080 design grid (same numbers as the HTML version).
# Angles follow CSS conic-gradient: 0 = 12 o'clock, clockwise. r0 = inner radius, r1 = outer radius,
# a = start angle, s = sweep. s >= 360 means a closed ring / disc.
GRID_W, GRID_H = 1920, 1080
EMU_PER_PX = 6350  # 13.333 in * 914400 / 1920


def _px(v: float) -> int:
    return int(round(v * EMU_PER_PX))


def fit_variant_bytes(img_path: Path) -> bytes:
    """Cover-fit one series image to exactly 1920x1080 so every variant shares one pixel grid."""
    with Image.open(img_path) as im:
        im = ImageOps.fit(im.convert("RGB"), (GRID_W, GRID_H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=90, optimize=True)
        return buf.getvalue()


def arc_tight_bbox(cx: float, cy: float, r0: float, r1: float, a: float, s: float) -> Tuple[float, float, float, float]:
    """Bounding box of the visible annular sector.

    PowerPoint stretches a picture into the bounding box of the *drawn path* (not the shape frame),
    so the crop must be computed from this box or the image will not line up with the background.
    """
    if s >= 360:
        return cx - r1, cy - r1, cx + r1, cy + r1

    def pt(r, ang):
        t = math.radians(ang)
        return cx + r * math.sin(t), cy - r * math.cos(t)

    pts = [pt(r1, a), pt(r1, a + s)]
    pts += [pt(r0, a), pt(r0, a + s)] if r0 > 0 else [(cx, cy)]
    k = math.ceil(a / 90.0) * 90
    while k <= a + s:
        pts.append(pt(r1, k))
        k += 90
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _arc_adjust(r0: float, r1: float, a: float, s: float, full_from: Optional[Tuple[float, float]] = None):
    """blockArc adj1/adj2/adj3. DrawingML angles start at 3 o'clock, so CSS angle - 90."""
    th = 50000 if r0 <= 0 else int(round(min(0.5, (r1 - r0) / (2.0 * r1)) * 100000))
    if s < 360:
        st = (a - 90) % 360
        en = (a + s - 90) % 360
        return st, en, th
    # Closed ring. Morph interpolates the raw adj values, so pick the closing angles that make the
    # previous slide's sector grow monotonically instead of shrinking and snapping shut.
    if full_from is None:
        return 0.0, 359.99, th
    st0, en0 = full_from
    if abs(en0 - st0) < 1e-6 or (st0, en0) == (0.0, 359.99):  # already closed: keep identical values
        return st0, en0, th
    if en0 < st0:  # sector wraps through 3 o'clock: close at the midpoint
        mid = (st0 + en0) / 2.0
        return mid, mid, th
    return 0.0, 359.99, th


def add_motif_arc(
    slide,
    name: str,
    variant_bytes: bytes,
    cx: float,
    cy: float,
    r0: float,
    r1: float,
    a: float,
    s: float,
    edge_hex: Optional[str] = "F6F1E7",
    shadow: bool = True,
    bevel: bool = True,
    full_from: Optional[Tuple[float, float]] = None,
):
    """A ring / sector / disc showing one variant of the series, aligned pixel-for-pixel with the slide.

    Native picture with blockArc geometry ("crop to shape"). Give the same `!!name` on consecutive
    slides and Morph will rotate, grow and move it; PowerPoint interpolates the arc angles and the crop.
    Returns the picture shape; read `.motif_angles` to feed `full_from` of the next slide.
    """
    x0, y0, d = cx - r1, cy - r1, 2 * r1
    pic = slide.shapes.add_picture(io.BytesIO(variant_bytes), _px(x0), _px(y0), _px(d), _px(d))
    pic.name = name

    st, en, th = _arc_adjust(r0, r1, a, s, full_from)
    bx0, by0, bx1, by1 = arc_tight_bbox(cx, cy, r0, r1, a, s)
    bf = pic._element.find(qn("p:blipFill"))
    src = bf.find(qn("a:srcRect"))
    if src is None:
        src = parse_xml(f'<a:srcRect {nsdecls("a")}/>')
        bf.find(qn("a:blip")).addnext(src)
    pct = lambda v: str(int(round(v * 100000)))  # noqa: E731
    src.set("l", pct(bx0 / GRID_W))
    src.set("t", pct(by0 / GRID_H))
    src.set("r", pct((GRID_W - bx1) / GRID_W))
    src.set("b", pct((GRID_H - by1) / GRID_H))

    geom = pic._element.spPr.find(qn("a:prstGeom"))
    geom.set("prst", "blockArc")
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = parse_xml(f'<a:avLst {nsdecls("a")}/>')
        geom.append(av)
    for c in list(av):
        av.remove(c)
    for n, v in (("adj1", int(round(st * 60000))), ("adj2", int(round(en * 60000))), ("adj3", th)):
        av.append(parse_xml(f'<a:gd {nsdecls("a")} name="{n}" fmla="val {v}"/>'))

    if edge_hex:
        pic.line.color.rgb = rgb(edge_hex)
        pic.line.width = Pt(0.75)
        ln_clr = pic._element.spPr.find(qn("a:ln")).find(qn("a:solidFill")).find(qn("a:srgbClr"))
        ln_clr.append(parse_xml(f'<a:alpha {nsdecls("a")} val="62000"/>'))
    if shadow:
        apply_drop_shadow(pic, blur_pt=14, dist_pt=5, dir_deg=45, alpha_pct=48)
    if bevel:
        sp_pr = pic._element.spPr
        sp_pr.append(parse_xml(
            f'<a:scene3d {nsdecls("a")}><a:camera prst="orthographicFront"/>'
            f'<a:lightRig rig="threePt" dir="t"/></a:scene3d>'))
        sp_pr.append(parse_xml(
            f'<a:sp3d {nsdecls("a")}><a:bevelT w="31750" h="19050" prst="softRound"/></a:sp3d>'))
    pic.motif_angles = (st, en)
    return pic


def add_full_variant(slide, name: str, variant_bytes: bytes):
    pic = slide.shapes.add_picture(io.BytesIO(variant_bytes), 0, 0, _px(GRID_W), _px(GRID_H))
    pic.name = name
    return pic


def add_image_patch(slide, name: str, variant_bytes: bytes, x: float, y: float, w: float, h: float):
    """A rectangle of one variant, cropped to exactly where it sits: covers objects underneath
    with the matching piece of the picture (used to show only half a word on the teaser page)."""
    pic = slide.shapes.add_picture(io.BytesIO(variant_bytes), _px(x), _px(y), _px(w), _px(h))
    pic.name = name
    pic.crop_left, pic.crop_top = x / GRID_W, y / GRID_H
    pic.crop_right, pic.crop_bottom = (GRID_W - x - w) / GRID_W, (GRID_H - y - h) / GRID_H
    return pic


def add_stamp_frame(slide, color_hex: str, inset: float = 46, notch_r: float = 11, step: float = 32, name: str = "!!frame"):
    """Postage-stamp frame: solid border whose inner edge bites into the picture with a row of semicircles."""
    x0, y0, x1, y1 = inset, inset, GRID_W - inset, GRID_H - inset
    nx = max(1, round((x1 - x0) / step))
    ny = max(1, round((y1 - y0) / step))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    seg = 10

    def notch(cxn, cyn, start_deg):
        # semicircle bulging inward (into the picture); angles in screen orientation, y down
        return [(cxn + notch_r * math.cos(math.radians(start_deg - 180 * k / seg)),
                 cyn + notch_r * math.sin(math.radians(start_deg - 180 * k / seg))) for k in range(seg + 1)]

    inner: List[Tuple[float, float]] = [(x0, y0)]
    for i in range(nx):  # top edge, left -> right
        inner += notch(x0 + sx * (i + 0.5), y0, 180)
    inner.append((x1, y0))
    for i in range(ny):  # right edge, top -> bottom
        inner += notch(x1, y0 + sy * (i + 0.5), 270)
    inner.append((x1, y1))
    for i in range(nx - 1, -1, -1):  # bottom edge, right -> left
        inner += notch(x0 + sx * (i + 0.5), y1, 0)
    inner.append((x0, y1))
    for i in range(ny - 1, -1, -1):  # left edge, bottom -> top
        inner += notch(x0, y0 + sy * (i + 0.5), 90)

    fb = slide.shapes.build_freeform(0, 0, scale=EMU_PER_PX)
    fb.add_line_segments([(GRID_W, 0), (GRID_W, GRID_H), (0, GRID_H)], close=True)  # outer, clockwise
    fb.move_to(*inner[0])
    fb.add_line_segments(list(reversed(inner[1:])), close=True)  # inner, counter-clockwise -> hole
    sh = fb.convert_to_shape(0, 0)
    sh.name = name
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(color_hex)
    sh.line.fill.background()
    return sh


def add_gradient_rect(slide, name: str, x: float, y: float, w: float, h: float, stops, path: Optional[str] = None, angle: float = 0):
    """Native gradient rectangle. stops = [(pos 0..100, hex, alpha 0..100)]; path='circle' for a vignette."""
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, _px(x), _px(y), _px(w), _px(h))
    sh.name = name
    sh.line.fill.background()
    gs = "".join(
        f'<a:gs pos="{int(p * 1000)}"><a:srgbClr val="{c}"><a:alpha val="{int(al * 1000)}"/></a:srgbClr></a:gs>'
        for p, c, al in stops
    )
    shade = (f'<a:path path="{path}"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>'
             if path else f'<a:lin ang="{int(angle * 60000)}" scaled="0"/>')
    sp_pr = sh._element.spPr
    for tag in ("a:solidFill", "a:noFill", "a:gradFill"):
        e = sp_pr.find(qn(tag))
        if e is not None:
            sp_pr.remove(e)
    sp_pr.find(qn("a:prstGeom")).addnext(parse_xml(f'<a:gradFill {nsdecls("a")} rotWithShape="1"><a:gsLst>{gs}</a:gsLst>{shade}</a:gradFill>'))
    return sh


def add_px_text(slide, x, y, w, h, text, size_pt, color_hex="F7F3EC", font=FONT_SANS, bold=False,
                align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.2, vertical=False, name=None, shadow=True):
    tb = add_text(slide, x / 144.0, y / 144.0, w / 144.0, h / 144.0, text, size_pt=size_pt, color_hex=color_hex,
                  font_name=font, bold=bold, align=align, valign=valign, line_spacing=line_spacing, name=name)
    if vertical:
        tb.text_frame._txBody.find(qn("a:bodyPr")).set("vert", "eaVert")
    if shadow:  # soft offset shadow for legibility on photos (a shadow, not a glow)
        apply_drop_shadow(tb, blur_pt=9, dist_pt=2, dir_deg=90, alpha_pct=42)
    return tb


MOTIF_DEMO_SPEC = {
    "title": "同一棵树",
    "subtitle": "一组图，五种时辰",
    "note": "年度视觉提案 · 主视觉系列",
    "toc_title": "目录",
    "pages": [
        {"label": "晨曦", "line": "第一缕光落在花上"},
        {"label": "长夏", "line": "叶子最密的时候"},
        {"label": "霜降", "line": "逆光里的一树金色"},
        {"label": "小雪", "line": "留白最多的一页"},
        {"label": "星河", "line": ""},
    ],
}


def build_motif_deck(variant_paths: List[Path], out_path: Path, theme_id: str = "gallery-obsidian",
                     spec: Optional[dict] = None, morph_ms: int = 1100, bevel: bool = True):
    """Cover (rings) -> contents (sector wheel) -> one page per middle variant (edge arc teases the next)
    -> teaser (last variant sweeps in only halfway). 4-6 aligned variants."""
    if not 4 <= len(variant_paths) <= 6:
        raise SystemExit(f"motif deck needs 4-6 aligned variants, got {len(variant_paths)}")
    theme = THEMES.get(theme_id, THEMES["gallery-obsidian"])
    spec = {**MOTIF_DEMO_SPEC, **(spec or {})}
    n = len(variant_paths)
    pages = list(spec["pages"])[:n]
    while len(pages) < n:
        pages.append({"label": f"第 {len(pages) + 1} 章", "line": ""})
    V = [fit_variant_bytes(p) for p in variant_paths]

    prs = Presentation()
    prs.slide_width, prs.slide_height = _px(GRID_W), _px(GRID_H)
    blank = prs.slide_layouts[6]
    total = n + 1  # cover + contents + (n-2) chapters + teaser
    ink, frame_hex = "F7F3EC", theme["bg"]

    def new_slide(idx):
        s = prs.slides.add_slide(blank)
        set_slide_bg(s, frame_hex)
        if idx > 1:
            add_morph_transition(s, speed="slow", duration_ms=morph_ms)
        return s

    def finish(s, idx, left_tint=False):
        if left_tint:
            add_gradient_rect(s, "!!tint_left", 0, 0, 1150, GRID_H, [(0, "040810", 58), (45, "040810", 26), (100, "040810", 0)])
        add_gradient_rect(s, "!!vignette", 0, 0, GRID_W, GRID_H,
                          [(0, "000000", 0), (62, "000000", 0), (100, "000000", 46)], path="circle")

    def chrome(s, idx):
        add_stamp_frame(s, frame_hex)
        add_px_text(s, 1560, 986, 260, 34, f"{idx:02d} / {total:02d}", 10, color_hex="E9E4DA", font=FONT_MONO,
                    align=PP_ALIGN.RIGHT, shadow=False)

    # ---- 1. Cover: base = variant 1, three concentric rings of variants 2..4 around a vertical title
    C = (600, 540)
    cover_rings = [(240, 312, -40, 300), (322, 394, 110, 250), (404, 476, 250, 210)]
    s = new_slide(1)
    add_full_variant(s, "!!full_v1", V[0])
    prev = {}
    for k, (r0, r1, a, sw) in enumerate(cover_rings):
        sh = add_motif_arc(s, f"!!arc_v{k + 2}", V[k + 1], C[0], C[1], r0, r1, a, sw, bevel=bevel)
        prev[k + 2] = sh.motif_angles
    finish(s, 1)
    add_px_text(s, C[0] - 70, C[1] - 228, 140, 456, spec["title"], 54, font=FONT_SERIF, bold=True,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, vertical=True, line_spacing=1.0)
    add_px_text(s, 1120, 660, 640, 70, spec["subtitle"], 24, font=FONT_SERIF, bold=True)
    add_px_text(s, 1122, 740, 640, 40, spec["note"], 12, color_hex="E9E4DA")
    chrome(s, 1)

    # ---- 2. Contents: the rings regroup into an n-sector wheel, one sector per variant
    W0 = (1300, 540)
    wedge = 360.0 / n
    s = new_slide(2)
    add_full_variant(s, "!!full_v1", V[0])
    wheel = {}
    for i in range(n):
        sh = add_motif_arc(s, f"!!arc_v{i + 1}", V[i], W0[0], W0[1], 150, 420, i * wedge + 1, wedge - 2, bevel=bevel)
        wheel[i + 1] = sh.motif_angles
    finish(s, 2, left_tint=True)
    add_px_text(s, 190, 250, 600, 110, spec["toc_title"], 44, font=FONT_SERIF, bold=True)
    for i, pg in enumerate(pages):
        add_px_text(s, 190, 400 + i * 74, 90, 60, f"{i + 1:02d}", 14, color_hex="E9E4DA", font=FONT_MONO, valign=MSO_ANCHOR.MIDDLE)
        add_px_text(s, 280, 400 + i * 74, 520, 60, pg["label"], 20, font=FONT_SERIF, bold=True, valign=MSO_ANCHOR.MIDDLE)
    chrome(s, 2)
    prev = wheel

    # Where each chapter's "next" sliver peeks in from (right edge -> bottom -> top; the left stays clear for text)
    slivers = [
        dict(cx=2100, cy=540, r0=430, r1=560, a=200, s=120),
        dict(cx=960, cy=1250, r0=360, r1=470, a=300, s=110),
        dict(cx=1240, cy=-200, r0=380, r1=480, a=125, s=110),
    ]
    FULL_R = 2300  # a disc this big covers the slide from any centre used here

    # ---- 3..n. One chapter per middle variant: previous variant underneath, current variant
    #      sweeps from its sector / sliver to a full disc, the next variant peeks in at an edge
    under = None
    for v in range(2, n):  # variant index (1-based) shown full on this chapter page
        idx = v + 1
        s = new_slide(idx)
        if under is None:
            add_full_variant(s, "!!full_v1", V[0])
        else:
            add_motif_arc(s, f"!!arc_v{under}", V[under - 1], *under_geom, 0, FULL_R, 0, 360, edge_hex=None,
                          shadow=False, bevel=False, full_from=under_angles)
        cxy = W0 if v == 2 else (sl["cx"], sl["cy"])
        cur = add_motif_arc(s, f"!!arc_v{v}", V[v - 1], cxy[0], cxy[1], 0, FULL_R, 0, 360, edge_hex=None,
                            shadow=False, bevel=False, full_from=prev[v])
        sl = slivers[(v - 2) % len(slivers)]
        nxt = add_motif_arc(s, f"!!arc_v{v + 1}", V[v], sl["cx"], sl["cy"], sl["r0"], sl["r1"], sl["a"], sl["s"], bevel=bevel)
        prev = {v + 1: nxt.motif_angles}
        under, under_geom, under_angles = v, cxy, cur.motif_angles
        finish(s, idx, left_tint=True)
        pg = pages[v - 1]
        add_px_text(s, 190, 330, 400, 40, f"{v:02d}", 14, color_hex="E9E4DA", font=FONT_MONO)
        add_px_text(s, 184, 380, 900, 190, pg["label"], 80, font=FONT_SERIF, bold=True, line_spacing=1.0)
        if pg.get("line"):
            add_px_text(s, 190, 590, 900, 56, pg["line"], 16)
        chrome(s, idx)

    # ---- last: teaser — the last variant sweeps in over only the left half, title cut mid-word
    idx = n + 1
    s = new_slide(idx)
    add_motif_arc(s, f"!!arc_v{under}", V[under - 1], *under_geom, 0, FULL_R, 0, 360, edge_hex=None,
                  shadow=False, bevel=False, full_from=under_angles)
    add_motif_arc(s, f"!!arc_v{n}", V[n - 1], 960, 540, 0, 1110, 180, 180, bevel=bevel)
    finish(s, idx)
    label = pages[n - 1]["label"]
    size_px = 168
    tx = 960 - size_px * (len(label) - 0.5)  # boundary falls through the middle of the last character
    add_px_text(s, 190, 330, 400, 40, f"{n:02d}", 14, color_hex="E9E4DA", font=FONT_MONO)
    add_px_text(s, tx - 6, 380, size_px * len(label) + 40, 190, label, 84, font=FONT_SERIF, bold=True, line_spacing=1.0)
    add_image_patch(s, "patch_half", V[under - 1], 961, 360, 300, 240)
    chrome(s, idx)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"OK: motif-morph PPTX ({len(prs.slides)} slides, {n} variants) -> {out_path}")


def list_variants(arg: str) -> List[Path]:
    p = Path(arg)
    if p.is_dir():
        return sorted(q for q in p.iterdir() if q.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    return [Path(x.strip()) for x in arg.split(",") if x.strip()]


def main():
    parser = argparse.ArgumentParser(description="Build native editable 16:9 .pptx with OOXML 3D perspective & Morph.")
    parser.add_argument("--mode", default="gallery", choices=["gallery", "motif"],
                        help="gallery = 9-slide art-direction deck; motif = image-series + ring-motif Morph deck")
    parser.add_argument("--assets", help="[gallery] directory of compressed artwork images")
    parser.add_argument("--variants", help="[motif] folder (sorted by name) or comma list of 4-6 aligned variants")
    parser.add_argument("--out", required=True, help="Output .pptx file path")
    parser.add_argument("--theme", default="gallery-obsidian", choices=list(THEMES.keys()), help="World palette")
    parser.add_argument("--spec", default=None, help="Optional JSON file with deck copy")
    parser.add_argument("--morph-ms", type=int, default=1100, help="[motif] Morph duration per slide")
    parser.add_argument("--no-bevel", action="store_true", help="[motif] flat rings (no 3D bevel), e.g. for WPS")
    args = parser.parse_args()

    spec = None
    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))

    if args.mode == "motif":
        if not args.variants:
            parser.error("--mode motif needs --variants")
        build_motif_deck(list_variants(args.variants), Path(args.out), theme_id=args.theme, spec=spec,
                         morph_ms=args.morph_ms, bevel=not args.no_bevel)
    else:
        if not args.assets:
            parser.error("--mode gallery needs --assets")
        build_deck(Path(args.assets), Path(args.out), theme_id=args.theme, spec=spec)


if __name__ == "__main__":
    main()
