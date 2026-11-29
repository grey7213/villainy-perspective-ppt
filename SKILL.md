---
name: villainy-perspective-ppt
description: >
  原生可编辑 .pptx + OOXML 真 3D 透视错觉 + 平滑切换（Morph）高审美 PPT 生成技能（v3.2 · by AIGCVillainy）。
  默认输出真正的、可在 WPS / Microsoft PowerPoint 直接打开编辑与 F5 全屏放映的 16:9 原生 .pptx 文件！
  内置反 AI 味十二诫、6 套高定世界观色板、本地 Midjourney/风格化大图零拉伸智能裁切、
  原生 OOXML <a:scene3d> 3D 透视旋转 + <a:sp3d> 实体厚度 + <p159:morph> 2D→3D 海报四层剥离动效；
  v3.2 新增「系列大图 × 几何母题」模式：一组同构图换色的 AI 系列图嵌进同心圆环 / 扇形色轮，
  环在页间旋转、扩张、扫满全屏（原生平滑切换），适合品牌年度视觉、四季 / 时辰主题与高级感封面段；
  仅在用户额外要求“同时给网页交互版”时才附带输出 HTML。
metadata:
  author: AIGCVillainy (grey7213)
  version: 3.2.0
  license: MIT
  repository: https://github.com/grey7213/villainy-perspective-ppt
---

# Villainy Perspective PPT v3.2 — 原生可编辑 `.pptx` × 空间透视 / 系列大图母题 × 严格排版引擎

> **两大不可违背底线**：
> 1. **原生可编辑 `.pptx` 优先**：默认主产物必须是可在 WPS / Microsoft PowerPoint 直接打开编辑与 F5 放映的 `.pptx` 文件（HTML 仅在用户主动要求时作为可选附加项）。
> 2. **零 Skill 署名、零工程黑话**：**严禁**在生成的 PPT 页面上印制任何 Skill 名称、作者水印、引擎版本号、GitHub 链接或 `OOXML / OKLCH / Anti-Slop` 等元术语——画面 100% 属于用户自己的内容！

---

## 0. 先选模式（两种视觉语法，一份 PPT 只用一种）

| 模式 | 什么时候用 | 质感来源 | 规范 | 命令 |
| :--- | :--- | :--- | :--- | :--- |
| **画廊透视（默认，`--mode gallery`）** | 复盘、提案、作品集；手上是一批风格各异的图，或要讲清逻辑与数据 | 排版克制 + 真 3D 透视 + 2D→3D 剥离 | 下面第 1 节的 5 步 | `build_pptx.py --assets …` |
| **系列大图 × 几何母题（`--mode motif`）** | 品牌年度视觉、产品系列、四季 / 节气 / 时辰主题、“要一眼高级”的封面段；字很少 | 一组同构图换色的系列图 + 一个圆环 / 色轮母题贯穿全篇 + 边缘露弧扫满全屏的转场 | **`references/motif-morph-deck.md`**（生图公式、6 个数的母题几何、原生实现与做不到的部分） | `build_pptx.py --mode motif --variants …` |

用户说“像那种圆环 / 一张图换几种颜色 / 每页都是大图 / 平滑切换很高级”的，或者给的是同一构图的几张变体图，走 motif；否则走默认。motif 模式下先按参考文档第二节让用户生成（或替用户写好提示词）系列图，再进入下面的第 3 步。

---

## 1. 标准 5 步生成流（豆包工作 / Claude Code / Codex 通用）

### Step 1｜素材预处理（若有本地图片 / Midjourney 图库）
当用户提供本地图片文件夹时，先运行 `scripts/pack_images.py` 扫描并压缩图片，避免 6–8 MB 原始 PNG 撑爆 `.pptx` 体积或比例拉伸：
```bash
python scripts/pack_images.py --src "<本地图片文件夹>" --out "./assets" --limit 11 --recursive
```
读取 `assets/manifest.json`，按 `landscape`（横幅封面 / 构图对比 / 终章）与 `portrait`（高定杂志满高跨页 / 3D 展墙）分配画幅。

