# 排版系统与中文精细排版规范（1280×720 画布）

> 本规范适用于 `youyang-ppt` 的 `1280×720`（`ppt169`）原生 SVG 幻灯片创作，并与本地 OFL 开源字体库（`.fonts/`）、无头 Chrome 截图渲染（`snapshot.py`）及 PPTX 字体嵌入/随包管线（`fonts.py`）配套使用。

---

## 1. 角色化字号阶梯（Role-Based Type Scale @ 1280×720）

严禁按"差不多大小"随手写字号。所有文字必须归属以下 **5 个排版角色** 之一，单页正文区域字号层级控制在 **3–4 级以内**，保证在会议室远距离投屏与手机小屏预览下都一眼可读：

> 选定旗舰风格后，字号以 `references/styles/<id>.md` 和 `style.json` 的 `type.roles` 为准；下表只用于风格没写到的角色。

| 角色（Role） | 推荐字号（px） | 字重（`font-weight`） | 行高倍率 | SVG `<tspan dy>` 换算参考 | 典型用途 |
|---|---:|---:|---:|---|---|
| **`display`** | **72 – 140** | `700` / `900`（杂志衬线可用 `600`/`700`） | **1.10 – 1.25** | 80px → `dy="92"`；96px → `dy="110"` | 封面主标题、章节大字报、超大数字冲击（Big KPI） |
| **`heading`** | **40 – 56** | `700`（杂志可用 `600`） | **1.20 – 1.32** | 44px → `dy="56"`；52px → `dy="66"` | 内容页主标题、观点句、左右分栏标题 |
| **`body`** | **≥ 22**（推荐 `22 – 28`） | `400` / `500` | **1.50 – 1.70** | 24px → `dy="38"`；22px → `dy="35"` | 正文阐述、要点说明、副标题（副标题可用 `26–30px`） |
| **`numeric`** | **48 – 136**（数据表内 `20 – 28`） | `700` / `900`（表格 `500`） | **1.00 – 1.15** | 单行不折行 | KPI 主数值、数据标注、增长率、坐标轴刻度（优先 `'Inter'` + `text-anchor="end"` 纵向对齐） |
| **`caption`** | **≥ 16**（硬下限 `16`，严禁 `< 16`） | `400` / `500` / `600` | **1.40 – 1.50** | 16px → `dy="24"`；18px → `dy="26"` | 数据来源、图注、页眉页脚、眉题（kicker）、坐标轴标签 |
| **读图说明** | **≥ 22**（旧页可保留 20） | `500` / `700` | **1.40 – 1.50** | 22px → `dy="32"` | “一格是一单，带斜纹的是发错的”这类不读就看不懂图的话；它不是页脚，不要写成来源那么小 |

### 数字纵向对齐（Numeric Alignment）

数据页、对比表、增长指标和 KPI 数值必须纵向对齐，禁止小数点或百分号左右晃动：

- **引擎契约限制（重要）**：**严禁在 SVG `<text>` / `<tspan>` 上写入 `font-variant-numeric`（如 `font-variant-numeric="tabular-nums"`）**。只读引擎 `vendor/ppt-master` v6.11.0 的 SVG 契约未注册该属性，写入会触发 `quality-check` 阻塞性 `[ERROR]`（原生 PPTX 导出也会忽略它）。
- **推荐实现**：
  - 使用 `'Inter'` 渲染数字（`Inter` 数字字宽规整，且 `fonts.py` 子集化时会保留其 OpenType 排版特性）；
  - 多行数值列与柱图末端数值统一使用 `text-anchor="end"`（右对齐），保证小数点、百分号与单位纵向齐平：
  ```xml
  <text x="420" y="340" text-anchor="end" font-family="'Inter', 'Noto Sans SC'" font-size="96" font-weight="700" fill="#111111">+42.8%</text>
  ```

---

## 2. 行高（Line-Height）与字距（Tracking / `letter-spacing`）

### 2.1 中文字体行高

汉字是方块字，字面率远高于拉丁字母，行距过紧会迅速"糊成一团"：

- **正文（`body`，22–28px）**：行高 **1.50 – 1.70**（推荐 `1.58 – 1.65`）。
  - 例：`font-size="24"` → 相邻 `<tspan>` 设定 `dy="38"`（`1.58×`）或 `dy="40"`（`1.67×`）。
- **展示大标题（`display`，72–140px）**：行高 **1.10 – 1.25**（推荐 `1.15 – 1.20`），避免两行巨型标题之间出现割裂的大白带。
  - 例：`font-size="88"` → 第二行 `dy="104"`（`1.18×`）。
- **页面主标题（`heading`，40–56px）**：行高 **1.20 – 1.32**。
- **图注/来源（`caption`，16–18px）**：行高 **1.40 – 1.50**。

### 2.2 字距（`letter-spacing`）

SVG `<text>` 支持以 `px` 或 `em` 为单位的 `letter-spacing`（推荐直接写 `px` 或 `em`，`ppt-master` 导出时自动换算为 DrawingML `spc`）：

