#!/usr/bin/env python3
"""
build_pptx.py — Native Editable .pptx Builder with OOXML 3D Perspective Illusion & Morph Transitions.

Part of Villainy Perspective PPT Skill v3.0 (by AIGCVillainy / grey7213, MIT License).
Generates 100% native, editable 16:9 PowerPoint / WPS (.pptx) decks featuring:
  - True OOXML <a:scene3d> 3D perspective camera rotation & <a:sp3d> physical extrusion thickness
  - True PowerPoint / WPS Morph (<p159:morph option="byObject"/>) transitions with !! object matching
    so Slide 4 (Flat 2D Poster) smoothly morphs into Slide 5 (4-Layer Exploded 3D Perspective Poster)
  - 6 OKLCH-calibrated Anti-Slop world palettes
  - Zero-distortion smart aspect cropping via Pillow (with upper-third portrait focus)
"""

import argparse
import io
import json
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
def add_morph_transition(slide, speed: str = "med"):
    """Insert ECMA-376 / MS-PPTX compliant Morph transition (<p159:morph/>) with fade fallback."""
    sld = slide._element
    # Remove existing transition/AlternateContent transitions if any
    for child in list(sld):
        if child.tag in (qn("p:transition"), "{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
            sld.remove(child)

    trans_xml = (
        f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
        f'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
        f'  <mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
        f'    <p:transition spd="{speed}" advClick="1">'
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
    """Subtle architectural frame & corner metadata (never generic SaaS headers)."""
    line_c = "3A404B" if over_dark_image else theme["line"]
    muted_c = "B8B4AC" if over_dark_image else theme["muted"]
    add_rect(slide, 0.34, 0.24, 12.65, 7.02, fill_hex=None, line_hex=line_c, line_pt=0.6)
    add_rect(slide, 0.50, 0.37, 0.08, 0.08, fill_hex=theme["accent"])
    add_text(slide, 0.66, 0.31, 6.0, 0.24, section_tag, size_pt=9.5, color_hex=muted_c, font_name=FONT_MONO, bold=True)
    add_text(
        slide, 9.8, 0.31, 3.0, 0.24,
        f"{page_num:02d} / {total_pages:02d}",
        size_pt=9.5, color_hex=muted_c, font_name=FONT_MONO, bold=True, align=PP_ALIGN.RIGHT,
    )
    add_text(
        slide, 0.50, 6.96, 7.5, 0.22,
        f"VILLAINY PERSPECTIVE ENGINE v3.0 · NATIVE EDITABLE PPTX · {theme['label']}",
        size_pt=8.5, color_hex=muted_c, font_name=FONT_MONO,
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
    title_main = spec.get("title", "绝对视觉")
    subtitle_main = spec.get(
        "subtitle",
        "当风格化 Midjourney 艺术资产遇上建筑级空间透视与原生平滑切换——\n2026 AI 视觉创意指导与商业化提案。",
    )
    author = spec.get("author", "AIGCVillainy")
    repo_url = spec.get("repo", "github.com/grey7213/villainy-perspective-ppt")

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

    add_chrome(s1, theme, 1, total, "§ 01 · AI VISUAL DIRECTION & SPATIAL PROPOSAL", over_dark_image=True)
    add_text(s1, 0.72, 3.15, 7.8, 0.32, "STYLIZED ART DIRECTION · 2026 ANNUAL DECK", size_pt=11, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s1, 0.68, 3.55, 8.2, 1.55, title_main, size_pt=72, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, line_spacing=1.02)
    add_text(s1, 0.72, 5.18, 7.4, 1.15, subtitle_main, size_pt=16, color_hex="D2CEC6", font_name=FONT_SANS, line_spacing=1.5)

    # Floating Museum Spec Placard
    p_card = add_rect(s1, 8.85, 4.45, 3.80, 2.20, fill_hex="0E1117", line_hex="454C59", line_pt=1.0, alpha_pct=86)
    apply_drop_shadow(p_card, blur_pt=16, dist_pt=12, alpha_pct=64)
    specs = [
        ("CURATOR", author),
        ("FORMAT", "16:9 NATIVE .PPTX"),
        ("ENGINE", "OOXML 3D + MORPH"),
        ("LICENSE", "MIT OPEN SOURCE"),
    ]
    for i, (k, v) in enumerate(specs):
        yy = 4.62 + i * 0.48
        add_text(s1, 9.08, yy, 1.4, 0.30, k, size_pt=10, color_hex="8A92A0", font_name=FONT_MONO, bold=True)
        add_text(
            s1, 10.45, yy, 2.0, 0.30, v,
            size_pt=10.5, color_hex=theme["accent"] if i == 2 else "F5F1EA",
            font_name=FONT_MONO if i > 0 else FONT_SANS, bold=True, align=PP_ALIGN.RIGHT,
        )
        if i < 3:
            add_rect(s1, 9.08, yy + 0.36, 3.36, 0.01, fill_hex="2A303B")

    # =========================================================================
    # SLIDE 2 — Asymmetric High-Fashion Editorial Spread (9:16 Portrait Bleed)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, theme["bg"])
    add_morph_transition(s2)
    add_chrome(s2, theme, 2, total, "§ 02 · ANTI-SLOP EDITORIAL MANIFESTO")

    if img_spread:
        pic2 = s2.shapes.add_picture(fit_image_stream(img_spread, 4.75, 6.20, center=(0.5, 0.22)), Inches(0.68), Inches(0.68), Inches(4.75), Inches(6.20))
        apply_drop_shadow(pic2, blur_pt=18, dist_pt=12, alpha_pct=52)
        add_rect(s2, 0.68, 0.68, 4.75, 6.20, fill_hex=None, line_hex=theme["line"], line_pt=1.0)
        add_rect(s2, 0.86, 6.24, 4.39, 0.46, fill_hex="0B0D10", line_hex="3B4250", line_pt=0.75, alpha_pct=84)
        add_text(s2, 1.00, 6.33, 4.10, 0.28, "FIG 01 · PORTRAIT BLEED · 9:16 NATIVE ASPECT", size_pt=9.5, color_hex="EAE6DE", font_name=FONT_MONO)

    add_text(s2, 5.95, 0.88, 6.6, 0.28, "VISUAL DISCIPLINE · 反 AI 味美术法则", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s2, 5.95, 1.24, 6.7, 1.35, "摆脱 AI 糖水片，\n建立作者级视觉语法", size_pt=40, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.12)

    rules = [
        ("01", "定向强光源，取代平均打亮", "拒绝塑料磨皮与无方向泛光，让 60% 暗部衬托唯一焦点，把高光留给材质边界。"),
        ("02", "原生画幅呼吸，绝不拉伸裁切", "竖图做满高出血杂志跨页，横图做全出血电影银幕，彻底消灭丑陋圆角小盒子。"),
        ("03", "原生 3D 透视 + 平滑切换（Morph）", "在真实可编辑 .pptx 内写入 OOXML 3D 镜头与厚度，全屏放映直出空间纵深动效。"),
    ]
    for i, (num, h, desc) in enumerate(rules):
        ry = 2.95 + i * 1.28
        add_rect(s2, 5.95, ry, 6.58, 0.015, fill_hex=theme["line"])
        add_text(s2, 5.95, ry + 0.16, 0.72, 0.50, num, size_pt=24, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
        add_text(s2, 6.76, ry + 0.15, 5.75, 0.36, h, size_pt=19, color_hex=theme["ink"], font_name=FONT_SANS, bold=True)
        add_text(s2, 6.76, ry + 0.56, 5.75, 0.62, desc, size_pt=13, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.45)

    # =========================================================================
    # SLIDE 3 — Composition Perspective Blueprint vs Full-Color Art Split
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, theme["bg"])
    add_morph_transition(s3)
    add_chrome(s3, theme, 3, total, "§ 03 · COMPOSITION & PERSPECTIVE ANATOMY")

    add_text(s3, 0.68, 0.72, 8.8, 0.28, "BLUEPRINT VS MASTERPIECE · 光影骨架与成图对照", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s3, 0.68, 1.04, 9.8, 0.68, "高级视觉不是玄学，是可拆解的构图与灭点秩序", size_pt=32, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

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
    add_rect(s3, box_x + half_w - 0.68, box_y + box_h / 2 - 0.24, 1.36, 0.48, fill_hex=theme["accent"])
    add_text(s3, box_x + half_w - 0.68, box_y + box_h / 2 - 0.16, 1.36, 0.32, "◀ SPLIT ▶", size_pt=11, color_hex=theme["accent_ink"], font_name=FONT_MONO, bold=True, align=PP_ALIGN.CENTER)
    add_rect(s3, box_x, box_y, box_w, box_h, fill_hex=None, line_hex=theme["line"], line_pt=1.2)

    add_rect(s3, box_x + 0.22, box_y + 0.22, 3.05, 0.36, fill_hex="0B0D10", line_hex="454C59", alpha_pct=84)
    add_text(s3, box_x + 0.34, box_y + 0.27, 2.85, 0.26, "PERSPECTIVE & LIGHTING GRID", size_pt=9.5, color_hex="EAE6DE", font_name=FONT_MONO, bold=True)
    add_rect(s3, box_x + box_w - 2.92, box_y + 0.22, 2.70, 0.36, fill_hex="0B0D10", line_hex=theme["accent"], alpha_pct=84)
    add_text(s3, box_x + box_w - 2.84, box_y + 0.27, 2.55, 0.26, "FINAL STYLIZED ARTWORK", size_pt=9.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # SLIDE 4 — 2D FLAT POSTER (MORPH PRE-STATE FOR 2D -> 3D PEEL!)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, theme["bg"])
    add_morph_transition(s4)
    add_chrome(s4, theme, 4, total, "§ 04 · SIGNATURE ILLUSION (STAGE 1/2 · 2D FLAT POSTER)")

    add_text(s4, 0.70, 1.18, 4.6, 0.28, "MORPH 2D → 3D · 扁平海报原态", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True, name="!!morph_kicker")
    add_text(s4, 0.70, 1.56, 4.7, 1.40, "一张严丝合缝的\n2D 先锋视觉海报", size_pt=36, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.12, name="!!morph_heading")
    add_text(
        s4, 0.70, 3.16, 4.5, 1.60,
        "所有图层此刻完全贴合在同一个二维平面上。\n\n全屏放映（F5）时按下下一页，PowerPoint / WPS 原生「平滑切换（Morph）」将把右侧海报瞬间折入 3D 透视空间并剥离四层立体厚度。",
        size_pt=14, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.6, name="!!morph_desc",
    )
    add_rect(s4, 0.70, 5.10, 3.45, 0.56, fill_hex=theme["accent"], name="!!morph_cta")
    add_text(s4, 0.70, 5.22, 3.45, 0.34, "按 [→] 触发原生 3D 透视剥离 ▸", size_pt=12.5, color_hex=theme["accent_ink"], font_name=FONT_SANS, bold=True, align=PP_ALIGN.CENTER, name="!!morph_cta_txt")

    # Right: Stacked 2D Flat Poster Layers (EXACT !! names matched on Slide 5!)
    px, py, pw, ph = 5.95, 1.05, 6.45, 5.45
    if img_poster:
        p1 = s4.shapes.add_picture(fit_image_stream(img_poster, pw, ph, center=(0.5, 0.35)), Inches(px), Inches(py), Inches(pw), Inches(ph))
        p1.name = "!!poster_art"
        apply_drop_shadow(p1, blur_pt=16, dist_pt=10, alpha_pct=55)

    p2 = add_rect(s4, px, py + ph - 1.10, pw, 1.10, fill_hex="0C0E12", line_hex="3F4756", line_pt=0.8, alpha_pct=78, name="!!poster_swatch")
    p3 = add_rect(s4, px + 0.16, py + 0.16, pw - 0.32, ph - 0.32, fill_hex=None, line_hex="E6E2DA", line_pt=1.0, name="!!poster_grid")
    p4 = add_text(s4, px + 0.34, py + ph - 1.06, 4.8, 0.96, "破界 · FORM", size_pt=48, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, name="!!poster_title")

    # =========================================================================
    # SLIDE 5 — SIGNATURE CLIMAX: NATIVE OOXML 3D PERSPECTIVE 4-LAYER PEEL!
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, theme["bg"])
    add_morph_transition(s5, speed="med")
    add_chrome(s5, theme, 5, total, "§ 05 · SIGNATURE ILLUSION (STAGE 2/2 · NATIVE 3D PERSPECTIVE PEEL)")

    add_text(s5, 0.70, 0.96, 4.6, 0.28, "OOXML <a:scene3d> + <a:sp3d> · 真 3D 空间剥离", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True, name="!!morph_kicker")
    add_text(s5, 0.70, 1.32, 4.6, 1.35, "四层立体剥离，\n且每一层都可双击编辑", size_pt=34, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14, name="!!morph_heading")
    add_text(
        s5, 0.70, 2.82, 4.3, 0.90,
        "非截屏死图——右侧四块带 14pt 实体厚度的 3D 透视板材均为原生 PowerPoint / WPS 对象。",
        size_pt=13.5, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.55, name="!!morph_desc",
    )

    layer_notes = [
        ("L04 · 巨型排版层", "Noto Serif SC 粗衬线浮动主标"),
        ("L03 · 建筑网格层", "瑞士标尺框线与光学构图基准"),
        ("L02 · 色谱暗角层", "压暗底噪并锁定主视觉色卡"),
        ("L01 · MJ 原图实板", "1600px 零拉伸艺术底图 + 3D 厚度"),
    ]
    for i, (lt, ld) in enumerate(layer_notes):
        ly = 3.92 + i * 0.72
        add_rect(s5, 0.70, ly, 4.10, 0.58, fill_hex=theme["surface"], line_hex=theme["accent"] if i == 0 else theme["line"], line_pt=0.9)
        add_text(s5, 0.86, ly + 0.06, 3.80, 0.24, lt, size_pt=11, color_hex=theme["accent"] if i == 0 else theme["ink"], font_name=FONT_MONO, bold=True)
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
    e4_txt = add_text(s5, bx + 2.18, by - 0.45, 4.60, 1.15, "破界 · FORM", size_pt=48, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, name="!!poster_title")
    apply_3d_perspective(e4_txt, lat_deg=24, lon_deg=332, rev_deg=8, fov_deg=50, extrusion_pt=0, edge_hex=theme["edge"])

    # =========================================================================
    # SLIDE 6 — 3D SPATIAL MUSEUM GALLERY WALL (Perspectively Angled Boards)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, theme["bg"])
    add_morph_transition(s6)
    add_chrome(s6, theme, 6, total, "§ 06 · 3D SPATIAL MUSEUM GALLERY WALL")

    add_text(s6, 0.68, 0.72, 9.0, 0.28, "CURATED STYLE UNIVERSE · 3D 透视展厅画廊墙", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s6, 0.68, 1.04, 10.5, 0.64, "多风格资产错落展陈，一眼建立美术馆级辨识度", size_pt=32, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

    gallery_specs = [
        (img_g1, 0.72, 2.02, 3.65, 2.35, 10, 344, 2, "01 · 东方 3D 电影国风", "perspectiveContrastingLeftFacing"),
        (img_g2, 4.62, 1.92, 2.60, 4.30, 8, 352, 0, "02 · 战甲冷调人像", "perspectiveRelaxedModerately"),
        (img_g3, 7.46, 2.02, 5.15, 2.40, 10, 16, 358, "03 · 空灵白纱宽幅", "perspectiveContrastingRightFacing"),
        (img_g4, 0.72, 4.58, 3.65, 2.05, 8, 346, 1, "04 · 细节微距氛围", "perspectiveContrastingLeftFacing"),
        (img_sheet1, 7.46, 4.62, 5.15, 2.00, 8, 14, 359, "05 · 三视图美术资产", "perspectiveContrastingRightFacing"),
    ]
    for img_p, gx, gy, gw, gh, lat, lon, rev, cap, cam in gallery_specs:
        if img_p:
            pic = s6.shapes.add_picture(fit_image_stream(img_p, gw, gh, center=(0.5, 0.26)), Inches(gx), Inches(gy), Inches(gw), Inches(gh))
            apply_drop_shadow(pic, blur_pt=16, dist_pt=10, alpha_pct=58)
            apply_3d_perspective(pic, lat_deg=lat, lon_deg=lon, rev_deg=rev, fov_deg=44, extrusion_pt=11, edge_hex=theme["edge"], camera_preset=cam)
        add_rect(s6, gx + 0.14, gy + gh - 0.38, 2.45, 0.30, fill_hex="0B0D10", line_hex="444C5A", alpha_pct=84)
        add_text(s6, gx + 0.22, gy + gh - 0.35, 2.30, 0.24, cap, size_pt=9.5, color_hex="F3EFE8", font_name=FONT_MONO, bold=True)

    # =========================================================================
    # SLIDE 7 — ASSET PIPELINE & COMMERCIAL GROWTH PROOF
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, theme["bg"])
    add_morph_transition(s7)
    add_chrome(s7, theme, 7, total, "§ 07 · VISUAL ASSET PIPELINE & COMMERCIAL ROI")

    add_text(s7, 0.68, 0.78, 5.8, 0.28, "FROM AESTHETICS TO REACH · 视觉护城河实测", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s7, 0.68, 1.12, 5.8, 1.15, "审美不是炫技，\n是最高杠杆的增长引擎", size_pt=34, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True, line_spacing=1.14)
    add_text(s7, 0.68, 2.48, 5.5, 1.35, "123.1W", size_pt=82, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s7, 0.68, 3.86, 5.4, 0.90, "单条高辨识度内容自然触达峰值，转发点赞比逼近 1:1，彻底脱离“纯流量买量”内卷。", size_pt=14, color_hex=theme["ink2"], font_name=FONT_SANS, line_spacing=1.55)

    kpis = [
        ("60×", "交付提速", "从通宵手搓排版到 Skill 一键直出原生 PPTX"),
        ("100%", "可编辑率", "原生文字 / 矢量 / 3D 图层，WPS 与 PPT 通用"),
        ("0 元", "边际成本", "零付费模板订阅，开源社区持续复用迭代"),
    ]
    for i, (kv, kt, kd) in enumerate(kpis):
        ky = 4.92 + i * 0.66
        add_rect(s7, 0.68, ky, 5.35, 0.54, fill_hex=theme["surface"], line_hex=theme["line"], line_pt=0.8)
        add_text(s7, 0.84, ky + 0.09, 1.10, 0.36, kv, size_pt=18, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
        add_text(s7, 2.02, ky + 0.08, 1.30, 0.34, kt, size_pt=13, color_hex=theme["ink"], font_name=FONT_SANS, bold=True)
        add_text(s7, 3.30, ky + 0.12, 2.65, 0.32, kd, size_pt=10.5, color_hex=theme["ink2"], font_name=FONT_SANS)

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
    add_chrome(s8, theme, 8, total, "§ 08 · SIX OKLCH ANTI-SLOP WORLD PALETTES")

    add_text(s8, 0.68, 0.72, 8.8, 0.28, "DESIGN TOKEN LIBRARY · 六套非默认建筑画册色板", size_pt=10.5, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s8, 0.68, 1.04, 10.6, 0.64, "一行参数切换整套 PPT 世界观，永远告别紫蓝默认风", size_pt=32, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)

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
        name_cn, name_en = t["label"].split(" / ")
        add_text(s8, cx + 0.22, cy + 0.82, cw - 0.44, 0.42, name_cn, size_pt=20, color_hex=theme["ink"], font_name=FONT_SERIF, bold=True)
        add_text(s8, cx + 0.22, cy + 1.28, cw - 0.44, 0.34, f"--theme {tk}", size_pt=11, color_hex=theme["accent"] if is_cur else theme["ink2"], font_name=FONT_MONO, bold=is_cur)
        add_text(s8, cx + 0.22, cy + 1.66, cw - 0.44, 0.32, f"BG #{t['bg']} · ACCENT #{t['accent']}", size_pt=9.5, color_hex=theme["muted"], font_name=FONT_MONO)

    # =========================================================================
    # SLIDE 9 — FULL-BLEED CINEMATIC FINALE
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, theme["bg"])
    add_morph_transition(s9)
    if img_finale:
        s9.shapes.add_picture(fit_image_stream(img_finale, 13.333, 7.5, center=(0.55, 0.3)), Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        add_rect(s9, 0, 0, 13.333, 7.5, fill_hex="090B0E", alpha_pct=56)

    add_chrome(s9, theme, 9, total, "§ 09 · OPEN SOURCE DESIGN SKILL · MIT LICENSE", over_dark_image=True)
    add_text(s9, 0.76, 2.05, 8.2, 0.32, "NATIVE EDITABLE PPTX · READY FOR DOUBAO WORK & WPS", size_pt=11, color_hex=theme["accent"], font_name=FONT_MONO, bold=True)
    add_text(s9, 0.72, 2.48, 9.8, 1.90, "把绝对审美，\n变成人人可编辑的 PPT 技能", size_pt=56, color_hex="F5F1EA", font_name=FONT_SERIF, bold=True, line_spacing=1.12)
    add_rect(s9, 0.76, 4.78, 6.20, 0.62, fill_hex="0D1016", line_hex=theme["accent"], line_pt=1.2, alpha_pct=88)
    add_text(s9, 0.96, 4.92, 5.80, 0.36, f"{repo_url}  ·  by {author}", size_pt=13, color_hex="F5F1EA", font_name=FONT_MONO, bold=True)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"OK: Generated native 3D+Morph PPTX ({len(prs.slides)} slides) -> {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Build native editable 16:9 .pptx with OOXML 3D perspective & Morph.")
    parser.add_argument("--assets", required=True, help="Directory of compressed artwork images")
    parser.add_argument("--out", required=True, help="Output .pptx file path")
    parser.add_argument("--theme", default="gallery-obsidian", choices=list(THEMES.keys()), help="World palette")
    parser.add_argument("--spec", default=None, help="Optional JSON file with title/subtitle/author/repo")
    args = parser.parse_args()

    spec = None
    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))

    build_deck(Path(args.assets), Path(args.out), theme_id=args.theme, spec=spec)


if __name__ == "__main__":
    main()
