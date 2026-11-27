#!/usr/bin/env python3
"""
pack_images.py — Prepare local Midjourney / artwork folders for 60fps HTML presentations.

Scans a local image directory, inspects dimensions/aspect ratios, compresses large PNG/JPG/WebP
files into fast web-ready JPEGs with safe ASCII filenames, and writes assets/manifest.json.
Uses Pillow if installed, falls back to ffmpeg, or copies directly if neither is present.
"""

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def read_png_size(path: Path):
    with path.open("rb") as f:
        header = f.read(24)
        if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", header[16:24])
    return (0, 0)


def read_jpeg_size(path: Path):
    with path.open("rb") as f:
        if f.read(2) != b"\xff\xd8":
            return (0, 0)
        while True:
            b = f.read(1)
            if not b:
                return (0, 0)
            while b == b"\xff":
                b = f.read(1)
            if not b:
                return (0, 0)
            marker = b[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3):
                f.read(3)
                h, w = struct.unpack(">HH", f.read(4))
                return (w, h)
            if marker in (0xD8, 0xD9, 0x01):
                continue
            seg_len_bytes = f.read(2)
            if len(seg_len_bytes) < 2:
                return (0, 0)
            seg_len = struct.unpack(">H", seg_len_bytes)[0]
            f.seek(seg_len - 2, 1)


def read_image_size(path: Path):
    try:
        from PIL import Image  # type: ignore
        with Image.open(path) as im:
            return im.size
    except Exception:
        pass
    ext = path.suffix.lower()
    if ext == ".png":
        return read_png_size(path)
    if ext in (".jpg", ".jpeg"):
        return read_jpeg_size(path)
    return (0, 0)


def classify_ar(w: int, h: int) -> str:
    if not w or not h:
        return "unknown"
    r = w / h
    if r >= 1.25:
        return "landscape"
    if r <= 0.85:
        return "portrait"
    return "square"


def compress_image(src: Path, dst: Path, max_dim: int = 1600, quality: int = 86) -> bool:
    try:
        from PIL import Image  # type: ignore
        with Image.open(src) as im:
            im = im.convert("RGB")
            im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            im.save(dst, "JPEG", quality=quality, optimize=True)
            return True
    except Exception:
        pass

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        vf = f"scale='min({max_dim},iw)':'min({max_dim},ih)':force_original_aspect_ratio=decrease"
        cmd = [
            ffmpeg, "-y", "-loglevel", "error",
            "-i", str(src),
            "-vf", vf,
            "-q:v", "3",
            str(dst),
        ]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode == 0 and dst.exists():
            return True

    shutil.copy2(src, dst)
    return False


def main():
    parser = argparse.ArgumentParser(description="Pack local artwork into fast 60fps slide assets.")
    parser.add_argument("--src", required=True, help="Source folder containing MJ/artwork images")
    parser.add_argument("--out", default="./assets", help="Output assets directory")
    parser.add_argument("--limit", type=int, default=12, help="Max number of images to pack")
    parser.add_argument("--max-dim", type=int, default=1600, help="Max width/height in pixels")
    parser.add_argument("--recursive", action="store_true", help="Scan subdirectories recursively")
    args = parser.parse_args()

    src_dir = Path(args.src)
    out_dir = Path(args.out)
    if not src_dir.is_dir():
        print(f"Error: source directory not found: {src_dir}", file=sys.stderr)
        sys.exit(1)

    out_dir.mkdir(parents=True, exist_ok=True)
    iterator = src_dir.rglob("*") if args.recursive else src_dir.iterdir()
    files = sorted(
        [p for p in iterator if p.is_file() and p.suffix.lower() in IMAGE_EXTS],
        key=lambda p: p.stat().st_size,
        reverse=True,
    )[: args.limit]

    manifest = []
    for idx, src in enumerate(files, start=1):
        w, h = read_image_size(src)
        kind = classify_ar(w, h)
        out_name = f"art_{idx:02d}_{kind}.jpg"
        dst = out_dir / out_name
        compressed = compress_image(src, dst, max_dim=args.max_dim)
        nw, nh = read_image_size(dst)
        manifest.append({
            "id": f"art_{idx:02d}",
            "file": out_name,
            "original_name": src.name,
            "kind": kind,
            "width": nw or w,
            "height": nh or h,
            "aspect_ratio": round((nw or w) / (nh or h), 2) if (nh or h) else 0,
            "size_kb": dst.stat().st_size // 1024 if dst.exists() else 0,
            "compressed": compressed,
            "recommended_slot": (
                "cover_spotlight / split_curtain"
                if kind == "landscape"
                else "magazine_spread / gallery_wall / poster_extrude"
                if kind == "portrait"
                else "gallery_wall / showcase_tile"
            ),
        })

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Packed {len(manifest)} images -> {manifest_path}")


if __name__ == "__main__":
    main()
