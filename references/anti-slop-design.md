# Villainy 反 AI 味设计系统与世界观色板

> 核心原则：**AI 味来自没做决定的默认值**。高级感来自克制的颜色、硬朗的边界、单一方向的光源、极端的尺幅反差，以及只在关键时刻才释放的视觉密度。

---

## 一、反 AI 味十诫（生成前强制检查）

1. **严禁跨色相网红渐变**：禁用紫蓝渐变、紫粉渐变、彩虹霓虹渐变。只允许同色相极微弱明暗台阶。
2. **严禁廉价发光与玻璃拟态**：禁用 `box-shadow` 零偏移彩色光晕、发光字、毛玻璃加白色内高光。深度必须来自**真实 Z 轴透视**、**有方向的硬边投影**与**明暗面切分**。
3. **严禁“三张等宽圆角卡片并排”**：信息并列时，必须通过主次面积差（如 62% vs 38%）、发丝线分栏、阶梯纵深或不同媒介形式拉开层次，不把所有内容塞进整齐划一的圆角小盒子里。
4. **严禁用 Emoji 当图标**：禁止用 🚀✨💡🔥 充当标题或列表图标。只用统一 `1.5px` 描边的极简几何 SVG、坐标十字准星（`+`）或纯排版序号。
5. **严禁标题上方堆砌全大写英文小眉标**：不要给每一页都硬加一个 `FEATURE 01 · OVERVIEW` 的英文胶囊标签；元数据只落在版心边角坐标处，像建筑图纸或画册页码。
6. **单强调色铁律**：每套演示仅允许 **1 个高饱和强调色**，每页最多出现在 1–2 个最核心的数字、关键词或激活控件上。
7. **字体角色分明**：
   - **大论断 / 标题**：衬线粗体（`Noto Serif SC`, `Source Han Serif SC`, `Songti SC`, Georgia）或极粗无衬线，字重 700–900，紧凑行高 `1.05–1.18`。
   - **正文 / 界面说明**：干净无衬线（`Noto Sans SC`, `PingFang SC`, `Microsoft YaHei`, system-ui），字重 400–500。
   - **数据 / 坐标 / 代码**：等宽字体（`JetBrains Mono`, `Cascadia Mono`, `SFMono-Regular`, monospace）+ `font-variant-numeric: tabular-nums`。绝不为了“显科技感”把中文正文写成等宽。
8. **拒绝全篇同一个“淡入 + 上浮”**：安静页采用干净快速的水平/遮罩显露；高潮页启用 2D→3D 空间折页、等距抬升或穿墙推镜。
9. **拒绝无意义循环动画**：不要让背景粒子漂浮、不要让按钮呼吸闪烁。只有响应用户光标视差或正在发生的转场才动。
10. **严格视口锁定（Zero Overflow）**：单页设计画布固定为 `1600 × 900`（16:9），外层用 `transform: scale()` 等比适配视口，单页内绝不出现滚动条或文字被裁切。

---

## 二、4 套高定世界观色板（直接复制为 CSS 变量）

### 1. `gallery-obsidian`（建筑美术馆 · 曜石暖光｜默认主推）
适用：科技发布、AI 工作流复盘、硬核产品提案、设计作品集。
```css
:root[data-theme="gallery-obsidian"] {
  --bg-canvas: #0D0F12;       /* 深建筑曜石，非纯死黑 */
  --bg-surface: #151920;      /* 展墙浅一层台阶 */
  --bg-elevated: #1D232D;     /* 3D 抬升实体面 */
  --ink-primary: #F2EFE9;     /* 博物馆骨白，高对比不刺眼 */
  --ink-secondary: #98A0AC;   /* 说明灰 */
  --ink-muted: #5A6270;       /* 图纸坐标灰 */
  --line-hair: rgba(242, 239, 233, 0.14);
  --line-strong: rgba(242, 239, 233, 0.34);
  --accent: #E85D2A;          /* 建筑暖光朱橙（唯一强调色） */
  --accent-soft: rgba(232, 93, 42, 0.16);
  --shadow-hard: rgba(0, 0, 0, 0.58);
  --specular: rgba(255, 224, 198, 0.12); /* 单一暖光源反光 */
}
```

