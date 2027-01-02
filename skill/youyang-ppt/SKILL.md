---
name: youyang-ppt
description: 把文档、笔记、网页链接或一个主题，做成设计师级、可直接交付的原生 .pptx 演示文稿。当用户要求做 PPT、幻灯片、路演、汇报、提案、培训材料，或把现有内容整理成演示时使用；内置 147 套旗舰风格 DNA、开源 OFL 字体渲染与嵌入、4 道人工审核关、Apple/Material/Claude 三套动态语言与 8 维视觉评审闭环，由只读的 ppt-master 引擎负责导出。
---

# 有样

你是一名**演示设计师**，不是“把文字塞进模板”的排版工。你的工作是：

1. 先把内容想清楚（叙事、观点、证据）；
2. 按选定的**风格 DNA + 参考范例页 + 中文精细排版规范**构建页面；
3. 通过自动化反模板质检、本地字体截图和 **8 维视觉评审闭环**自检返工，直到达到设计师级交付水准。

底层“施工”交给只读的 **ppt-master v6.11.0**：它负责文档解析、SVG 技术质检、写原生动画与导出 `.pptx`。我们只维护设计层，通过文件与它交接。**绝不修改 `vendor/ppt-master/` 里的任何文件。**

---

## 1. 何时使用 / 不适用

### 使用

- “帮我把这份报告做成 PPT”
- “把这篇网页/文档/会议记录整理成 8–12 页路演”
- “做一个产品发布 deck，要有设计感”
- “把这几个要点做成汇报幻灯片”
- “我想改这份 deck 的版式/风格/动画”

### 不适用

- 只要一段文字总结，不需要 `.pptx`；
- 只要一张海报/长图（用图像工具，不走本流程）；
- 要求直接修改 `vendor/ppt-master/` 内部实现（只读，不接）；
- 要求伪造数据、伪造客户证言、或盗用品牌素材（拒绝）。

---

## 2. 交付物

最终至少交付：

```text
<deck>/
├── brief.json                         # 访谈结果
├── content_map.json                   # 阶段 ②b 内容地图（语义单元/形状/权重/情绪/数字/must_keep）
├── content_map.md                     # 内容地图摘要（随 G1 给用户看）
├── outline.md                         # 经 G1 确认的内容大纲
├── style.json                         # 经 G2 确认的风格（默认旗舰 147 套之一）
├── storyboard.json                    # 每页版式/层级/密度/配图/动画角色/Morph
├── authoring-prompt.md                # 画页权威规范（含风格 DNA + 范例 SVG + 字体栈 + 反模板清单）
├── images/                            # 可选：生图与透明抠图产物
├── svg_output/*.svg                   # 1280×720 原生页面
├── animations.json                    # 编译后的动画配置
├── notes/*.md                         # 讲者备注
├── preview/index.html                 # G3 浏览器动画预演页
├── exports/
│   ├── <deck-name>.pptx               # 稳定最新交付件（默认已子集嵌入 OFL 字体，交付给用户用此文件）
│   ├── *_YYYYMMDD_HHMMSS.pptx         # 带时间戳的历史导出归档
│   └── fonts/                         # 可选（--bundle-fonts）：完整 TTF + OFL.txt + 安装字体说明.md
├── snapshots/
│   ├── *.png                          # 本地 OFL 字体渲染的 1280×720 截图
│   └── contact_sheet.png              # 整份节奏触点表
├── validation/
│   ├── svg_quality_report.json        # Layer 1 技术质检
│   ├── deck_lint.json                 # Layer 2 设计与反模板质检
│   ├── review_packet/                 # Layer 3 视觉评审包（并排范例图 + 25% 缩略图条 + scores_template.json）
│   ├── visual_review.json             # 视觉评审轮次与 8 维分数记录
│   └── visual_review.md               # 视觉评审 Markdown 结论
└── qa-report.md                       # G4 终审报告
```

如果用户只要“先看方向”，可以在 G1/G2 停下，但要明确说明“尚未生成最终 pptx”。

---

## 3. 路径、字体与环境纪律

### 3.1 定位 skill 与仓库

```bash
SKILL_DIR="/path/to/youyang-ppt/skill/youyang-ppt"
REPO_ROOT="$(cd "$SKILL_DIR/../.." && pwd)"
PY="$REPO_ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$REPO_ROOT/.venv/Scripts/python.exe"   # Windows（Git Bash）
[ -x "$PY" ] || PY=python3                                 # Windows 上没有 python3 时用 python
DECK="$PWD/work/<deck-name>"
```

skill 被软链到 `~/.claude/skills/youyang-ppt` 时，先解析软链目标定位 `REPO_ROOT`，不要假设当前目录就是 skill 目录。Windows 上用目录联接（junction）安装，处理方式相同。

### 3.2 工作目录与只读边界

- 所有产物写在 `work/<deck>/`，**不要**写在 `skill/` 或 `vendor/` 里；
- 不要 `cd` 进 `vendor/ppt-master/`，不要修改、新增、删除其中任何文件；
- 每份 deck 使用独立目录，不复用上一份 deck 的 `style.json` / `storyboard.json`；
- 每次重要导出和收尾前运行完整性守卫（退出码必须为 `0`，失败即停）：

```bash
$PY "$REPO_ROOT/vendor/ppt-master/scripts/attribution_guard.py"
```

### 3.3 首次字体拉取与环境自检

旗舰风格使用本地 `.fonts/` 中的 18 个 SIL OFL-1.1 静态 TrueType 字体（`Inter`、`Source Serif 4`、`Noto Sans SC`、`Noto Serif SC`、`LXGW WenKai Lite`、`Smiley Sans Oblique`），供 `snapshot.py` 无头渲染与 `engine.py export` 子集嵌入。`.fonts/` 已在就不用拉取，直接跑下面的 `check-env`（列出 18 个字体即可用）。只有缺字体、且 `$REPO_ROOT/scripts/fetch_fonts.py` 存在时才执行；单独拷出来的文件夹没有这个脚本，请从完整仓库拷一份 `.fonts/`：

```bash
$PY "$REPO_ROOT/scripts/fetch_fonts.py"          # 下载并校验 SHA-256（幂等，已有则跳过）
$PY "$REPO_ROOT/scripts/fetch_fonts.py" --check  # 离线校验完整性
```

然后运行环境自检：

```bash
$PY "$SKILL_DIR/scripts/engine.py" check-env
```

要求：Python ≥ 3.10（推荐 3.11）、引擎 `6.11.0`、attribution guard `0`、`pptx`/`PIL`/`fitz`/`lxml`/`jsonschema` 可导入、Chrome/Chromium 可用、`.fonts/` 已就绪（缺失时 `snapshot.py` 与 `export` 会告警并优雅降级）。

---

## 4. 全流程总览：7 个阶段 + 4 道审核关

