# 版式原型手册（20 种）

本文件是分镜阶段（⑤）的**版式语义与构图基准**。`storyboard.json` 里的 `archetype` 必须使用
`storyboard.schema.json` 中的精确 ID；画页阶段不得擅自改变版式原型、模块顺序或分组 ID。

> **风格 DNA 优先**：下文的 12 栏默认参数（`margin_x=80, margin_y=72, gutter=20`）与各原型坐标蓝图均为**通用基准参考**。当选定旗舰风格时，**以 `style.json` `grid` 与 `references/styles/<style_id>.md` 的网格、边距、栏距、标志性母题与禁用清单覆盖默认蓝图**（例如 `keynote-apple` 禁用卡片、外边距 `100/80`；`editorial-magazine` 用 `84/64` + `1px` 细线取代卡片；`swiss-data` 用 `64/56` 全程左对齐且 `rx=0`）。
>
> **使用顺序**：先读 `references/styles/<style_id>.md`（尤其是 §9 原型适配表）→ 在本手册选精确 `archetype` ID → 核对 `references/typography.md` 与 `references/design-rules.md` → 写 `storyboard.json` → 跑 `engine.py authoring-brief` → **画页前打开匹配范例页 `references/exemplars/<style_id>/<archetype>.png`**。

---

## 0. 画布、网格与范例约定

### 0.1 基本参数（通用基准，可被风格 DNA 覆盖）

| 项目 | 通用基准规格 |
|---|---|
| 画布 | 16:9，`1280 × 720`，`viewBox="0 0 1280 720"` |
| 安全区 | 默认 `x: 80..1200`，`y: 72..648`（**以风格 DNA `grid` 覆盖**） |
| 外边距 | 默认左右 80px，上下 72px（**以风格 DNA `grid.margin_x/y` 覆盖**） |
| 栏数 / 栏距 | 默认 12 栏、栏距 20px、单栏宽 75px（**以风格 DNA `grid` 覆盖**） |
| 基线 | 8px；所有 y 坐标尽量取 8 的倍数 |
| 模块间距 | 24 / 32 / 48px 三档；默认 32px |
| 正文字号（`body`） | **≥ 22px**（推荐 `22–28px`，按 `style.json` `type.roles.body` 设定；**纯文字页正文合计 ≤ 40 个汉字时，正文须 ≥ 24px**） |
| 最小可读字号（`caption`） | **≥ 16px**（硬下限 `16px`；仅 `footer`/`page-number` 页码豁免至 `≥ 12px`） |
| 纯文字页垂直平衡 | 非 `statement` 的纯文字原型（如 `three-pillar`、`timeline`、`two-column-compare`）严禁把全部内容挤在安全区顶部 55% 而让下半屏 ≥ 35% 空置；须将内容块垂直居中/向下锚定至 `y ≈ 520–580`，必要时按风格 DNA 加入 1 张配图或大号序号（`48–96px`）稳住大屏重心（受 `deck_lint.py` `CONTENT_VERTICAL_BALANCE` 检查） |

12 栏的起点：

```text
栏 01: x =  80   栏 02: x = 175   栏 03: x = 270   栏 04: x = 365
栏 05: x = 460   栏 06: x = 555   栏 07: x = 650   栏 08: x = 745
栏 09: x = 840   栏 10: x = 935   栏 11: x = 1030  栏 12: x = 1125
```

常用横向切分：

| 区域 | y 范围 | 高度 | 用途 |
|---|---|---|---|
| 顶部呼吸带 | 72–104 | 32 | kicker / 章节眉眼 |
| 标题区 | 104–240 | 136 | 一句话标题 |
| 主内容区 | 240–560 | 320 | 图表、图片、卡片、正文 |
| 结论/注释区 | 560–616 | 56 | 一句结论、来源、脚注 |
| 页脚带 | 616–648 | 32 | 页码、品牌、页脚 |

### 0.2 模块边界（`data-pptx-bounds`）

每个 `motion.units[].id` 必须对应一个**直接根子元素**：

```xml
<g id="headline" data-pptx-bounds="80 112 1120 128"> ... </g>
```

- 四个数字依次是 `x y width height`，单位是画布像素。
- 边界表示“构图占位”，不是裁剪框；文字仍可自然溢出，但视觉上应落在边界内。
- 同一页所有普通模块的边界重叠不得超过 1px。
- `data-pptx-role="background|decoration|header|footer|page-number|watermark|logo"`
  的组可豁免重叠检查；Morph 的离屏起点可标 `data-pptx-morph-staging="true"`。
- 不要把整页包进一个大 `<g>`；那会让动画和 Morph 失去语义。

### 0.3 密度与字数

本手册使用 **CJK 等效字**：

- 1 个中日韩字符 = 1.0；
- 1 个拉丁/数字词元 = 1.5（例如 `2027`、`AI`、`API` 各算 1.5）。

每页总预算（包含标题、正文、标签、注释，不含页码/页脚/纯装饰）：

| `density` | 总预算 | 适用 |
|---|---:|---|
| `anchor` | ≤ 50 | 封面、金句、单数字、章节页、收尾 |
| `breathing` | ≤ 100 | 常规内容页、两栏对比、三支柱 |
| `dense` | ≤ 180 | 表格、矩阵、流程图、信息图 |

单行标题上限：**26 CJK 等效字**为舒适线；`deck_lint.py` 在 32 以上给 warning，
45 以上给 error。超过 26 就应拆成“标题 + 副标题”，不要硬压字号。

### 0.4 动态单元的通用纪律

