# Villainy Perspective PPT Skill v3.2

> **真正输出原生可编辑 `.pptx` 文件的「真 3D 透视错觉 + 平滑切换（Morph）+ 反 AI 味高审美」PPT Agent Skill！**
>
> 完美适配 **豆包工作（PC 端）/ WPS 演示 / Microsoft PowerPoint / Claude Code / Codex**
>
> Created by **AIGCVillainy** (`grey7213`) · MIT License

普通 AI PPT 工具的通病：要么套五年前的土味蓝白卡片模板，要么直接甩给你一个无法放进 PowerPoint/WPS 的纯网页或死图片。

**`villainy-perspective-ppt v3.0`** 彻底打通了 **「原生可编辑 `.pptx`」×「OOXML 真 3D 透视错觉 & 平滑切换（Morph）」×「风格化视觉艺术指导」**——双击直接用 **WPS / PowerPoint** 打开，所有文字、数字、图层全可自由改写，按下 **F5 放映** 直接上演 **2D 扁平海报 → 3D 四层立体透视剥离**！

---

## 核心特性（v3.0 原生 `.pptx` 引擎）

1. **100% 原生可编辑 `.pptx`（非死图、非纯网页）**
   - 直接输出标准 16:9 `.pptx` 文件，**WPS 演示 / Microsoft PowerPoint 双击即开**，所有中文衬线/无衬线标题、数据、图例、矢量辅助线均为原生可编辑对象。
2. **原生 OOXML 真 3D 透视旋转 + 实体厚度 + 平滑切换（Morph）**
   - 内置合规 ECMA-376 / MS-PPTX XML 注入引擎：直接为形状和画作写入 `<a:scene3d>`（真 3D 透视相机）、`<a:sp3d>`（12–16pt 物理侧壁厚度）与 `<p159:morph option="byObject"/>`（平滑切换），配合 `!!` 同名图层，在 PowerPoint / WPS 里按右键即可丝滑触发 **2D → 3D 四层空间剥离**！
3. **本地 Midjourney / 视觉图库零拉伸智能排版**
   - 内置 `scripts/pack_images.py` + Pillow 智能裁切（人像自动锁定上三分之一构图，绝不切头、绝不拉伸变形），支持全出血电影封面、9:16 杂志满高跨页、构图线稿↔原图双联剖析与 3D 倾斜美术馆展墙。
4. **零 Skill 署名纯净画布 + 严格字体版式约束（v3.1 新增）**
   - 严禁在生成的 PPT 页面印制任何 Skill 名称、引擎版本号、作者水印或 `OOXML / OKLCH` 等技术黑话；画面 100% 属于用户自己的汇报内容。
   - 严格锁死中文字体角色（主标 `Noto Serif SC / 思源宋体`、正文 `Noto Sans SC / 思源黑体`、纯数字等宽）、16:9 字号阶梯与 ≥ 35% 呼吸留白（详见 `references/typography-rules.md`）。
5. **系列大图 × 几何母题模式（v3.2 新增，`--mode motif`）**
   - 一组同构图、只换季节 / 时辰的 AI 系列图（4–6 张），嵌进同心圆环和扇形色轮：封面三环 → 目录色轮 → 每章下一张图的弧从边缘露出、翻页扫满全屏 → 预告页只扫半屏。全部是原生图片 + `blockArc` 几何 + 平滑切换，在 PowerPoint 里逐帧导出视频验证过对齐。
   - 附生图提示词公式（用途 + 主体 + 方向 + 气质 + 排除项）和“保持构图只换季节”的图生图话术，详见 `references/motif-morph-deck.md`。

   ![四时示例 · PowerPoint 导出的六页](examples/demo-four-seasons-preview.jpg)

6. **可选附带网页交互增强版**
   - 需要在线展示或录屏炫技时，还可按需额外输出带鼠标聚光灯、拖拽幕帘和 60fps 交互的 `index.html`。

---

## 快速安装与使用

### 方式一：在「豆包工作（PC 端）」中一键安装使用（推荐）

1. 打开 **豆包电脑版**，在首页正中央切换进入 **「工作」（豆包工作）**（本地电脑模式）。
2. 发送下面这段话，让豆包安装 v3.0 技能：

