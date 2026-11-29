#!/usr/bin/env python3
"""
demo_variants.py — paint a placeholder "one composition, five moods" image series.

Every variant is drawn from the same seeded geometry (ridges, tree, canopy, particles),
so the five images line up pixel for pixel, the same way an img2img series from
豆包 / Midjourney should ("keep composition, change only season and light").
Use it to test a motif-morph deck before the real images exist; replace the files
with the user's own series for delivery.

Only Pillow is required.

    python scripts/demo_variants.py --out examples/assets/four-seasons
"""

import argparse
import math
import random
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1920, 1080
SS = 2  # supersampling factor for the vector parts

Color = Tuple[int, int, int]


def hx(s: str) -> Color:
    s = s.lstrip("#")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def mix(a: Color, b: Color, t: float) -> Color:
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore


# Five moods of the same scene. Keys are stable file stems (v1..v5).
VARIANTS: Dict[str, dict] = {
    "v1": dict(
        label="晨曦",
        sky=[(0.00, "#232A57"), (0.42, "#8A6FA8"), (0.70, "#E3A6B8"), (1.00, "#F7D3BE")],
        sun=((0.66, 0.40), "#FFE9D6", 0.95),
        ridges=["#8C7BA6", "#6B5E8C", "#4A4268"],
        haze="#EDBFCB",
        canopy=["#F2B3CC", "#E58FB2", "#FAD6E4", "#D27399", "#F7C4D6"],
        trunk="#2B2338",
        ground="#2C2640",
        particles="petal",
    ),
    "v2": dict(
        label="长夏",
        sky=[(0.00, "#0F4C8A"), (0.45, "#3C8FD0"), (0.80, "#9FD2EE"), (1.00, "#D9EEF4")],
        sun=((0.66, 0.22), "#FFFBEA", 1.0),
        ridges=["#6FA3B8", "#4D8494", "#2F6470"],
        haze="#BFE3EC",
        canopy=["#2F7D3C", "#3F9A48", "#256B33", "#5DB25A", "#1E5A2C"],
        trunk="#1E2A1C",
        ground="#1F3A22",
        particles="mote",
    ),
    "v3": dict(
        label="霜降",
        sky=[(0.00, "#3B2A4A"), (0.40, "#B8574A"), (0.72, "#F0A04B"), (1.00, "#FFD9A0")],
        sun=((0.66, 0.48), "#FFE2A8", 1.0),
        ridges=["#B9715A", "#8C4E45", "#5C3236"],
        haze="#F6B77A",
        canopy=["#E8892E", "#F2B13E", "#C9521F", "#F7C85A", "#A8401E"],
        trunk="#2A1714",
        ground="#3A1E18",
        particles="leaf",
    ),
    "v4": dict(
        label="小雪",
        sky=[(0.00, "#7D8794"), (0.50, "#B9C1C9"), (0.85, "#DCE1E5"), (1.00, "#EEF0F1")],
        sun=((0.66, 0.30), "#FFFFFF", 0.45),
        ridges=["#A6AFB8", "#87929D", "#66717E"],
        haze="#E6EAEC",
        canopy=["#F4F6F7", "#E2E7EA", "#FFFFFF", "#CBD3D9", "#EDF1F3"],
        trunk="#3A3F47",
        ground="#D7DCE0",
        particles="snow",
    ),
    "v5": dict(
        label="星河",
        sky=[(0.00, "#04070F"), (0.45, "#0B1A36"), (0.80, "#16305A"), (1.00, "#2A4470")],
        sun=((0.66, 0.30), "#9FB8FF", 0.30),
        ridges=["#1D2D4A", "#14223B", "#0C162B"],
        haze="#2D4672",
        canopy=["#0A1222", "#0E182B", "#081020", "#121D33", "#0B1426"],
        trunk="#060B16",
        ground="#070C18",
        particles="star",
    ),
}


# ---------------------------------------------------------------------------
# Shared geometry (identical for every variant)
# ---------------------------------------------------------------------------
def ridge_y(x: float, layer: int) -> float:
    base = [0.60, 0.67, 0.75][layer] * H
    amp = [70, 60, 44][layer]
    phases = [(0.0021, 1.3), (0.0047, 0.4), (0.0113, 2.2), (0.0251, 0.9)]
    y = 0.0
    for k, (f, p) in enumerate(phases):
        y += math.sin(x * f * (1 + layer * 0.37) + p + layer * 1.7) * amp / (k + 1)
    return base - y


