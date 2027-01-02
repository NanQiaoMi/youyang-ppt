# 装饰细节与视觉质感指南（PPT-Safe）

好的装饰**不抢戏、不堆砌**，只做两件事：**建立空间层次**（光影、景深、框线）与**增强语义锚点**（双色图标、角落基准标、流程节点）。以下全部手法均兼容 `ppt-master` SVG 质检与原生 `.pptx` 导出。

---

## 1. 环境光晕与卡片质感（`<defs>`）

> **风格 DNA 硬门禁（必须先核对 `style.json` `forbidden`）**：
> - **`editorial-magazine`、`swiss-data`**：**严禁**使用 `<radialGradient>` 环境光晕、线性卡片渐变与 `feDropShadow` 阴影。
> - **`keynote-apple`**：**严禁**卡片容器、硬边框、阴影与装饰性光晕（坚持扁平浅银灰画廊舞台）。
> - **`cn-launch-stage`**：允许在主数字或 3D 主视觉正后方放 1 枚受控径向冷光与地平线光带（见风格 DNA §3）；禁止给抠图或卡片加矩形投影。
> - **`paperlight`**：允许一处灯光用径向渐变，允许纸影（`paper`、`paper-small` 两种，方向一致）；不允许卡片渐变和文字阴影。
> - 以下卡片渐变与投影配方**仅限明确允许渐变/阴影/卡片的经典预设（`tier: "legacy"`）**。

严禁使用 CSS `<style>` 或 `class`；所有允许使用的渐变与柔影全部写在根 `<svg>` 的 `<defs>` 内并用 `url(#id)` 引用。

### 1.1 柔和环境光晕（`<radialGradient>` — 仅限允许渐变的风格）

- **深色发布会/科技风（`cn-launch-stage` / 允许渐变的 legacy 深色预设）**：在主图形或核心 KPI 后方铺冷青/主强调色径向微光（`stop-opacity="0.18–0.22" → "0"`），营造景深而非霓虹刺眼感。
- **允许渐变的经典浅色预设（`tier: "legacy"` 如 `warm-editorial`）**：可在视觉焦点铺一层极淡暖色光晕（`stop-opacity="0.10" → "0"`）；**旗舰 `editorial-magazine`、`swiss-data`、`keynote-apple` 严禁使用**。

### 1.2 卡片微渐变与统一光源柔影（仅限允许卡片与阴影的经典预设）

```xml
<linearGradient id="cardSurface" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#192235" />
  <stop offset="100%" stop-color="#121826" />
</linearGradient>
<filter id="cardSoft" x="-12%" y="-12%" width="124%" height="130%">
  <feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#0B0F17" flood-opacity="0.10" />
</filter>
```

- 同一套 deck 的投影方向与模糊半径保持一致（如 `dx="0" dy="8"`），避免多光源打架。
- 卡片顶部可加 `28–40px` 宽、 `3–4px` 高的强调色短横条（`rx="2"`），取代生硬的整圈高饱和边框。

---

## 2. 建筑感网格与克制框线

把细线、页码、底纹数字等辅助元素放进 `<g id="folio" data-pptx-role="decoration" data-pptx-bounds="...">`：

1. **网格细线（Hairlines）**：`1px` 极低对比边框色（`stroke-opacity="0.45–0.75"`）划定左右分栏或页眉/页脚安全带。
2. **角落取景框（`L`-Brackets）**：在封面、跨页主图或核心数据区四角放 `14–18px` 细折线角标（`stroke-width="1.5"`），建立杂志排版或工程仪表盘的精致收边。
3. **低透明度底纹序号（Watermark Numerals）**：在大数字或章节点位放 `opacity="0.06–0.10"` 的超大衬线/无衬线编号（如 `01` / `02`），必须放在 `data-pptx-role="decoration"` 组内以免触发内容字号档位计数。
4. **流程连接线与节点**：三栏流程或时间线卡片之间，用 `1.5px` 连接线 + 实心/外环小圆点串联阅读动线，让“先后顺序”一眼可见。

---

## 3. Phosphor Duotone 双色矢量图标