- 每页只能有 **1 个 `hero`**。
- 语义单元按“阅读顺序”写进 `hierarchy`；动画编译器按该顺序错开入场。
- 纯装饰用 `decor`，不写入 `animations.json`，保持静态。
- 需要跨页延续的元素才做 Morph；每对相邻页最多 1 组 Morph 配对，最多 3 个元素。
- Morph 源和目标都必须是各自页面的直接根 `<g id>`，且 `data-pptx-bounds` 有效。
- 背景、页码、页脚、装饰线不参与 Morph。

### 0.5 范例页参照约定（Exemplars）

各旗舰风格的参考范例页按统一约定存放于：

```text
skill/youyang-ppt/references/exemplars/<style_id>/<archetype>.{svg,png,md}
```

- `engine.py authoring-brief` 会自动将本 deck 用到的每个 `archetype` 的匹配范例 SVG（或摘录）与 `.md` 设计说明注入 `authoring-prompt.md`；
- 画页前必须打开对应 `.png` 视觉对齐品质标杆（迁移构图与克制感，绝不照抄文案）；
- 若某 `(style_id, archetype)` 暂无范例页，以风格 DNA 文档与下文基准蓝图为准。

---

## 1. `cover-hero`

**沟通任务**：开场定调，让观众在 3 秒内知道“这是什么、为什么值得听”。
**范例页**：`references/exemplars/<style_id>/cover-hero.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `cover` |
| 推荐 `density` | `anchor` |
| 主视觉 | 右侧 1/3 图片，或左侧大面积负空间 + 一条强调线 |
| 阅读顺序 | kicker → headline → subtitle → meta |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | 品类/场景/年份 |
| `headline` | `hero` | 主张式标题，最多 16 CJK 等效字 |
| `subtitle` | `secondary` | 一句解释，最多 28 字 |
| `meta` | `supporting` | 讲者、日期、公司，最多 12 字 |
| `media` | `decor` | 封面图，静态 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `80 88 520 32` |
| `headline` | `80 160 840 192` |
| `subtitle` | `80 376 760 72` |
| `meta` | `80 544 520 40` |
| `media` | `936 128 264 400` |

标题最多 2 行；副标题最多 2 行；`meta` 与标题左对齐，不居中。

### 图片安全区

- 右侧竖图：`x 936..1200, y 128..528`，建议 2:3 或 3:4。
- 人脸/产品焦点放在图片上半部（y 128..360），避免被标题遮挡。
- 若使用全宽图，必须加可读性遮罩，并把文字放到图片的“安静区”。

### Morph 钩子

- `headline` → 下一页 `headline` 或 `hero-number`，共享键 `hero-line`。
- 只在两页文字含义连续时使用；不要为了“炫技”把封面标题 Morph 成无关图形。
- 背景与 `media` 不参与 Morph。

---

## 2. `section-break`

**沟通任务**：把长 deck 切成 3–5 个叙事章节，让观众知道“现在进入哪一段”。
**范例页**：`references/exemplars/<style_id>/section-break.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `section` |
| 推荐 `density` | `anchor` |
| 主视觉 | 超大章节序号 + 一条竖线/横线；不放正文 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `section-number` | `secondary` | 01 / 02 / 03，字号 96–160px |
| `headline` | `hero` | 章节名，最多 14 字 |
| `hint` | `supporting` | 一句过渡，最多 20 字 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `section-number` | `80 152 320 160` |
| `headline` | `80 336 1000 128` |
| `hint` | `80 488 760 56` |

### 图片安全区

默认无图。若品牌要求，可在右侧 `x 900..1200, y 72..648` 放低对比纹理，
透明度不高于 12%，且不能进入标题安全区。

### Morph 钩子

- `section-number` 可延续到下一章的同位置序号，但只在章节结构连续时；
- `headline` 若与下一页首句完全相同，可配对为 `section-to-headline`；
- 章节页到内容页默认用 `section` 转场（揭开、擦除或推入，由动态语言决定），不要整页 Morph。

---

## 3. `statement`

**沟通任务**：用一句话打穿一个判断，适合痛点、洞察、转折。
**范例页**：`references/exemplars/<style_id>/statement.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `anchor` 或 `breathing` |
| 主视觉 | 左侧大字标题 + 一条短支撑句；大量留白 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | 问题/洞察/结论 |
| `headline` | `hero` | 一句话主张，最多 18 字 |
| `support` | `secondary` | 解释或数据，最多 30 字 |
| `source` | `decor` | 来源，≥ 16px（仅页脚/页码豁免至 ≥ 12px） |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `80 96 320 32` |
| `headline` | `80 160 1120 192` |
| `support` | `80 384 900 96` |
| `source` | `80 576 600 40` |

### 图片安全区

默认无图。若加背景图，只在右侧 `x 880..1200` 放低对比局部，不能压住标题。

### Morph 钩子

- `headline` → 下一页 `headline`，共享键 `statement-headline`；
- 只允许文字内容相同或仅做“数字放大”的连续页；
- `support` 不参与 Morph，避免长句变形。

---

## 4. `big-kpi`

**沟通任务**：让一个数字成为全场记忆点，适合增长、效率、规模、节省。
**范例页**：`references/exemplars/<style_id>/big-kpi.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `anchor` |
| 主视觉 | 超大数字占左侧 60%，右侧放解释或小图 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `metric` | `hero` | 数字 + 单位，最多 10 字 |
| `label` | `secondary` | 数字指什么，最多 18 字 |
| `context` | `supporting` | 对比/时间/口径，最多 28 字 |
| `side-note` | `supporting` | 右侧解释或小图注 |
| `source` | `decor` | 来源 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `metric` | `80 120 760 240` |
| `label` | `80 384 700 64` |
| `context` | `80 472 760 80` |
| `side-note` | `900 120 300 432` |
| `source` | `80 576 900 32` |

### 图片安全区

- 右侧小图：`x 900..1200, y 120..552`，建议 1:1 或 4:5；
- 不要把数字叠在复杂图片上；数字必须落在纯色或低纹理背景。