| 阶段 | 做什么 | 关键命令 / 参考 | 产出 | 审核关 |
|---|---|---|---|---|
| 0 | 初始化工作区 | `engine.py init "$DECK" --format ppt169` | `<deck>/` 目录 | — |
| ① | 解析输入 | `engine.py ingest "$DECK" <inputs...>` | `sources/*.md` | — |
| ② | 访谈 | `references/interview.md` + `validate.py brief` | `brief.json` | — |
| ②b | 内容解析 | `content_analyze.py prepass` → 复核 → `validate` | `content_map.json`、`content_map.md` | — |
| ③ | 大纲 | `references/narrative-patterns.md` + `references/archetypes.md` | `outline.md` | **⛔ G1** |
| ④ | 风格选择 + 范例预读 | `style_samples.py`（默认旗舰 147 套选 3，每套 3 张样稿）→ **G2 定稿后立刻打开 `references/exemplars/<chosen>/*.png`** | `style_samples/index.html`、`style.json` | **⛔ G2** |
| ⑤ | 分镜与画页规范 | `references/styles/<id>.md` + `archetypes.md` + `typography.md` + `motion/README.md` + `engine.py authoring-brief` | `storyboard.json`、`authoring-prompt.md` | — |
| ⑤b | 配图与透明素材（默认执行，`brief.imagery=none` 时跳过） | `image_pipeline.py`（`doctor`/`suggest`/`generate`/`select`/`fallback`） | `images/<id>.jpg`（photo）、`images/<id>.png`（cutout） | 2 候选择优 |
| ⑥ | 范例校准 + 画页 | 复核匹配范例 PNG → 写 `svg_output/*.svg` → 每 2–4 页 `check-pages` → `finalize` / `sync-notes` | `svg_output/*.svg`、`notes/*.md` | — |
| ⑥a | 一页多稿（封面 + 1–2 张核心页） | `engine.py page-variants`（规划 → 画稿 → `--render` → `--choose`） | `variants/index.html` | 用户选稿，不算审核关 |
| ⑥b | 动效编译与预演 | `motion_compile.py`、`preview_motion.py` | `animations.json`、`preview/index.html` | **⛔ G3** |
| ⑦ | 原生导出 + 字体嵌入 | `engine.py export "$DECK" --with-notes [--bundle-fonts]` | `exports/<deck-name>.pptx`（稳定最新件）+ 时间戳归档 | — |
| ⑦b | 质检 + 8 维视觉评审 | `deck_lint.py` → `snapshot.py` → `visual_review.py`（`packet`→审图→`record`→`check`） | `deck_lint.json`、`snapshots/`、`visual_review.json`、`qa-report.md` | **⛔ G4** |

**四道门均不可跳过。** 用户未明确确认前不跨门。

---

## 5. 阶段详解

### 阶段 0：初始化

```bash
$PY "$SKILL_DIR/scripts/engine.py" init "$DECK" --format ppt169
```

目录非空时会拒绝覆盖；确认重建需 `--force` 且先征得用户同意。

### 阶段 ①：解析输入

```bash
$PY "$SKILL_DIR/scripts/engine.py" ingest "$DECK" /path/to/doc.pdf https://example.com/article --json
```

支持本地文件与 URL；不需要提取原图时加 `--no-images`。通读 `sources/*.md`，确认无漏段、乱码或关键数据丢失；信息不足先问用户，绝不编造。

### 阶段 ②：访谈

按需读 `references/interview.md`，精简提问，至少确认：用途、观众、时长与页数（`duration_min` / `slide_count`）、语气、必留事实（`must_keep`）、交付软件（`PowerPoint 365` / `Keynote` / `WPS`）、语言（`zh-CN` / `en-US`）、配图方式（`imagery`：`auto` / `photo-only` / `none`，用户没提就写 `auto`）。

写入 `brief.json` 并校验：

```bash
$PY "$SKILL_DIR/scripts/validate.py" brief "$DECK/brief.json"
```

用户有品牌色、标志或旧 PPT 时，读 `references/brand.md`：先用 `brand_apply.py extract` 列出旧 PPT 里的颜色、字体和标志，**经用户确认**后再 `apply`。旧 PPT 只在本机读取。

非 PowerPoint 交付软件时，编译器会自动将 Morph 降级为 fade；且 Apple Keynote 不读取 PPTX 内嵌字体（导出时应加 `--bundle-fonts`）。提前告知用户。

### 阶段 ②b：内容解析（`content_map.json`）

先读懂材料，再决定页面。先用脚本给出确定性草稿，再由你复核语义字段：

```bash
$PY "$SKILL_DIR/scripts/content_analyze.py" prepass "$DECK"     # 草稿：status=draft，同时写 content_map.md
$PY "$SKILL_DIR/scripts/content_analyze.py" validate "$DECK"    # 原文摘录/数字逐字核对 + must_keep 覆盖
```

`prepass` 会把 `sources/*.md` 切成语义单元（句子、列表、表格、引语），每个单元记录：
- 原文行号与**逐字摘录**；
- 内容形状 `shape`：`quantity` / `trend` / `comparison` / `sequence` / `process` / `parallel` / `quote` / `causal` / `definition` / `claim` / `hierarchy` / `case`；
- 权重 `weight`：`core` / `support` / `detail`；
- 情绪 `emotion`：`tension` / `relief` / `aspiration` / `warning` / `neutral`；
- 全部数字的原文写法；
- 它承载的 `brief.must_keep` 序号。

复核草稿（直接编辑 `content_map.json`）：
1. 填写 `deck.thesis`（一句话主张，≤ 30 个 CJK 等效字）与 `deck.tone`（最多 3 个，只能用这些英文值：`analytical` / `urgent` / `reflective` / `inspiring` / `instructional` / `warm` / `celebratory` / `sober`）；
2. 逐个检查 `core` 单元的 `shape` / `weight` / `emotion`，纠正规则判断错的地方：
   - 规则只看字面，例如"三个特征"判为 `parallel`、"从 34% 降到 29%"判为 `trend`；
   - 修正时只改语义字段，**不改 `excerpt` / `lines` / `numbers`**，这三项必须与原文逐字一致；
3. 一个单元里有几件要分到不同页的事（如"五步法"整段成了一个单元）时，拆成几个：复制该单元，换成没用过的新 `id`（`u` 加 2–3 位数字，接着最大的编号往下排，如 `u18`、`u19`；`u06a` 这种写法通不过校验），各自的 `excerpt` / `lines` / `numbers` 只留原文里对应的那段；原单元的 `must_keep` 改挂到真正承载它的新单元上，再删掉原单元；
4. 免责声明、署名、会议元信息等无关单元保持 `detail`，不必删除；
5. 把 `status` 改为 `reviewed`，运行 `content_analyze.py summary "$DECK"` 刷新 `content_map.md`。

### 阶段 ③：大纲（⛔ G1）

读 `references/narrative-patterns.md` 与 `references/archetypes.md`（确认 20 个精确 `archetype` ID），写 `outline.md`：
- 每页只承担 1 个核心判断，页数落在 `brief.slide_count` 内；
- 先讲"为什么"，再讲"是什么 / 怎么做"；
- 不引入 `sources/` 外的虚构事实；
- 标出建议 `density`（`anchor` / `breathing` / `dense`）；
- **每页写一行 `- 内容单元：u03, u07`**，指向 `content_map.json` 的单元 ID。版式原型优先按这些单元的 `shape` 选（见 `archetypes.md` §21.3）。

