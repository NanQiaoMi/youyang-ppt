# 设计规则：可量化的视觉纪律

这份文件不是审美口号，而是可以在 `storyboard.json`、`style.json` 和
`svg_output/*.svg` 上逐条检查的约束。`deck_lint.py` 覆盖其中可自动化的部分；
其余部分由 `qa-checklist.md` 的看图检查兜底。

> 核心原则：**一页只做一个判断；层级不超过三层；留白是结构，不是剩余空间；
> 颜色有语义；动效只服务理解。**

---

## 1. 层级与字号

### 1.1 每页最多 3 档内容字号

“内容字号”指承载信息的 `<text>` 的 `font-size`，不含页码、页脚、来源等
chrome 文本。内容页的硬上限：

| 不同字号数 | 结论 |
|---:|---|
| 1–3 | 合格 |
| 4 | warning；检查是否存在“为了塞下内容而随手缩字号” |
| ≥5 | error；必须合并层级 |

封面、章节页、收尾页也建议遵守；`deck_lint.py` 只对
`data-pptx-page-role="content"` 的页面强制统计。

### 1.2 角色字号阶梯（@ 1280×720）

完整中文精细排版细则见 `references/typography.md`；当选定旗舰风格时，**优先执行 `style.json` `type.roles` 与 `references/styles/<id>.md` 的角色字号**。通用基准如下：

| 角色（Role） | 推荐字号（px） | 相对 24px 正文 | 用途 |
|---|---:|---:|---|
| `caption` | **≥ 16**（硬下限 `16`） | 0.67–0.75 | 来源、图注、坐标轴标签、克制眉题（仅 `footer`/`page-number` 可豁免至 `≥ 12`） |
| `body` | **≥ 22**（推荐 `22–28`） | 1.00 | 正文阐述、导语、要点说明 |
| `heading` | **40–56** | 1.65–2.30 | 内容页主标题、观点句、分栏标题 |
| `numeric` | **48–136**（表格内 `20–28`） | 2.00–5.65 | KPI 巨数字、数据标注（用 `'Inter'` + `text-anchor="end"` 对齐；**禁止写 `font-variant-numeric`**，引擎契约不支持） |
| `display` | **72–140** | 3.00–5.80 | 封面大字、章节大字报、单句冲击声明 |

- 相邻层级至少相差 **1.25 倍**，否则观众看不出层级。
- 不要出现 25px / 26px / 27px 这种“差 1px”的伪层级。
- **硬下限（1280×720 画布）**：正文 **≥ 22px**，注释/图注/标签 **≥ 16px**；严禁为塞下长文缩字号或用 `transform="scale(...)"` 缩小文字，先删内容或拆页。
- 大数字可以打破比例，但一页只能有一个“超大层级”。
- 不靠“加粗一切”建立层级；字号、颜色、留白至少用两种手段区分。

### 1.3 字重与字体

- 每页最多 **2–3 个字重**：Regular（400）+ Medium/Semibold/Bold（500–700）；`cn-launch-stage` / `keynote-apple` 的 `display` / `numeric` 可按风格 DNA 使用 Black/Heavy（`900`）。
- 不用 faux bold（描边模拟粗体）；SVG 里写真实 `font-weight`。
- **旗舰风格（默认）**：使用 `style.json` `type.roles` 中声明的本地开源 **OFL-1.1 字体配对**（`Inter` / `Source Serif 4` + `Source Han Sans SC` / `Noto Sans SC` / `Source Han Serif SC` / `Noto Serif SC`）及其跨平台回退栈：
  - **单引号铁律**：SVG `font-family` 中所有具体字体名必须用单引号包裹（例如 `font-family="'Source Serif 4', 'Source Han Serif SC', 'Georgia', 'SimSun', serif"`），CSS 通用族（`serif` / `sans-serif` / `monospace`）不加引号。含数字的 `'Source Serif 4'` 若不加引号，Chromium/Blink 会静默丢弃整条声明。
  - 本地 `.fonts/`（`scripts/fetch_fonts.py` 拉取）会被 `snapshot.py` 自动加载，并在 `engine.py export` 时子集嵌入 `.pptx`（同时回写引擎默认的 `Microsoft YaHei`/`SimSun` 回退）。