def ground_y(x: float) -> float:
    # A low hill rising toward the tree on the right
    t = x / W
    return H * (0.93 - 0.10 * math.exp(-((t - 0.74) ** 2) / 0.035))


def build_geometry(seed: int = 7) -> dict:
    rng = random.Random(seed)
    branches: List[Tuple[float, float, float, float, float]] = []  # x0,y0,x1,y1,width
    tips: List[Tuple[float, float]] = []

    def grow(x, y, ang, length, width, depth):
        x1 = x + math.cos(ang) * length
        y1 = y - math.sin(ang) * length
        branches.append((x, y, x1, y1, width))
        if depth == 0 or length < 26:
            tips.append((x1, y1))
            return
        n = 3 if depth > 3 and rng.random() < 0.45 else 2
        for i in range(n):
            spread = rng.uniform(0.30, 0.58)
            da = (-spread if i == 0 else spread) if n == 2 else (-spread, 0.04, spread)[i]
            grow(x1, y1, ang + da + rng.uniform(-0.08, 0.08), length * rng.uniform(0.70, 0.80),
                 width * 0.68, depth - 1)

    root_x = W * 0.735
    grow(root_x, ground_y(root_x) + 6, math.radians(95), 250, 46, 7)

    blobs = []  # x, y, r, palette index
    for (tx, ty) in tips:
        for _ in range(11):
            blobs.append((tx + rng.gauss(0, 36), ty + rng.gauss(0, 28), rng.uniform(10, 30), rng.randrange(5)))
    blobs.sort(key=lambda b: b[1])  # paint top to bottom so lower clusters overlap

    parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.0), rng.uniform(0, math.pi)) for _ in range(260)]
    stars = [(rng.uniform(0, W), rng.uniform(0, H * 0.62), rng.uniform(0.6, 2.4), rng.random()) for _ in range(900)]
    grain = Image.frombytes("L", (W, H), random.Random(seed + 1).randbytes(W * H)).filter(ImageFilter.GaussianBlur(0.6))
    return dict(branches=branches, blobs=blobs, parts=parts, stars=stars, grain=grain)