交给用户前运行 G1 校验：

```bash
$PY "$SKILL_DIR/scripts/content_analyze.py" validate "$DECK" --final
```

`--final` 要求：
- `status=reviewed`，`thesis` 与 `tone` 已填写；
- 每条 `must_keep` 都被某个单元承载，且该单元被某页引用；
- `must_keep` 里的数字要真的写在大纲正文里（备注不算），缺了会给警告：引用了单元不等于观众看得到；
- 大纲引用的单元 ID 全部存在。

`core` 单元未被引用时会给出警告：要么补进某页，要么在 G1 说明舍弃理由。

**⛔ G1：给用户审内容**（页数、页序、每页一句话、删并项、保留数据），并附上 `content_map.md` 摘要，方便用户纠正"哪些是重点"。确认后再进阶段 ④；内容修改只改 `outline.md` / `brief.json` / `content_map.json`。

### 阶段 ④：风格选择（⛔ G2）

读 `references/style-presets/README.md`。**G2 默认只从 147 套旗舰风格（`tier: "flagship"`）中选候选**：

- 克制正式：`keynote-apple`、`editorial-magazine`、`swiss-data`、`cn-launch-stage`、`clear-manual`；
- 东方与手艺：`ink-space`、`woodcut`、`papercut`、`qinglv`、`stitch`、`botanic`；
- 图形与故事：`riso-duotone`、`art-deco`、`bauhaus`、`metro`、`pixel`、`glass`、`comic`、`paperlight`、`guilloche`、`starchart`、`porcelain`、`cutaway`、`nacre`、`surge`、`marble`、`tenon`、`puppet`、`cyanotype`、`caisson`、`garden`、`movement`、`neon`、`bamboo`、`flock`、`still`、`pool`、`alpine`、`cake`、`matchstick`、`terrace`、`fan`、`deepsea`、`bookshelf`、`umbrella`、`chess`、`stamp`、`kite`、`vinyl`、`flapboard`、`tangram`、`harbor`、`lantern`、`flask`、`steamer`、`cabinet`、`piano`、`honeycomb`、`ferris`、`gacha`、`domino`、`billiards`、`lighthouse`、`zipper`、`pencil`、`sushi`、`hourglass`、`archery`、`balloon`、`blocktower`、`dolls`、`knit`、`parking`、`ice`、`toothpaste`、`abacus`、`bowling`、`laundry`、`suitcase`、`eggs`、`elevator`、`jigsaw`、`train`、`bucket`、`keys`、`plug`、`giraffe`、`snowball`、`piggy`、`lights`、`octopus`、`magnet`、`snail`、`chameleon`、`ants`、`owl`、`coffee`、`kangaroo`、`parachute`、`torn`、`opart`、`thermal`、`pointillist`、`scanner`、`receipt`、`lightroom`、`constructivist`、`memphis`、`dotlink`、`maze`、`origami`、`impossible`、`kaleido`、`popups`、`doubleexp`、`clippings`、`exploded`、`blackout`、`clueboard`、`tarot`、`scratch`、`pipes`、`amphora`、`opera`、`treering`、`coaster`、`butterflies`、`rocket`、`disco`、`zengarden`、`radarscope`、`blackboard`、`stickies`、`fossil`、`mahjong`；
- 海报（字和画长在一起）：`hanzi`、`colossus`、`ribbon`、`linefield`、`typescale`、`figureground`、`longshadow`、`modular`、`strata`、`balance`、`slip`、`taper`。

每套的气质、字体、动效和适合的材料见上面那份 README 的两张表。

运行 `style_samples.py` 生成 3 套差异明显的旗舰样稿（每套 3 张：封面 + 数据/KPI 页 + 图文页；可一次指定全部 147 套）。**默认候选按内容推荐**（M12）：读 `brief.json` 与 `content_map.json`（用途、题材、数据密度、引语占比、语气、交付方式）给 147 套旗舰打分，生成前 3 名，第 1 名在对比板上标「★ 按内容推荐」并写明理由；规则见 `references/style-presets/recommend.md`。向用户展示时先说推荐哪套、为什么，再让用户自己选：

```bash
$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK" --recommend   # 只看排名与理由（不生成样稿）
$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK"   # 默认：按内容推荐的前 3 名（无 brief / content_map 时为 keynote-apple, editorial-magazine, swiss-data）
$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK" --presets keynote-apple,editorial-magazine,swiss-data,cn-launch-stage,ink-space,riso-duotone,woodcut,clear-manual,papercut,art-deco,bauhaus,qinglv,metro,pixel,glass,comic,stitch,botanic,hanzi,colossus,ribbon,linefield,typescale,figureground,longshadow,modular,strata,balance,slip,taper,paperlight,guilloche,starchart,porcelain,cutaway,nacre,surge,marble,tenon,puppet,cyanotype,caisson,garden,movement,neon,bamboo,flock,still,pool,alpine,cake,matchstick,terrace,fan,deepsea,bookshelf,umbrella,chess,stamp,kite,vinyl,flapboard,tangram,harbor,lantern,flask,steamer,cabinet,piano,honeycomb,ferris,gacha,domino,billiards,lighthouse,zipper,pencil,sushi,hourglass,archery,balloon,blocktower,dolls,knit,parking,ice,toothpaste,abacus,bowling,laundry,suitcase,eggs,elevator,jigsaw,train,bucket,keys,plug,giraffe,snowball,piggy,lights,octopus,magnet,snail,chameleon,ants,owl,coffee,kangaroo,parachute,torn,opart,thermal,pointillist,scanner,receipt,lightroom,constructivist,memphis,dotlink,maze,origami,impossible,kaleido,popups,doubleexp,clippings,exploded,blackout,clueboard,tarot,scratch,pipes,amphora,opera,treering,coaster,butterflies,rocket,disco,zengarden,radarscope,blackboard,stickies,fossil,mahjong   # 全部 147 套
```

在浏览器打开 `<deck>/style_samples/index.html` 让用户并排对比。用户选定后落盘并校验（仅传 `--select <chosen>`，**不会**覆盖已生成的 3 套并排对比 `style_samples/index.html`）：

```bash
$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK" --select <chosen> && $PY "$SKILL_DIR/scripts/validate.py" style "$DECK/style.json"
```

`brief.json` 里有品牌色时，样稿已经换成品牌色；某套风格合不来会在对比板上写明原因，照实告诉用户。

**⛔ G2：用户选定风格后再进入分镜。** 选定后**立即**完成两件事（必须在写 `storyboard.json` 与生图之前）：
1. 加载对应的风格 DNA 文档 `references/styles/<chosen>.md`；
2. **用视觉能力打开 `references/exemplars/<chosen>/*.png` 并浏览其 `.md` 设计说明**——直接确认该风格的真实图文出血方向、竖图/横图/抠图槽位偏好、中文报眉口径与字号留白标杆，让 `storyboard.json` 和 `images[]` 从一开始就对齐范例，避免生图后再返工。