### Morph 钩子

- `metric` → 下一页 `metric` / `hero-number`，共享键 `hero-number`；
- 下一页若把数字变成图表标题，可配 `metric` → `chart-title`；
- Morph 时保持同一数字内容，不要从“90 分钟”变成“3 倍”这类语义跳变。

---

## 5. `split-media`

**沟通任务**：左文右图，解释一个产品、场景、人物或案例。
**范例页**：`references/exemplars/<style_id>/split-media.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左 45% 文字，右 55% 图片；或镜像 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | 场景标签 |
| `headline` | `hero` | 最多 18 字 |
| `body` | `secondary` | 最多 50 字，2–3 行 |
| `media` | `supporting` | 图片/产品图 |
| `caption` | `decor` | 图注 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `80 72 320 24` |
| `headline` | `80 112 520 144` |
| `body` | `80 264 520 240` |
| `media` | `640 80 560 480` |
| `caption` | `640 576 560 32` |

### 图片安全区

- 右侧图片 `x 640..1200, y 80..560`，建议 4:3 或 3:2；
- 主体位于图片中心偏上，避免被图注压住；
- 文字区与图片之间至少留 40px。

### Morph 钩子

- `headline` → 下一页 `headline`，共享键 `split-headline`；
- 图片默认不 Morph；只有同一产品/人物在两页连续出现时才配 `media` → `media`。

---

## 6. `full-bleed-overlay`

**沟通任务**：用一张强图片建立情绪，再压一句主张；适合开场、转折、案例高潮。
**范例页**：`references/exemplars/<style_id>/full-bleed-overlay.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `anchor` |
| 主视觉 | 全幅图片 + 可读性遮罩 + 左下角文字 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `media` | `decor` | 全幅图，静态 |
| `kicker` | `supporting` | 场景标签 |
| `headline` | `hero` | 最多 16 字 |
| `support` | `secondary` | 最多 28 字 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `media` | `0 0 1280 720`（`data-pptx-role="decoration"`） |
| `kicker` | `80 360 320 32` |
| `headline` | `80 408 900 128` |
| `support` | `80 552 760 56` |

`media` 是唯一覆盖整页的模块，必须标记为
`data-pptx-role="decoration"`；`engine.py verify_alignment` 会豁免结构组，
其余文字模块之间仍然不得重叠。

### 图片安全区

- 图片铺满 `0 0 1280 720`；
- 文字安全区 `x 80..920, y 360..608`；
- 该区域内不能有高对比细节；必要时加 45–65% 黑色/深色遮罩；
- 人脸、产品 logo、关键物件不要落在文字安全区。

### Morph 钩子

- 默认不 Morph 全幅图；
- 若下一页是 `split-media` 且延续同一主体，可配 `media` → `media`，共享键 `case-image`；
- `headline` 可延续到下一页 `headline`，但目标必须是纯色背景，否则文字变形会显脏。

---

## 7. `two-column-compare`

**沟通任务**：对比旧/新、我们/他们、现状/目标、方案 A/B。
**范例页**：`references/exemplars/<style_id>/two-column-compare.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左右等宽双栏 + 中央分隔线 + 底部结论 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 对比命题，最多 16 字 |
| `left` | `secondary` | 左栏标题 + 2–3 条 |
| `right` | `secondary` | 右栏标题 + 2–3 条 |
| `verdict` | `supporting` | 一句话结论，最多 22 字 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 104` |
| `left` | `80 232 520 288` |
| `right` | `680 232 520 288` |
| `verdict` | `80 552 1120 56` |

中央分隔线建议 `x=616`，作为 decoration，不写进 units。

### 图片安全区

默认无图。若每栏顶部放图标，图标区 `64×64`，位于栏内左上角，
不占用文字行；不要用两张不同风格的图库照片做“对比”。

### Morph 钩子

- `left` / `right` 不参与 Morph（栏内多段文字变形会乱）；
- `headline` 可延续到下一页 `headline`；
- 若下一页把两栏收束为一个结论，可把 `verdict` 作为目标组，共享键 `verdict-line`。

---

## 8. `three-pillar`

**沟通任务**：把方法、能力、价值拆成三个并列支柱。
**范例页**：`references/exemplars/<style_id>/three-pillar.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖；无卡片风格如 `keynote-apple` / `editorial-magazine` 用顶部/横向 `1px` 细线与序号分栏，**绝不套白卡片**）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing`（每条 1 行）或 `dense`（每条 2–3 行） |
| 主视觉 | 三等分栏，栏间 56px 间距，标题在上，支柱在下 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `p1` | `supporting` | 支柱 1：标题 + 1–2 行 |
| `p2` | `supporting` | 支柱 2 |
| `p3` | `supporting` | 支柱 3 |
| `footnote` | `decor` | 来源/口径 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `p1` | `80 240 336 272` |
| `p2` | `472 240 336 272` |
| `p3` | `864 240 336 272` |
| `footnote` | `80 552 1120 48` |

每栏最多：标题 8 字 + 正文 20 字；三栏合计不超过 84 字。

> **1280×720 大屏纯文字平衡指引**：若三栏合计正文 ≤ 40 个汉字，正文须提至 **`≥ 24px`**（24–28px），并将三栏内容块（含大号序号 `48–80px` 或细线横排三行）在安全区内垂直居中/向下锚定至 `y ≈ 520–580`，或按风格 DNA 配 1 张纪实图/3D 抠图，杜绝“上半屏挤满、下半屏全空”。

### 图片安全区

每栏可放 40×40 线性图标，位于栏顶；图标必须同一套线宽与圆角。
不要用三张不同色调的图库照片，那会破坏并列关系。

### Morph 钩子

