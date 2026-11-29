# Changelog

## 3.2.0 — 2026-11-29

- 新增「系列大图 × 几何母题」页型：`references/motif-morph-deck.md`，`build_pptx.py --mode motif`（原生图片 + `blockArc` 几何的圆环 / 扇形、邮票齿孔画框、内暗角、半字预告页，平滑切换在 PowerPoint 16.0 导出视频中逐帧检查过对齐），示例 `examples/demo-four-seasons.pptx` / `.html`。
- 新增 `scripts/demo_variants.py`（对齐的占位系列图）、`scripts/inline_html.py`（网页版单文件打包）、`scripts/pptx_preview.ps1`（PowerPoint 渲染检查）。
- `add_morph_transition()` 支持 `duration_ms`；`anti-slop-design.md` / `typography-rules.md` / `art-direction-gallery.md` 写明这一页型的规则例外和单母题纪律。

## 3.1.0

- 零 Skill 署名规则与中文字体、字号约束（`references/typography-rules.md`）。

## 3.0.0

- 原生可编辑 `.pptx` 编译器：OOXML 3D 透视、挤出厚度、平滑切换 2D→3D 海报剥离。
