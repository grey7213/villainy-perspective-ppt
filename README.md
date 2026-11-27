# Villainy Perspective PPT Skill v2.5

> **绝对艺术画廊 × Awwwards 级空间交互 × 反 AI 味动态 PPT 引擎（专为豆包工作 / Claude Code / Codex 打造）**
>
> Created by **AIGCVillainy** (`grey7213`) · MIT License

普通 AI 做出来的 PPT 为什么一眼廉价？因为默认给你的全是五年前的圆角蓝白卡片、紫蓝渐变，以及把绝美图片强行塞进丑陋边框的机械模板。

**`villainy-perspective-ppt v2.5`** 打通了 **「硬核商业复盘」×「绝对艺术视觉创意画廊」** 两大模式：既支持纯代码生成 Awwwards 级交互商业汇报，也能直接读取你本地的 **Midjourney / 风格化生图资产**，自动压缩分类并生成带 **聚光灯出血封面、构图透视↔原图拖拽幕帘、2D→3D 海报四层透视剥离、3D 空间美术馆画廊墙** 的电影级单文件 HTML 演示文稿。

---

## 核心特性（v2.5 融合版）

1. **绝对艺术 × 风格化大图交互画廊（全新升级）**
   - **内置本地图库预处理脚本 (`scripts/pack_images.py`)**：一键扫描本地 Midjourney / 摄影目录，自动识别横图/竖图/方图比例并压制成 60fps 轻量图片，绝不卡顿、绝不裂图。
   - **展厅聚光灯出血封面**：暗室全出血艺术大图 + 实时跟随光标的展厅聚光灯。
   - **构图透视线稿 ↔ 风格化原图拖拽幕帘**：左边三分法/灭点射线/光影解剖，一拉幕帘瞬间释放绝美全彩原图。
   - **艺术海报 2D → 3D 四层透视剥离（按 `E` 键）**：整张先锋海报瞬间倾斜，把画作底图、光影色谱、网格标尺、巨型排版四层沿 Z 轴带真实物理厚度剥离悬浮。
   - **3D 空间美术馆交互画廊墙**：多幅风格化作品错落悬浮于不同 Z 轴深度，鼠标移动产生真实景深视差，点击任意画幅弹出展签与色卡拆解。
2. **8 大 Awwwards 级商业与设计交互构件**
   - 光学磁力矢量场 Canvas · 可悬停测绘 SVG 增长曲线 · Before/After 拖拽幕帘 · 2D→3D 真实厚度架构剖面 · 博朗/TE 硬件刻度拨盘 · 二维竞争象限坐标图 · 测绘准星光标与磁吸微交互 · 多语法电影转场（空间折页 / 快门裁剪 / 穿墙推镜）。
3. **Villainy 反 AI 味十二诫 + 6 套 OKLCH 世界观色板（按 `T` 键实时换肤）**
   - `gallery-obsidian`（曜石暖光）· `swiss-concrete`（清水混凝土）· `blueprint-studio`（测绘蓝图）· `editorial-vermilion`（宣纸朱砂）· `brutalist-signal`（粗野黑黄）· `atelier-sage`（博朗灰绿）。
4. **零依赖 & 浏览器双击改字**
   - 按 `M` 键直接在浏览器改任意标题/数据并一键保存新 HTML；按 `Ctrl / Cmd + P` 无损导出 16:9 高清 PDF。

---

## 快速安装与使用

### 方式一：在「豆包工作（PC 端）」中一键安装使用（推荐）

1. 打开 **豆包电脑版**，在首页正中央切换进入 **「工作」（豆包工作）**（本地电脑模式）。
2. 发送下面这段话，让豆包自动安装完整 v2.5 技能：

```text
帮我从 GitHub 安装技能：
仓库地址：https://github.com/grey7213/villainy-perspective-ppt
请下载仓库并读取 SKILL.md、references/ 下的全部设计规范（anti-slop-design.md、perspective-engine.md、interaction-arsenal.md、art-direction-gallery.md）以及 scripts/pack_images.py，安装成我的本地技能，安装好后告诉我。
```

3. **用法 A｜结合本地 Midjourney / 视觉图片目录做「绝对艺术 × 视觉创意提案」**：

```text
用 villainy-perspective-ppt 技能（绝对艺术融合模式），先运行 scripts/pack_images.py 扫描我本地的图片文件夹 <你的图片文件夹路径>，帮我挑选风格最炸的一组图片，做成一份 8 页 16:9 的《2026 AI 视觉创意与艺术指导提案》交互 PPT：
- 第 1 页做展厅聚光灯出血大图封面
- 对比页做「构图透视线稿 ↔ 风格化原图」可拖拽幕帘
- 视觉页做「3D 空间美术馆多幅画廊墙」（点击看展签与色卡）
- 高潮页做「艺术海报 2D→3D 四层透视剥离」（按 E 键展开）
- 结合真实商业增长曲线页 + 6 套色板实时换肤（T 键）+ 浏览器双击改字（M 键）
输出到桌面并打开浏览器预览。
```

4. **用法 B｜纯代码商业复盘 / 毕业答辩 / 产品路演**：直接拖入你的 Word / Markdown 大纲，让豆包调用 `villainy-perspective-ppt` 生成 8 页真实任务交互演示。

### 方式二：Claude Code / Codex / 通用 Agent Skills 安装

```bash
git clone https://github.com/grey7213/villainy-perspective-ppt.git ~/.claude/skills/villainy-perspective-ppt
```

---

## 仓库结构

```text
villainy-perspective-ppt/
├── SKILL.md                          # v2.5 核心技能定义（商业复盘 × 绝对艺术画廊双模融合）
├── references/
│   ├── anti-slop-design.md           # 反 AI 味十二诫 + 6 套 OKLCH 世界观色板
│   ├── perspective-engine.md         # 16:9 锁定舞台、多语法 3D 转场与编辑/PDF 导出
│   ├── interaction-arsenal.md        # 8 大 Awwwards 级交互构件零依赖规范
│   └── art-direction-gallery.md      # 绝对艺术 × MJ 大图画廊、聚光灯、构图幕帘与海报 3D 剥离
├── scripts/
│   └── pack_images.py                # 本地生图资产扫描、画幅分类与 60fps 压缩打包脚本
├── examples/
│   └── demo-2026-review.html         # 8 页纯代码商业复盘标杆成品（双击浏览器直接体验）
├── README.md
└── LICENSE                           # MIT
```

---

## 演示快捷键一览

| 按键 | 功能 |
| :--- | :--- |
| `←` / `→` / `Space` / 滚轮 | 翻页（空间折页 / 快门裁剪 / 穿墙推镜） |
| `E` | 一键展开 / 收起 **2D → 3D 立体剖面 / 艺术海报四层透视剥离** |
| `T` | 实时切换 **6 套高定世界观色板** |
| `M` | 开启 / 关闭 **浏览器内双击改字模式**（支持保存修改后的 HTML） |
| `F` | 沉浸全屏演示 |
| `Ctrl / Cmd + P` | 一键导出 16:9 高清 PDF |

---

## 许可与交流

- **MIT License** 开源，欢迎二创、魔改与商用，点个 Star ⭐ 支持持续更新。
- 抖音搜索 **@AIGCVillainy**，交流 AI 视觉创意、Vibe Coding 与高审美工作流。
