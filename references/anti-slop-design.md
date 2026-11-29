# Villainy 反 AI 味设计系统与 6 套世界观色板（v2.0 · v3.2 补充 motif 页型例外）

> 融合 `Editorial Swiss`、`Impeccable`、`web-design`（Awwwards SOTD 基准）与 Villainy 视觉宪法。
> 核心铁律：**AI 味来自没做决定的默认值；顶级审美来自单一方向承诺、实体材质逻辑与克制的视觉爆发。**

---

## 一、反 AI 味十二诫（绝对禁令）

1. **严禁跨色相网红渐变**：禁用紫蓝、紫粉、青紫等 SaaS 模板渐变。颜色过渡只允许同色相极克制的明暗台阶。
2. **严禁廉价发光与玻璃拟态**：禁用零偏移彩色光晕、发光霓虹字、`backdrop-filter` 毛玻璃加白边高光。纵深来自**真实 Z 轴透视**、**物理侧壁厚度**与**有方向的硬边阴影**。
3. **严禁“三张等宽圆角卡片并排”**：破除模板感的第一刀——改用 `62/38` 不对称分栏、发丝线表格、阶梯纵深或交互视觉构件承载信息。
4. **严禁 Emoji 当图标**：禁止 🚀✨💡🔥 充当要点符号。统一使用极简 `1.5px` 线性几何 SVG、测绘十字准星（`+`）或等宽坐标编号。
5. **严禁空洞套话**：禁用“赋能未来”“全方位提升”“一站式解决方案”“Built for modern teams”。所有标题必须讲清**具体动作、具体对象或具体结果**。
6. **严禁全篇同一种“淡入 + 上浮”**：安静页用干净的裁剪/位移显露；高潮页用 3D 空间折页、穿墙推镜或 2D→3D 等距剖面。
7. **严禁无意义的循环动画**：禁止漂浮光球、闪烁呼吸灯、无限晃动按钮。所有动态必须响应**翻页转场、数据呈现或用户光标交互**。
8. **单强调色武器化**：每套色板仅保留 **1 个高辨识强调色**，全页只给 1–2 个最核心数字、曲线或主交互控件，绝不四处染色。
9. **字体角色严格分离**：
   - **视觉主标题 / 宣言**：`Noto Serif SC` 700–900（行高 `1.04–1.14`），制造雕塑级对比；
   - **正文 / 逻辑说明**：`Noto Sans SC` 400–500（行高 `1.62–1.72`），保证高可读性；
   - **指标数字 / 坐标 / 代码**：`JetBrains Mono` + `tabular-nums`，绝不用等宽字体强行装“科技感”去排大段中文。
10. **禁止错误的风格混搭（Forbidden Combos）**：
    - 瑞士纸墨风绝不配重度发光阴影（只用发丝线与轻薄物理纸影）；
    - 粗野工业风绝不配软绵绵的慢速弹性曲线（必须利落干脆）；
    - 深色展厅风绝不用纯 `#000000` 死黑配纯 `#FFFFFF` 刺眼白（必须带冷/暖材质色偏）。
11. **单页字数硬预算**：主标题 ≤ 14 字，单页正文总字数 ≤ 65 字，关键数据用视觉图形表达而非文字堆砌。
12. **严格 1600×900 视口锁定**：外层等比缩放，任何分辨率下零滚动条、零文字裁切、零元素撞车。

---

## 一点五、页型例外：系列大图 × 几何母题（v3.2，`references/motif-morph-deck.md`）

这一页型的质感靠浓郁的满出血系列图撑起来，下面几条通用规则在它内部改写，其余全部照旧：

| 通用规则 | 在 motif 页型里 | 不变的底线 |
| :--- | :--- | :--- |
| 第 1 条：禁跨色相渐变 | **允许高饱和、跨色相的系列摄影 / AI 图**（暖粉 → 绿 → 金橙 → 灰白 → 深蓝），颜色在图里，不在界面渐变里 | 界面元素（底色、按钮、标题、压暗层）仍然不用彩色渐变；压暗只用单色透明度渐变 |
| 第 8 条：单强调色 | **这组图就是色彩系统**，页面不再另加强调色 | 页码、编号只用低对比暖白 |
| 第 11 条 + 字号阶梯 | 章节名可到 72–96 pt（2–4 字）；正文更少 | 单页正文仍 ≤ 55 字；字体仍只用 Noto Serif SC / Noto Sans SC |
| 画面暗部 60% 克制 | 图每页满出血、不整页压暗；只在有字的一侧铺定向压暗 | 字的对比度 ≥ 4.5:1 |

**单母题纪律（本页型新增的硬约束）**：整份 PPT 只有一个几何母题族（同心环 / 光圈 / 扇形色轮），同心环 ≤ 3 圈，色轮扇形数 = 变体数，画框只用一种（邮票齿孔）；不再混用 3D 剥离、画廊墙、卡片、图标或发丝线装饰。母题的立体感只来自倒角高光、偏移投影和内暗角，**仍然禁止发光、霓虹和毛玻璃**；文字阴影必须有偏移、是暗色。

---

## 二、6 套高定世界观色板（OKLCH 对比度校准）

