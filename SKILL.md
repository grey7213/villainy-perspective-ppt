---
name: villainy-perspective-ppt
description: >
  Awwwards 级空间交互 × 绝对艺术画廊 × 反 AI 味动态 PPT 引擎（v2.5 · by AIGCVillainy）。
  融合全球顶级设计技能与风格化 AI 视觉艺术指导（Editorial Swiss、Impeccable Anti-Slop、2D→3D 透视错觉、
  磁力矢量场 Canvas、展厅聚光灯出血封面、构图透视↔原图拖拽幕帘、海报四层 3D 剥离、3D 空间美术馆画廊、
  交互数据曲线与硬件刻度拨盘）。
  当用户需要制作高审美年终复盘、AI 视觉创意提案、美术设定集、产品发布会、融资路演、毕业/期末答辩，
  或结合本地 Midjourney / 风格化生图资产打造炸裂交互 HTML PPT 时触发。
metadata:
  author: AIGCVillainy (grey7213)
  version: 2.5.0
  license: MIT
  repository: https://github.com/grey7213/villainy-perspective-ppt
---

# Villainy Perspective PPT v2.5 — 绝对艺术 × 空间交互演示引擎

> **核心原则**：透视错觉只是空间维度；视觉与真实任务才是灵魂。无论是硬核商业复盘，还是携本地 Midjourney 神图的绝对艺术视觉提案，每一页都必须具备 **Awwwards SOTD / 建筑美术馆级审美**，绝不生成千篇一律的廉价 AI 模板。

---

## 1. 自动识别三大模式（根据任务与素材智能融合）

1. **Mode A｜商业 / 学术数据复盘模式**（纯代码高精度视觉）：光学磁力矢量场 + 可悬停 SVG 数据曲线 + Before/After 幕帘 + 2D→3D 架构剖面 + 硬件拨盘 + 二维象限矩阵。
2. **Mode B｜绝对艺术 × MJ 视觉创意模式**（当用户提供本地图片/生图文件夹，或主题为艺术指导/美术设定/品牌视觉时自动启用）：先调用 `scripts/pack_images.py` 打包优化本地大图，再按 `references/art-direction-gallery.md` 编排聚光灯出血封面、杂志跨页、构图线稿↔原图幕帘、2D→3D 海报四层透视剥离与 3D 空间美术馆画廊墙。
3. **Mode C｜融合模式（推荐）**：把绝美风格化艺术视觉（前 60% 震撼人心）与硬核业务数据/架构/路线图（后 40% 真实落地）无缝融进同一套 16:9 交互演示！

---

## 2. 标准 5 步执行工作流

### Step 1｜素材处理与任务定调
- 若用户提供了本地图片/MJ 素材文件夹，**第一步先运行**：
  ```bash
  python scripts/pack_images.py --src "<本地图片文件夹>" --out "./assets" --limit 10 --recursive
  ```
  读取生成的 `assets/manifest.json`，按 `landscape`（横幅封面/幕帘）与 `portrait`（杂志跨页/画廊墙/海报剥离）分配对应页型，**严禁拉伸变形或直接塞入 7MB 未压缩原图**。
- 明确交付场景、2–3 个具象性格词（禁用“高级、大气、科技感”），从 `references/anti-slop-design.md` 的 6 套 OKLCH 世界观色板中选定主风格。

### Step 2｜按真实任务编排 6–10 页（一页一交互构件，相邻页不同构图）
- **字数预算**：主标题 ≤ 14 字，单页正文 ≤ 65 字，所有数字启用 `tabular-nums`。
- **交互构件自由组合**：
  - 封面：`展厅聚光灯出血大图` 或 `光学磁力矢量场 Canvas`
  - 观点与画幅：`非对称杂志跨页（9:16 竖图出血 + 极简留白）`
  - 对比页：`构图透视线稿 ↔ 原图` 或 `旧版 ↔ 新版` 可拖拽 Split Curtain 幕帘
  - 视觉高潮页：`2D → 3D 真实厚度四层等距剖面 / 艺术海报四层透视剥离（按 E 键）`
  - 作品集群页：`3D 空间美术馆交互画廊墙（多幅画作 Z 轴景深悬浮 + 点击看展签）`
  - 数据证明页：`可悬停测绘 SVG 曲线` / `博朗硬件刻度拨盘（Q1–Q4）` / `二维竞争象限坐标图`
  - 视觉资产页：`6 套 OKLCH 世界观色板实时换肤展柜（按 T 键）`

### Step 3｜装配零依赖单文件引擎
严格读取 `references/perspective-engine.md`、`references/interaction-arsenal.md` 与 `references/art-direction-gallery.md`：
- 固定 `1600×900` 舞台等比缩放，支持多语法转场（空间折页 `fold` / 快门裁剪 `shutter` / 穿墙推镜 `portal`）；
- 自定义测绘准星光标 + 极淡程序化胶片颗粒 + 磁吸主按钮；
- 完整演讲操控：`←/→/Space/滚轮` 翻页、`E` 展开 3D 剖面/海报剥离、`T` 切换 6 套色板、`M` 浏览器双击直改文字并保存 HTML、`F` 全屏、`Ctrl+P` 导出 16:9 PDF。

### Step 4｜Impeccable 反 AI 味十二诫自检
- [ ] 无紫蓝/紫粉渐变、无霓虹发光字、无玻璃拟态卡片、无漂浮光球、无 Emoji 图标、无三张等宽圆角卡片并排？
- [ ] 图片全部使用相对路径 `./assets/art_xx.jpg` 且按原画幅 `object-fit: cover` 精准裁切，无拉伸、无裂图、无丑陋粗圆角框？
- [ ] 全篇文案紧扣真实任务，数据与逻辑自洽，零 `Lorem ipsum`？
- [ ] 在 `1280×720` / `1920×1080` 下无溢出、无重叠，断网零外部 JS 依赖照常 60fps？

### Step 5｜交付输出
输出可直接双击打开的 `.html`（连同 `./assets/` 轻量图片目录）并附上快捷键清单。

---

## 3. 参考文档与脚本索引

- `references/anti-slop-design.md`：反 AI 味十二诫 + 6 套 OKLCH 世界观色板。
- `references/perspective-engine.md`：16:9 锁定舞台、多语法 3D 转场与编辑/PDF 导出。
- `references/interaction-arsenal.md`：8 大 Awwwards 级交互构件零依赖代码范式。
- `references/art-direction-gallery.md`：绝对艺术 × MJ 风格化大图排版、聚光灯封面、构图幕帘、海报 3D 剥离与 3D 空间美术馆画廊规范。
- `scripts/pack_images.py`：本地生图资产自动扫描、画幅分类与 60fps 轻量化压缩脚本。
- `examples/demo-2026-review.html`：8 页真实商业复盘标杆成品（纯代码零图版，可直接双击预览）。
