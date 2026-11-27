# 2D → 3D 透视错觉引擎规范（零依赖纯 HTML / CSS 3D / JS）

本文件给出 5 种经过实测的**透视错觉（Perspective Illusion）**工程实现规范，保证单文件 HTML 零外部脚本依赖、60fps 丝滑渲染，且支持浏览器内直接双击改字与 PDF 导出。

---

## 1. 固定 16:9 透视舞台骨架（绝不跑版的核心）

所有幻灯片固定设计为 `1600 × 900`，通过外层容器计算 `Math.min(vw / 1600, vh / 900)` 等比缩放，彻底杜绝不同分辨率下文字重叠或裁切：

```css
.viewport {
  position: fixed;
  inset: 0;
  display: grid;
  place-items: center;
  background: var(--bg-canvas);
  overflow: hidden;
  perspective: 1800px; /* 全局透视视距：自然电影感景深 */
}

.deck-stage {
  position: relative;
  width: 1600px;
  height: 900px;
  transform-style: preserve-3d;
  transform: scale(var(--stage-scale, 1));
  transform-origin: center center;
}
```

---

## 2. 透视错觉 ①：空间折页与穿墙转场（Architectural Fold & Portal Push）

每一页 `.slide` 在 3D 空间中按状态切换，使用物理阻尼曲线 `cubic-bezier(0.16, 1, 0.3, 1)`，**禁止使用匀速 linear 或机械 fade-up**：

```css
.slide {
  position: absolute;
  inset: 0;
  transform-style: preserve-3d;
  opacity: 0;
  pointer-events: none;
  transition:
    transform 0.92s cubic-bezier(0.16, 1, 0.3, 1),
    opacity 0.58s cubic-bezier(0.16, 1, 0.3, 1);
  will-change: transform, opacity;
}

/* 模式 A：空间折页（默认） */
.slide[data-state="prev"] {
  opacity: 0;
  transform: translate3d(-12%, 0, -280px) rotateY(16deg) scale(0.94);
}
.slide[data-state="active"] {
  opacity: 1;
  pointer-events: auto;
  transform: translate3d(0, 0, 0) rotateY(0deg) scale(1);
}
.slide[data-state="next"] {
  opacity: 0;
  transform: translate3d(12%, 0, -280px) rotateY(-16deg) scale(0.94);
}

/* 模式 B：穿墙推镜（给高潮页加 data-transition="portal"） */
.slide[data-transition="portal"][data-state="prev"] {
  opacity: 0;
  transform: translate3d(0, 0, 320px) scale(1.14);
}
.slide[data-transition="portal"][data-state="next"] {
  opacity: 0;
  transform: translate3d(0, 0, -480px) scale(0.84);
}
```

---

## 3. 透视错觉 ②：Z 轴多层浮雕视差 + 单光源扫光（Z-Depth Parallax Stage）

在单页内部将内容放到不同的 Z 深度平面，并由 JS 监听鼠标位置（带平滑阻尼 `lerp`，绝不生硬跳动）实时驱动整个 3D 舞台倾斜 `±5deg`：

```css
.parallax-rig {
  position: relative;
  width: 100%;
  height: 100%;
  transform-style: preserve-3d;
  transform:
    rotateX(calc(var(--py, 0) * -5.5deg))
    rotateY(calc(var(--px, 0) * 6.5deg));
  transition: transform 0.14s ease-out;
}

/* 三层真实 Z 轴深度 */
.z-back  { transform: translateZ(-120px) scale(1.07); } /* 背景超大建筑字/网格 */
.z-mid   { transform: translateZ(0px); }                /* 主体信息平面 */
.z-front { transform: translateZ(64px); }               /* 前景浮动标尺/关键数据 */
.z-peak  { transform: translateZ(110px); }              /* 签名视觉物件 */
```

---

## 4. 透视错觉 ③：扁平 → 3D 等距剖面解构（Flat-to-Isometric Extrude）

全篇最吸睛的“签名交互时刻”：平时是极简克制的 2D 平面分层图；按下 `E` 键或点击舞台按钮添加 `.is-extruded` 类后，整个平面沿等距轴倾斜，各层按真实物理高度沿 Z 轴垂直悬浮分离，同时投射出真实偏移的硬边地影！

```css
.iso-stage {
  position: relative;
  width: 780px;
  height: 460px;
  transform-style: preserve-3d;
  transition: transform 1.05s cubic-bezier(0.16, 1, 0.3, 1);
  transform: rotateX(0deg) rotateZ(0deg) translateY(0px);
}

.iso-stage.is-extruded {
  transform: rotateX(55deg) rotateZ(-36deg) translateY(-18px) scale(0.88);
}

.iso-layer {
  position: absolute;
  inset: 0;
  border: 1px solid var(--line-strong);
  background: var(--bg-surface);
  transform-style: preserve-3d;
  transition:
    transform 1.05s cubic-bezier(0.16, 1, 0.3, 1),
    box-shadow 1.05s cubic-bezier(0.16, 1, 0.3, 1),
    opacity 0.6s ease;
}

/* 扁平态：整洁堆叠为单平面架构图；展开态：沿 Z 轴拉出三层真实空间厚度 */
.iso-stage.is-extruded .iso-layer[data-level="1"] {
  transform: translateZ(0px);
  box-shadow: -22px 26px 0px var(--shadow-hard);
}
.iso-stage.is-extruded .iso-layer[data-level="2"] {
  transform: translateZ(92px);
  box-shadow: -30px 38px 24px var(--shadow-hard);
}
.iso-stage.is-extruded .iso-layer[data-level="3"] {
  transform: translateZ(184px);
  border-color: var(--accent);
  box-shadow: -38px 50px 36px var(--shadow-hard);
}
```

---

## 5. 浏览器内直改文字 + 导出 PDF / HTML 规范

1. **编辑模式（`M` 键）**：切换 `document.body.classList.toggle('edit-mode')`，为所有带 `[data-editable]` 属性的标题/数字/段落设置 `contenteditable="true"`，演讲前随时直接在浏览器修改文案，无需回改代码。
2. **保存修改后的 HTML**：点击「保存 HTML」按钮时，自动关闭编辑态并将当前 `document.documentElement.outerHTML` 打包为 `.html` 下载，二次修改永久落盘。
3. **高清 16:9 PDF 导出**：
```css
@media print {
  @page { size: 1600px 900px; margin: 0; }
  .hud-bar, .edit-banner { display: none !important; }
  .viewport { position: static; overflow: visible; perspective: none; }
  .deck-stage { transform: none !important; height: auto; }
  .slide {
    position: relative !important;
    opacity: 1 !important;
    transform: none !important;
    page-break-after: always;
    break-after: page;
  }
}
```

---

## 6. 无障碍与降级保底

必须包含 `@media (prefers-reduced-motion: reduce)`，在系统开启减弱动态效果时取消 3D 旋转与视差，确保内容依然 100% 清晰可读。