| 场景 | 推荐 `letter-spacing` | 说明 |
|---|---|---|
| **中文 Display 大标题（≥ 72px）** | **`-0.01em` 到 `-0.02em`**（如 80px 用 `-1.2` 到 `-1.6`） | 大号黑体/宋体视觉偏松，微收字距能显著增强海报张力与块面感 |
| **中文 Heading（40–56px）** | `-0.005em` 到 `-0.01em`（或 `0`） | 保持紧凑但不粘连 |
| **中文 Body（22–28px）** | `0`（默认）或 `+0.01em` | 正文禁止负字距，否则小字易拥挤 |
| **全大写英文眉题 / 标签（Caps）** | **`+0.04em` 到 `+0.08em`**（如 16px 用 `0.8` 到 `1.3`） | 全大写拉丁字母必须加宽字距以提升透气度与识别度 |
| **大号纯数字（Numeric KPI）** | `-0.02em` 到 `-0.03em` | 仅对 ≥ 64px 的单组展示数字收紧；表格数字保持 `0` |

---

## 3. 中英文与数字混排规范

1. **盘古之白（中英/中数间距）**：
   - 汉字与拉丁字母、阿拉伯数字之间**必须保留 1 个半角空格**（例如：`提升 38% 效率`、`基于 FlowOS 2027 架构`、`耗时 2.4 秒`）。
   - 例外：中文全角标点（`、`、`，`、`。`、`（`、`）`、`「`、`」`）与英文/数字相邻时**不加空格**（例如：`「FlowOS」发布，耗时 12 秒。`）。
   - 百分号、货币符与数字紧贴（`+42%`、`$12.8M`、`¥2,999`），英文单位与数字之间按惯例加空格（`128 GB`、`3.2 ms`）。
2. **拉丁与数字使用西文字体**：
   - 所有 SVG `font-family` 字体栈**必须把西文字体放在前面、中文字体放在后面**（例如 `font-family="'Inter', 'Noto Sans SC'"`）。
   - 浏览器与 PowerPoint 会自动按字形覆盖拆分：拉丁字母与阿拉伯数字优先由 `'Inter'` 或 `'Source Serif 4'` 渲染，汉字由 `'Noto Sans SC'` / `'Noto Serif SC'` 渲染；无需为每个数字单独套 `<tspan>`（除非数字要切换字重或颜色）。
   - 导出 `.pptx` 时，和 `'Noto Serif SC'` 配在一起的 `'Source Serif 4'` 会换成思源宋体来画数字和英文（PowerPoint 有时不载入内嵌字体，数字会变成黑体）。宽度和基线不变，笔画略细，页面里照常写 `'Source Serif 4'`。
3. **标点全半角统一**：
   - 中文语境一律使用全角标点（`，`、`。`、`、`、`：`、`；`、`？`、`！`、`——`、`……`），引号优先用中文直角引号 `「」` 或弯引号 `“”`，全 deck 保持一致。
   - 纯英文标题/眉题使用半角标点（`,`、`.`、`:`、`/`、`—`）。

---

## 4. 标点避头尾、行长上限与 SVG `<tspan>` 手动断行

SVG 1.1 没有自动换行引擎，所有多行文本都依赖作者通过 `<tspan x="..." dy="...">` 手动断行。断行质量直接决定页面看起来是"设计师排版"还是"机器硬切"。

### 4.1 单行最大字数（Max Line Length）

| 角色 | 中文建议行长（汉字数） | 英文建议行长（字符数） | 视觉宽度参考（@1280） |
|---|---:|---:|---|
| **`display` 封面/章节大字** | **6 – 12 字**（最多 2 行） | 14 – 24 chars | 640 – 1080 px |
| **`heading` 内容页标题** | **10 – 18 字**（尽量 1 行，最多 2 行） | 24 – 42 chars | 720 – 1120 px |
| **`body` 正文段落** | **18 – 28 字**（超过 28 字必须分栏或精简） | 45 – 68 chars | 460 – 720 px |
| **多栏/要点说明** | **12 – 18 字** | 28 – 42 chars | 280 – 440 px |

> **22px 和 20px 的分工**：写作时正文按 22px 起；自动检查到 20px 才提醒，因为它分不清正文和标签。会议室投影、大会场在 `brief.json` 写 `delivery.venue`，底线会自动抬高。
>
> **禁止孤字成行（Widow / Orphan）**：最后一行不得只剩 1–3 个汉字（如最后一行为 `方式。` 或 `提升。`）；应提前在前一行按语义断行，或精炼文案。

### 4.2 标点避头尾规则（CJK Line-Breaking Rules）

手动切分 `<tspan>` 时，严格遵守中文排印避头尾（GB/T 15834 / W3C CLREQ）：

- **禁放行首（避头标点）**：`，`、`。`、`、`、`；`、`：`、`？`、`！`、`）`、`」`、`』`、`》`、`】`、`”`、`’`、`%`、`‰`、`·`
  - 若某行末尾刚好放不下句末标点，把标点前的 1–2 个字一起移到下一行，**绝对不要让逗号或句号出现在下一行行首**。
- **禁放行尾（避尾标点）**：`（`、`「`、`『`、`《`、`【`、`“`、`‘`、`¥`、`$`
  - 前引号或前括号必须跟着后面的词一起换行，不得孤零零留在行尾。