- **经典兼容预设（`tier: "legacy"`）**：沿用 PowerPoint 跨平台安全字体组合（`Segoe UI` / `Arial` / `Calibri` / `Cambria` / `Georgia` / `Consolas` + `Microsoft YaHei` / `SimSun`）。
- 禁止把未嵌入的 macOS 专属系统别名（`Helvetica Neue`、`SF Pro`、`Avenir`、`Hiragino Sans`、`-apple-system`）作为主字体写入 SVG；`FONT_ROLE_MISMATCH` 规则会拦截未在 `style.json` `type.roles` 中声明的字体。

### 1.4 行高、行宽与对齐

- 中文正文（`body`，22–28px）行高 **`1.50–1.70`**；`heading` **`1.20–1.32`**；`display` **`1.10–1.25`**；`caption` **`1.40–1.50`**。
- 单行正文宽度：中文 **`18–28 字`**（超过 28 字必须分栏或精简）；英文 `45–68` 字符。
- 中英文与数字混排留 1 个半角空格（盘古之白），全角中文标点旁不加空格；`<tspan>` 手动断行遵守中文标点避头尾，禁止孤字/孤行（末行仅 1–3 字）。
- 正文每段最多 3 行；超过 3 行就拆段或删减。
- 默认左对齐（`swiss-data` 全程严格左对齐）；封面、章节页、收尾页或中心舞台页按风格 DNA 决定居中或左对齐。
- 禁止居中的项目符号墙（centered bullet wall）。
- 标题与正文左边缘对齐；不要标题居中、正文左对齐。
- 数字列使用 `'Inter'` + `text-anchor="end"` 右对齐（不要写 `font-variant-numeric`，引擎契约不支持），文字列左对齐；小数点对齐。
- 不用下划线表示强调；用字重、颜色或前置短线。

### 1.5 标题上限

- 内容页标题：**≤ 26 CJK 等效字**。
- `deck_lint.py` 的自动阈值：> 32 warning，> 45 error。
- 标题超过 26 字时，拆成“主张标题 + 一行副标题”，不要压成两行小字。
- 标题只表达一个判断；不要用“以及/同时/另外”把两个判断塞进标题。
- 标题里最多 1 个数字；多个数字放进正文或图表。

---

## 2. 留白与密度节奏

### 2.1 字数预算

单位：CJK 等效字（1 个中日韩字符 = 1.0；1 个拉丁/数字词元 = 1.5）。

| `density` | 总预算 | 视觉留白占比 | 适用 |
|---|---:|---:|---|
| `anchor` | ≤ 50 | ≥ 55% | 封面、金句、单数字、章节页、收尾 |
| `breathing` | ≤ 100 | 35%–50% | 常规内容页、对比、三支柱 |
| `dense` | ≤ 180 | 20%–30% | 表格、矩阵、流程、信息图 |

自动规则：

- 超出预算 1%–25%：warning；
- 超出预算 >25%：error；
- 预算包含标题、正文、标签、注释；不含页码、页脚、纯装饰；
- 单页标题 >32 warning，>45 error。

### 2.2 一页一个判断

用“3 秒测试”检查：

> 遮住正文，只看标题和最大视觉元素，观众能否在 3 秒内说出这页的观点？

不能，就说明这页有两个以上中心，应该拆页或删信息。

### 2.3 节奏

推荐密度序列：

```text
anchor → breathing → breathing → dense → breathing → anchor
```

硬规则：

- 不允许连续 **3 页**使用同一 `archetype`；
- 连续 `dense` 不超过 **2 页**；
- 每 4–6 页内容插入 1 页 `section-break` / `statement` 作为呼吸点；
- 封面、章节页、收尾页必须是 `anchor`；
- 一页最多 1 个“视觉主角”（大数字、大图、大色块三选一）。

### 2.4 间距与网格系统（以风格 DNA 为准）

下表为通用 12 栏基准；**选定旗舰风格时，以 `style.json` `grid` 与 `references/styles/<id>.md` 覆盖**（例如 `keynote-apple` 外边距 `100/80`、`editorial-magazine` `84/64` + 栏距 `28`、`swiss-data` `64/56` + 栏距 `24`）：