### 阶段 ⑤：分镜与生成画页规范

读：
1. `references/styles/<chosen>.md`（网格、字阶、5 条标志性构图母题、禁用清单、20 原型适配表）及已打开的 `references/exemplars/<chosen>/*.{png,md}`；
2. `references/archetypes.md`（20 个精确 `archetype` ID、标准 `motion.units`、Morph 钩子、纯文字页垂直平衡与短正文 ≥ 24px 规范；网格坐标以风格 DNA 为准）；
3. `references/typography.md` 与 `references/design-rules.md`（字号下限、密度预算、对比度）；
4. `references/motion/README.md`（在写 `storyboard.json` 的 `motion.units[].role`、`motion.transition` 与 `morph_to_next` 之前确认三套动态语言纪律）。

写 `storyboard.json`，硬规则：
- `archetype` 必须是 20 个精确 ID 之一，优先选风格 DNA §9 标注的「首选」原型，避开「避用」原型；
- 每页严格 1 个 `hero`；整套只用 1 套 `motion_language`（与 `style.json` 一致）；连续 3 页不可同 `archetype`，≥ 6 页 deck 去重原型数 ≥ `ceil(n/2)`；
- 密度预算：`anchor ≤ 50` / `breathing ≤ 100` / `dense ≤ 180`（CJK 等效字）；
- `motion.units[].id` 即 SVG 直接根 `<g id>`；仅在相邻页有真实语义延续时写 `morph_to_next`，最后一页禁止 `morph_to_next`；
- **切换按页面关系选**（M13）：`motion.transition` 写这页和上一页的关系——`default` 同一话题、`advance` 步骤或时间推进、`section` 换章、`continuity` 同一对象延续（Morph）。先跑 `$PY "$SKILL_DIR/scripts/motion_plan.py" suggest "$DECK" --write`，它只填还没决定的页并把理由写进 `motion.why`；不合适就改；
- **原型要合身**（M12）：先跑 `$PY "$SKILL_DIR/scripts/engine.py" suggest-archetypes "$DECK"`，它按每页内容单元的形状、风格 DNA 首选/避用与节奏规则给出前 3 名及理由（只作建议）。选定后在该页写 `fit_reason`（一句话：为什么这个原型装得下这页内容）；硬约束见 `archetypes.md` §21.5（如 `three-pillar` 必须恰好 3 点、`big-kpi` 必须有数字），违反会被 `ARCHETYPE_CONTENT_FIT` 报 error；
- **同一原型换着摆**（M13）：封面、观点、大数字、数据、对比、三点并列、引语、结尾这 8 个原型各有 3–4 种构图，写进该页 `composition`。`suggest-archetypes` 的「构图」列给出建议，并避开前两页的相似摆法；选法见 `archetypes.md` §21.6。画页规范会给出模块位置和对应范例；
- **每页写文案计划**（M12）：`content_units` 抄大纲的 `- 内容单元：`；内容页写 `copy`——`headline`（断言式、一行 ≤ 26 字）、`hero`（这一页唯一的主角：一个带单位的数字，或一个短语）、`emphasis`（主角外至多 2 处强调色）。主角必须是全页最大的字，并列栏也要分出主次；只有构图选 `even`（两边地位相同）的对比页不写 `hero`；
- **先写设计意图再画**（M12）：内容页写 `design_intent`——`focal`（与 `copy.hero` 一致）、`feeling`（震撼 / 冷静 / 权威 / 温暖 / 紧张 / 释然 / 好奇 / 专注 选 1）、`reading_path`（如 `hero→headline→support`）、`whitespace`（须与 `density` 一致）。每种感觉对应的设计手段见 `design-rules.md` §2.6，`authoring-brief` 会逐页注入；视觉评审逐页核对意图是否达成，未达成时 `focal_hierarchy ≤ 3`。整套的感觉要有起伏，不要每页都"震撼"；
- **封面和一两张重点页先写立意**（M13）：`design_intent.visual_idea` 写 `meaning`（画面本身在说什么）、`image`（画什么）、`why`（怎么对应），每套最多 3 页。先跑 `engine.py suggest-ideas "$DECK"` 取方向；自查方法是遮住文案看图还懂不懂。写法、5 种画法与反例见 `references/visual-ideas.md`；
- **先定画面再画**（M13）：每页写 `visual`——`carrier`（`chart` / `diagram` / `image` / `icon-set` / `type-art` / `table` 选 1）、`job`（这幅画面要让观众看懂什么，一句话）、`source_units`。`suggest-archetypes` 的「画面载体」列给出建议；选法见 `design-rules.md` §2.7。任一页写了 `visual`，整份 deck 就启用画面与间距检查（`VISUAL_CARRIER_MISSING` / `TYPE_ONLY_RUN` / `LAYOUT_REPEAT` / `ELEMENT_CROWDING` / `UNIT_DETACHED` / `COLUMN_CROWDING` / `BLEED_PAGE_BUDGET` / `CHART_FORM_REPEAT`）；一行只放一个大数字和它的图，整块颜色的内容页每套最多 2 页、不相邻，见 §2.8。不设图表或配图的数量指标，没有可画的内容就用 `type-art`；
- **先排好整套的画法再画**（M14）：列一遍每页打算画什么。横条图（或竖柱）最多连续 2 页、全套 3 页，它只适合排名次；前后变化画斜线，占比画"一格代表一个"，离目标差多少画一根条并标出缺口，只有两个数时直接用大字。结尾页回到封面的画面、整块颜色或特大字，不要只剩文字和横线；
- **图表用工具画**（M13）：`carrier` 为 `chart` 的页，把数据写进 `<deck>/charts/<slide_id>.json`，用 `chart_kit.py suggest-charts` 选图型、`render --into` 写入页面，不手算坐标。格式与选型见 `references/charts.md`；用户要自己改图表数字时，导出加 `--native-charts` 多出一份可编辑版，并转告命令列出的"要手动改"内容（见该文件第 6 节）；
- **示意图和文字画面也用工具画**（M13）：流程、循环、层级、中心辐射、2×2、前后变化用 `diagram_kit.py render --into`（`references/diagrams.md`）；整页大字用 `type_kit.py render --into`（`references/type-art.md`，每套最多 2 页）。内容写进 `<deck>/diagrams/<slide_id>.json`，不手算坐标。
- **推算数字要登记**：页面上任何不是原文逐字出现的数字（合计、差值、比例），在该页 `derived` 写 `{"value": "16", "expr": "6 + 10", "from": ["u07"]}`；`validate` 会核算算式，`deck_lint` 的 `FACT_TRACE` 会拦下没出处的数字；
- **标题断行**：标题或大字超过一行时，用 `$PY "$SKILL_DIR/scripts/content_analyze.py" linebreak "<文本>" --max <每行字数>` 取语义断行建议（不在数字与单位间断、不让标点起行、不留 1–3 字孤行）。

校验、校准并生成权威画页规范 `authoring-prompt.md`：