- **不可拆断单元**：
  - 英文单词、品牌名（`FlowOS`、`PowerPoint`）、完整数字与单位（`99.9%`、`120 ms`、`2026 年`）以及双字符标点（`——`、`……`）不得跨行拆开。
- **语义优先断行**：
  - 大标题按语义短语断行，而不是机械等字数切分。
  - 好的断行：`把创造流，` / `接回来。`（语义完整，节奏有停顿）
  - 差的断行：`把创造流，接` / `回来。`（把动宾短语硬扯断）

### 4.3 规范的 SVG 多行 `<tspan>` 模板

```xml
<text x="80" y="260"
      font-family="'Inter', 'Noto Sans SC'"
      font-size="24" font-weight="400" fill="#374151">
  <tspan x="80" dy="0">单行控制在 18–28 个汉字以内，保持 1.6 倍行高，</tspan>
  <tspan x="80" dy="38">中英文与数字（如 2026 年 Q4）之间留一个半角空格，</tspan>
  <tspan x="80" dy="38">标点不落行首，结尾不留两三个字的孤行。</tspan>
</text>
```

---

## 5. 一百四十七套旗舰风格字体配对表与 SVG `font-family` 写法

> **极其重要的 CSS/SVG 语法规则（Wave 0 实测踩坑结论）**：
> 凡是字体家族名包含**空格或数字**（尤其是 **`'Source Serif 4'`**），在 SVG `font-family` 属性中**必须使用单引号包裹**！
> 若未加引号写成 `font-family="Source Serif 4, Noto Serif SC"`，Chromium/Blink 会把独立数字 `4` 判定为非法 `<number>`，导致**整条 `font-family` 声明被静默丢弃**（连后面的中文字体也会失效）。
> **统一约定**：在所有旗舰风格的 SVG 中，每个字体名均用单引号包裹。

### 5.1 字体配对总表