`vendor/ppt-master/templates/icons/phosphor-duotone/` 内置完整双色（`256×256` 坐标系）矢量图标库，**严禁手搓 2–3 条线充当图标**。

### 推荐工作流

1. **同步嵌入（推荐）**：
   - 执行 `engine.py sync-icons "$DECK" phosphor-duotone/<name> ...`；
   - SVG 内放置 `<use data-icon="phosphor-duotone/<name>" x="..." y="..." width="24" height="24" fill="#..."/>`；
   - 运行 `engine.py finalize "$DECK" --only embed-icons align-images` 自动展开为内联双色 `<g>`。
2. **标准放置容器**：在图标外放一个 `38–44px` 方形浅底徽章（`rx="10"` 或直角微底色），图标居中缩放为 `20–24px`（`scale(0.0859375)` 对应 `22px`），既稳重又不会孤零零悬浮。

### 按风格常用图标建议

| 风格/主题 | 推荐 `phosphor-duotone/*` 图标 |
|---|---|
| 效率 / 异步写作 / 编辑 | `clock-countdown`, `pencil-line`, `book-open-text`, `file-text`, `hourglass-medium`, `seal-check` |
| 科技 / 算力 / 架构基准 | `cpu`, `stack`, `gauge`, `lightning`, `thermometer-simple`, `code`, `pulse`, `rocket-launch` |
| 通用商业 / 产品发布 | `compass`, `sparkle`, `chart-line-up`, `shield-check`, `target`, `users-three` |

---

## 4. 图片自然融入与裁切边界（可配置 `edge_fade`）

使用 `image_pipeline.py select` 后，普通照片（`kind: "photo"`）会自动按 2× Retina 分辨率裁切并保存为 JPEG（`images/<id>.jpg`），具备：
- 与画布背景色协同的微调色（6% 氛围融合 + 柔和对比度）；
- 当 `safe_zone` 为 `left`/`right`/`top`/`bottom`（或角组合）时，基于 cubic smoothstep 叠加保护区渐变压暗/提亮；
- **边缘羽化（`edge_fade`）按风格 DNA 与槽位配置决定，不再一刀切强制开启**：
  - 旗舰 `editorial-magazine`、`swiss-data`、`keynote-apple` 默认 `image_edge_fade: false`——保留**锐利 90° 直角裁切或无羽化出血边**，契合杂志印刷与画廊摄影质感；
  - `cn-launch-stage` 默认 `image_edge_fade: true`（当设置 `safe_zone` 时柔和融入 `#07090F` 暗场）；
  - 任何风格下，全幅/出血图（`role` 含 `bleed`）或 `safe_zone` 为空/`"none"` 时，默认关闭羽化；
  - 可在 `storyboard.json` 单个槽位写 `"edge_fade": true/false`，或在命令行用 `--edge-fade` / `--no-edge-fade` 显式覆盖。

因此**在 SVG 内摆图时**：
1. **杂志/画廊直角与出血图（`edge_fade=false`）**：直接贴齐网格栏线或向画布边缘出血，不加圆角与厚重阴影；图注放在图外（≥ 16px）。
2. **暗场/柔边插图（`edge_fade=true`）**：去掉 `1px` 四边硬框，让羽化边缘自然融入背景色。
3. **全幅背景图**：放进 `<g id="backdrop" data-pptx-role="decoration" data-pptx-bounds="0 0 1280 720">`，配合 `safe_zone` 保护区即可获得清晰文字可读性。
4. **严格等比**：`<image width height>` 必须与导出图片（`images/<id>.jpg`）的真实纵横比一致，并保持 `preserveAspectRatio="xMidYMid slice"`。

---

## 5. 透明底装饰素材（`kind: "cutout"`）

抠图素材是“道具”，不是内容：它负责给页面加景深与记忆点，永远不承载信息。

### 5.1 写提示词