### 1. `gallery-obsidian`（建筑美术馆 · 曜石暖光｜默认主推）
适用：年度产品复盘、科技发布会、AI 工作流提案、高端作品集。
```css
:root[data-theme="gallery-obsidian"] {
  --bg-canvas: #0C0E12;
  --bg-surface: #141820;
  --bg-elevated: #1D232E;
  --bg-slab: #171C25;
  --slab-edge: #080A0D;
  --ink-primary: #F3EFE8;
  --ink-secondary: #9AA3B0;
  --ink-muted: #606A7A;
  --line-hair: rgba(243, 239, 232, 0.13);
  --line-strong: rgba(243, 239, 232, 0.34);
  --accent: #EA5B28;
  --accent-ink: #FFF8F4;
  --accent-soft: rgba(234, 91, 40, 0.15);
  --shadow-hard: rgba(0, 0, 0, 0.64);
  --specular: rgba(255, 224, 196, 0.11);
  --vector-ink: rgba(243, 239, 232, 0.22);
}
```

### 2. `swiss-concrete`（瑞士国际主义 · 清水混凝土）
适用：商业策略复盘、高校学术答辩、咨询级数据报告。
```css
:root[data-theme="swiss-concrete"] {
  --bg-canvas: #E7E5DF;
  --bg-surface: #F2F0EB;
  --bg-elevated: #FFFFFF;
  --bg-slab: #F7F5F0;
  --slab-edge: #C9C6BE;
  --ink-primary: #141413;
  --ink-secondary: #4D4C48;
  --ink-muted: #828078;
  --line-hair: rgba(20, 20, 19, 0.14);
  --line-strong: rgba(20, 20, 19, 0.38);
  --accent: #D7261E;
  --accent-ink: #FFFFFF;
  --accent-soft: rgba(215, 38, 30, 0.09);
  --shadow-hard: rgba(20, 20, 19, 0.20);
  --specular: rgba(255, 255, 255, 0.56);
  --vector-ink: rgba(20, 20, 19, 0.22);
}
```

### 3. `blueprint-studio`（精密工程蓝图 · 普鲁士测绘）
适用：技术架构拆解、工科毕业答辩、开源项目路演、硬件工程。
```css
:root[data-theme="blueprint-studio"] {
  --bg-canvas: #081729;
  --bg-surface: #0F233D;
  --bg-elevated: #173459;
  --bg-slab: #122A48;
  --slab-edge: #050E1B;
  --ink-primary: #EEF4FA;
  --ink-secondary: #9AB3CF;
  --ink-muted: #5E7FA3;
  --line-hair: rgba(238, 244, 250, 0.16);
  --line-strong: rgba(238, 244, 250, 0.40);
  --accent: #F4C430;
  --accent-ink: #081729;
  --accent-soft: rgba(244, 196, 48, 0.14);
  --shadow-hard: rgba(2, 8, 18, 0.68);
  --specular: rgba(176, 214, 255, 0.13);
  --vector-ink: rgba(238, 244, 250, 0.24);
}
```

### 4. `editorial-vermilion`（东方精装画册 · 生宣朱砂）
适用：品牌故事、文化展陈、创意视觉提案、人文研究。
```css
:root[data-theme="editorial-vermilion"] {
  --bg-canvas: #EFECE4;
  --bg-surface: #F7F5EE;
  --bg-elevated: #FDFCF9;
  --bg-slab: #F9F7F1;
  --slab-edge: #D2CCC0;
  --ink-primary: #1B1917;
  --ink-secondary: #58534B;
  --ink-muted: #8E877C;
  --line-hair: rgba(27, 25, 23, 0.14);
  --line-strong: rgba(27, 25, 23, 0.36);
  --accent: #B8292F;
  --accent-ink: #FFFFFF;
  --accent-soft: rgba(184, 41, 47, 0.10);
  --shadow-hard: rgba(27, 25, 23, 0.18);
  --specular: rgba(255, 250, 238, 0.62);
  --vector-ink: rgba(27, 25, 23, 0.20);
}
```

### 5. `brutalist-signal`（粗野工业信号 · 极客黑黄）
适用：先锋产品发布、AI Agent 路演、极客开发者大会。
```css
:root[data-theme="brutalist-signal"] {
  --bg-canvas: #101010;
  --bg-surface: #181818;
  --bg-elevated: #222222;
  --bg-slab: #1B1B1B;
  --slab-edge: #050505;
  --ink-primary: #F5F5F0;
  --ink-secondary: #A3A39E;
  --ink-muted: #666660;
  --line-hair: rgba(245, 245, 240, 0.15);
  --line-strong: rgba(245, 245, 240, 0.42);
  --accent: #D4FF00;
  --accent-ink: #101010;
  --accent-soft: rgba(212, 255, 0, 0.14);
  --shadow-hard: rgba(0, 0, 0, 0.76);
  --specular: rgba(212, 255, 0, 0.08);
  --vector-ink: rgba(245, 245, 240, 0.22);
}
```

### 6. `atelier-sage`（博朗工业工作室 · 暖灰鼠尾草）
适用：工业设计、消费硬件提案、可持续战略、医疗/生活方式产品。
```css
:root[data-theme="atelier-sage"] {
  --bg-canvas: #DFE3DE;
  --bg-surface: #ECEFE9;
  --bg-elevated: #F8F9F6;
  --bg-slab: #F2F4F0;
  --slab-edge: #BAC2B8;
  --ink-primary: #17211C;
  --ink-secondary: #485750;
  --ink-muted: #788880;
  --line-hair: rgba(23, 33, 28, 0.14);
  --line-strong: rgba(23, 33, 28, 0.36);
  --accent: #1B6B4F;
  --accent-ink: #F4FBF8;
  --accent-soft: rgba(27, 107, 79, 0.11);
  --shadow-hard: rgba(23, 33, 28, 0.18);
  --specular: rgba(255, 255, 255, 0.52);
  --vector-ink: rgba(23, 33, 28, 0.22);
}
```