| 关系 | 通用基准 |
|---|---|
| 页面外边距 | 左右 80px，上下 72px（由风格 DNA `grid` 覆盖） |
| 栏间距 | 20px（由风格 DNA `grid.gutter` 覆盖） |
| 模块间距 | 24 / 32 / 48px |
| 标题到正文 | 32–48px |
| 正文段间距 | 16–24px |
| 容器内边距（仅风格允许时） | 24–32px（无卡片风格如 `keynote-apple` / `editorial-magazine` 禁止套卡片） |
| 图标与文字（仅风格允许时） | 16–24px |
| 图片与图注 | 12–16px |

- 同类元素间距必须一致；不要这页 24、下页 28。
- 大间距只用于分组，不用于“撑满页面”。
- 所有 y 坐标尽量落在 8px 基线上。
- 12 栏网格用于对齐，不要求每页都用满 12 栏；安全区内容覆盖率 ≤ 65%（保证 ≥ 35% 呼吸留白）。

### 2.5 留白不是剩余空间

- 先决定内容区与留白区，再放内容；不要先排满再找地方呼吸。
- `anchor` 页至少保留一个完整的“空象限”。
- 大标题周围至少留 0.5 个标题高度的空白。
- 图片边缘不要贴安全区；至少留 24px。
- 卡片不要顶到页脚；底部至少留 32px。

---

### 2.6 设计意图：感觉 → 设计手段（M12）

分镜每页可写 `design_intent`：`focal`（焦点，应与 `copy.hero` 一致）、`feeling`（下表 8 个词选 1）、
`reading_path`（如 `hero→headline→support`）与 `whitespace`（`generous` / `balanced` / `compact`，
须与 `density` 一致：anchor → generous/balanced，breathing → balanced/generous，dense → compact/balanced）。
画页时按下表落地；评审逐页核对"意图是否达成"，未达成时该页 `focal_hierarchy` 封顶 3 分。

| 感觉 | 设计手段 |
|---|---|
| 震撼 | 一个超大主角（数字 ≥ 136px 或单句 ≥ 72px），周围留白 ≥ 40%，其余文字全部降到辅助字号 |
| 冷静 | 单色或近单色，细线分隔，严格左对齐，字重不超过两档，不用强调色块 |
| 权威 | 清晰网格与直接标注的数据，来源/口径写在页脚，标题是结论句 |
| 温暖 | 暖色或人像/生活影像，较大行距，圆润而不卡通，语气词保留 |
| 紧张 | 高对比（强调色只给风险数字），留白收紧，对比或下滑方向一眼可见 |
| 释然 | 从紧到松：前一页的压力在这一页被解答，留白放大，强调色转为中性或正向色 |
| 好奇 | 先抛问题或悬念，答案留到下一页或用 Morph 揭示，画面留出未完成的空位 |
| 专注 | 单一信息块居中或沿阅读线展开，去掉一切装饰与次要信息，步骤编号清楚 |

一份 deck 的感觉要有起伏：连续几页都是"震撼"，等于没有震撼；"紧张"之后通常接"释然"或"权威"。

### 2.7 画面载体与间距（M13）

分镜每页可写 `visual`：`carrier`（载体）、`job`（要让观众看懂什么）、`source_units`（依据的内容单元）。
画面由数据或关系决定，不为热闹加装饰。

| 内容形状 | 首选载体 | 备选 |
|---|---|---|
| `quantity` | `chart`：数字配目标线、占比条或方阵 | `type-art`：超大数字 |
| `trend` | `chart`：折线，两个时间点用斜率图 | `type-art`：超大变化值 |
| `comparison` | `chart`：斜率图、哑铃图（有数字时） | `table` |
| `sequence` / `process` | `diagram`：时间线、流程图 | `table` / `icon-set` |
| `hierarchy` / `causal` | `diagram`：层级图、因果链 | `table` / `type-art` |
| `parallel` | `icon-set`（`editorial-magazine`、`swiss-data` 不用图标） | `table`：细线列表 |
| `quote` / `definition` / `claim` | `type-art` | `image` / `diagram` |
| `case` | `image` | `diagram` |