- 只描述**一个**主体和材质，例如 `frosted glass torus with soft teal inner glow`、`three translucent ribbon swooshes in warm terracotta`、`small ceramic plant pot with eucalyptus sprigs`；
- 画的是材料里的产品时，先回原文核对它的形态再写：原文有“单耳 4.6 克”“充电盒”，就是入耳式耳机，不能画成头戴式。选候选图时再核对一遍；
- 颜色与抠图专属材质灯光由流水线根据 `palette` 自动注入（不会注入含背景/地平线的摄影 `image_direction`），不要写背景色；透明底约束段落也由流水线自动追加；
- 风格与 deck 一致：编辑风用纸、陶瓷、植物、黄铜；科技风用玻璃、金属、发光体、几何体。

### 5.2 摆放配方（由 `asset_kit.py` 计算坐标）

**不要手算坐标，也不要手写抠图的 `<image>`。** 先画好文字和图表、给素材留出空位，再运行：

```bash
$PY "$SKILL_DIR/scripts/asset_kit.py" place "$DECK"                          # 放好所有透明素材
$PY "$SKILL_DIR/scripts/asset_kit.py" place "$DECK" --recipe 02=hero-object  # 某页换一种配方试试
```

- 脚本量出文字、图片和图表的位置，按素材**真实轮廓**避让；重复运行只替换它自己写的组，改完文字后重跑即可。
- 配方写在 `images[].placement`；不写时按版式原型选默认值。`--recipe` 只管这一次，满意后把它写回 `placement`。
- 放不下会说明原因。`hero-object`、`beside-number` 会退到角落点缀并提示，其余配方直接报错，由你调整版面。
- 同一素材再次出现：后面的页写 `"reuse_of": "<前面的图片 id>"` 加 `"placement": "carry"`，不会重新生成。

| 配方 | 做法 | 尺寸 / 不透明度 |
|---|---|---|
| `hero-object` 主角物件 | 放在空白最宽裕处，与文字垂直居中；`cn-launch-stage` 自动加一枚柔光 | 高 220–580px；页面有巨型数字时不超过数字高的 3.2 倍 |
| `corner-bleed` 角落点缀 | 压在离文字最远的角，约 1/4 出血到画布外 | 短边 160–300px |
| `title-backing` 标题后衬 | 大号浅影放在最大的文字后方 | 宽 520–760px，`opacity` 深色 0.30 / 浅色 0.22 |
| `beside-number` 数字旁陪衬 | 版面较满时用；贴着最大的数字（≥ 72px），与数字居中对齐 | 数字字高的 0.85–1.5 倍 |
| `overlap` 前后景叠压 | 压住照片或色块的一角，约六成在内 | 不超过照片高度的 55% |
| `carry` 跨页延续 | 前面页的素材缩小后放在页边，沿用同一个组 id | 约为原高的 42% |

主角物件可以动：`motion_plan.py suggest --write` 会给它加上 `visual` 角色（淡入，再很慢地推近）；相邻页用 `carry` 复用同一素材时，会配成 Morph。柔光是单独的 `<组 id>-glow`，始终静止。

抠图素材的接触阴影不提供：142 套旗舰风格都不允许。`paperlight` 的纸影是另一回事：它由 `paper_shapes.shadow_defs()` 写进 `<defs>`，只加在整张纸和剪出来的小物件上，不加在图片和文字上。

### 5.3 脚本写出的 SVG

```xml
<g id="decor-orb" data-pptx-role="decoration" data-pptx-bounds="1010 40 230 230">
  <image href="../images/glass-orb.png" x="1010" y="40" width="230" height="230"
         preserveAspectRatio="xMidYMid meet" />
</g>
```

- 抠图用 `preserveAspectRatio="xMidYMid meet"`，宽高比严格等于 `select` 回报的 PNG 尺寸（`CUTOUT_ASPECT_MISMATCH`）；
- 降低不透明度时把 `opacity` 写在 `<image>` 上，不要写在 `<g>` 上（引擎会对组级透明度报保真度警告）；
- 不加边框、不加 `feDropShadow`（素材自带光影，再加阴影会出现矩形阴影）；
- 每页 ≤2 个；太小（长边 < 90px）报 `ASSET_TOO_SMALL`，与底色分不开报 `ASSET_LOW_CONTRAST`，整份素材不成套报 `ASSET_SET_MIXED`；同一 deck 的物件材质与光源方向保持一致。