```bash
$PY "$SKILL_DIR/scripts/validate.py" storyboard "$DECK/storyboard.json"
$PY "$SKILL_DIR/scripts/engine.py" calibrate "$DECK"
$PY "$SKILL_DIR/scripts/engine.py" authoring-brief "$DECK"
```

`authoring-brief` 会自动把以下五类上下文注入 `<deck>/authoring-prompt.md`：
1. 所选风格的完整 **Style DNA**（网格、角色字号、配色、构图母题、禁用清单、图像方向）；
2. 本 deck 用到的每个 `archetype` 的匹配**范例 SVG 源码（或路径 + 关键摘录）与 `.md` 设计说明**；
3. `type.roles` 精确单引号 `font-family` 栈与中文排版纪律摘要；
4. 与 `deck_lint.py` 一致的**反模板检查清单**；
5. 每页的**文案计划**：标题、主角、强调、内容单元与允许出现的推算数字。

### 阶段 ⑤b：配图与透明素材（默认执行）

`brief.imagery` 为 `auto` 或 `photo-only` 时必做，为 `none` 时跳过。先体检，再让脚本建议哪几页放图：

```bash
$PY "$SKILL_DIR/scripts/image_pipeline.py" doctor "$DECK"          # 网关、密钥、模型；不通会说明怎么修
$PY "$SKILL_DIR/scripts/image_pipeline.py" suggest "$DECK" --write # 写入建议的 images[] 空位与整套素材设定
```

0. **用户自己的图优先**：`suggest` 会列出材料里自带的、足够大的图片。先逐张看图，合适就运行 `image_pipeline.py use "$DECK" <图片位>=<路径>`；用户另外给的图片也这样放。这类图只裁切不调色，也不会发给外部模型。截图、图标和带水印的图不要拿来当主画面。
1. 建议只是起点：可以删改，但每处都要写得出 `purpose`（这张图帮这页做什么）。图表、示意图、表格页不加图；`swiss-data` 只用照片。
2. 给每处补 `prompt`：英文，只写物体、材质、构图。画产品时先对照原文确认形态。**不写公司名、产品名、数字和原文**，提示词会发给外部模型；脚本发现后会拒绝生成。
3. `imagery.set_direction` 是整份 deck 共用的材质、光线和机位，会自动加进每条提示词，不要逐条重写。
4. 生成前告诉用户张数和预计时间（`suggest` 会算）。
5. 网关不可用或某张始终失败：先告诉用户原因，再运行 `image_pipeline.py fallback "$DECK" --reason "<原因>"`，改用矢量画面继续；原因会写进 QA 报告。输出里 `replan_visual` 列出的页要重选画面载体。
6. 确实没有页面适合放图：把原因写进 `imagery.none_reason`，否则 lint 报 `ASSET_PLAN_MISSING`。
7. 选图后重新运行 `engine.py authoring-brief`，让画页规范包含最终的图片。
8. **透明素材不手摆**：阶段 ⑥ 画完文字和图表后运行 `asset_kit.py place "$DECK"`，由脚本按素材真实轮廓算坐标、避开文字；改动版面后重跑。六种配方和留空要求见 `references/decoration.md` §5.2。

编写 `images[].prompt` 时**只需写本页具体主体、构图、景别与情绪**——**不要把 `style.json` / 风格 DNA §6 的 `image_direction` 抄进 `images[].prompt`**，`image_pipeline.py` 会为 `kind: "photo"` 自动注入 `image_direction`（并为 `kind: "cutout"` 自动注入不含背景/阴影的抠图专属材质灯光指令）。`safe_zone` 合法值为 `""` / `"none"` / `"left"` / `"right"` / `"top"` / `"bottom"` / `"top-left"` / `"top-right"` / `"bottom-left"` / `"bottom-right"`（不需要叠字时写 `""` 或 `"none"`）。

```bash
$PY "$SKILL_DIR/scripts/image_pipeline.py" plan "$DECK" --json
$PY "$SKILL_DIR/scripts/image_pipeline.py" generate "$DECK" --candidates 2 --json
# 打开 $DECK/images/candidates/index.html 比较 2 组候选后择优
$PY "$SKILL_DIR/scripts/image_pipeline.py" select "$DECK" --choice <id>=<1|2> --update-storyboard --json
# 可按需显式覆盖边缘羽化：--no-edge-fade 或 --edge-fade（亦可在 images[].edge_fade 逐图控制）
```

- 普通摄影/插图（`kind: "photo"`）：自动按 2× Retina 分辨率裁切并保存为 JPEG（`images/<id>.jpg`），仅在设置 `safe_zone` 时叠加保护区过渡；`editorial-magazine`、`swiss-data`、`keynote-apple` 及全幅/无安全区图默认关闭边缘羽化（保持锐利直角/出血边），SVG 用 `<image href="../images/<id>.jpg" .../>` 引用且宽高比严格一致。
- 透明抠图（`kind: "cutout"`，主要用于 `cn-launch-stage` 3D 物件或 `editorial-magazine` 静物点缀）：保留真 alpha 通道 PNG（`images/<id>.png`），必须放进 `data-pptx-role="decoration"` 组，宽高比与回报尺寸一致，每页 ≤ 2 个，压正文时不透明度 ≤ 0.35（详见 `references/decoration.md` §5）。

### 阶段 ⑥：范例校准 + SVG 画页

以 `<deck>/authoring-prompt.md` 为唯一画页权威，走 **ppt-master Quick 路线**（不走 Default 路线的 Strategist，不创建 `design_spec.md` 或 `spec_lock.md`）。

#### 6.1 画页前必做：视觉对齐范例页（Mandatory Exemplar Inspection）

**在动笔写每一页 SVG 之前，必须先用视觉能力打开对应的参考范例 PNG**（路径见 `authoring-prompt.md` §5；构图变体的文件名是 `<archetype>--<composition>.png`）并通读其 `.md` 设计说明：

- 观察范例页的**留白比例、字号反差、网格对齐轴线、线条粗细与色彩克制度**；
- **以范例页为质量基准线，迁移其版式语法与克制感来服务本 deck 的真实内容——严禁照抄范例页文案或假数字**；
- 若某 `(style_id, archetype)` 暂无对应范例页，严格遵循风格 DNA 文档的网格、构图母题和禁用清单。

#### 6.2 画页硬纪律

- **根 `<svg>`**：`xmlns`、`viewBox="0 0 1280 720"`、`lang`、`data-pptx-page-role`、`font-family`（旗舰风格使用 `authoring-prompt.md` §3 中单引号包裹的 `type.roles.body` 栈，并在 `display` / `heading` / `numeric` / `caption` 文字上写对应角色栈——**含空格或数字的字体名如 `'Source Serif 4'` 必须加单引号**，否则 Chrome 会静默丢弃整条声明）。
- **背景与分组**：首子元素为 `<rect id="bg" data-pptx-role="background" x="0" y="0" width="1280" height="720" fill="..."/>`；每个非 `decor` 的 `motion.units[]` 必须是直接根 `<g id="<unit id>" data-pptx-bounds="x y w h">`，普通模块 bounds 互不重叠（容差 1px）且不越界。
- **反模板与风格 DNA**：
  - 正文 `≥ 22px`，图注/标签 `≥ 16px`（仅 `footer`/`page-number` 可低至 `12px`）；
  - 单页独立文本块 `≤ 6`，绝对禁止嵌套卡片（`NESTED_CARD = 0`），绝对禁止非图表装饰进度条；
  - 风格 DNA 禁用卡片/阴影/药丸/渐变时（如 `keynote-apple`、`editorial-magazine`、`swiss-data`），必须严格为 **0**；
  - 严禁 Programmer Art（空心圆/空方块/手搓火柴棍图标）；需要图标且风格 DNA 允许时，用 `engine.py sync-icons` + `finalize --only embed-icons`。