### Step 2｜定调、字体约束与真实任务结构（严禁空洞自夸与水印噪音）
严格读取 `references/typography-rules.md` 与 `references/anti-slop-design.md`，根据用户真实任务确定：
1. **严格字体与字号锁死**：标题用 `Noto Serif SC / 思源宋体`（封面 `54–68pt`，内页 `28–34pt`），正文用 `Noto Sans SC / 思源黑体`（`12–13.5pt`，行距 `1.55`，单页 ≤ 55 字），纯数字用等宽字体；禁止堆砌全大写英文眉标与四边工程水印。
2. **主世界观色板**：从 6 套非默认色板中选 1 套（默认 `gallery-obsidian` 曜石暖光）。
3. **核心页型编排（推荐 8–9 页，相邻页不同构图）**：
   - **第 1 页｜电影全出血封面**：原生大图 + 定向暗幕 + 巨型衬线主标 + 展签卡片。
   - **第 2 页｜非对称高定杂志跨页**：左侧满高竖图出血 + 右侧三段发丝线大字宣言（零圆角卡片堆砌）。
   - **第 3 页｜构图透视线稿 vs 原图双联剖析**：左半去色高对比 + 原生矢量三分线与透视焦点准星，右半全彩成图。
   - **第 4 → 第 5 页｜全篇核弹：原生 Morph 2D → 3D 透视四层剥离**：
     - 第 4 页为严丝合缝的 **2D 扁平海报**（使用 `!!poster_art`、`!!poster_swatch`、`!!poster_grid`、`!!poster_title` 命名）；
     - 第 5 页为 **同一组 `!!` 命名对象**，通过 OOXML `<a:scene3d>`（真 3D 透视相机）+ `<a:sp3d>`（14pt 物理侧壁厚度）+ `<p159:morph option="byObject"/>`（WPS / PowerPoint 原生平滑切换），放映时一按右键直接上演 **2D 扁平海报 → 3D 四层立体剥离**！
   - **第 6 页｜3D 空间美术馆倾斜画廊墙**：多幅风格化作品应用不同左右透视相机角与实体厚度，错落展陈。
   - **第 7 页｜商业结果 / 资产流水线证明**：巨型等宽 KPI + 三视图/项目证言，避免“纯娱乐”。
   - **第 8 页｜六套 OKLCH 世界观色板规范**。
   - **第 9 页｜电影全出血终章收敛**。

### Step 3｜生成真正的原生可编辑 `.pptx`（必须执行！）
使用 `python-pptx` 与本技能内置的 **`scripts/build_pptx.py`**（可直接调用，也可基于其 OOXML 3D 与 Morph 辅助函数按用户的具体业务文案深度定制每一页）：
```bash
python scripts/build_pptx.py --assets "./assets" --out "<桌面或目标路径>/成品提案.pptx" --theme gallery-obsidian
```
- **若用户要求定制每一页的具体文案/数据/图表**：复制并修改 `scripts/build_pptx.py` 中的页面内容函数，保留 `add_morph_transition()`、`apply_3d_perspective()`、`apply_drop_shadow()` 与 `fit_image_stream()` 四大底层引擎函数，确保生成的 `.pptx` **100% 文本可编辑、100% 零拉伸裁切、100% 合法 OOXML 零报错弹窗**！
- **绝对禁止**：把整页文字渲染成死图片贴进 PPT！每一页的标题、正文、数字、图例必须是 PowerPoint / WPS 原生文本框与原生形状。

