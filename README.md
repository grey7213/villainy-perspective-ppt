# Villainy Perspective PPT Skill

> **把「2D → 3D 透视错觉」与「反 AI 味建筑画册审美」装进豆包工作 / Claude Code / Codex 的开源 PPT 技能。**
>
> Created by **AIGCVillainy** (`grey7213`) · MIT License

普通 AI 做出来的 PPT 为什么一眼廉价？因为默认给你的全是五年前的圆角蓝白卡片、紫蓝渐变和千篇一律的淡入上浮。

**`villainy-perspective-ppt`** 把一套经过实战打磨的视觉规范和 **5 种原生 CSS 3D 空间透视错觉引擎** 蒸馏成了标准 Agent Skill——**零外部构建依赖、单文件 HTML 双击即演示、支持浏览器内双击直改文字与 16:9 高清 PDF 导出**。

---

## 核心特性

1. **5 种真实「2D → 3D 透视错觉」空间语言**
   - **空间折页转场（Architectural Fold）**：页间沿真实景深 Z 轴与灭点立体折转，告别机械硬切。
   - **Z 轴多层浮雕视差（Z-Depth Parallax Stage）**：背景巨型排版、主体内容、前景坐标标尺分置不同 Z 深度，随光标产生电影级景深视差。
   - **扁平 → 3D 等距剖面解构（Flat-to-Isometric Extrude）**：按 `E` 键或点击按钮，原本克制的 2D 扁平架构图瞬间倾斜并沿 Z 轴拉起多层立体剖面，呈现真实物理厚度与硬边地影。
   - **穿墙推镜转场（Portal Tunnel Push）**：高潮页镜头沿 Z 轴直接穿过几何画框切入下一空间。
   - **单光源硬边台阶（Directional Hard-Shadow Lift）**：统一光源方向与硬边投影，拒绝廉价发光。
2. **Villainy 反 AI 味十诫（Anti-Slop Baseline）**
   - 内置严格视觉禁令：禁用紫蓝渐变、玻璃卡片、漂浮粒子、Emoji 图标、三张等宽圆角卡片并排；强约束单页字数与留白节奏。
3. **4 套高定世界观色板（演示时按 `T` 键实时切换）**
   - `gallery-obsidian`（建筑美术馆 · 曜石暖光）
   - `swiss-concrete`（瑞士国际主义 · 清水混凝土）
   - `blueprint-studio`（精密工程蓝图 · 胶片测绘）
   - `editorial-vermilion`（东方画册 · 宣纸朱砂）
4. **即开即用 & 可直接编辑**
   - 按 `M` 键开启浏览器内双击改字模式，改完一键保存为新 HTML；按 `Ctrl/Cmd + P` 直接导出 16:9 无失真 PDF。

---

## 快速安装与使用

### 方式一：在「豆包工作（PC 端）」中一键安装使用（推荐）

1. 打开 **豆包电脑版**，在首页切换进入 **「豆包工作」**（本地电脑模式）。
2. 直接复制发送下面这段话，让豆包自动安装技能：

```text
帮我从 GitHub 安装技能：
仓库地址：https://github.com/grey7213/villainy-perspective-ppt
请下载仓库（或读取里面的 SKILL.md 以及 references/ 下的设计规范和透视错觉引擎文档），把它安装成我的本地技能，安装好后告诉我怎么用。
```

3. 安装完成后，直接发一句大白话即可出片（可顺手拖入你的 Word / Markdown / 提纲材料）：

```text
用 villainy-perspective-ppt 技能，把这份材料做成一份 7 页 16:9 的年终复盘交互 PPT，风格选 gallery-obsidian（曜石暖光），第 4 页做 2D→3D 等距剖面解构，直接保存为单文件 HTML 放到桌面。
```

### 方式二：Claude Code / Codex / 通用 Agent Skills 安装

```bash
git clone https://github.com/grey7213/villainy-perspective-ppt.git ~/.claude/skills/villainy-perspective-ppt
```

---

## 仓库结构

```text
villainy-perspective-ppt/
├── SKILL.md                          # 核心技能定义（YAML 元数据 + 5 步生成工作流）
├── references/
│   ├── anti-slop-design.md           # Villainy 反 AI 味十诫 + 4 套世界观色板 Token
│   └── perspective-engine.md         # 5 种 2D→3D 透视错觉引擎 CSS/JS 工程规范
├── examples/
│   └── demo-2026-review.html         # 7 页 16:9 完整可运行标杆成品（双击浏览器直接体验）
├── README.md
└── LICENSE                           # MIT
```

---

## 演示快捷键一览

| 按键 | 功能 |
| :--- | :--- |
| `←` / `→` / `Space` / 滚轮 | 翻页（触发空间折页 / 穿墙推镜透视转场） |
| `E` | 在架构页一键展开 / 收起 **2D → 3D 等距立体剖面** |
| `T` | 实时切换 4 套世界观高定色板 |
| `M` | 开启 / 关闭 **浏览器内双击改字模式**（支持保存修改后的 HTML） |
| `F` | 进入 / 退出沉浸全屏演示 |
| `Ctrl / Cmd + P` | 一键导出 16:9 高清 PDF |

---

## 致谢与许可

- 本技能以 **MIT License** 完全开源，欢迎二创、魔改与商用，欢迎点一颗 Star ⭐。
- 欢迎在抖音搜索 **@AIGCVillainy** 交流 AI 视觉、Vibe Coding 与高审美工作流。