- `chart` 用 `scripts/chart_kit.py` 生成，选型与数据格式见 `charts.md`；不要手算坐标。
- `diagram` 用 `scripts/diagram_kit.py` 生成 6 种关系图，见 `diagrams.md`；整页的 `type-art` 用 `scripts/type_kit.py`，见 `type-art.md`，每套最多 2 页。
- `type-art` 指文字本身就是画面：有一处 ≥ 72px，或 40px 以上的大字占画布 8% 以上。它和 `table` 仍算文字页，连续 3 页没有图表、示意图、图片或图标会报 `TYPE_ONLY_RUN`。
- 标签与它下方或上方的数字：间距 ≥ 标签字号的 0.4 倍（`ELEMENT_CROWDING`）。
- 96px 以上的大字与旁边的文字或图形：间距 ≥ 大字字号的 0.2 倍（`ELEMENT_CROWDING`）。
- 单位写进数字同一个 `<text>` 的 `<tspan>`，不要另起 `<text>` 估算 x；间距超过单位字号的 1 倍会报 `UNIT_DETACHED`。
- 两个内容页的主要区块位置、大小和内容类型几乎相同，会报 `LAYOUT_REPEAT`；相邻两页用 `morph_to_next` 衔接时除外。

### 2.8 横向分配与整块颜色（M14）

- **一行只放一对**：大数字和说明它的图可以并排；第三块内容放到下方、写成一句注释，或拆到下一页。大数字（≥ 72px）、图和第三块排成一行、其中有间距不足 64px 时报 `COLUMN_CROWDING`。三点等重的短内容仍可用三栏。
- **整块颜色是重音**：与页面底色反差明显、至少贴住两条页边、占画布 30% 以上的纯色块算一页"整块颜色"。每套内容页最多 2 页、不相邻，留给转折处；封面和结尾另计。超出或相邻报 `BLEED_PAGE_BUDGET`。
- **色块里的内容上下均衡**：下方比上方多空出色块高度的 20% 以上，报 `CONTENT_VERTICAL_BALANCE`（`kind: colour_block`）。把内容放到中间、放大，或缩短色块。
- **每一栏都要撑得住**：一页分成左右几栏时，任何一栏（宽 ≥ 260px）的内容不能停在半路、下面空出 40% 以上的高度，报 `CONTENT_VERTICAL_BALANCE`（`kind: column_empty`）。放大内容、补上属于它的画面、让它对着另一栏居中，或者整页只留一栏。封面、章节页、大字报和引语页除外。整页空多空少不是问题，某一栏空一半才显得没做完。
- **同一种图别一直用**：横条图（或竖柱）连续超过 2 页、或全套超过 3 页，报 `CHART_FORM_REPEAT`。换成更贴意思的画法：前后变化用斜线（`slope`），占比用"一格代表一个"，离目标的差距用一根条标出缺口，两个数直接用大字。
- 这几条都随 `visual` 字段启用，阈值按 1160 张范例页校准（范例 0 误报），确有需要时在 `style.json` 的 `lint_overrides` 调整。

## 3. 颜色与对比度

### 3.1 WCAG 对比度

所有文字必须满足：

| 文字大小 | 最低对比度 |
|---|---:|
| < 32px | **4.5:1** |
| ≥ 32px（大字号/展示字） | **3.0:1** |

辅助文字（muted）对背景：

- 推荐 ≥ 3.0:1；
- 2.5–3.0:1 给 warning；
- < 2.5:1 给 error。

计算方式：WCAG 2.1 相对亮度公式；代码里直接调用
`validate.wcag_contrast_ratio(foreground, background)`。

常见失败：

- `#999999` 文字压在白底：约 2.85:1，正文不合格；
- `#CCCCCC` 压在白底：约 1.6:1，严重不合格；
- 白字压在亮橙/亮黄品牌色上：经常只有 2–3:1；
- 浅灰字压在浅灰卡片上：卡片底色变了，但文字没换；
- 半透明文字（`fill-opacity<1`）实际对比度更低，不要用来“变柔和”。

### 3.2 60/30/10

一份 deck 的颜色分配：

| 比例 | 角色 | 示例 |
|---:|---|---|
| 60% | 背景/大面积底色 | 米白、深墨、品牌浅底 |
| 30% | 文字、卡片、次级面 | 深灰正文、surface 卡片 |
| 10% | 强调色 | 橙、蓝、绿，只给重点 |

- 强调色只用于：一个关键词、一个数字、一个 CTA、一条重点线。
- 不要每个图标一个颜色；图标默认同色或同灰度。
- 一份 deck 最多 1 个主强调色 + 1 个辅助强调色。
- 图表颜色从同一色系取 3–5 档，不用彩虹色。
- 语义色（红=风险、绿=通过）必须同时配文字/图标，不能只靠颜色。

