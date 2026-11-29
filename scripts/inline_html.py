#!/usr/bin/env python3
"""
inline_html.py — turn a deck HTML into one self-contained file (no CDN, no sibling files).

* Every local file referenced by url(...) / src="..." / href="..." (images, scripts, css) is
  inlined as a data URI. Remote URLs are left alone and reported, so you notice them.
* Fonts referenced as url("font:<key>") are subset to the characters actually used in the page
  and inlined as woff2 (needs fontTools + brotli; falls back to the full font as-is otherwise).
  Map keys to files with --font key=path. Only use fonts whose licence allows embedding
  (Noto Serif SC / Noto Sans SC are SIL OFL 1.1).

    python scripts/inline_html.py examples/src/demo-four-seasons.html examples/demo-four-seasons.html \
        --font noto-serif-sc=C:/Windows/Fonts/NotoSerifSC-VF.ttf \
        --font noto-sans-sc=C:/Windows/Fonts/NotoSansSC-VF.ttf \
        --max-image-width 1600
"""

import argparse
import base64
import io
import mimetypes
import re
import sys
from pathlib import Path

MIME = {".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf",
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
        ".svg": "image/svg+xml", ".js": "text/javascript", ".css": "text/css", ".mp3": "audio/mpeg"}


def data_uri(raw: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def used_chars(html: str) -> str:
    text = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    # strings inside scripts may also be rendered (page numbers, labels)
    chars = set(text) | set("".join(re.findall(r'"([^"\\]*)"', html))) | set("".join(re.findall(r"'([^'\\]*)'", html)))
    chars |= set("0123456789/ ·，。、：；！？「」（）-")
    return "".join(sorted(c for c in chars if c.isprintable()))


def subset_font(path: Path, chars: str) -> bytes:
    try:
        from fontTools import subset
    except ImportError:
        print(f"  ! fontTools missing, embedding full font {path.name}", file=sys.stderr)
        return path.read_bytes()
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = subset.load_font(str(path), opts)
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(font)
    buf = io.BytesIO()
    subset.save_font(font, buf, opts)
    return buf.getvalue()


def shrink_image(path: Path, max_w: int, quality: int) -> bytes:
    raw = path.read_bytes()
    if not max_w or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        return raw
    try:
        from PIL import Image
    except ImportError:
        return raw
    with Image.open(path) as im:
        if im.width <= max_w:
            return raw
        im = im.convert("RGB").resize((max_w, round(im.height * max_w / im.width)), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
        return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description="Inline local assets and subset fonts into a single HTML file.")
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--font", action="append", default=[], help="key=path, used by url(\"font:key\")")
    ap.add_argument("--max-image-width", type=int, default=0, help="downscale larger images (JPEG re-encode)")
    ap.add_argument("--quality", type=int, default=82)
    args = ap.parse_args()

    src = Path(args.src).resolve()
    html = src.read_text(encoding="utf-8")
    fonts = dict(f.split("=", 1) for f in args.font)
    chars = used_chars(html)
    cache = {}

    def resolve(ref: str):
        if ref.startswith("font:"):
            key = ref[5:]
            if key not in fonts:
                raise SystemExit(f"no --font mapping for {key}")
            raw = subset_font(Path(fonts[key]), chars)
            print(f"  font {key}: {len(chars)} chars -> {len(raw) // 1024} KB")
            return data_uri(raw, "font/woff2")
        if re.match(r"^(data:|https?:|//|#)", ref):
            if ref.startswith(("http", "//")):
                print(f"  ! remote reference left as-is: {ref}", file=sys.stderr)
            return None
        p = (src.parent / ref).resolve()
        if not p.exists():
            print(f"  ! missing local file: {ref}", file=sys.stderr)
            return None
        orig = p.read_bytes()
        raw = shrink_image(p, args.max_image_width, args.quality)
        mime = MIME.get(p.suffix.lower()) or mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        if raw != orig:  # re-encoded as JPEG
            mime = "image/jpeg"
        print(f"  {ref} -> {len(raw) // 1024} KB")
        return data_uri(raw, mime)

    def sub(m):
        ref = m.group(2)
        if ref not in cache:
            cache[ref] = resolve(ref)
        return m.group(0) if cache[ref] is None else f"{m.group(1)}{cache[ref]}{m.group(3)}"

    html = re.sub(r"""(url\(\s*["']?)([^"')]+)(["']?\s*\))""", sub, html)
    html = re.sub(r"""((?:src|href)=["'])([^"']+)(["'])""", sub, html)
    out = Path(args.out)
    out.write_text(html, encoding="utf-8")
    print(f"OK: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