# ---------------------------------------------------------------------------
# Painter
# ---------------------------------------------------------------------------
def paint(v: dict, g: dict) -> Image.Image:
    # Sky gradient
    sky = Image.new("RGB", (1, H))
    stops = [(p, hx(c)) for p, c in v["sky"]]
    for y in range(H):
        t = y / (H - 1)
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                u = (t - stops[i][0]) / (stops[i + 1][0] - stops[i][0])
                sky.putpixel((0, y), mix(stops[i][1], stops[i + 1][1], u))
                break
    img = sky.resize((W, H))

    # Sun / light source glow (part of the photo, not a UI effect)
    (sx, sy), scol, strength = v["sun"]
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    for r, a in ((520, 40), (320, 70), (170, 120), (70, 230)):
        gd.ellipse((sx * W - r, sy * H - r, sx * W + r, sy * H + r), fill=int(a * strength))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.composite(Image.new("RGB", (W, H), hx(scol)), img, glow)

    # Stars and milky band (night only)
    if v["particles"] == "star":
        band = Image.new("L", (W, H), 0)
        bd = ImageDraw.Draw(band)
        bd.polygon([(W * 0.05, H * 0.62), (W * 0.30, H * 0.0), (W * 0.48, H * 0.0), (W * 0.22, H * 0.62)], fill=70)
        band = band.filter(ImageFilter.GaussianBlur(120))
        img = Image.composite(Image.new("RGB", (W, H), hx("#5A6FA8")), img, band)
        sd = ImageDraw.Draw(img)
        for (x, y, r, b) in g["stars"]:
            c = mix(hx("#9FB3E0"), hx("#FFFFFF"), b)
            sd.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=c)

    # Ridges with aerial haze, drawn supersampled
    big = img.resize((W * SS, H * SS), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(big)
    for layer in range(3):
        col = hx(v["ridges"][layer])
        pts = [(x * SS, ridge_y(x, layer) * SS) for x in range(0, W + 8, 8)]
        d.polygon(pts + [(W * SS, H * SS), (0, H * SS)], fill=col)
    img = big.resize((W, H), Image.Resampling.LANCZOS)
    fog = Image.linear_gradient("L").resize((W, H))  # 0 at top -> 255 at bottom
    fog = fog.point(lambda p: int(max(0, 120 - abs(p - 175) * 1.6)))
    img = Image.composite(Image.new("RGB", (W, H), hx(v["haze"])), img, fog)

    # Ground, tree, canopy
    big = img.resize((W * SS, H * SS), Image.Resampling.BILINEAR)
    d = ImageDraw.Draw(big)
    gpts = [(x * SS, ground_y(x) * SS) for x in range(0, W + 8, 8)]
    d.polygon(gpts + [(W * SS, H * SS), (0, H * SS)], fill=hx(v["ground"]))
    for (x0, y0, x1, y1, wd) in g["branches"]:
        d.line((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=hx(v["trunk"]), width=max(2, int(wd * SS)))
        r = wd * SS / 2
        d.ellipse((x1 * SS - r, y1 * SS - r, x1 * SS + r, y1 * SS + r), fill=hx(v["trunk"]))
    pal = [hx(c) for c in v["canopy"]]
    shadow = mix(hx(v["trunk"]), pal[0], 0.35)
    lx, ly = sx * W, sy * H
    for (x, y, r, k) in g["blobs"]:
        # side facing the light source stays bright, the far side falls into shadow
        dist = math.hypot(x - lx, y - ly) / W
        c = mix(pal[k], shadow, min(0.55, max(0.0, (dist - 0.08) * 1.3)))
        d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=c)
        hr = r * 0.55
        d.ellipse(((x - r * 0.25 - hr) * SS, (y - r * 0.3 - hr) * SS, (x - r * 0.25 + hr) * SS, (y - r * 0.3 + hr) * SS),
                  fill=mix(c, hx(scol), 0.18))
    img = big.resize((W, H), Image.Resampling.LANCZOS)

    # Night: a few warm lights in the canopy
    if v["particles"] == "star":
        ld = Image.new("L", (W, H), 0)
        dd = ImageDraw.Draw(ld)
        for (x, y, r, k) in g["blobs"][::23]:
            dd.ellipse((x - 5, y - 5, x + 5, y + 5), fill=255)
        ld = ld.filter(ImageFilter.GaussianBlur(4))
        img = Image.composite(Image.new("RGB", (W, H), hx("#FFC978")), img, ld)

    # Particles
    kind = v["particles"]
    if kind in ("petal", "leaf", "snow", "mote"):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pd = ImageDraw.Draw(layer)
        cols = {"petal": pal[:3], "leaf": pal[:4], "snow": [hx("#FFFFFF")], "mote": [hx("#FFF6D8")]}[kind]
        for i, (x, y, s, rot) in enumerate(g["parts"]):
            if kind == "mote" and i % 3:
                continue
            c = cols[i % len(cols)]
            if kind == "snow":
                r = 1.5 + s * 3.5
                pd.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(150 + 90 * s),))
            elif kind == "mote":
                r = 1.2 + s * 1.8
                pd.ellipse((x - r, y - r, x + r, y + r), fill=c + (150,))
            else:
                a, b = 7 * s, 3.6 * s
                ca, sa = math.cos(rot), math.sin(rot)
                poly = [(x + a * math.cos(t) * ca - b * math.sin(t) * sa, y + a * math.cos(t) * sa + b * math.sin(t) * ca)
                        for t in [k * math.pi / 6 for k in range(12)]]
                pd.polygon(poly, fill=c + (210,))
        if kind == "snow":
            layer = layer.filter(ImageFilter.GaussianBlur(0.8))
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

    # Film grain (seeded, identical across variants)
    grain_rgb = Image.merge("RGB", (g["grain"],) * 3)
    img = Image.blend(img, ImageChops.overlay(img, grain_rgb), 0.10)
    return img


def main():
    ap = argparse.ArgumentParser(description="Paint a 5-variant aligned placeholder image series.")
    ap.add_argument("--out", required=True, help="output folder")
    ap.add_argument("--width", type=int, default=1920, help="output width (height keeps 16:9)")
    ap.add_argument("--quality", type=int, default=86)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    g = build_geometry()
    for key, v in VARIANTS.items():
        im = paint(v, g)
        if args.width != W:
            im = im.resize((args.width, round(args.width * 9 / 16)), Image.Resampling.LANCZOS)
        p = out / f"{key}.jpg"
        im.save(p, quality=args.quality, optimize=True, progressive=True)
        print(f"{p}  {im.size[0]}x{im.size[1]}  {p.stat().st_size // 1024} KB  ({v['label']})")


if __name__ == "__main__":
    main()