### 3.3 颜色格式

- 所有颜色写成大写六位 `#RRGGBB`，例如 `#E4572E`。
- 允许 `none`；不允许 `red`、`rgb(...)`、小写 hex、三位简写。
- SVG 里不要用 `style="fill:#..."` 代替正式属性；canonical 模式只认属性。
- 渐变可以用于背景/装饰，但不能用于正文文字。
- 深色背景上的正文用 `#F5F5F2` 这类暖白，不用纯白大面积刺眼。

### 3.4 深色模式

- 深色底不等于纯黑 `#000000`；优先 `#0E1116`、`#14171C`。
- 深色底正文对比度仍按 4.5:1 检查。
- 深色底的强调色要提亮 10–15%，否则会“糊”在背景里。
- 深色模式下阴影不可见；用边框/亮度差建立层级。

### 3.5 颜色与层级

用颜色表达层级时，遵循：

1. 主标题：`text` 色；
2. 正文：`text` 色；
3. 辅助信息：`muted` 色；
4. 强调：`accent` 色；
5. 辅助面与分隔线：`surface` 色（用于表格高亮行、引语底带或风格 DNA 允许的承托面，而非默认圆角白卡片）+ `border` 色（`1px` 细线）。

不要用“浅灰正文 + 深灰标题 + 黑色强调”三种灰同时出现；
灰阶最多 3 档。

---

## 4. 图片

### 4.1 不拉伸

- 必须保持原始宽高比；`preserveAspectRatio="xMidYMid slice"` 或预先裁切。
- 禁止把 4:3 图片硬拉成 16:9。
- 图片分辨率至少为显示尺寸的 2 倍（Retina 友好）。
- 同一页多图必须统一裁切比例、色调、圆角。

### 4.2 主体与安全区

- 人脸/产品主体放在图片中心偏上，避免被标题、图注、遮罩压住。
- 全幅图必须给文字留“安静区”，并加 45–65% 深色遮罩。
- 图片上不放超过 2 行文字；超过就改成 `split-media`。
- 图注放在图外，字号 **≥ 16px**；不要用小号白字压在复杂图片上。

### 4.3 图片风格

- 一份 deck 只用一种摄影/插画语言：纪实、产品、3D、线稿，不混用。
- 不用带水印、明显 AI 瑕疵、过度锐化的图。
- 不用纯装饰的“商务握手”“地球网络”图库图。
- 图标与照片不要混在同一视觉层级；图标统一线宽与圆角。

---

## 5. 图表与表格

- 图表只保留回答问题的元素；删掉多余网格线、图例、数据标签。
- 一页最多 1 张主图；不要 4 个小图拼成“仪表盘墙”。
- 主图占内容区至少 50% 宽度。
- 数据标签只标重点值；不要每个点都标。
- 坐标轴从 0 开始（除非是百分比/指数，并明确标注）。
- 表格行数 ≤ 6（含表头），列数 ≤ 4；单元格 ≤ 8 字。
- 表格只保留横线或斑马纹；不要全网格。
- 重点行只强调一次；不要整列高亮。
- 数据必须有来源与口径；没有来源的数字不要上页。

---

## 6. 动效纪律

### 6.1 入场

- 每页最多 **1 个 hero**。
- 常用时长：hero 0.5–0.8s；secondary 0.4–0.6s；supporting 0.3–0.5s。
- 错开间隔：Apple 0.09s，Material 0.06s，Claude 0.14s。
- 默认只用 fade / faded_zoom / rise_up / float 这类克制效果。
- 同页元素按阅读顺序入场；不要从四面飞入。
- 背景、页码、页脚、装饰线不动画。

### 6.2 禁止效果

```text
entrance_bounce
entrance_spinner
emphasis_spin
entrance_boomerang
entrance_pinwheel
entrance_whip
entrance_spiral
```

以及任何“弹跳、旋转、螺旋、鞭打、风车、回旋镖”式效果。
这些效果会让专业内容显得廉价，也会干扰阅读。

### 6.3 转场与 Morph