```text
帮我从 GitHub 安装技能：
仓库地址：https://github.com/grey7213/villainy-perspective-ppt
请下载最新仓库并读取 SKILL.md、scripts/build_pptx.py、scripts/pack_images.py 以及 references/ 下的全部设计规范，安装成我的本地技能，安装好后告诉我。
```

3. 安装完成后，直接发一句大白话生成**真正的原生可编辑 `.pptx` 文件**：

```text
用 villainy-perspective-ppt 技能，先扫描我本地文件夹 <你的图片文件夹路径>，挑选风格统一的高质感素材，直接帮我生成一份 9 页 16:9 的原生可编辑 .pptx 文件《2026 AI 视觉创意与艺术指导提案.pptx》保存到桌面：
- 严格遵守反 AI 味十二诫，使用 gallery-obsidian（曜石暖光）色板
- 必须调用 scripts/build_pptx.py 写入原生 OOXML 3D 透视旋转、实体厚度和平滑切换（Morph），让第 4 页 2D 海报翻到第 5 页时在 WPS/PowerPoint 里直接平滑剥离成 3D 四层立体透视
- 所有文字和图形保持 100% 可编辑，生成后直接帮我打开 .pptx 预览。
```

### 方式二：命令行直接本地生成测试

```bash
pip install python-pptx pillow
python scripts/pack_images.py --src "<你的图片目录>" --out "./assets" --limit 11 --recursive
python scripts/build_pptx.py --assets "./assets" --out "./2026-AI视觉提案.pptx" --theme gallery-obsidian

# 系列大图 × 几何母题（先用占位系列图跑通，再换成自己的 4–6 张同构图）
python scripts/demo_variants.py --out "./series"
python scripts/build_pptx.py --mode motif --variants "./series" --out "./四时.pptx"
```

### 方式三：Claude Code / Codex 安装

```bash
git clone https://github.com/grey7213/villainy-perspective-ppt.git ~/.claude/skills/villainy-perspective-ppt
```

---

## 仓库结构

```text
villainy-perspective-ppt/
├── SKILL.md                          # v3.0 核心技能规范（默认强制输出原生可编辑 .pptx）
├── scripts/
│   ├── build_pptx.py                 # 核心原生 .pptx 编译器（OOXML 真 3D 透视 + 厚度 + Morph；--mode motif 圆环母题）
│   ├── pack_images.py                # 本地生图资产扫描、画幅分类与智能压缩脚本
│   ├── demo_variants.py              # v3.2：5 张像素对齐的占位系列图
│   ├── inline_html.py                # v3.2：网页版打包成单文件（图片内嵌、字体子集化）
│   └── pptx_preview.ps1              # v3.2：用 PowerPoint 逐页导出 PNG + 含平滑切换的视频（Windows）
├── references/
│   ├── motif-morph-deck.md           # v3.2 新增：系列大图 × 几何母题页型（生图公式、母题几何、原生实现与限制）
│   ├── typography-rules.md           # v3.1 新增：零 Skill 署名铁律、中文字体锁死与留白规范
│   ├── anti-slop-design.md           # 反 AI 味十二诫 + 6 套世界观色板
│   ├── art-direction-gallery.md      # 风格化大图画幅规则与视觉艺术指导规范
│   ├── perspective-engine.md         # 可选网页交互增强版 CSS 3D 规范
│   └── interaction-arsenal.md        # 可选网页交互增强版 8 大构件库
├── examples/
│   ├── demo-2026-review.html         # 可选网页交互增强版参考成品
│   ├── demo-four-seasons.pptx        # v3.2：motif 模式原生示例
│   ├── demo-four-seasons.html        # v3.2：motif 模式网页版（单文件，无 CDN）
│   ├── demo-four-seasons-preview.jpg # v3.2：PowerPoint 导出的六页预览
│   ├── src/demo-four-seasons.html    # 网页版源文件（未打包）
│   └── assets/four-seasons/          # 占位系列图 v1–v5（demo_variants.py 生成）
├── README.md
├── CHANGELOG.md
└── LICENSE                           # MIT
```

---

## 许可与交流

- **MIT License** 完全开源，欢迎 Star ⭐、二创与商用。
- 抖音搜索 **@纯欲大反派Villainy**，交流 AI 视觉创意、Vibe Coding 与高审美工作流。