- `p1`/`p2`/`p3` 若在下一页变成 `process-flow` 的三个步骤，可逐对配对，
  共享键 `pillar-1`、`pillar-2`、`pillar-3`；
- 只配标题文字，不要配整栏卡片；
- 三对以上 Morph 会让节奏变慢，超过 3 个就改为 fade。

---

## 9. `timeline`

**沟通任务**：讲发展历程、路线图、项目阶段、版本演进。
**范例页**：`references/exemplars/<style_id>/timeline.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` 或 `dense` |
| 主视觉 | 横向时间轴，4–5 个节点；节点上方年份，下方事件 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 16 字 |
| `milestones` | `secondary` | 4–5 个节点整体 |
| `callout` | `supporting` | 强调某个节点，最多 20 字 |
| `source` | `decor` | 来源 |

若需要逐节点入场，可拆成 `m1`–`m5`（`supporting`），但每页仍只能有一个 `hero`。

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `milestones` | `80 232 1120 240` |
| `callout` | `80 504 520 72` |
| `source` | `800 504 400 40` |

时间轴轴线建议 `y=352`，作为 decoration；节点圆点直径 12px。

> **1280×720 大屏纯文字平衡指引**：时间轴若仅有简短节点说明（合计正文 ≤ 40 个汉字），节点正文须 **`≥ 24px`**；可采用上下交错节点、增大时间轴纵跨度（或底部结论/里程碑锚点落至 `y ≈ 520–580`），必要时按风格 DNA 加入大号阶段年份（`48–72px`）或 1 张配图，防止所有内容堆在安全区顶部 55% 以内。

### 图片安全区

默认无图。若每节点配小图，图片统一 `96×96`，放在节点上方 `y 232..328`，
不能压住年份与事件文字。

### Morph 钩子

- `milestones` 整体不作为 Morph 目标；若下一页是 `process-flow`，
  只把当前强调节点 `callout` → 下一步骤配一对，共享键 `current-step`；
- 时间轴本身跨页 Morph 会拉扯所有节点，禁止。

---

## 10. `process-flow`

**沟通任务**：解释步骤、流程、机制、漏斗；强调先后关系。
**范例页**：`references/exemplars/<style_id>/process-flow.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` 或 `dense` |
| 主视觉 | 3–5 个步骤横向排列，箭头/连线表示方向，底部写结果 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `steps` | `secondary` | 步骤整体（或拆成 `s1`–`s5`） |
| `outcome` | `supporting` | 结果/收益，最多 16 字 |
| `footnote` | `decor` | 口径/来源 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `steps` | `80 248 1120 208` |
| `outcome` | `80 488 1120 80` |
| `footnote` | `80 592 1120 32` |

4 步时单步宽 244px，间距 48px；5 步时单步宽 192px，间距 40px。
每步：序号 20–24px + 步骤名 24–28px + 说明 ≥ 22px（紧凑标签 ≥ 16px），最多 3 行。

### 图片安全区

流程默认用图形与文字，不用照片。若必须放产品截图，统一 16:10，
放在步骤下方，且不得改变步骤等宽关系。

### Morph 钩子

- `steps` 整体不 Morph；若下一页只放大其中一步，配 `s2` → `callout`，
  共享键 `focus-step`；
- 箭头与连线是 decoration，不参与 Morph。

---

## 11. `pull-quote`

**沟通任务**：用客户原话、用户证言、专家观点制造可信度与停顿。
**范例页**：`references/exemplars/<style_id>/pull-quote.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 大字引语 + 署名；引号作为低对比装饰 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | “客户说”/“现场反馈” |
| `quote` | `hero` | 引语，最多 36 字 |
| `attribution` | `secondary` | 姓名/职位/公司，最多 16 字 |
| `source` | `decor` | 出处 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `120 96 320 32` |
| `quote` | `120 136 1040 240` |
| `attribution` | `120 416 640 56` |
| `source` | `120 576 800 40` |

引语最多 3 行；行高 1.25–1.35；左对齐，不要居中成大段。

### 图片安全区

默认无图。若放人物头像，圆形 96px，位于署名左侧 `x 120..216, y 416..512`；
引语区域不得叠图。

### Morph 钩子

- `quote` 若下一页继续同一观点，可 → `headline`，共享键 `quote-line`；
- 只在文字不变时使用；引语换句就 fade，不要变形。

---

## 12. `data-spotlight`

**沟通任务**：让一个关键数据 + 一张图共同说话；适合报告、复盘、增长分析。
**范例页**：`references/exemplars/<style_id>/data-spotlight.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左侧大数字 + 一句洞察，右侧图表 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `secondary` | 页面标题，最多 16 字 |
| `metric` | `hero` | 核心数字，最多 10 字 |
| `insight` | `supporting` | 一句解释，最多 24 字 |
| `chart` | `secondary` | 图表区 |
| `source` | `decor` | 数据来源/口径 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 88` |
| `metric` | `80 208 480 176` |
| `insight` | `80 416 480 96` |
| `chart` | `608 208 592 272` |
| `source` | `80 576 900 32` |

图表只保留必要的轴线与标签；不要给每个数据点加数值，除非它是重点。

### 图片安全区

图表区 `x 608..1200, y 208..480`；图例放在图表上方或右侧，
不能压住数据；图片型背景会让图表失真，默认不用。

### Morph 钩子

- `metric` → 下一页 `metric`，共享键 `hero-number`；
- `chart` 若跨页展示同一张图的不同区间，可配 `chart` → `chart`，
  共享键 `main-chart`；只允许一次，且两页图表尺寸变化不超过 1.5 倍。

---

## 13. `feature-grid`

**沟通任务**：展示 4–6 个能力、功能、优势、目录项。
**范例页**：`references/exemplars/<style_id>/feature-grid.{png,svg,md}`（**风格 DNA 警告**：4–6 格卡片墙会触发 `CARD_COUNT` (>3) 告警，且被 `keynote-apple` / `editorial-magazine` / `cn-launch-stage` 明确避用；确需展示 4–6 项时，去掉封闭卡片框，改为无边框细线横排清单/序号网格，或拆成两页）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content`（目录页可用 `toc`） |
| 推荐 `density` | `breathing`（仅标题）或 `dense`（标题 + 说明） |
| 主视觉 | 2×2 或 2×3 卡片网格，等宽等高，间距一致 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `f1`–`f4` | `supporting` | 4 个功能卡片 |
| `f5`–`f6` | `supporting` | 6 卡布局时追加 |
| `footnote` | `decor` | 注释 |