- 默认 `fade`；章节切换可用 `section` fade 0.9s。
- 只有“同一元素在相邻页连续出现”时才用 Morph。
- 每对相邻页最多 1 组 Morph，最多 3 个配对元素。
- Morph 时长 0.7–0.9s；目标页转场写 `morph`。
- 不 Morph 背景、页码、页脚、装饰线、不同字体的文字。
- 连续 3 页强转场（非 fade/none）会 warning；需要插入 fade 作为呼吸。

---

## 7. 反业余清单（Anti-Amateur）

出现以下任一项，G4 不能通过：

### 7.1 排版

- [ ] 居中的项目符号墙；
- [ ] 一页 5 种以上内容字号（4 档必须记录取舍）；
- [ ] 一页 3 个以上字体家族；
- [ ] 正文低于 22px 或图注/标签低于 16px（仅 `footer`/`page-number` 可低至 12px）；
- [ ] 标题两行以上且每行都挤满；
- [ ] 正文贴边、顶到页脚、没有安全区；
- [ ] 同类卡片宽高/间距不一致；
- [ ] 标题居中、正文左对齐的混排；
- [ ] 用下划线/斜体/全大写同时强调同一句；
- [ ] 孤字、孤行、单词被拆断。

### 7.2 颜色

- [ ] 彩虹图标/彩虹图表；
- [ ] 每页换一个强调色；
- [ ] 浅灰字压浅灰卡片；
- [ ] 白字压亮橙/亮黄；
- [ ] 用红色/绿色单独表达对错；
- [ ] 文字渐变、文字阴影、发光字；
- [ ] 大面积纯黑 + 纯白高对比刺眼；
- [ ] 半透明文字假装“柔和”。

### 7.3 图片

- [ ] 图片被拉伸变形；
- [ ] 图片上压大段文字且没有遮罩；
- [ ] 一页多图比例/色调不一致；
- [ ] 图库握手/地球/齿轮等陈词滥调；
- [ ] 带水印、低分辨率、明显 AI 瑕疵；
- [ ] 人脸被标题/图注遮住。

### 7.4 结构

- [ ] 连续 3 页同一版式；
- [ ] 一页两个中心/两个 CTA；
- [ ] 目录超过 6 项；
- [ ] 表格超过 6 行 × 4 列；
- [ ] 每页都塞满，没有呼吸页；
- [ ] 结论页又引入新信息；
- [ ] 最后一页写“谢谢聆听”而没有下一步。

### 7.5 技术

- [ ] 普通模块 `data-pptx-bounds` 重叠 >1px；
- [ ] bounds 越出画布；
- [ ] SVG 根节点缺 `viewBox` / `lang` / `data-pptx-page-role` / `font-family`；
- [ ] `motion.units[].id` 与直接根 `<g id>` 不一致；
- [ ] `animations.json` 引用了不存在的组；
- [ ] 使用禁用动画效果；
- [ ] 混用两套动态语言；
- [ ] 修改 `vendor/ppt-master/`（绝对禁止）。

### 7.6 反模板化与风格 DNA 工艺（取代“卡片套卡片 / SaaS 后台风”）

通过字数和对比度不等于好看，而盲目堆砌“卡片 + 图标 + 药丸 + 进度条 + 投影”只会把演示做成廉价 SaaS 后台。所有视觉手法必须服从所选风格 DNA（`references/styles/<id>.md`）并通过 `deck_lint.py` 反模板规则：

