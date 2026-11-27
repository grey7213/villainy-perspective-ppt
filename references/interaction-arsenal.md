# 顶级交互设计元素兵器库（Awwwards-Tier Interaction Arsenal）

> 透视错觉只是空间维度；本兵器库沉淀了 **8 类零依赖、60fps 的高定交互视觉构件**，确保整套演示文稿每一页都具备“电影级产品网站”的真实手感与视觉密度。

---

## 1. 光学磁力矢量场 Canvas（Magnetic Vector Field）
- **视觉作用**：替代廉价的漂浮粒子/网格。由精密排列的建筑测绘短线段组成，每根指针实时计算与鼠标光标的夹角并带阻尼旋转，靠近光标的区域被唯一强调色点亮。
- **性能守则**：仅在封面页处于 `active` 时运行 `requestAnimationFrame`，切走页面自动暂停渲染，零发热、60fps。
- **核心算法**：
```js
const angle = Math.atan2(mouseY - y, mouseX - x);
const dist = Math.hypot(mouseX - x, mouseY - y);
const influence = Math.max(0, 1 - dist / 340);
ctx.save();
ctx.translate(x, y);
ctx.rotate(angle * influence + baseAngle * (1 - influence));
ctx.strokeStyle = influence > 0.35 ? accentColor : vectorInkColor;
ctx.lineWidth = 1 + influence * 1.6;
ctx.beginPath();
ctx.moveTo(-len * 0.5, 0);
ctx.lineTo(len * 0.5, 0);
ctx.stroke();
ctx.restore();
```

---

## 2. 自定义测绘准星光标 + 磁吸控件（Precision Crosshair & Magnetic Pull）
- **视觉作用**：把鼠标变成精致的建筑坐标准星；移入可拖拽幕帘、3D 剖面舞台、数据节点或色板时，光标形态与状态标签实时切换（`DRAG` / `EXTRUDE` / `INSPECT` / `SWITCH`），主按钮产生微妙物理磁吸位移。
- **安全降级**：触摸设备（`pointer: coarse`）与编辑模式（`body.edit-mode`）自动恢复原生光标，绝不阻碍改字。

---

## 3. 可拖拽 Before / After 幕帘对比滑块（Split Curtain）
- **视觉作用**：产品改版、算法优化、方案前后对比的终极杀器！通过 `clip-path: inset(0 calc(100% - var(--split)) 0 0)` 实时裁切上层“重构后画面”，中间一根带坐标读数的发丝拉杆支持指针拖拽与点击定位。
- **演讲价值**：录屏或现场演示时轻轻一拉，新旧方案的视觉秩序与转化指标差异瞬间穿透屏幕。

---

## 4. 真实物理厚度的 2D → 3D 等距剖面（Extruded Isometric Slabs + Z-Axis Pins）
- **升级要点（v2.0）**：在 `references/perspective-engine.md` 的基础平面上，为每个 `.iso-layer` 增加 CSS 3D 侧壁厚度（`::before` 前侧壁 `rotateX(-90deg)` + `::after` 右侧壁 `rotateY(90deg)`），并在展开态点亮连接四层的垂直 Z 轴校准引脚，使每一层看起来像真实切割出来的建筑亚克力/金属板材！

---

## 5. 可交互 SVG 数据雕塑与悬停测绘标尺（Interactive Data Sculpture）
- **视觉作用**：拒绝静态截屏图表！使用纯原生 SVG 贝塞尔曲线（入场时用 `stroke-dashoffset` 丝滑绘制），配一根随光标横向移动的垂直测绘虚线与动态数据气泡，滑过 12 个月实时读取每月具体指标与业务事件。

---

## 6. 博朗 / TE 风格硬件刻度拨盘时间轴（Tactile Rotary Dial Timeline）
- **视觉作用**：用工业级圆形刻度盘（SVG `stroke-dasharray` 弧线 + 旋转指针 + 精密刻度线）配合 Q1–Q4 阶梯里程碑按钮；点击或用数字键 `1–4` 切换季度时，指针精准转动，进度弧与右侧成果档案实时联动更新。

---

## 7. 交互式二维竞争象限坐标图（Coordinate Positioning Matrix）
- **视觉作用**：用干净的建筑坐标十字轴替代丑陋表格。鼠标悬停或点击象限内的竞品/自身坐标点，自动拉出虚线投影到 X/Y 轴，并在右侧工程读数面板显示该节点的定位剖析。

---

## 8. 多语法电影转场 + 实体胶片微颗粒（Multi-Grammar Cinema Transitions）
- **三种转场交替编排**：
  1. `fold`（默认）：空间折页（沿 Y 轴立体折转 + Z 轴退让）；
  2. `shutter`（数据/对比页）：相机快门裁剪（`clip-path: inset(...)` 利落拉开）；
  3. `portal`（架构高潮/终章页）：穿墙推镜（镜头沿 Z 轴穿透几何画框进入下一室）。
- **程序化胶片微颗粒**：使用内联 SVG `feTurbulence` 数据 URI 叠加极淡纹理（`opacity: 0.032`），赋予屏幕纸墨与胶片的实体呼吸感，零网络请求。