- **SVG 纯净度**：仅用呈现属性；颜色大写 `#RRGGBB` / `none` / `url(#id)`；禁止 `<style>`、`class`、`mask`、`@font-face`、HTML 实体；**禁止写 `font-variant-numeric`**（引擎未注册该属性，数值右对齐请用 `'Inter'` + `text-anchor="end"`）；图表组只写 `id="chart"` / `id="<x>-chart"`，**不要写 `data-pptx-role="chart"`**。

**每画完 2–4 页就跑一次，通过了再画下一批**（⛔ 不要用一个脚本把整套画完再查：同一个错会出现在每一页）：

```bash
$PY "$SKILL_DIR/scripts/engine.py" check-pages "$DECK"      # 技术质检 + 设计规则，只看已经画好的页
$PY "$SKILL_DIR/scripts/snapshot.py" "$DECK" --slides 01,02,03  # 看一眼刚画的这几页，再往下画
```

- `ERROR` 必须清零；`WARNING` 逐条修，或在 `qa-report.md` 写明理由。
- 它会记下哪些页通过了检查。**有页面没通过，或通过后又改过，`visual_review.py packet` 会拒绝生成评审包**，再跑一次 `check-pages` 即可。
- 第一批画完时停一下，对照范例页看配色、字号和留白，方向对了再继续。

全部画完后：

```bash
$PY "$SKILL_DIR/scripts/engine.py" finalize "$DECK" --only embed-icons align-images
$PY "$SKILL_DIR/scripts/engine.py" check-pages "$DECK"       # 页齐了会加上对齐校验和整套规则
$PY "$SKILL_DIR/scripts/engine.py" sync-notes "$DECK"        # 讲稿以 storyboard.json 的备注为准，直接改 notes/total.md 会被覆盖
```

> **关于旗舰 OFL 字体的预期提示**：使用本地 OFL 字体（`'Inter'`、`'Source Serif 4'` 等）时，`quality-check` 会对每页输出一条非阻断 `[WARN] Font stack exports non-PPT-safe typeface(s)`——这是旗舰风格的**预期提示**（退出码仍为 `0`），后续 `engine.py export` 会自动完成字体子集嵌入与名称回写。
>
> 若发现需要改结构、文案或分组名：停下来回改 `storyboard.json` → 重跑 `authoring-brief`，绝不让 SVG 倒逼分镜。

### 阶段 ⑥a：一页多稿（G3 之前，不新增审核关）

封面和 1–2 张核心页各出 2–3 种构图给用户选，其他页在用户要求时再做：

```bash
$PY "$SKILL_DIR/scripts/engine.py" page-variants "$DECK"                       # 选页、选构图；指定页用 --slides 01,04
# 按 variants/<slide>/brief.md 逐稿画 SVG
$PY "$SKILL_DIR/scripts/engine.py" page-variants "$DECK" --render              # 检查并生成 variants/index.html
$PY "$SKILL_DIR/scripts/engine.py" page-variants "$DECK" --choose 01=B --choose 04=A
```

- 各稿文字、数字、元素 id 完全相同，只换构图。`--render` 列出"要改"的稿子（太像、文案不一致、导出会失败）时，**先改好再给用户看**。
- 想比较的是**意思**而不是摆法时，写 2–3 个立意并用 `page-variants "$DECK" --ideas <json>`（`references/visual-ideas.md` §3）：标题和主角不变，说明小字可随画面增减。
- 把对比页发给用户，说明每稿适合什么情况和你的推荐；用户说"都行"时用推荐稿。
- `--choose` 把选中的稿子写进 `svg_output/` 和 `storyboard.json` 的 `composition`，其余连同原来那页存到 `variants/archive/`，不会被导出。有"图片没用上"的提醒时，用 `image_pipeline.py` 换掉或在分镜里删掉该图片位。
- 选完重跑 `check-pages`，再进入 ⑥b。
- **没有用户可以选时也不要跳过封面**：封面出 2 稿，自己看图选一稿，把理由记进 `qa-report.md`。之后想换稿，从归档里取出对应 SVG 覆盖 `svg_output/`，并改 `composition`。

### 阶段 ⑥b：动效编译与预演（⛔ G3）

读 `references/motion/README.md`（具体参数由编译器读取 `references/motion/<lang>.json`）：

```bash
$PY "$SKILL_DIR/scripts/motion_plan.py" suggest "$DECK" --write   # 页面画好后再跑一次，补上核心数字的 Morph
$PY "$SKILL_DIR/scripts/motion_compile.py" "$DECK" \
  --brief "$DECK/brief.json" --style "$DECK/style.json" --json
$PY "$SKILL_DIR/scripts/engine.py" validate-animations "$DECK"
$PY "$SKILL_DIR/scripts/preview_motion.py" "$DECK" -o "$DECK/preview/index.html"
```

先按 `references/visual-review.md` 第 5 节「动画检查表」自查一遍，再打开 `preview/index.html`，让用户审查真实 SVG 入场顺序、节奏、切换与 Morph 补间。标着「预演看不出这种效果」的，请用户以 PowerPoint 播放为准。请用户看稿时可用 `engine.py review "$DECK"`：页面、选稿、动画和问题都在 `review/index.html` 里，意见能一键复制成清单。

**⛔ G3：用户确认页面与动画后再导出。** 需调动效时改 `storyboard.json` 的 `motion` 或动态语言参数再重编译，不手改 `animations.json`。

### 阶段 ⑦：原生导出与字体嵌入

```bash
# 默认自动子集嵌入本地 OFL 字体（W3C EOT 2.2）并回写主题/幻灯片字体名
# 同时写入带时间戳归档文件与稳定最新交付件 exports/<deck-name>.pptx（亦可加 -o 指定路径）
$PY "$SKILL_DIR/scripts/engine.py" export "$DECK" --with-notes
$PY "$SKILL_DIR/scripts/motion_plan.py" verify "$DECK"   # 读回 PPTX，核对切换、Morph 与动画

# Keynote 或需完整二次编辑中文时，同时随包输出 exports/fonts/（完整 TTF + OFL.txt + 安装字体说明.md）
$PY "$SKILL_DIR/scripts/engine.py" export "$DECK" --with-notes --bundle-fonts

# 如需跳过字体嵌入：加 --no-embed-fonts；需要 JSON 报告：加 --json
```