- [ ] **拒绝卡片泛滥与嵌套容器（`CARD_COUNT` / `NESTED_CARD`）**：单页含文字容器矩形 ≤ 3 张，**风格 DNA 禁止卡片时（如 `keynote-apple`、`editorial-magazine`）必须为 0**；严禁卡片套卡片（嵌套深度恒为 0）。优先用开放字排、1px 细线、编号分栏与留白建立秩序；
- [ ] **拒绝药丸标签与装饰进度条（`PILL_TAG_COUNT` / `PROGRESS_BAR_DECOR`）**：单页胶囊标签 ≤ 2（风格禁用时为 0），改用纯文本元数据或 `·` 分隔；严禁在非图表组外画装饰性“轨道+填充”进度条，真实数据须放入命名图表组（`id="chart"` / `id="...-chart"`，**不要写 `data-pptx-role="chart"`**，只读引擎未注册该 role）；
- [ ] **控制阅读单元与眉题重复（`TEXT_BLOCK_COUNT` / `KICKER_REPETITION`）**：单页独立文本块 ≤ 6（>9 报错）；全大写英文眉题全 deck 占比 ≤ 30%，不要每页顶部机械套用 `THE COST OF ...`；
- [ ] **释放结构性留白与跨页多样性（`WHITESPACE_RATIO` / `ARCHETYPE_DIVERSITY`）**：安全区内容覆盖率 ≤ 65%（保留 ≥ 35% 呼吸留白）；连续 3 页不得呈雷同版式结构，≥ 6 页 deck 去重原型数 ≥ `ceil(n/2)`；
- [ ] **页面读成一个整体（`CONTENT_VERTICAL_BALANCE`）**：内容页底部空置 < 27% 安全区高度，内容之间不出现 ≥ 19% 安全区高度的整条空带（标题与主体、主体与底部锚点行之间尤其注意）；
- [ ] **禁止无信息几何瞎拼图（Programmer Art）**：严禁在右半屏堆砌空心圆、空白方块、无意义虚线或手搓火柴棍图标；每个视觉区域必须承载真实信息——直接标注图表、纪实/产品摄影、结构图或风格匹配的 M8 透明抠图。仅在风格 DNA 允许图标时使用 `engine.py sync-icons` + `finalize --only embed-icons`；
- [ ] **按风格 DNA 克制使用光效与明暗**：`editorial-magazine` 与 `swiss-data` 严禁阴影与渐变；`keynote-apple` 坚持浅银灰画廊舞台、零卡片零边框；`cn-launch-stage` 使用深色曜石舞台、受控径向光晕与 M8 3D 透明抠图——绝不把一种风格的特效强加给另一种风格；
- [ ] **一页一个主角（`HERO_NOT_DOMINANT` / `HERO_MISSING`）**：分镜写了 `copy.hero` 的页，主角必须是页面上的可编辑文字，且字号 ≥ 其他任何文字（图表内部除外）的 1.25 倍；并列的两三栏不能做成一样大，要选出一个主角，其余降级为支撑；
- [ ] **强调色只给主角和至多两处强调（`EMPHASIS_OVERUSE`）**：除主角外，用强调色的文字最多 2 段（即 `copy.emphasis`）；处处高亮等于没有高亮；
- [ ] **数字有出处（`FACT_TRACE`）**：deck 有 `content_map.json` 时，页面上每个数字（含页脚、封面年份）都必须能在原文找到；推算出来的数（如"两期共 16 周"）要在该页 `derived` 里写明算式（`6 + 10`），不能凭空写年份、样本量或"约等于"的改写数；
- [ ] **有意义的 Morph**：Morph 延续对象在前后两页之间必须产生清晰的**位移、缩放或版面角色转换**，不要停在完全相同的坐标与字号原地不动。

---

## 8. 自动规则与人工规则的边界

| 规则 | 自动检查 | 人工检查 |
|---|---|---|
| 连续 3 页同版式 / 结构多样性 | `deck_lint.py`（`CONSECUTIVE_ARCHETYPE` / `ARCHETYPE_DIVERSITY`） | 是否真正换了视觉节奏 |
| 字数预算与独立文本块 | `deck_lint.py`（`TEXT_DENSITY_EXCEEDED` / `TEXT_BLOCK_COUNT`） | 是否一页一个判断 |
| 字号下限、层级与角色字体 | `deck_lint.py`（`MIN_FONT_SIZE` / `FONT_HIERARCHY_*` / `FONT_ROLE_MISMATCH`） | 排版是否精致、无孤字 |
| 反模板纪律（卡片/胶囊/进度条/留白） | `deck_lint.py`（`CARD_COUNT` / `NESTED_CARD` / `PILL_TAG_COUNT` / `PROGRESS_BAR_DECOR` / `WHITESPACE_RATIO` / `KICKER_REPETITION`） | 是否精准兑现风格 DNA |
| 原型与内容形状是否合身 | `deck_lint.py`（`ARCHETYPE_CONTENT_FIT`）+ `engine.py suggest-archetypes` | 版式是否服务于这页的论证 |
| 主角、强调与数字出处 | `deck_lint.py`（`HERO_NOT_DOMINANT` / `HERO_MISSING` / `EMPHASIS_OVERUSE` / `FACT_TRACE`） | 主角是不是这页真正要说的那件事 |
| 画面载体、版式重复与元素间距 | `deck_lint.py`（`VISUAL_CARRIER_MISSING` / `TYPE_ONLY_RUN` / `LAYOUT_REPEAT` / `ELEMENT_CROWDING` / `UNIT_DETACHED` / `COLUMN_CROWDING` / `BLEED_PAGE_BUDGET` / `CHART_FORM_REPEAT`） | 画面有没有把 `visual.job` 讲清楚 |
| 对比度 | `deck_lint.py` | 颜色是否有语义 |
| 动画纪律 | `deck_lint.py` | 节奏是否舒服 |
| 分组 ID / bounds | `engine.py verify-alignment` + `deck_lint.py` | 构图是否平衡 |
| 8 维审美质量（焦点、留白、对齐、字体、色彩、图像、风格一致、25% 远看） | `visual_review.py`（`packet` / `record` / `check`） | Agent 看图举证 + G4 用户终审 |
| 叙事/事实/品牌 | `content_analyze.py validate --final`（必留事实落页）+ `FACT_TRACE` | G1 / G4 人工审核 |