### 坐标蓝图

4 卡（2×2，单片 520×152）：

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `f1` | `80 224 520 152` |
| `f2` | `680 224 520 152` |
| `f3` | `80 408 520 152` |
| `f4` | `680 408 520 152` |
| `footnote` | `80 584 1120 32` |

6 卡（3×2，单片 346×152，间距 41）：

| 模块 | `data-pptx-bounds` |
|---|---|
| `f1` | `80 224 346 152` |
| `f2` | `467 224 346 152` |
| `f3` | `854 224 346 152` |
| `f4` | `80 408 346 152` |
| `f5` | `467 408 346 152` |
| `f6` | `854 408 346 152` |

4 卡表与 6 卡表是**二选一**，不要在同一页同时使用；6 卡布局沿用 4 卡表中的
`headline` 与 `footnote` 行，只替换卡片区。两套卡片坐标不参与同一页的重叠检查。

每卡：图标 32px + 标题 8 字 + 说明 18 字；卡片内边距 24px。

### 图片安全区

仅在风格 DNA 允许图标时放置 32×32 同套线性图标；不使用照片。
在旗舰无卡片风格中，**禁止用带描边/圆角的卡片包裹每项**，改用 `1px` 细线、序号与留白对齐；仅在经典兼容预设允许容器时使用克制的 `surface` / `border`。

### Morph 钩子

- `f1`–`f4` 可整体 fade，不建议逐卡 Morph；
- 若下一页深入讲某一项，配 `f2` → `callout`，共享键 `feature-focus`；
- 卡片容器不 Morph，避免圆角/阴影插值出现脏边。

---

## 14. `before-after`

**沟通任务**：展示改造前后、使用前后、旧流程与新流程的差异。
**范例页**：`references/exemplars/<style_id>/before-after.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左右两栏 + 中央箭头/分隔；顶部一句结论 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `before` | `secondary` | 左栏：Before 标题 + 2–3 条 |
| `after` | `secondary` | 右栏：After 标题 + 2–3 条 |
| `delta` | `supporting` | 变化量/结论，最多 14 字 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `before` | `80 232 520 264` |
| `after` | `680 232 520 264` |
| `delta` | `80 520 1120 56` |

`before` 使用低饱和灰阶，`after` 使用品牌色或更高对比；
中央箭头放在 `x 600..680`，作为 decoration。

### 图片安全区

若两栏放截图，统一 16:10，宽 480px，放在栏内顶部 `y 232..532`；
文字压在截图下方，不要覆盖截图关键 UI。

### Morph 钩子

- `before` / `after` 不 Morph；
- `headline` 可延续；`delta` 若下一页是 `big-kpi`，可配 `delta` → `metric`，
  共享键 `delta-number`。

---

## 15. `editorial-spread`

**沟通任务**：杂志式长文、人物故事、深度案例；文字与图片并重。
**范例页**：`references/exemplars/<style_id>/editorial-spread.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖；`editorial-magazine` 支持右侧摄影出血至 `x=1280`）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `dense` |
| 主视觉 | 左 45% 文字，右 55% 大图；标题可有衬线感 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | 栏目/人物标签 |
| `headline` | `hero` | 最多 20 字，可 2 行 |
| `standfirst` | `secondary` | 导语，最多 28 字 |
| `body` | `supporting` | 正文，最多 60 字 |
| `media` | `supporting` | 大图 |
| `caption` | `decor` | 图注/摄影 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `80 80 320 32` |
| `headline` | `80 136 560 160` |
| `standfirst` | `80 312 520 72` |
| `body` | `80 408 520 160` |
| `media` | `680 72 520 496` |
| `caption` | `680 584 520 32` |

正文单行不超过 34 个 CJK 字；最多 3 段；段间距 16px。

### 图片安全区

- 右侧图 `x 680..1200, y 72..568`，建议 4:5 或 3:2；
- 人物视线朝向文字区时，文字区应留白更多；
- 图注放在图片下方，不叠在图上。

### Morph 钩子

- `headline` → 下一页 `headline`，共享键 `editorial-headline`；
- `media` 默认不 Morph；同一人物连续两页可配 `media` → `media`，
  共享键 `portrait`，但两页裁切比例必须一致。

---

## 16. `diagram-topology`

**沟通任务**：解释系统结构、组织关系、节点连接、生态。
**范例页**：`references/exemplars/<style_id>/diagram-topology.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `dense` |
| 主视觉 | 左侧拓扑图，右侧图例/说明；连线清晰 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `diagram` | `secondary` | 节点与连线整体 |
| `legend` | `supporting` | 图例/角色说明 |
| `note` | `supporting` | 一句结论 |
| `source` | `decor` | 来源 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 80 1120 88` |
| `diagram` | `80 200 880 336` |
| `legend` | `984 200 216 240` |
| `note` | `80 552 1120 48` |
| `source` | `80 608 600 24` |

节点标签最多 8 字；连线不穿过文字；箭头方向一致。

### 图片安全区

默认纯图形。若节点用 logo，统一 32×32，放在节点左侧；
不要在同一张图里混用实拍、3D 和线性图标。