**motif 模式**（系列大图 × 几何母题，6 页：封面同心三环 → 目录 N 等分色轮 → 每章“下一张图的弧从边缘露出、翻页扫满全屏” → 预告页只扫半屏、标题露一个半字）：
```bash
python scripts/build_pptx.py --mode motif --variants "<系列图文件夹，4–6 张同构图>" --out "<目标路径>/成品.pptx" --spec spec.json
```
- 页面文案放进 `spec.json`（`title / subtitle / note / toc_title / pages[{label, line}]`），格式见 `references/motif-morph-deck.md` 第五节。
- 母题底层函数：`add_motif_arc()`（图片 + `blockArc` 几何，按弧的紧包围盒裁图保证与底图对齐）、`add_stamp_frame()`、`add_image_patch()`、`add_gradient_rect()`；改版式时保留它们。
- 还没有真图时先跑 `python scripts/demo_variants.py --out ./series` 生成对齐的占位系列，把版式和切换做通。
- 原生做不到的（页内错峰、落定后自转、文字蒙版、WPS 未实测）写在参考文档里，交付时照实告诉用户。

### Step 4｜可选附加：网页交互增强版（仅当用户明确要求时生成）
只有当用户明确说“**顺便再给一份带鼠标拖拽幕帘/网页交互的 HTML 版**”时，才参考 `references/interaction-arsenal.md` 与 `references/art-direction-gallery.md` 额外附带输出 `index.html`。否则专注交付高质量 `.pptx`！
motif 模式的网页版以 `examples/src/demo-four-seasons.html` 为底（同一组 1920×1080 数字、CSS 遮罩圆环 ∩ 扇形、纯函数 `render(pos)`），交付前用 `scripts/inline_html.py` 打包成不依赖 CDN 的单文件。

### Step 5｜交付与检验
1. 校验 `.pptx` 文件存在、非空、可用 `python-pptx` 重新打开读取全部页数；
   - 本机是 Windows 且装了桌面版 PowerPoint 时，再跑 `pwsh -File scripts/pptx_preview.ps1 -Pptx <文件> -OutDir <目录>`：PowerPoint 自己逐页导出 PNG，并导出一段带平滑切换的视频，抽帧检查过渡中途有没有黑块、错位；
2. 告诉用户 `.pptx` 的完整保存路径，并提示：**用 WPS 演示或 Microsoft PowerPoint 打开 → 按 F5 全屏放映 → 翻到第 4→5 页即可看到原生平滑切换触发 2D→3D 四层透视剥离，且任意文字均可直接双击修改！**

---

## 2. 仓库核心文件索引

- `scripts/build_pptx.py`：**v3.0 核心原生 `.pptx` 编译器**（内含合规 OOXML `<a:scene3d>` 真 3D 透视、`<a:sp3d>` 实体厚度、`<p159:morph>` 平滑切换、Pillow 零拉伸智能裁切与 6 套色板；v3.2 起 `--mode motif` 生成系列大图 × 圆环母题 deck）。
- `scripts/pack_images.py`：本地 Midjourney / 生图资产扫描、画幅分类与 60fps 轻量化压缩脚本。
- `scripts/demo_variants.py`：**v3.2 新增**，画一套 5 张像素对齐的占位系列图（同一组种子几何换 5 种色调），motif 模式没有真图时先用它。
- `scripts/inline_html.py`：**v3.2 新增**，把网页版打包成单文件：本地图片转 data URI、字体按页面用字子集化为 woff2。
- `scripts/pptx_preview.ps1`：**v3.2 新增**（Windows + PowerPoint），逐页导出 PNG 并导出含平滑切换的视频，用来检查过渡帧。
- `references/motif-morph-deck.md`：**v3.2 新增：系列大图 × 几何母题页型**（四个质感来源、生图提示词公式与图生图追问话术、母题几何表、原生 `.pptx` 实现与做不到的部分、网页版遮罩实现）。
- `examples/demo-four-seasons.pptx` / `.html`：motif 模式示例成品（占位系列图），`examples/demo-four-seasons-preview.jpg` 为 PowerPoint 导出的六页预览。
- `references/typography-rules.md`：**v3.1 新增：零 Skill 署名铁律、中文字体家族锁死、16:9 精准字号阶梯与留白规范**。
- `references/anti-slop-design.md`：反 AI 味十二诫 + 6 套高定世界观色板。
- `references/art-direction-gallery.md`：风格化大图画幅规则与视觉艺术指导规范。
- `references/perspective-engine.md` & `references/interaction-arsenal.md`：可选网页交互增强版引擎规范。