自动规则通过不等于设计通过；自动规则只负责拦住“明显业余”和“技术不可交付”。

---

## 9. 按归属层修复

每个问题先判断归属层，再动手：

| 症状 | 归属层 | 改哪里 | 改完重跑 |
|---|---|---|---|
| 观点太多、页数不对、叙事断裂 | `outline` | `outline.md` | G1 → 分镜 → 画页 |
| 配色/字体/对比度不达标 | `style` | `style.json` / 风格预设 | G2 → 校准 → 画页 |
| 版式重复、密度标记错误、动画角色错误 | `storyboard` | `storyboard.json` | `authoring-brief` → 画页 / `motion_compile` |
| 单页文字溢出、字号过多、卡片/胶囊违规、对比度、bounds 重叠 | `authoring` / `svg` | `svg_output/<slide>.svg` | `quality-check` → `verify-alignment` → `deck_lint` → `snapshot` → `visual_review` |
| 配图画质/色调/安全区/抠图问题 | `image` | `image_pipeline.py` 重生/重选 | `finalize --only align-images` → `snapshot` → `visual_review` |
| hero 过多、禁用效果、语言混用、转场过密 | `motion` | `storyboard.json` 的 `motion` / `animations.json` | `motion_compile` → `preview_motion` |

**不要跨层打补丁**：

- 内容太多，不要靠缩字号解决（那是 `outline` 的问题）；
- 对比度不够，不要给文字加描边（那是 `style`/`svg` 的问题）；
- bounds 重叠，不要给嵌套组加 bounds 糊弄检查（那是构图问题）；
- 动画太花，不要只改 `animations.json` 而保留错误角色（先改 storyboard）。

---

## 10. 交付前量化自检

```text
[ ] 每页 1 个判断
[ ] 每页 1 个 hero
[ ] 正文 ≥ 22px、图注/标签 ≥ 16px（仅 footer/page-number ≥ 12px）
[ ] 内容页 ≤ 3 档字号，仅使用 style.json type.roles 声明字体（单引号包裹）
[ ] 单页独立文本块 ≤ 6、卡片 ≤ 3（风格禁用时为 0）、嵌套卡片 0、装饰进度条 0
[ ] 安全区留白 ≥ 35%，严格遵守所选风格 DNA 禁用清单
[ ] 标题 ≤ 26 CJK 等效字
[ ] anchor ≤ 50 / breathing ≤ 100 / dense ≤ 180
[ ] 正文对比度 ≥ 4.5:1（大字 ≥ 3.0:1）
[ ] 强调色 ≤ 10% 视觉面积
[ ] 连续 3 页不同版式，且 ≥ 6 页 deck 去重原型 ≥ ceil(n/2)
[ ] 连续 dense ≤ 2 页
[ ] 普通模块 bounds 不重叠、不越界
[ ] 禁用动画效果 0 个
[ ] 整套只用 1 套动态语言
[ ] 图片不拉伸、主体不被压
[ ] 表格 ≤ 6 行 × 4 列
[ ] 最后一页有明确 CTA
[ ] 视觉评审 PASS（单页 ≥ 4.0、任意单维 ≥ 3、整套 ≥ 4.2）
```