| 旗舰风格 ID | 定位与气质 | Display / Heading 字体 | Body / Caption 字体 | Numeric 字体 | 推荐字重组合 |
|---|---|---|---|---|---|
| **`keynote-apple`** | 苹果发布会式：极简舞台、极大留白、一句定调 | `'Inter', 'Noto Sans SC'` | `'Inter', 'Noto Sans SC'` | `'Inter', 'Noto Sans SC'`（表格列 `text-anchor="end"`） | Display `700`/`900` · Heading `700` · Body `400` · Caption `500` |
| **`editorial-magazine`** | 杂志编辑风：人文叙事、衬线张力、细线分栏 | `'Source Serif 4', 'Noto Serif SC'` | `'Inter', 'Noto Sans SC'`（长引语可用 `'Source Serif 4', 'Noto Serif SC'`） | `'Source Serif 4', 'Inter'`（表格用 `'Inter'` + `text-anchor="end"`） | Display/Heading `700`（英文可用 `600`）· 引语 `400 italic` · Body `400` |
| **`swiss-data`** | 瑞士极简 / 数据新闻：客观理性、图表即主角 | `'Inter', 'Noto Sans SC'` | `'Inter', 'Noto Sans SC'` | `'Inter', 'Noto Sans SC'`（数值列 `text-anchor="end"`，**禁止写 `font-variant-numeric`**） | Display `700` · Heading `700` · Body `400` · 数据标签 `500`/`700` |
| **`cn-launch-stage`** | 国内大厂发布会：深色舞台、超大数字冲击、强中心构图 | `'Inter', 'Noto Sans SC'`（大字报与冲击标题用 **`900` Black / `700` Bold**） | `'Inter', 'Noto Sans SC'` | `'Inter', 'Noto Sans SC'`（`900` / `700`） | Display `900` · Heading `700` · Body `400`/`500` |
| **`ink-space`** | 东方留白：竖排楷体、浓淡墨、一枚朱印 | `'LXGW WenKai Lite Medium', 'LXGW WenKai Lite', 'KaiTi', serif` | `'LXGW WenKai Lite', 'KaiTi', serif` | `'Source Serif 4', 'Georgia', serif` | 全部 `400`；楷体没有粗体，不写 `600` 以上 |
| **`woodcut`** | 木刻版画：实黑、刀痕、一处朱红 | `'Source Serif 4', 'Noto Serif SC', 'SimSun', serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字一律 `900`；正文 `400`，标签可 `500`–`700` |
| **`clear-manual`** | 清晰手册：立体线稿、引线、尺寸线 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `700`；正文 `400`，零件名 `500`–`700` |
| **`papercut`** | 剪纸拼贴：手剪大色块、剪掉的洞 | `'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `500`，写在色块上 `700` |
| **`art-deco`** | 装饰艺术：戏院招牌、台阶、放射光 | `'Source Serif 4', 'Noto Serif SC', 'SimSun', serif` | `'Source Serif 4', 'Noto Serif SC', 'SimSun', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`，大标题加字距；正文 `700` |
| **`bauhaus`** | 包豪斯几何：圆、方、三角站在黑色地面上 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `500`，写在黄色上 `700` |
| **`qinglv`** | 青绿长卷：绢色底上的重彩山水 | `'Source Serif 4', 'Noto Serif SC', 'SimSun', serif` | `'Source Serif 4', 'Noto Serif SC', 'SimSun', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；正文、图注 `700` |
| **`metro`** | 线路图：暖白底上的粗线与圆站 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字、站名 `900`；正文、图注 `500` |
| **`pixel`** | 像素游戏：夜空底上的横版闯关 | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文、图注 `500`；不用像素字体 |
| **`glass`** | 彩窗：铅黑墙上的几何玻璃 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `700`；注脚 `500`；字不压铅条 |
| **`comic`** | 漫画分镜：纸白底粗黑框的分镜格 | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文、图注 `500`；字永远横排，不用拟声字 |
| **`stitch`** | 十字绣：亚麻底上的藏蓝针织布 | `'Noto Serif SC', SimSun, serif` | `'LXGW WenKai Lite Medium', 'LXGW WenKai Lite', KaiTi, STKaiti, serif` | `'Noto Serif SC', SimSun, serif` | 标题、数字 `900`；正文、注脚 `400`；字不绣成针脚，文字后面不放织纹 |
| **`botanic`** | 植物图谱：标本页上的宋体标题和手写标签 | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | `'LXGW WenKai Lite', KaiTi, serif` | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | 标题、数字 `900`；正文和标签 `400`；注脚 `400`；字不压叶子 |
| **`hanzi`** | 汉字造像：放大的字就是画面 | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `Inter, 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | 标题、数字 `900`；正文、注脚 `500`；标题是真字，放大的字是图形 |
| **`colossus`** | 一物巨像：正红底上的奶白巨物 | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | 标题、数字 `900`；正文 `700`；注脚 `400`；深字只写在奶白和黄上，红底上用奶白 |
| **`ribbon`** | 折带：粉底上的一条折纸带 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `700`；注脚 `500`；字不跨折线，橙底只放墨色字 |
| **`linefield`** | 线场：让开的空处里的粗宋体 | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | `'Source Serif 4', 'Noto Serif SC', SimSun, serif` | 标题、数字 `900`；正文 `700`；注脚 `400`；字不描边不垫底，线离字 24–30px |
| **`typescale`** | 字号：钴蓝底上只有大小悬殊的字 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 大字、标题 `900`；标签 `700`；注脚 `500`；最大一行 600px，压实页顶时基线为字号 × 0.85 |
| **`figureground`** | 图底：两块颜色，字反过来写 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `700`；注脚 `500`；一个字不跨交界线，薄荷上的重点小字用深红 |
| **`longshadow`** | 长影：橙黄地面上的梅紫长影 | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', SimHei, sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `400`（得意黑只有一个字重，不加粗）；正文 `700`；注脚 `500`；28px 以下用思源黑体，奶白和薄荷绿的字只写在影子里 |
| **`modular`** | 拼格：深莓红底上的大方格 | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；正文 `700`；注脚 `500`；短标题一字一格，一个文本框，字距 = 格宽 − 字号 |
| **`strata`** | 地层：沙色到深褐的土层剖面 | `'Noto Serif SC', 'Songti SC', SimSun, serif` | `'Noto Serif SC', 'Songti SC', SimSun, serif` | `'Noto Serif SC', 'Songti SC', serif` | 标题、数字 `900`；说明、注脚 `700`；大标题一行占一层 |
| **`balance`** | 悬挂：天蓝底、深蓝与奶白重物 | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `700`；注脚 `500`；字写在大圆和牌子里 |
| **`slip`** | 错位：冷灰底、近黑实物 | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `700`；注脚 `500`；标题写在没推开的那一条里 |
| **`taper`** | 宽流：深青岸、奶白宽河 | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', 'PingFang SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `700`；注脚 `500`；河多宽字就能多大 |
| **`paperlight`** | 纸雕光影：奶油到深酒红的层叠纸 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400`；一行字落在同一张纸上 |
| **`guilloche`** | 钞纹细刻：墨绿细线刻在证券纸上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400`；字不压在深色线纹上 |
| **`starchart`** | 星图：星白的字写在深夜蓝上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `700`；说明 `500–700`；注脚 `400`；深底上说明不低于 `500` |
| **`porcelain`** | 青花：浓蓝的粗宋体写在冷白底上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；名字 `700`；说明 `500`；注脚 `400` |
| **`cutaway`** | 剖面楼：最粗的黑体，夜里奶油白，白天近黑 | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；名字 `700`；说明、注脚 `500` |
| **`nacre`** | 螺钿漆器：象牙白的粗宋体写在黑漆上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`surge`** | 海浪：墨蓝的粗宋体写在纸色的天上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`marble`** | 湖染纸：靛蓝的粗宋体写在书名签和素纸上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`tenon`** | 榫卯：墨色的粗宋体写在素纸上，不压木头 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`puppet`** | 皮影：深褐的粗宋体写在幕布上，不压角色 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`cyanotype`** | 蓝晒：蓝墨的粗宋体写在纸上，白字写在蓝上 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`caisson`** | 藻井：深褐的粗宋体写在素墙上，不压花纹 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`garden`** | 园林：墨色的粗宋体写在白墙上，不进门洞 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`movement`** | 机芯：深墨色的粗宋体写在银灰底上，夜色页改用冷白 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`neon`** | 霓虹：奶白的得意黑写在暗墙上，字本身不发光 | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', SimHei, sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题 `400`（得意黑只有一个字重，不加粗）；数字 `900`；说明 `700`；注脚 `400` |
| **`bamboo`** | 竹编：墨绿的粗宋体写在淡竹白上，不压编纹 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`flock`** | 鸟群：墨色的粗黑体写在空着的天上，不压着鸟 | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `700`；注脚 `400` |
| **`still`** | 静物：墨蓝的粗宋体写在空墙上，不压器物 | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `'Source Serif 4', 'Noto Serif SC', 'Songti SC', serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`pool`** | 泳池：最粗的黑体写在池岸和天上，不压光网 | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | `Inter, 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚 `400` |
| **`alpine`** | 雪山：最粗的宋体写在天上或山脚的绿地上，不压山脊 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`cake`** | 蛋糕：最粗的宋体写在墙上，不压蛋糕 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`matchstick`** | 火柴：最粗的宋体在黑里，不压火苗 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`terrace`** | 梯田：最粗的宋体写在天上，不压田 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`fan`** | 折扇：最粗的宋体写在纸底上，不压画好的扇面 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`deepsea`** | 深海：最粗的白宋体写在深水里，不写在浅水上 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`bookshelf`** | 书架：最粗的宋体写在纸底或绿墙上，不压书脊 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`umbrella`** | 雨伞：最粗的宋体写在湿路面或雾灰底上，雨丝绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`chess`** | 棋局：最粗的宋体写在天上或纸底上，不压棋盘 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`stamp`** | 邮票：最粗的宋体写在牛皮纸或深蓝底上，邮戳不压正文 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`kite`** | 风筝：最粗的宋体写在空的天上，线绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`vinyl`** | 唱片：最粗的宋体写在米黄上，彩带绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`flapboard`** | 翻牌屏：大标题一个字占一块牌，仍是一整段可编辑的文字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`tangram`** | 七巧板：最粗的宋体写在平涂的底上，图形只有直边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`harbor`** | 港口：最粗的宋体写在空的天上，吊臂绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`lantern`** | 灯笼：最粗的宋体写在藏蓝的夜空里，屋檐和灯笼绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`flask`** | 烧瓶：最粗的宋体写在浅薄荷的瓷砖墙上，玻璃器皿在右下 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`steamer`** | 蒸笼：最粗的宋体写在墨绿的瓷砖墙上，蒸笼和热气绕开字 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`cabinet`** | 药柜：最粗的宋体写在米黄的墙上，胡桃木药柜占右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`piano`** | 钢琴：最粗的宋体写在玫瑰色地面上，从上往下看的三角钢琴占右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`honeycomb`** | 蜂巢：最粗的宋体写在浅天蓝上，一框巢脾从蜂箱里提出来占右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`ferris`** | 摩天轮：最粗的宋体写在深梅子色的天上，奶油色大轮靠右出画 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`gacha`** | 扭蛋机：最粗的宋体写在薄荷绿的墙上，扭蛋机占右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`domino`** | 多米诺：最粗的宋体写在芥末黄桌面的空处，骨牌从近处排向远处 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`billiards`** | 台球：最粗的宋体写在酒红台呢上，从上往下看的球台铺满整页 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`lighthouse`** | 灯塔：最粗的宋体写在奶黄色的光里，或写在蓝灰的夜色上 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`zipper`** | 拉链：最粗的宋体写在靛蓝牛仔布上，一条黄铜拉链斜着拉到一半 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`pencil`** | 铅笔：最粗的宋体写在灰白纸上，一支削到一半的红铅笔斜在右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`sushi`** | 回转寿司：米白粗宋体写在墨绿台面上，一条寿司带从右上绕过来 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`hourglass`** | 沙漏：深褐粗宋体写在陶粉色墙上，一只木架沙漏立在右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`archery`** | 射箭：墨绿粗宋体写在草地上，一只草编箭靶斜立在右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`balloon`** | 热气球：墨绿粗宋体写在桃色的清晨天空里，一只条纹热气球升在右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`blocktower`** | 叠叠木：奶白粗宋体写在砖红的墙上，一座原木积木塔立在右边 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`dolls`** | 套娃：深酒红粗宋体写在粉墙上，右边一只打开的木头套娃 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`knit`** | 毛线：藏青粗宋体写在芥末黄上，右边一片挂在棒针上的毛衣 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`parking`** | 停车场：白色粗宋体写在柏油灰上，右边两排从上往下看的小车 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`ice`** | 冰棍：深紫粗宋体写在淡紫墙上，右边一根正在化的三色冰棍 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`toothpaste`** | 牙膏：深蓝粗宋体写在薄荷绿瓷砖上，右边一支卷起尾巴的三色牙膏 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`abacus`** | 算盘：奶油色粗宋体写在深绿绒面上，右边一把拨好数的木算盘 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`bowling`** | 保龄球：白色粗宋体写在深蓝幕布上，下面是一条木球道和几个球瓶 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`laundry`** | 晾衣绳：藏青粗宋体写在浅蓝天空上，下面一根绳子夹着几件衣服 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`suitcase`** | 行李箱：藏青粗宋体写在杏橙色上，右边一只摊开的行李箱 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`eggs`** | 鸡蛋：深棕粗宋体写在蛋黄色上，右下一盒鸡蛋和一只刚出壳的小鸡 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`elevator`** | 电梯：奶油色粗宋体写在酒红墙面上，右边一部黄铜电梯和楼层盘 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`jigsaw`** | 拼图：白色粗宋体写在钴蓝桌面上，右边一幅缺了一块的拼图 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`train`** | 小火车：藏青粗宋体写在奶油色的天上，下面一列颜色不同的货车 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`bucket`** | 木桶：白色粗宋体写在青绿底上，右边一只短了一块板的木桶 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`keys`** | 钥匙：白色粗宋体写在正红底上，右边一把打开的金色挂锁 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`plug`** | 插线板：白色粗宋体写在深紫底上，下面一根白电线连着插线板和台灯 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`giraffe`** | 长颈鹿：深莓色粗宋体写在粉底上，右边一把尺子和一只长颈鹿 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`snowball`** | 雪球：深蓝粗宋体写在浅蓝天色上，右下是雪坡、企鹅和雪球 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`piggy`** | 存钱罐：深绿粗宋体写在薄荷绿底上，右边桌上一只存钱罐 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`lights`** | 红绿灯：白色粗宋体写在深靛蓝底上，右边一组红绿灯和几辆车 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`octopus`** | 章鱼：白色粗宋体写在青蓝底上，右边一只大章鱼 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`magnet`** | 磁铁：深棕粗宋体写在明黄底上，右边一块红磁铁和飞过来的回形针 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`snail`** | 蜗牛：深紫粗宋体写在浅紫底上，下面一根树枝和一只蜗牛 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`chameleon`** | 变色龙：深紫粗宋体写在奶油底上，右边几条蓝绿、橙、紫的大色块 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`ants`** | 蚂蚁：深褐红粗宋体写在暖橙底上，下面一队往右走的蚂蚁 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`owl`** | 猫头鹰：白色粗宋体写在墨绿夜空上，右边一轮大月亮 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`coffee`** | 手冲咖啡：奶白粗宋体写在深咖啡底上，右边壶、滤杯、玻璃壶从上到下一条线 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`kangaroo`** | 袋鼠：白色粗宋体写在草绿底上，下面一条橙黄的土地和一串弧线 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`parachute`** | 降落伞：深紫粗宋体写在珊瑚粉底上，右边一顶大降落伞对着靶心 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`torn`** | 撕海报：黑色粗黑体直接印在明黄海报上，撕开的地方写白字 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`opart`** | 视幻：粗黑体写在白地上或球里，全页只有一处蓝 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`thermal`** | 热成像：白色粗黑体写在深紫的冷墙上，亮黄只给最热的那一处 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`pointillist`** | 点彩：深蓝粗宋体写在米黄纸上，下面是一点点拼出来的画 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`scanner`** | 安检机：深蓝粗黑体写在浅灰白底上，要紧的东西用红角框框出来 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`receipt`** | 小票：票上用黑和红的粗黑体，台面上用白和亮黄 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`lightroom`** | 光室：宋体大字写在光染过的墙上，也可以竖排 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`constructivist`** | 构成：粗黑体顺着黑块的斜边写，正文放平 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`memphis`** | 孟菲斯：得意黑跟着桌板一起歪，字只写在纯色上 | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', sans-serif` | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', sans-serif` | `'Smiley Sans Oblique', 'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `400`（得意黑只有一个字重，不加粗）；28px 以下用思源黑体；说明 `500–700`；注脚 `400` |
| **`dotlink`** | 连线画：粗黑体写在大象肚子里，点上的号码也是黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`maze`** | 迷宫：粗黑体写在迷宫中间的空地上，墙只有一种黑 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`origami`** | 折纸：宋体大字写在灰白桌面上，红字和红纸呼应 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`impossible`** | 矛盾空间：桃色底上用藏青和深红的粗黑体，梁上的字用米白 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`kaleido`** | 万花筒：深紫底上用米白和金黄的宋体，注脚用黑体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`popups`** | 老电脑弹窗：深青绿底上用白和亮黄的粗黑体，窗口里用黑和蓝 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`doubleexp`** | 双重曝光：浅米粉底上用墨绿和深赭的宋体，注脚用黑体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`clippings`** | 剪报拼字：大红底上用米白和亮黄的粗黑体，纸片上黑体宋体混着来 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`exploded`** | 爆炸图：薄荷绿底上用墨绿和深红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`blackout`** | 涂黑：米白纸上用黑和深红的粗黑体，字写在没涂的空隙里 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`clueboard`** | 线索墙：软木底上用黑和深红的粗黑体，卡片上写黑字 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`tarot`** | 塔罗牌：深蓝底上用米白和亮金的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`scratch`** | 刮画：黑底上用白和亮黄的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`pipes`** | 水管：明黄底上用黑和深红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`amphora`** | 希腊陶瓶：陶土橙底上用黑和深红的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`opera`** | 脸谱：米黄底上用墨黑和深红的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`treering`** | 年轮：深森林绿底上用米黄和珊瑚橙的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`coaster`** | 过山车：浅天蓝底上用深蓝和深红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`butterflies`** | 蝴蝶标本：米色亚麻底上用墨黑和砖红的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`rocket`** | 火箭：暖橙底上用深紫和酒红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`disco`** | 迪斯科球：深紫底上用白和亮黄的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`zengarden`** | 枯山水：浅沙底上用墨黑和赭红的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`radarscope`** | 雷达：近黑的墨绿底上用白和橙的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`blackboard`** | 黑板：墨绿底上用粉笔白和黄的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`stickies`** | 便利贴：浅灰蓝底上用深蓝黑和莓红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`fossil`** | 恐龙骨架：砖红底上用米白和金黄的粗宋体 | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | `'Source Serif 4', 'Noto Serif SC', serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`mahjong`** | 麻将：浅桃底上用墨黑和深红的粗黑体 | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | `'Inter', 'Noto Sans SC', sans-serif` | 标题、数字 `900`；说明 `500–700`；注脚用黑体 `400` |
| **`riso-duotone`** | 孔版双色：两墨叠印、网点、窄斜大标题 | `'Smiley Sans Oblique', 'Noto Sans SC', 'SimHei', sans-serif` | `'Inter', 'Noto Sans SC', 'Microsoft YaHei', sans-serif` | `'Smiley Sans Oblique', 'Noto Sans SC', sans-serif` | 得意黑一律 `400`；正文 `400`，标签可 `500`–`700` |

> **光学尺寸提示**：若在自定义实验中使用 `Source Serif 4 Display`，仅限 ≥ 36px 的大标题；`< 28px` 的正文与图注一律使用正文版 `'Source Serif 4'` 或无衬线 `'Inter', 'Noto Sans SC'`，避免小号高对比衬线笔画过细发虚。

### 5.2 各风格精确 SVG `font-family` 属性写法

- **`keynote-apple`**（根 `<svg>` 与全部文字）：
  ```xml
  font-family="'Inter', 'Noto Sans SC'"
  ```
- **`editorial-magazine`**：
  - 根 `<svg>`（正文默认）：
    ```xml
    font-family="'Inter', 'Noto Sans SC'"
    ```
  - 封面标题、章节页、内容页 `display` / `heading` / 大号引语 `<text>`：
    ```xml
    font-family="'Source Serif 4', 'Noto Serif SC'"
    ```
- **`swiss-data`**（根 `<svg>` 与全部图表/文字）：
  ```xml
  font-family="'Inter', 'Noto Sans SC'"
  ```
- **`cn-launch-stage`**：
  - 根 `<svg>`：
    ```xml
    font-family="'Inter', 'Noto Sans SC'"
    ```
  - 超粗大字报 / KPI 标题（配合 `font-weight="900"`）：
    ```xml
    <text x="640" y="320" text-anchor="middle"
          font-family="'Inter', 'Noto Sans SC'"
          font-size="112" font-weight="900" letter-spacing="-2"
          fill="#FFFFFF">快到看不见延迟</text>
    ```

### 5.3 家族别名映射（`fonts.py` 自动兼容）

本地 `.fonts/` 固化的是 Google Fonts / Adobe 官方 **OFL-1.1 静态 TrueType（`.ttf`，`glyf` 轮廓）** 文件。`fonts.py` 与 `snapshot.py` 双向支持以下别名映射，优先推荐直接书写标准名称：

| 标准推荐写法（SVG / `style.json`） | 自动兼容的别名 | 对应本地文件前缀 |
|---|---|---|
| `'Noto Sans SC'` | `'Source Han Sans SC'`、`Source Han Sans CN`、`Noto Sans CJK SC`、`思源黑体 SC` | `NotoSansSC-*.ttf`（400 / 500 / 700 / 900） |
| `'Noto Serif SC'` | `'Source Han Serif SC'`、`Source Han Serif CN`、`Noto Serif CJK SC`、`思源宋体 SC` | `NotoSerifSC-*.ttf`（400 / 700 / 900） |
| `'Inter'` | `'Inter Display'` | `Inter-*.ttf`（400 / 500 / 700 / 900） |
| `'Source Serif 4'` | `'Source Serif 4 Display'` | `SourceSerif4-*.ttf`（400 / 600 / 700 / 400 italic） |
| `'LXGW WenKai Lite'` | `霞鹜文楷`、`霞鹜文楷 轻便版`、`LXGW WenKai` | `LXGWWenKaiLite-*.ttf`（400 / 500） |
| `'Smiley Sans Oblique'` | `得意黑`、`Smiley Sans` | `SmileySans-Oblique.ttf`（仅 400） |

### 5.4 文楷与得意黑的写法

只读引擎不认识这两种字体是中文字体，字体栈里要紧跟一个它认识的“替身”，导出后 `fonts.py` 再换回真名：

```xml
font-family="'LXGW WenKai Lite', 'KaiTi', serif"
font-family="'Source Serif 4', 'LXGW WenKai Lite', 'KaiTi', serif"
font-family="'Smiley Sans Oblique', 'SimHei', sans-serif"
```

- 前面有西文字体而漏写替身时，汉字会导出成别的字体；`engine.py export` 会打印 `WARN` 并给出改法。
- 收件人电脑没有加载内嵌字体时，会落到替身：楷体或黑体。
- 文楷要更重，直接写 `'LXGW WenKai Lite Medium'`，且放在第一位；与西文混排时只能用常规字重。
- 两种字体都不写 `font-weight` 600 以上：没有对应字重，浏览器和 PowerPoint 会各自描粗。
- 两种字体都收全 GB2312 的 6763 个汉字；得意黑没有 `≥` 这类数学符号，用思源黑体写。
- 得意黑比方块字窄，但引擎按每字一个全宽估算，标题过长会先报越界，以质检为准。

---

## 6. 字体获取、无头截图渲染与 PPTX 嵌入 / 随包行为

### 6.1 一次拉取本地字体库

仓库不提交二进制字体文件（`.fonts/` 在 `.gitignore` 中），首次使用或在 CI 外本地运行前执行：

```bash
python3 scripts/fetch_fonts.py          # 下载 18 个固化 OFL 静态 TTF 并校验 SHA-256，同时写入 .fonts/OFL.txt
python3 scripts/fetch_fonts.py --check  # 离线校验完整性
```

- **幂等与离线安全**：已存在且 SHA-256 一致的文件会直接跳过；无网络环境运行 `fonts.py` / `snapshot.py` 不会报错，而是优雅降级。

### 6.2 无头 Chrome 截图（`snapshot.py`）

- 当 `.fonts/` 存在时，`snapshot.py` 自动调用 `fonts.py` 生成带单引号家族名与 `font-display: block` 的 `@font-face` CSS，通过 `file://` URL 注入临时 HTML 包装页（无需在操作系统安装字体、无需起本地 HTTP 服务），并对未加引号的含数字/空格字体名做自动容错归一化。
- 如需对比系统回退字体或强制关闭本地字体加载，传入 `--no-local-fonts`。