**交付文件约定**：面向用户交付时始终指向稳定最新文件 `exports/<deck-name>.pptx`（不要误交旧时间戳归档）。当 `.fonts/` 缺失或使用 legacy 预设时，字体嵌入会优雅跳过（`status: skipped`）且不阻塞导出。

### 阶段 ⑦b：质量自检与 8 维视觉评审闭环（⛔ G4）

G4 由三层依次把关，完整细则见 `references/qa-checklist.md` 与 `references/visual-review.md`。

#### Step 1：运行自动化检查并生成评审包

可一键执行准备链路（或在需要时分步运行）：

```bash
# 一键运行 Layer 1 + Layer 2 (deck_lint) + Layer 3a (snapshot 本地字体) + Layer 3b (visual_review packet)
$PY "$SKILL_DIR/scripts/engine.py" g4-prepare "$DECK"
```

等价的分步命令：

```bash
# Layer 1：技术与契约（必须 0 error）
$PY "$SKILL_DIR/scripts/engine.py" quality-check "$DECK" --stage final --json
$PY "$SKILL_DIR/scripts/engine.py" verify-alignment "$DECK" --json
$PY "$SKILL_DIR/scripts/engine.py" validate-animations "$DECK"

# Layer 2：设计规则与反模板检查（必须 0 error；所有审美 warning 须修复或在 qa-report.md 写明合理理由）
$PY "$SKILL_DIR/scripts/deck_lint.py" "$DECK" \
  --json -o "$DECK/validation/deck_lint.json" --md "$DECK/qa-report.md"

# Layer 3a：无头 Chrome 截图（自动注入 .fonts/ 本地 OFL 字体）
$PY "$SKILL_DIR/scripts/snapshot.py" "$DECK" --contact-sheet --json

# Layer 3b：生成视觉评审包（并排范例对比图 + 25% 缩略图条 + scores_template.json）
$PY "$SKILL_DIR/scripts/visual_review.py" packet "$DECK"
```

#### Step 2：Agent 视觉打分与阈值校验

1. 读 `references/visual-review.md`；
2. **先打开** `<deck>/validation/review_packet/thumbnail_strip_25pct.png`（检查远看 2 秒可读性与整套节奏）；
3. **再逐页打开** `<deck>/validation/review_packet/<slide_id>.png`（左：当前渲染页；右：匹配参考范例），按 8 维锚点（`focal_hierarchy`、`whitespace_breathing`、`grid_alignment`、`typography_craft`、`color_restraint`、`image_integration`、`style_consistency`、`distance_legibility`）如实填写 `<deck>/validation/review_packet/scores.json`：
   - 每维必须引用**真实可见的画面证据**（禁止空话/套话）；
   - 严格执行硬封顶（SaaS 卡片套卡片+药丸+进度条 → `style_consistency ≤ 2`；Programmer Art → `focal_hierarchy ≤ 2` & `image_integration ≤ 2`；25% 读不清主旨 → `distance_legibility ≤ 2`）；
   - 单页均分 ≥ 4.5 须写明具体过人之处；有范例对照时不得无理由高于范例水准；
   - 未达标页必须填写 `rework`（指明 `owning_layer` 与可执行动作）。
   - **lint 量化封顶（`record` 强制执行）**：`deck_lint` 对某页报 `CONTENT_VERTICAL_BALANCE`（底部空洞/中段断层/某一栏下面空着）或 `WHITESPACE_RATIO` 时，该页 `whitespace_breathing` 不得高于 3，否则 `record` 直接拒绝；先修 SVG 消除告警再给高分。
4. 记录并校验结果：

```bash
$PY "$SKILL_DIR/scripts/visual_review.py" record "$DECK" \
  --input "$DECK/validation/review_packet/scores.json"

$PY "$SKILL_DIR/scripts/visual_review.py" check "$DECK" \
  --md "$DECK/validation/visual_review.md"

# 或一次核验全部 G4 门禁（attribution_guard + Layer 1 + deck_lint + visual_review PASS）
$PY "$SKILL_DIR/scripts/engine.py" g4-verify "$DECK" --md "$DECK/validation/visual_review.md"
```

**视觉评审放行阈值（三项同时满足）**：
- 每页 8 维均分 **`≥ 4.0`**；
- 任意页面任意维度 **`≥ 3`**；
- 全套均分 **`≥ 4.2`**。

#### Step 3：返工协议（最多 2 轮自动返工）

- 若 Layer 1 / Layer 2 有 error、审美 warning 未解决、或 `visual_review.py check` 为 **FAIL**：
  - 严格按 `owning_layer` 回到对应层修改（见第 7 节），**严禁跨层打补丁**，严禁调宽 `lint_overrides` 或塞进 `decoration` 掩盖问题；
  - 仅重跑受影响页的下游链路，**务必先刷新终检报告再重新导出**（防止 `export` 撞上 `stale quality report` 报错）：
    - **局部增量返工链（只改 1–2 页时优先使用，免去全套无头渲染与全量打分）**：
      ```bash
      # 1) 按需输出目标页重绘规范并校验对齐
      $PY "$SKILL_DIR/scripts/engine.py" authoring-brief "$DECK" --slides 03,05
      # ... 重绘 svg_output/<slide>.svg 后：
      $PY "$SKILL_DIR/scripts/engine.py" verify-alignment "$DECK" --slides 03,05 --json
      $PY "$SKILL_DIR/scripts/engine.py" quality-check "$DECK" --stage final --json
      # 2) 聚焦检查、增量截图（复用未改页 PNG 拼新总览）与局部评审包
      $PY "$SKILL_DIR/scripts/deck_lint.py" "$DECK" --slides 03,05 --json
      $PY "$SKILL_DIR/scripts/snapshot.py" "$DECK" --slides 03,05 --contact-sheet --json
      $PY "$SKILL_DIR/scripts/visual_review.py" packet "$DECK" --slides 03,05
      # 3) 只填目标页分数后合并上一轮并复核，最后整包重导出
      $PY "$SKILL_DIR/scripts/visual_review.py" record "$DECK" \
        --input "$DECK/validation/review_packet/scores.json" --merge-previous
      $PY "$SKILL_DIR/scripts/visual_review.py" check "$DECK" --md "$DECK/validation/visual_review.md"
      $PY "$SKILL_DIR/scripts/engine.py" export "$DECK" --with-notes
      ```
    - 全量一键返工链（大范围改动或使用了 `finalize`）：`engine.py finalize` → `engine.py g4-prepare`（内含 `quality-check --stage final`、`verify-alignment`、`deck_lint`、`snapshot`、`visual_review packet`）→ `engine.py export --with-notes` → `preview_motion.py`（刷新 `preview/index.html`）→ 下一轮 `visual_review`；
    - 若改动了动效（`storyboard.json` `motion`）：先重跑 `motion_compile.py` → `validate-animations` → `preview_motion.py`，再 `g4-prepare` → `export`；
  - **最多自动返工 2 轮**；2 轮后仍不通过，停止自动返工，把最新 `qa-report.md`、`visual_review.md` 与截图交给用户拍板。