### Morph 钩子

- `diagram` 整体不 Morph；
- 若下一页只放大一个节点，配 `node-api` → `callout`，共享键 `focus-node`；
- 节点位置变化超过 200px 时不要 Morph，改用 fade + 重新构图。

---

## 17. `table-matrix`

**沟通任务**：展示多维比较、优先级、评分、能力矩阵。
**范例页**：`references/exemplars/<style_id>/table-matrix.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖；`swiss-data` / `editorial-magazine` 采用经典三线表 + `'Inter'` `text-anchor="end"` 右对齐数字）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `dense` |
| 主视觉 | 简洁表格；只保留横线或斑马纹，不用全网格 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `table` | `secondary` | 表头 + 数据区 |
| `note` | `supporting` | 一句解读，最多 22 字 |
| `source` | `decor` | 来源 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 80 1120 80` |
| `table` | `80 192 1120 336` |
| `note` | `80 552 1120 40` |
| `source` | `80 608 600 24` |

行数 ≤ 6（含表头），列数 ≤ 4；单元格最多 8 字；
数字右对齐，文字左对齐；重点行用一次强调色，不要每行都上色。

### 图片安全区

默认无图。若放缩略图列，统一 32×32，放在首列；
不要让图片把表格行高撑得不一致。

### Morph 钩子

- 表格不 Morph；
- `headline` 可延续；若下一页是 `data-spotlight`，
  可把选中行的关键数字配为 `metric`，共享键 `row-metric`。

---

## 18. `callout-focus`

