# Villainy Perspective PPT Skill v2.0

> **Awwwards 级空间交互审美 × 反 AI 味动态 PPT 引擎（专为豆包工作 / Claude Code / Codex 打造）**
>
> Created by **AIGCVillainy** (`grey7213`) · MIT License

普通 AI 做出来的 PPT 为什么一眼廉价？因为模型默认给你的全是五年前的圆角蓝白卡片、紫蓝渐变和千篇一律的“淡入上浮”。

**`villainy-perspective-ppt v2.0`** 不只做“透视错觉”——它蒸馏融合了全球顶级设计工程理念（`Editorial Swiss`、`Impeccable` 反 AI 味、博朗工业交互、`Awwwards SOTD` 动效语法），把 **8 大可交互视觉构件 + 6 套 OKLCH 校准世界观色板 + 多语法电影转场** 封装成一套标准 Agent Skill，**零外部 JS 依赖、单文件 HTML 双击即演示、支持浏览器内双击直改文字与 16:9 高清 PDF 导出**。

---

## 核心特性（v2.0 全面升级）

1. **8 大 Awwwards 级交互设计构件（按真实任务智能匹配，拒绝千篇一律）**
   - **光学磁力矢量场 Canvas**：60fps 精密建筑磁力指针矩阵，随光标实时偏转与点亮。
   - **可拖拽 Before / After 幕帘滑块**：左右拖动精密标尺，直观对比改版前后的视觉与指标跃迁。
   - **2D → 3D 真实厚度等距剖面（按 `E` 键）**：扁平工程图纸一键折出带物理侧壁厚度、Z 轴激光引脚与悬停抬升的四层立体架构模型。
   - **可交互 SVG 数据雕塑**：动态绘制增长曲线 + 光标横向测绘标尺，实时读取逐月指标与事件。
   - **博朗 / TE 风格硬件刻度拨盘**：精密旋转指针与弧线进度，丝滑切换 Q1–Q4 里程碑档案。
   - **二维竞争象限坐标图**：悬停/点击节点实时拉出 X/Y 轴投影线与定位读数。
   - **自定义测绘准星光标 + 磁吸微交互**：随悬停构件实时变换状态标签（`DRAG` / `EXTRUDE` / `INSPECT` / `SWITCH`）。
   - **多语法电影转场 + 程序化胶片微颗粒**：空间折页、相机快门裁剪、穿墙推镜交替编排。
2. **Villainy 反 AI 味十二诫**
   - 严格禁用紫蓝/紫粉渐变、霓虹发光字、玻璃拟态卡片、漂浮光球、Emoji 图标、三张等宽圆角卡片并排与空洞套话。
3. **6 套高定世界观色板（演示时按 `T` 键实时换肤）**
   - `gallery-obsidian`（曜石暖光）· `swiss-concrete`（清水混凝土）· `blueprint-studio`（测绘蓝图）· `editorial-vermilion`（宣纸朱砂）· `brutalist-signal`（粗野黑黄）· `atelier-sage`（博朗暖灰绿）
4. **真实可交付 & 双击即改**
   - 标杆示例 `examples/demo-2026-review.html` 是一份完整的 **8 页真实任务复盘提案**（《AURA 2026 年度产品体验与增长复盘》），而非空洞的自夸模板。
   - 按 `M` 键开启浏览器内双击改字并一键保存新 HTML；按 `Ctrl / Cmd + P` 导出 16:9 高清 PDF。

---

## 快速安装与使用

### 方式一：在「豆包工作（PC 端）」中一键安装使用（推荐）

1. 打开 **豆包电脑版**，在首页正中央切换进入 **「工作」（豆包工作）**（本地电脑模式）。
2. 复制下面这段话发给豆包，一键安装技能：

```text
帮我从 GitHub 安装技能：
仓库地址：https://github.com/grey7213/villainy-perspective-ppt
请下载仓库并读取里面的 SKILL.md、references/anti-slop-design.md、references/perspective-engine.md、references/interaction-arsenal.md 和 examples/demo-2026-review.html，把它安装到我的本地技能中，安装好后告诉我。
```

3. 安装完成后，把你的**真实汇报资料 / 大纲 / 论文 / 产品文档**拖进对话框，发一句大白话即可生成：

```text
用 villainy-perspective-ppt 技能，把这份真实资料做成一份 8 页 16:9 的交互汇报 PPT，不要套模板、严守反 AI 味十二诫：
- 封面配光学磁力矢量场 Canvas
- 数据页做可悬停读取的动态 SVG 增长曲线
- 对比页做可拖拽 Before/After 幕帘滑块
- 架构页做按 E 键展开的 2D→3D 真实厚度四层等距剖面
- 保留 T 键切换 6 套高定色板、M 键双击改字和 Ctrl+P 导出 PDF
直接保存为单文件 HTML 到桌面并打开预览。
```

### 方式二：Claude Code / Codex / 通用 Agent Skills 安装

```bash
git clone https://github.com/grey7213/villainy-perspective-ppt.git ~/.claude/skills/villainy-perspective-ppt
```

---

## 仓库结构

```text
villainy-perspective-ppt/
├── SKILL.md                          # v2.0 核心技能定义（真实任务导向 + 5 步工作流）
├── references/
│   ├── anti-slop-design.md           # 反 AI 味十二诫 + 6 套 OKLCH 校准世界观色板
│   ├── perspective-engine.md         # 16:9 锁定舞台、多语法 3D 转场与编辑/PDF 导出
│   └── interaction-arsenal.md        # 8 大 Awwwards 级交互设计元素零依赖实现规范
├── examples/
│   └── demo-2026-review.html         # 8 页真实任务标杆成品（《AURA 2026 产品体验与增长复盘》）
├── README.md
└── LICENSE                           # MIT
```

---

## 演示快捷键一览

| 按键 | 功能 |
| :--- | :--- |
| `←` / `→` / `Space` / 滚轮 | 翻页（触发空间折页 / 快门裁剪 / 穿墙推镜多语法转场） |
| `E` | 在架构页一键展开 / 收起 **2D → 3D 真实厚度四层等距剖面** |
| `T` | 实时切换 **6 套高定世界观色板**（同步改变光影与 Canvas 矢量场） |
| `M` | 开启 / 关闭 **浏览器内双击改字模式**（支持保存修改后的 HTML） |
| `F` | 进入 / 退出沉浸全屏演示 |
| `Ctrl / Cmd + P` | 一键导出 16:9 高清 PDF |

---

## 许可与交流

- **MIT License** 完全开源，欢迎二创、魔改与商用，喜欢请点一颗 Star ⭐。
- 抖音搜索 **@AIGCVillainy**，一起交流 AI 视觉、Vibe Coding 与高审美工作流。