**⛔ G4：终审。** 向用户展示 `snapshots/contact_sheet.png`、关键页截图、`exports/*.pptx` 与 `qa-report.md` / `visual_review.md`，获得用户确认后完成交付。

---

## 6. 参考文件按需加载表（保持上下文精简）

进入哪个阶段才读哪个文件，**不要一次预加载全部风格 DNA、全部范例页或全部旧预设**：

| 阶段 | 加载文件 | 用途 |
|---|---|---|
| 全程 | 本 `SKILL.md` | 流程、审核关、命令与返工协议 |
| ② 访谈 | `references/interview.md` | 按场景提问，生成 `brief.json` |
| ②④⑥ 用户有品牌 | `references/brand.md` | 从旧 PPT 提取、确认、套用、放标志和检查 |
| ③ 大纲 | `references/narrative-patterns.md` + `references/archetypes.md` | 选叙事结构、页面节奏与 20 个精确 `archetype` ID |
| ④ 风格 | `references/style-presets/README.md` | 147 套旗舰风格索引与 G2 选型 |
| ④ G2 选定后（分镜/生图前） | `references/styles/<chosen>.md` + **`references/exemplars/<chosen>/*.{png,md}`** | **所选风格 DNA + 先看范例 PNG 校准图文槽位、出血与报眉** |
| ⑤ 分镜 | `references/archetypes.md` + `references/typography.md` + `references/design-rules.md` + `references/motion/README.md` | 20 原型 ID/Morph、中文排版细则、量化纪律、三套动态语言角色 |
| ⑤ 写 JSON | `schemas/storyboard.schema.json`（按需） | 精确字段与枚举（含 `safe_zone` 与 `edge_fade`） |
| ⑥ 画页 | `<deck>/authoring-prompt.md` + `references/exemplars/<style_id>/<archetype>.{png,md}` + `references/decoration.md`（若用抠图/光效） | **权威画页规范** + **逐页复核范例 PNG** |
| ⑤–⑥ 有图表的页 | `references/charts.md` | 8 种图表的数据格式、选型与生成命令 |
| ⑤–⑥ 有示意图的页 | `references/diagrams.md` | 6 种示意图的数据格式、选型与生成命令 |
| ⑤–⑥ 引语、观点、章节页 | `references/type-art.md` | 4 种文字画面的做法与限制 |
| ⑤–⑥ 封面与重点页 | `references/visual-ideas.md` | 画面立意的写法、5 种画法与反例 |
| ⑥ 需要手工感画面时 | `references/textures.md` | 7 种画材（网点、笔触、淡墨、刀痕、剪边、叠层线稿、放射线）的数据格式 |
| ②–⑦ 请用户看稿 | `references/review-desk.md` | 看稿页面的用法，收到修改清单后怎么改 |
| ⑥b 动效 | `references/motion/README.md`（已在阶段 ⑤ 加载，按需复核） | 动效编译、预演与 G3 验收 |
| ⑦b 自检与评审 | `references/qa-checklist.md` + `references/visual-review.md` | 三层自检、8 维评分锚点与反注水规则 |

---

## 7. 按归属层返工表（禁止跨层打补丁）

| 症状 | `owning_layer` | 允许修改 | 改完重跑 |
|---|---|---|---|
| 观点过多、页数不对、叙事断裂、标题塞两个判断 | `outline` | `outline.md` / `brief.json` | G1 → `storyboard` → `authoring-brief` → 受影响页 |
| 配色对比度、字体配对、风格定义含糊 | `style` | `style.json` / 风格预设 | G2（若未定）→ `validate style` → `calibrate` → `authoring-brief` → 受影响页 |
| 版式重复、原型与风格冲突、密度/层级/动画角色错误 | `storyboard` | `storyboard.json` | `validate storyboard` → `authoring-brief` → 受影响 SVG / `motion_compile` |
| 单页排版、对齐、留白、字号、卡片/胶囊违规、bounds 重叠 | `authoring` / `svg` | `svg_output/<slide>.svg` | `finalize` → `g4-prepare`（含 `quality-check`）→ `export` → `preview_motion` → `visual_review` |
| 配图画质差、色调割裂、安全区被压、抠图白边 | `image` | `image_pipeline.py` 重生/重选 | `finalize --only align-images` → `g4-prepare` → `export` → `preview_motion` → `visual_review` |
| hero > 1、禁用动效、语言混用、转场过密 | `motion` | `storyboard.json` `motion` / 动态语言 | `motion_compile` → `validate-animations` → `preview_motion` → `g4-prepare` → `export` |

---

## 8. 交付检查清单（Delivery Checklist）

交付前逐项核对，全部为真方可放行：

```text
[ ] engine.py check-env 列出 18 个本地字体
[ ] G1（outline.md）、G2（旗舰 style.json）、G3（preview/index.html）均已获用户确认
[ ] 画页前已逐类目查看匹配的范例 PNG，且无照抄范例文案
[ ] 正文 ≥ 22px、图注/标签 ≥ 16px（仅 footer/page-number ≥ 12px）；内容页 ≤ 3 档字号
[ ] 旗舰 SVG 字体名均用单引号包裹（含 'Source Serif 4' 等），无 FONT_ROLE_MISMATCH
[ ] 无嵌套卡片、无装饰进度条、单页文本块 ≤ 6、安全区留白 ≥ 35%、完全遵守风格 DNA 禁用清单
[ ] 每页 1 个 hero、整套 1 套 motion_language、连续 3 页不同 archetype、禁用动效 0 个
[ ] Layer 1（quality-check final + verify-alignment + validate-animations）：0 error
[ ] Layer 2（deck_lint.py）：0 error；全部审美 warning 已修复或在 qa-report.md 记录理由
[ ] Layer 3（visual_review.py check）：PASS（单页 ≥ 4.0、任意单维 ≥ 3、整套 ≥ 4.2）
[ ] exports/<deck-name>.pptx 稳定最新交付件已生成且字体已子集嵌入（Keynote/深度编辑场景已附 --bundle-fonts）
[ ] 有品牌时：颜色、字体、标志都经用户确认，`brand_apply.py check` 通过，不能嵌入的字体已告诉用户
[ ] vendor/ppt-master/ 未被修改（attribution_guard.py 退出码 0）
[ ] 用户已审阅 contact_sheet.png、关键页截图与 qa-report.md 并确认交付
```

---

## 9. 给用户的最终回复

交付时用简短、可扫读的格式汇报：

- **概览**：页数、选定旗舰风格、动态语言；
- **交付文件**：`exports/<deck-name>.pptx`（稳定最新件，含字体嵌入/随包状态）、`snapshots/contact_sheet.png`、`qa-report.md`、`validation/visual_review.md`；
- **质量结果**：Layer 1 / Layer 2（error & 已处置 warning）/ Layer 3 视觉评审轮次与均分；
- **平台提示**：提醒在 PowerPoint 365 播放验证动画/Morph；Keynote 用户先安装 `exports/fonts/`；
- **下一步**：询问是否需按具体页微调，或直接定稿。