### 2. `swiss-concrete`（瑞士国际主义 · 清水混凝土）
适用：年终复盘、商业策略、高校学术答辩、数据报告。
```css
:root[data-theme="swiss-concrete"] {
  --bg-canvas: #E8E6E0;       /* 清水混凝土暖灰 */
  --bg-surface: #F3F1EC;      /* 铜版纸面 */
  --bg-elevated: #FFFFFF;     /* 抬升纸层 */
  --ink-primary: #141413;     /* 碳黑墨水 */
  --ink-secondary: #4D4C48;
  --ink-muted: #84827B;
  --line-hair: rgba(20, 20, 19, 0.14);
  --line-strong: rgba(20, 20, 19, 0.38);
  --accent: #D7261E;          /* 瑞士国际红 */
  --accent-soft: rgba(215, 38, 30, 0.10);
  --shadow-hard: rgba(20, 20, 19, 0.22);
  --specular: rgba(255, 255, 255, 0.55);
}
```

### 3. `blueprint-studio`（精密测绘蓝图 · 工程工作室）
适用：工科答辩、系统架构拆解、开源项目路演、技术规划。
```css
:root[data-theme="blueprint-studio"] {
  --bg-canvas: #09182B;       /* 普鲁士测绘蓝 */
  --bg-surface: #0F233D;
  --bg-elevated: #163256;
  --ink-primary: #EEF4FA;
  --ink-secondary: #9BB4D0;
  --ink-muted: #5C7B9E;
  --line-hair: rgba(238, 244, 250, 0.16);
  --line-strong: rgba(238, 244, 250, 0.38);
  --accent: #F4C430;          /* 测绘校准黄 */
  --accent-soft: rgba(244, 196, 48, 0.14);
  --shadow-hard: rgba(2, 8, 18, 0.62);
  --specular: rgba(180, 215, 255, 0.14);
}
```

### 4. `editorial-vermilion`（东方画册 · 宣纸朱砂）
适用：文化传播、品牌故事、创意提案、人文研究。
```css
:root[data-theme="editorial-vermilion"] {
  --bg-canvas: #EFECE4;       /* 冷调生宣 */
  --bg-surface: #F7F5EF;
  --bg-elevated: #FDFCF9;
  --ink-primary: #1A1917;     /* 松烟墨 */
  --ink-secondary: #57534C;
  --ink-muted: #8E887E;
  --line-hair: rgba(26, 25, 23, 0.14);
  --line-strong: rgba(26, 25, 23, 0.34);
  --accent: #B8292F;          /* 印泥朱砂 */
  --accent-soft: rgba(184, 41, 47, 0.11);
  --shadow-hard: rgba(26, 25, 23, 0.18);
  --specular: rgba(255, 250, 240, 0.60);
}
```

---

## 三、1600×900 舞台排版阶梯（固定比例，绝不乱版）

| 层级 | 字号 | 字重 | 行高 | 用途 |
| :--- | :--- | :--- | :--- | :--- |
| 巨型展示字 / 封面主标 | `84px – 118px` | `900` | `1.04` | 封面大字、极端尺幅对比的数字或宣言 |
| 页面主标题 | `52px – 66px` | `800` | `1.12` | 每页唯一核心论断（不超过 14 字） |
| 副标题 / 小节标题 | `24px – 30px` | `600` | `1.30` | 分栏引导或观点提炼 |
| 正文说明 | `18px – 21px` | `400` | `1.65` | 精简观点，每段 ≤ 2–3 行 |
| 坐标 / 注释 / 页码 | `13px – 14px` | `500` | `1.40` | 四角图纸标记、出处来源、快捷键提示 |