### 6.3 PPTX 导出后处理：嵌入（EMBED）与随包（BUNDLE）

只读渲染引擎 `vendor/ppt-master` 内置 Windows 安全字体回退表（`FONT_FALLBACK_WIN`），在导出 `.pptx` 时会把 `Noto Sans SC` / `Source Han Sans SC` 静默改写为 `Microsoft YaHei`，把 `Noto Serif SC` / `Source Han Serif SC` 静默改写为 `SimSun`。因此**必须在导出 `.pptx` 后执行 `fonts.py embed`**：

```bash
.venv/bin/python skill/youyang-ppt/scripts/fonts.py embed \
  work/<deck>/exports/<deck>.pptx \
  --deck work/<deck> \
  --bundle
```

执行后自动完成 4 件事（全部幂等，重复运行不会产生重复关系或重复字体文件）：

1. **名称回写**：将 `ppt/theme/theme*.xml` 及 `ppt/slides/slide*.xml` 中被引擎替换的 `Microsoft YaHei` / `SimSun` 等回写为 `style.json` 声明的真实家族名（`Noto Sans SC` / `Noto Serif SC` / `Inter` / `Source Serif 4`）。
2. **按页子集化 + W3C EOT 2.2 封装嵌入（EMBED）**：
   - 提取全 deck 幻灯片与备注中实际使用的全部字符，通过 `fontTools` 子集化（6 页双语 deck 仅增约 130–180 KB）。
   - 封装为 PowerPoint 要求的 **W3C EOT 2.2（`.fntdata`，`application/x-fontdata`，魔数 `0x504C`）**，写入 `ppt/fonts/fontN.fntdata`，更新 `presentation.xml.rels`、`[Content_Types].xml`、`<p:embeddedFontLst>` 及 `<p:presentation embedTrueTypeFonts="1" saveSubsetFonts="1">`。
   - 非 RIBBI 字重（`Medium 500`、`Semibold 600`、`Black 900`）按 Windows `nameID=1`（如 `Noto Sans SC Black`、`Inter Medium`）作为独立 `<p:embeddedFont>` 条目写入，满足 OOXML 4 槽位限制并与 `vendor/ppt-master/scripts/pptx_embedded_fonts.py` 完全兼容。
3. **随包兜底（`--bundle` / BUNDLE）**：
   - 额外在 `<deck_dir>/exports/fonts/` 下输出本 deck 用到的完整静态 `.ttf`、`OFL.txt` 与中文《`安装字体说明.md`》。
   - **适用场景**：Apple Keynote 完全忽略 PPTX 内嵌字体，必须先安装随包字体；PowerPoint 用户如需在导出后继续输入新汉字，也应安装随包字体避免新字回退。
4. **优雅降级**：若 `.fonts/` 缺失或为空，`fonts.py embed` 会打印 warning 并以状态 `skipped`、退出码 `0` 结束，绝不阻塞离线测试或 CI。