**沟通任务**：从复杂信息中拎出一个重点、风险、机会、决策项。
**范例页**：`references/exemplars/<style_id>/callout-focus.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖；无卡片风格改用直角 `rx=0` 浅底带或左侧强调竖线，不套圆角投影卡片）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左侧大色块 callout + 一句解释；右侧补充说明 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `kicker` | `supporting` | 风险/机会/决策 |
| `headline` | `secondary` | 页面标题，最多 16 字 |
| `callout` | `hero` | 重点句，最多 30 字 |
| `detail` | `supporting` | 解释，最多 24 字 |
| `side-note` | `supporting` | 右侧补充，最多 30 字 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `kicker` | `80 96 320 32` |
| `headline` | `80 152 1120 112` |
| `callout` | `80 296 800 160` |
| `detail` | `80 480 800 64` |
| `side-note` | `920 296 280 248` |

callout 底色用 accent 的 8–12% 浅色，文字仍用高对比深色；
不要把白字压在亮黄/亮橙上。

### 图片安全区

默认无图。右侧 `side-note` 可放 1 个 48×48 图标或一张 280×160 小图；
不能抢过 callout 的视觉权重。

### Morph 钩子

- `callout` → 下一页 `headline`，共享键 `focus-line`；
- 只在文字相同或仅做强调层级变化时使用；
- 色块容器不 Morph。

---

## 19. `summary-takeaways`

**沟通任务**：收束 3 个结论，并给出下一步行动。
**范例页**：`references/exemplars/<style_id>/summary-takeaways.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `content` |
| 推荐 `density` | `breathing` |
| 主视觉 | 左侧 3 条 takeaway，右侧 next action 行动区（无卡片风格用细线与留白分区） |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `takeaways` | `secondary` | 3 条结论整体 |
| `next-action` | `supporting` | 下一步，最多 14 字 |
| `contact` | `supporting` | 联系人/链接 |
| `note` | `decor` | 备注 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 88 1120 96` |
| `takeaways` | `80 224 760 336` |
| `next-action` | `880 224 320 160` |
| `contact` | `880 416 320 120` |
| `note` | `80 584 1120 32` |

每条 takeaway：序号 + 一句 18 字以内；三条之间至少 24px。

### 图片安全区

默认无图。`next-action` 卡片内可放 32×32 图标；
不要用三张不同图片对应三条结论。

### Morph 钩子

- `next-action` → 下一页 `cta`，共享键 `next-action`；
- `headline` 可延续；`takeaways` 不整体 Morph。

---

## 20. `closing-cta`

**沟通任务**：留下一个明确动作，让观众知道下一步做什么。
**范例页**：`references/exemplars/<style_id>/closing-cta.{png,svg,md}`（坐标蓝图以所选风格 DNA 网格覆盖）

| 项目 | 规范 |
|---|---|
| `data-pptx-page-role` | `ending` |
| 推荐 `density` | `anchor` |
| 主视觉 | 大标题 + CTA + 联系方式；可配品牌标记 |

### 标准 `motion.units`

| id | role | 说明 |
|---|---|---|
| `headline` | `hero` | 最多 14 字 |
| `cta` | `secondary` | 行动指令，最多 10 字 |
| `contact` | `supporting` | 邮箱/二维码/链接，最多 20 字 |
| `mark` | `decor` | 品牌标记/图形 |
| `note` | `decor` | 感谢/版权 |

### 坐标蓝图

| 模块 | `data-pptx-bounds` |
|---|---|
| `headline` | `80 152 760 144` |
| `cta` | `80 336 640 80` |
| `contact` | `80 464 640 72` |
| `mark` | `920 152 280 280` |
| `note` | `80 584 1120 32` |

CTA 必须是一个动作（“预约演示”“扫码试用”“把决策写下来”），
不要写“谢谢聆听”。

### 图片安全区

- 品牌标记区 `x 920..1200, y 152..432`；
- 二维码若使用，统一 120×120，放在 `contact` 右侧；
- 不要用全幅图压住 CTA。

### Morph 钩子

- `cta` 从 `summary-takeaways.next-action` 延续，共享键 `next-action`；
- 默认收尾不再向后 Morph；最后一页禁止 `morph_to_next`。

---

## 21. 版式节奏与选择规则

### 21.1 不可连续

- 不允许连续 3 页使用同一 `archetype`；`deck_lint.py` 会报
  `CONSECUTIVE_ARCHETYPE`（error）。
- 连续 2 页同版式可以，但第二页应改变图片位置、栏宽或强调色，
  让观众感知到“同构但不同页”。

### 21.2 密度节奏

推荐节奏：

```text
anchor → breathing → breathing → dense → breathing → anchor
```

- `dense` 之后必须跟 `breathing` 或 `anchor`；
- 连续 `dense` 不超过 2 页；
- 每 4–6 页内容插入 1 页 `section-break` 或 `statement` 作为呼吸点；
- 封面、章节页、收尾页使用 `anchor`。

### 21.3 版式与内容匹配

| 内容意图 | 首选 | 备选 |
|---|---|---|
| 开场定调 | `cover-hero` | `full-bleed-overlay` |
| 章节切换 | `section-break` | `statement` |
| 一个判断 | `statement` | `pull-quote` |
| 一个数字 | `big-kpi` | `data-spotlight` |
| 产品/场景解释 | `split-media` | `editorial-spread` |
| 情绪/案例高潮 | `full-bleed-overlay` | `pull-quote` |
| 两方对比 | `two-column-compare` | `before-after` |
| 三个并列 | `three-pillar` | `feature-grid` |
| 时间演进 | `timeline` | `process-flow` |
| 步骤/机制 | `process-flow` | `diagram-topology` |
| 证言 | `pull-quote` | `statement` |
| 数据 + 图表 | `data-spotlight` | `big-kpi` |
| 4–6 个能力 | `feature-grid` | `three-pillar` |
| 改造前后 | `before-after` | `two-column-compare` |
| 深度故事 | `editorial-spread` | `split-media` |
| 系统结构 | `diagram-topology` | `process-flow` |
| 多维比较 | `table-matrix` | `two-column-compare` |
| 强调一个重点 | `callout-focus` | `statement` |
| 收束结论 | `summary-takeaways` | `three-pillar` |
| 行动号召 | `closing-cta` | `statement` |

### 21.4 目录页（`role: "toc"`）

20 个原型中没有独立的 `toc` ID。目录页使用 `feature-grid` 或
`summary-takeaways` 的构图，但根 `<svg>` 的
`data-pptx-page-role` 必须写 `toc`，不要写 `content`。

目录最多 6 项；每项“序号 + 章节名”，不超过 10 字；
不要放长说明，目录的任务是让人扫读。

### 21.5 内容形状适配与硬约束（M12）

内容形状来自 `content_map.json` 的 `shape`。分镜每页写 `content_units` 后，
`engine.py suggest-archetypes "$DECK"` 会按本表、风格 DNA 首选/避用和节奏规则给出前 3 名，并附画面载体建议（M13）；
`deck_lint` 的 `ARCHETYPE_CONTENT_FIT` 按同一张表检查（规则源码：`scripts/archetype_fit.py`）。

| 原型 | 适合形状 | 硬约束（违反 = error） |
|---|---|---|
| `big-kpi` / `data-spotlight` | `quantity` `trend`（核心单元带数字的对比/判断也可） | 内容单元里至少有 1 个数字 |
| `three-pillar` | `parallel` | 恰好 3 个并列点；2 个用 `two-column-compare`，4–6 个用 `feature-grid` |
| `feature-grid` | `parallel` `hierarchy` | 4–6 个并列点 |
| `timeline` / `process-flow` | `sequence` `trend` / `process` `sequence` `causal` | 至少 3 个有序节点 |
| `two-column-compare` / `before-after` | `comparison`（`before-after` 也接受 `trend`） | 有对比/前后变化，或恰好 2 个点 |
| `pull-quote` | `quote` | 原文里有真实引语，不能把普通句子包装成"金句" |
| `statement` | `claim` `definition` `quote` | 最多 2 个内容点（一页一个判断） |
| `table-matrix` | `comparison` `hierarchy` `quantity` | — |
| `diagram-topology` | `hierarchy` `causal` `process` | — |
| `callout-focus` | `claim` `definition` `causal` | — |
| `split-media` / `editorial-spread` / `full-bleed-overlay` | `case` `claim` `quote` 等叙事内容 | — |
| `cover-hero` / `section-break` / `closing-cta` 及封面、章节、目录、结尾页 | 任意 | 不检查 |

"并列点"的数法：一页只挂 1 个列表单元时数它的条目；否则数内容单元个数，不算用来定调的 `claim` 单元。
形状不在"适合"列时报 warning；确属有意为之，在该页 `fit_reason` 写一句理由即可消除。

### 21.6 构图变体（M13）

一页有两组以上数据却用 `big-kpi` / `data-spotlight` / `before-after` 时，「构图」列会附一句「注意」：一组做主，其余放下方或拆页，不要三块排成一行。

原型决定"这页讲什么"，构图决定"重量放在哪"。最常用的 8 个原型各有 3–4 种构图，在分镜该页写 `composition`。
`suggest-archetypes` 会配着推荐 1 给出一种，并避开前两页用过的相似构图；改用别的原型时，用
`scripts/composition.py list <原型> --style "$DECK/style.json"` 查看可选构图和这套风格网格上的模块位置。

| 原型 | `composition` | 名称 | 标题位置 | 重心 | 主次比例（栏） | 出血 | 什么时候用 |
|---|---|---|---|---|---|---|---|
| `cover-hero` | `split`（默认） | 左题右图 | 左上 | 左 | 8:4 | 无 | 有一张竖图；标题两行以内 |
| `cover-hero` | `bottom-title` | 上图下题 | 左下 | 上 | 6:4（上下） | 上、左、右 | 有一张横图，画面本身就能定调 |
| `cover-hero` | `half-bleed` | 半幅出血 | 左中 | 右 | 5:7 | 上、右、下 | 主体是人物、产品或建筑，图比字重要 |
| `cover-hero` | `type-wall` | 大字封面 | 左下 | 下 | 12 | 无 | 没有合适的图；标题 8 字以内 |
| `statement` | `top-left`（默认） | 左上大字 | 左上 | 上 | 12 | 无 | 判断加一句支撑，最稳妥 |
| `statement` | `low-left` | 大字压底 | 左下 | 下 | 12 | 无 | 转折或收束：先留空，再落下结论 |
| `statement` | `margin-note` | 窄栏旁注 | 右侧宽栏 | 右 | 3:9 | 无 | 判断需要一条旁注：定义、出处或反例 |
| `statement` | `center` | 居中独白 | 正中 | 中 | 12 | 无 | 全场停下来听的一句话 |
| `big-kpi` | `left-number`（默认） | 左数右注 | 左上 | 左 | 7:5 | 无 | 数字旁边要放参照或分项 |
| `big-kpi` | `bottom-number` | 数字压底 | 左上 | 下 | 4:6（上下） | 无 | 数字短（4 字符以内），越大越好 |
| `big-kpi` | `right-number` | 左注右数 | 左中 | 右 | 4:8 | 无 | 先说背景，再亮出数字 |
| `big-kpi` | `center-number` | 居中数字 | 数字下方 | 中 | 12 | 无 | 发布会式的震撼页 |
| `data-spotlight` | `left-metric`（默认） | 左数右图 | 左上 | 左 | 4:8 | 无 | 一个数字领着一张图 |
| `data-spotlight` | `chart-wide` | 图表通栏 | 左上 | 下 | 2:8（上下） | 无 | 趋势长、数据点多，图要占满宽度 |
| `data-spotlight` | `chart-left` | 左图右数 | 右上 | 左 | 8:4 | 无 | 先看图，再给结论 |
| `two-column-compare` | `even`（默认） | 左右对等 | 左上 | 左右均等 | 6:6 | 无 | 两边地位相同，留给观众判断 |
| `two-column-compare` | `tilted` | 偏重一边 | 左上窄栏 | 右 | 4:8 | 上、右、下 | 你有明确立场：旧的收窄，新的铺开 |
| `two-column-compare` | `stacked` | 上下两行 | 左侧竖栏 | 右 | 4:8 | 无 | 按同一指标比较，数字上下对齐 |
| `two-column-compare` | `versus` | 两半对撞 | 左下 | 上 | 6:6 | 上、左、右 | 反差强烈，两边各用一种底色 |
| `three-pillar` | `columns`（默认） | 三栏并列 | 左上 | 三栏均等 | 4:4:4 | 无 | 三点同等重要，每点很短 |
| `three-pillar` | `lead` | 一主两辅 | 左上 | 左 | 7:5 | 无 | 三点里有一点更重要 |
| `three-pillar` | `rows` | 左题右列 | 左侧竖栏 | 右 | 4:8 | 无 | 每点有一句完整说明 |
| `three-pillar` | `steps` | 阶梯抬升 | 左上 | 右下 | 4:4:4（错落） | 下 | 三点逐级递进 |
| `pull-quote` | `wide`（默认） | 通栏引语 | 左中 | 左 | 12 | 无 | 引语长，需要整行 |
| `pull-quote` | `portrait` | 人像配语 | 右侧 | 右 | 5:7 | 上、左、下 | 有说话人或现场的照片 |
| `pull-quote` | `low-quote` | 引语压底 | 左下 | 下 | 3:7（上下） | 无 | 先报出说话人，再落下这句话 |
| `pull-quote` | `margin` | 署名旁栏 | 右侧宽栏 | 右 | 3:9 | 无 | 署名带身份或背景，值得单独一栏 |
| `closing-cta` | `left-stack`（默认） | 左侧堆叠 | 左上 | 左 | 8:4 | 无 | 一句收束加一个动作，右侧放品牌图形 |
| `closing-cta` | `center` | 居中收束 | 正中 | 中 | 12 | 无 | 发布会式收尾 |
| `closing-cta` | `action-band` | 底部行动带 | 左上 | 下 | 6:4（上下） | 左、右、下 | 行动比感谢重要 |
| `closing-cta` | `next-steps` | 左题右步骤 | 左侧竖栏 | 右 | 5:7 | 无 | 要会后做 2–3 件事，写明谁和何时 |

- 构图会替换该原型上文的默认蓝图；模块 id 不变。
- 出血只给图片和色块，文字始终留在边距内。铺到两条以上页边的色块算第二层底色，不计入 65% 的内容覆盖率。
- 居中构图只在 `keynote-apple`、`cn-launch-stage` 和 `art-deco` 推荐，另外一百四十一套风格不居中（`ink-space` 标题竖排在右）。

---

## 22. 交付前的自检

逐页确认：

- [ ] `archetype` 是本文档中的精确 ID；
- [ ] `data-pptx-page-role` 与页面语义一致；
- [ ] 每页只有 1 个 `hero`；
- [ ] `motion.units[].id` 与 SVG 直接根 `<g id>` 一一对应；
- [ ] 所有普通模块 `data-pptx-bounds` 互不重叠且不越界；
- [ ] 总字数在 `density` 预算内，标题不超过 26 CJK 等效字；
- [ ] 内容页字号不超过 3 档；
- [ ] 文字与背景/卡片对比度达标；
- [ ] 图片有明确安全区，主体不被文字压住；
- [ ] Morph 只连接真正连续的内容；
- [ ] 连续 3 页没有重复 `archetype`。

若任何一项不通过，先回到 `storyboard.json` 改意图，再改 SVG；
不要用缩小字号、压行距或加遮罩来掩盖结构问题。
