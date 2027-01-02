# 开发说明

给想改代码、看原理或跑测试的人。只想用的话，看[首页](../README.md)就够了。

- **内容先行**：先确定每页一个观点，再做版式；不把长文硬塞进模板。
- **设计可追溯**：`brief.json` → `outline.md` → `style.json` → `storyboard.json` 是唯一设计源，页面与动画都从这些文件推导。
- **引擎只读**：读取文档、写入原生动画与导出 PowerPoint 交给固定版本的 ppt-master v6.11.0；`vendor/ppt-master/` 不修改、不新增、不删除。

Windows 上把命令里的 `.venv/bin/python` 换成 `.venv\Scripts\python.exe`。跑测试前另装 `pytest`（`uv pip install --python .venv pytest`），并先设 `$env:PYTHONUTF8 = "1"`。

---

## 架构

```text
用户输入（文档 / 网页 / 主题）
              │
              ▼
┌───────────────────── youyang-ppt（设计层）─────────────────────┐
│ ① ingest → ② brief → ③ outline ──[G1]                        │
│      → ④ style samples ──[G2] → ⑤ storyboard                 │
│      → ⑥ SVG 画页 → ⑥b 动画编译 + 浏览器预演 ──[G3]          │
│      → ⑦ pptx 导出 → ⑦b deck lint + 截图总览 ──[G4]          │
└───────────────┬───────────────────────────────┬────────────────┘
                │ 只通过文件交接                 │
                ▼                               ▼
      storyboard.json / SVG          animations.json
                │                               │
        ┌───────┴───────────────────────────────┴───────┐
        │ ppt-master v6.11.0（vendor，只读）             │
        │ SVG 技术质检 · 动画 OOXML · 原生 .pptx 导出    │
        └────────────────────────────────────────────────┘
```

**只读边界**：`vendor/ppt-master/` 是固定依赖。所有 deck 产物写到用户项目的
`work/<deck>/`；不要把预览、截图或缓存写进 vendor。

---

## 自检

```bash
.venv/bin/python skill/youyang-ppt/scripts/engine.py check-env
```

应当看到 Python 版本、引擎版本 `6.11.0`、`Attribution guard: OK`、Chrome 路径以及 `.fonts/` 本地字体数。
如果 Chrome 或 `.fonts/` 缺失，截图与字体嵌入会告警并优雅降级，不影响离线测试。

---

## 7 个阶段 + G1–G4

先设置路径变量：

```bash
export REPO_ROOT="/abs/path/to/youyang-ppt"
export SKILL_DIR="$REPO_ROOT/skill/youyang-ppt"
export PY="$REPO_ROOT/.venv/bin/python"
export DECK="$PWD/work/flowos-launch"
```

| 阶段 / 门 | 做什么 | 命令 | 关键产出 |
|---|---|---|---|
| 0 | 初始化 | `$PY "$SKILL_DIR/scripts/engine.py" init "$DECK" --format ppt169` | `sources/ svg_output/ notes/ exports/ validation/ preview/` |
| ① | 解析输入 | `$PY "$SKILL_DIR/scripts/engine.py" ingest "$DECK" ./input.md --no-images --json` | `sources/*.md` |
| ② | 访谈 | 写 `brief.json` 后运行 `$PY "$SKILL_DIR/scripts/validate.py" brief "$DECK/brief.json"` | `brief.json` |
| ③ / **G1** | 大纲与内容确认 | 写 `outline.md`；逐页审内容，用户确认后才可继续 | `outline.md` |
| ④ / **G2** | 旗舰风格选择 | `$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK"`（默认从 147 套旗舰选 3 套，每套 3 张样稿）<br>`$PY "$SKILL_DIR/scripts/style_samples.py" "$DECK" --presets editorial-magazine --select editorial-magazine` | `style_samples/index.html`、`style.json` |
| ⑤ | 分镜与画页规范 | `$PY "$SKILL_DIR/scripts/validate.py" storyboard "$DECK/storyboard.json"`<br>`$PY "$SKILL_DIR/scripts/engine.py" calibrate "$DECK"`<br>`$PY "$SKILL_DIR/scripts/engine.py" authoring-brief "$DECK"` | `storyboard.json`、`validation/typography_calibration.txt`、`authoring-prompt.md`（含风格 DNA + 范例 SVG + 字体栈 + 反模板清单） |
| ⑥ | 画页与技术质检 | 先打开匹配范例 PNG → 写 SVG → `$PY "$SKILL_DIR/scripts/engine.py" verify-alignment "$DECK" --json`<br>`$PY "$SKILL_DIR/scripts/engine.py" quality-check "$DECK" --stage final`<br>`$PY "$SKILL_DIR/scripts/engine.py" sync-notes "$DECK"` | `svg_output/*.svg`、`notes/*.md`、`validation/svg_quality_report.json` |
| ⑥b / **G3** | 动画编译与预演 | `$PY "$SKILL_DIR/scripts/motion_compile.py" "$DECK" --brief "$DECK/brief.json" --style "$DECK/style.json" --json`<br>`$PY "$SKILL_DIR/scripts/engine.py" validate-animations "$DECK"`<br>`$PY "$SKILL_DIR/scripts/preview_motion.py" "$DECK"` | `animations.json`、`preview/index.html` |
| ⑦ | 原生导出 + 字体嵌入 | `$PY "$SKILL_DIR/scripts/engine.py" export "$DECK" --with-notes [--bundle-fonts]` | `exports/*.pptx`（默认子集嵌入 OFL 字体；可选 `exports/fonts/`） |
| ⑦b / **G4** | 反模板质检与视觉评审 | `$PY "$SKILL_DIR/scripts/engine.py" g4-prepare "$DECK"`<br>审图填写 `scores.json` → `visual_review.py record` → `$PY "$SKILL_DIR/scripts/engine.py" g4-verify "$DECK"` | `validation/deck_lint.json`、`snapshots/`、`validation/review_packet/`、`validation/visual_review.{json,md}`、`qa-report.md` |

### 四道门

- **G1 内容**：页数、顺序、每页一句话、删改合并；用户确认后才写最终视觉参数。
- **G2 风格**：默认从 147 套旗舰风格中选 3 套并排对比（每套 封面 + 数据/KPI + 图文 3 张样稿）；确认后才定稿 `style.json`。
- **G3 页面与动画**：看真实 SVG、时间轴、Morph 补间；动画太花/太慢时改
  `storyboard.json` 或动态语言参数，不手改 `animations.json`。
- **看稿**：`engine.py review <deck>` 把样稿、选稿、动画和检查结果放进一个本地网页，意见一键复制成修改清单，不联网、不上传。
- **G4 终审**：`quality-check`、`deck_lint` 0 error（审美 warning 须修复或写入 `qa-report.md` 说明）；本地字体截图 → `visual_review.py` 8 维评审 PASS（单页 ≥ 4.0、单项 ≥ 3、整套 ≥ 4.2；最多自动返工 2 轮）；`attribution_guard.py` 退出 0；用户确认。

---

## 旗舰风格、开源字体与视觉评审闭环（M9）

### 147 套旗舰风格 DNA（`tier: "flagship"`）

G2 默认从以下 147 套具备完整设计立场（1280×720 网格、5 角色字阶、5 条构图母题、明确禁用清单与图像方向）的旗舰风格中选择（原有 8 套预设保留为 `tier: "legacy"` 兼容）：

| ID | 名称 | 核心设计 DNA | 开源字体配对（OFL-1.1） | 动态语言 |
|---|---|---|---|---|
| `keynote-apple` | 苹果发布会式 | 浅银灰画廊、48–62% 留白、一页一事、零卡片零边框 | `Inter Display` + `Noto Sans SC` | `apple` |
| `editorial-magazine` | 杂志编辑风 | 暖棉纸底、衬线大标题、8+4/5+7 不对称分栏、1px 印刷细线 | `Source Serif 4` / `Noto Serif SC` + `Noto Sans SC` | `claude` |
| `swiss-data` | 瑞士极简 / 数据新闻 | 严格 12 栏左对齐、黑白+信号红、`rx=0`、直接标注图表与三线表 | `Inter` (`tabular-nums`) + `Noto Sans SC` | `material` |
| `cn-launch-stage` | 国内大厂发布会 | 深邃曜石舞台、中心大字报、136px 巨数字、受控极光青光效与 3D 透明抠图 | `Noto Sans SC` Heavy + `Inter Display` | `apple` |
| `ink-space` | 东方留白 | 纸色大留白、右侧竖排标题（导出为可编辑的竖排文本框）、浓淡墨、一枚朱印 | `LXGW WenKai Lite` + `Source Serif 4` | `claude` |
| `woodcut` | 木刻版画 | 大块实黑里用刀痕刻出光，每页只有一处朱红 | `Noto Serif SC` 黑体字重 + `Inter` / `Noto Sans SC` | `claude` |
| `clear-manual` | 清晰手册 | 同一件东西拆开、标名、量尺寸，橙色只给该动的那一块 | `Inter` / `Noto Sans SC` | `material` |
| `papercut` | 剪纸拼贴 | 手剪的大色块，从封面缺一块讲到结尾补上 | `Noto Sans SC` 900 | `material` |
| `art-deco` | 装饰艺术 | 三十年代戏院：对称、台阶和一束光，标题就是招牌 | `Source Serif 4` + 思源宋体 900 | `apple` |
| `bauhaus` | 包豪斯几何 | 圆、方、三角各有一个意思，靠滚动、阻挡、切开讲关系 | `Inter` + 思源黑体 900 | `material` |
| `qinglv` | 青绿长卷 | 石青石绿的重彩山水，山高就是数值，一条水贯穿整套 | `Source Serif 4` + 思源宋体 900 | `claude` |
| `metro` | 线路图 | 一件事画成一张线路图：线是责任线，换乘是交接，线长就是时间 | `Inter` + 思源黑体 900 | `material` |
| `pixel` | 像素游戏 | 把一件事画成一关横版闯关：坑有几格、砖有几块都按数字来 | `Inter` + 思源黑体 900 | `material` |
| `glass` | 彩窗 | 整页是一扇铅条窗：玻璃露出来的面积就是份额，灰的还没做到，琥珀是重点 | `Inter` + 思源黑体 900 | `material` |
| `comic` | 漫画分镜 | 把一件事画成一页分镜：格子的大小就是时间，格与格之间的空白就是停顿 | `Inter` + 思源黑体 900 | `material` |
| `stitch` | 十字绣 | 问题是布上的洞，改进是补上去的补丁：一针就是一次，数得出来 | 思源宋体 900 + 霞鹜文楷 | `material` |
| `botanic` | 植物图谱 | 整套是一株植物标本：根是原因，枯叶是流失，红果是结果；叶子可以数，枝长可以量 | `Source Serif 4` + 思源宋体 900，正文霞鹜文楷 | `material` |
| `hanzi` | 汉字造像 | 字就是画面：一个“人”字是一个人，标题住在笔画的空处 | Inter + 思源黑体 900 | `apple` |
| `colossus` | 一物巨像 | 一份只讲一件东西，大到一页装不下；字和数住在它里面，切开、剖开、剩一角都是同一件 | Source Serif 4 + 思源宋体 900 | `apple` |
| `ribbon` | 折带 | 一条折纸带从第一页折到最后一页：长度就是时间或钱，每道折是一次转变，橙色只给唯一的重点 | `Inter` + 思源黑体 900 | `material` |
| `linefield` | 线场 | 满页平行细线，平的地方没事，弯起来就是事情：拱多高、抖多大就是数值，字住在线让开的空处 | `Source Serif 4` + 思源宋体 900 | `apple` |
| `typescale` | 字号 | 整页只有字：字号就是数值，最大的压住页顶，最小的要凑近看，全部能直接改字 | `Inter` + 思源黑体 900 | `apple` |
| `figureground` | 图底 | 只有薄荷和墨绿两块颜色，一条交界线两边各是一样东西；深色占多少面积，数字就是多少 | `Inter` + 思源黑体 900 | `material` |
| `longshadow` | 长影 | 小东西拖出又长又大的影子：影子的形状是它的将来，影子的长度就是数值，薄荷绿只给将来、重点或缺口 | 得意黑 + 思源黑体 | `apple` |
| `modular` | 拼格 | 一张大方格上只用方块、四分之一圆和三角拼出一切：一格就是一份，橙色只给唯一的那一块 | `Inter` + 思源黑体 900 | `material` |
| `strata` | 地层 | 整页是地面以下的剖面：越往下越早，层厚和井深就是数值，青绿一页只有一处 | 思源宋体 900 | `material` |
| `balance` | 悬挂 | 所有东西挂在杆上，圆多大就多重，杆平不平是算出来的 | Inter + 思源黑体 900 | `material` |
| `slip` | 错位 | 一件东西横着切成几条推开，推多远就是差多少，改好以后合上 | Inter + 思源黑体 900 | `material` |
| `taper` | 宽流 | 一条很宽的河流过整页，河宽就是数值，少掉的拐弯流走，字漂在河面上 | Inter + 思源黑体 900 | `material` |
| `paperlight` | 纸雕光影 | 一层层彩纸往里挖，每层有真实的纸影，最深处亮着一盏灯；挖掉多大就是有多少 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `material` |
| `guilloche` | 钞纹细刻 | 像老证券那样全靠细线：团花、织带、刻线实物；一根线是一个单位，线织得越密说明攒得越多 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `starchart` | 星图 | 深夜蓝纸上的手绘老星图：一颗星是一个，线是关系，月亮亮着的面积就是比例 | Source Serif 4 + 思源宋体 700，说明 Inter + 思源黑体 | `claude` |
| `porcelain` | 青花 | 白釉上的蓝：花纹绕着盘、瓶、碗走，一圈花纹的高度就是数，红色只给补过的地方 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `cutaway` | 剖面楼 | 把一栋楼切开：一间房是一件事，房间面积就是占比，亮灯的是重点 | Inter + 思源黑体 900 | `material` |
| `nacre` | 螺钿漆器 | 黑漆底上贴贝壳：一片是一个，磨到哪里亮到哪里，金色只给要强调的 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `surge` | 海浪 | 分色套印的海：浪多高数就多大，船吃多深担子就多重，红色只给船和最要紧的数 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `marble` | 湖染纸 | 老书的湖染封面：颜色有多少数就有多大，花纹越整齐事情理得越顺 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `tenon` | 榫卯 | 拆开的木构：一个部件是一个角色，木头多长数就多大，朱红只涂接口 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `puppet` | 皮影 | 一台皮影戏：一个皮影是一个角色，身量多高数就多大，灯亮了颜色才出来 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `cyanotype` | 蓝晒 | 一张晒出来的蓝图：压过的地方留白，晒得越久蓝得越深，只有蓝和白 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `caisson` | 藻井 | 一口往里收的藻井：里面的方正好是外面的一半大，正中那朵花就是结论 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `garden` | 园林 | 白墙上的门洞：门开多大数就多大，门套着门就是一步步走进去 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `movement` | 机芯 | 揭开后盖的机芯：一个齿是一个单位，轮带着轮，快几倍由齿数算出来 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `neon` | 霓虹 | 夜里的霓虹招牌：亮着的灯管多长数就多大，没做到的是灰玻璃管，一根管走完一整夜 | 标题得意黑，数字与说明 Inter + 思源黑体 | `claude` |
| `bamboo` | 竹编 | 正在编的竹器：一根篾是一个，一圈是一个，青的是新编的 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `flock` | 鸟群 | 傍晚的大天空：画一只就是一只，群有多大数就有多大，雁阵、电线上的燕子都数得出来 | Inter + 思源黑体 900，说明 Inter + 思源黑体 | `claude` |
| `still` | 静物 | 一张桌子、几件陶器、一束侧光：东西多高数就多大，影子多长就是几点钟 | Source Serif 4 + 思源宋体 900，说明 Inter + 思源黑体 | `claude` |
| `pool` | 泳池 | 正午的泳池：指尖停在几米数就是几，一个浮标是一个，游过的水是皱的 | Inter + 思源黑体 900，说明 500–700 | `claude` |
| `alpine` | 雪山 | 老式旅行海报里的雪山：山多高数就多大，缆车停在哪就是走到哪，一棵树是一个 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `cake` | 蛋糕 | 台子上的一个蛋糕：切下几成就是几成，一层多厚数就多大，一根蜡烛是一个 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `matchstick` | 火柴 | 黑暗里的火柴：烧掉多长就是用了多少，火苗多高数就多大，一根火柴是一个 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `terrace` | 梯田 | 一层一层的梯田：一块田是一个，一级多高数就多大，水面多宽就是还剩多少 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `fan` | 折扇 | 一把慢慢打开的折扇：打开多大数就多大，一折是一份，图案顺着折痕拐弯 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `deepsea` | 深海 | 从海面一层层暗到海底：挂多深数就多大，一条鱼是一个，灯照到的才看得见 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `bookshelf` | 书架 | 一架彩色书脊的旧书：一本是一本，多高多厚就是多少，空着的一格就是还差的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `umbrella` | 雨伞 | 从楼上往下看一条下雨的街：一把伞是一个人，伞面分几份就是占多少，雨量筒里水多高数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `chess` | 棋局 | 日落时的国际象棋棋盘：一格是一个，棋子走多远数就多大，一枚子是一个角色 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `stamp` | 邮票 | 航空信封和一枚枚邮票：一枚是一件事，盖了戳就是办完了，一条邮票有多长数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `kite` | 风筝 | 山坡上放风筝：飞多高数就多大，一只小风筝是一个，线始终在手里 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `vinyl` | 唱片 | 七十年代的唱片行：一圈是一首，唱针停在哪就放到哪，一摞多高数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `flapboard` | 翻牌屏 | 车站的翻牌屏：一字一牌，一行是一班车，亮多长数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `tangram` | 七巧板 | 同样七块木板拼成不同的样子：切多大就占多少，块数不变，换个拼法 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `harbor` | 港口 | 集装箱码头：一箱是一单，一摞多高数就多大，船一站一站地开 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `lantern` | 灯笼 | 老街夜灯：一盏灯是一家，一串多长数就多大，灭了的灯留在那里 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `flask` | 烧瓶 | 实验台：液面多高数就多大，一支试管是一个，管子连着的就是步骤 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `steamer` | 蒸笼 | 早茶桌：一笼是一份，一摞多高数就多大，冒热气的才是做好的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `cabinet` | 药柜 | 百子柜：一格是一个，拉开的就是要讲的，一罐多满数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `piano` | 钢琴 | 一架三角钢琴：一个键是一个，红的是按下的，弦多长数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `honeycomb` | 蜂巢 | 一框从蜂箱里提出来的巢脾：一格是一个，封了盖的是完结，空格是还差的，蜜多高数就多大 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `ferris` | 摩天轮 | 傍晚的一座摩天轮：一个座舱是一个，转过多少角度就是走了多少，转满一圈是一个周期 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `gacha` | 扭蛋机 | 一台扭蛋机：一颗扭蛋是一个，罐里剩多少就是还有多少，颜色的比例就是占的份 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `domino` | 多米诺 | 一列骨牌：第几张就有几点，谁碰倒谁就是因果，朱红的一张最关键 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `billiards` | 台球 | 灯下的一张台球桌：一颗球是一件事，走多远数就多大，进袋就是办成 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `lighthouse` | 灯塔 | 黄昏海边的一座灯塔：光扫过多大角就是覆盖多少，光多长数就多大，一条船是一个 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `zipper` | 拉链 | 一条缝在牛仔布上的拉链：一对牙是一个，拉头停在第几对就合上了几个，敞着的地方露出珊瑚红里衬 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `pencil` | 铅笔 | 灰白纸上的几支铅笔：剩多长就是还剩多少，用掉一成，刨花转一圈，灰线描的是原来的长度 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `sushi` | 回转寿司 | 墨绿台面上一条回转寿司带：一碟是一个，拿走的地方留一个圈，空碟叠在旁边 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `hourglass` | 沙漏 | 陶粉色墙前一只木架沙漏：一层沙是一份时间，每层一样多，上面剩几层就是还剩几份 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `archery` | 射箭 | 草地上一只草编箭靶：一支箭是一次，离靶心几环就是偏了多少，脱靶的落在草里 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `balloon` | 热气球 | 清晨麦田上一只条纹热气球：扔掉一袋沙，就升高一节；篮上挂几袋，就是还剩几件 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `blocktower` | 叠叠木 | 砖红的墙前一座木块塔：抽掉几根，塔上就空几处，抽出来的摆在旁边 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `dolls` | 套娃 | 粉墙前一套木头套娃：打开一只，里面还有一只，问到打不开为止 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `knit` | 毛线 | 芥末黄底上一片织到一半的毛衣：漏了一针，往下拆几行再补 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `parking` | 停车场 | 柏油地上一片从正上方看的停车场：停满了，就先开走一辆 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `ice` | 冰棍 | 淡紫墙前一根三色冰棍：放着不管就一层层化掉 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `toothpaste` | 牙膏 | 薄荷绿瓷砖墙前一支从尾巴卷起来的牙膏：觉得没了，再挤一挤还有 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `abacus` | 算盘 | 深绿绒面上一把能读数的算盘：拨出来的珠子就是那个数 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `bowling` | 保龄球 | 深蓝幕布前的一条木球道：倒了的瓶是办完的，站着的是没办的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `laundry` | 晾衣绳 | 浅蓝天空下的一根晾衣绳：滴水的还没好，干了的先收回来 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `suitcase` | 行李箱 | 杏橙底上一只摊开的行李箱：装得下的摆整齐，装不下的留在外面 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `eggs` | 鸡蛋 | 蛋黄色底上一盒鸡蛋，十二个里先孵出来一只小鸡 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `elevator` | 电梯 | 酒红大堂里一部老式黄铜电梯：指针停在几，就是走到了第几步 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `jigsaw` | 拼图 | 钴蓝桌面上一幅快拼完的画：空着几块，就是还差几件 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `train` | 小火车 | 奶油色黄昏里一列小货车：挂上的才算数，没挂上的那节还在后面 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `bucket` | 木桶 | 青绿底上一只有短板的木桶：水面有多高，看最短的那块 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `keys` | 钥匙 | 正红底上一把打开的金色挂锁：插着的那把对了，别的都试过 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `plug` | 插线板 | 深紫底上一块插线板连着一盏台灯：插头插上，那一头才亮 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `giraffe` | 长颈鹿 | 粉底上一只长颈鹿站在尺子旁边：半年长高了一截，刻度上读得出来 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `snowball` | 雪球 | 浅蓝天色下一只企鹅推着雪球下坡：越滚越大，身后的沟越来越宽 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `piggy` | 存钱罐 | 薄荷绿底上一只粉色存钱罐：肚子上开一扇窗，攒了几成看得见 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `lights` | 红绿灯 | 傍晚的路口立着一组红绿灯：绿的先走，红的排队等 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `octopus` | 章鱼 | 青蓝的海底一只珊瑚色章鱼：八只手，一手一件事 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `magnet` | 磁铁 | 明黄底上一块红色马蹄形磁铁：还没碰到，回形针就自己飞过来了 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `snail` | 蜗牛 | 浅紫底上一只蜗牛沿着树枝往前爬：身后亮着的，就是走完的那一段 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `chameleon` | 变色龙 | 奶油底上几条大色块，一只变色龙站到哪块，身上就是哪块的颜色 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `ants` | 蚂蚁 | 暖橙底上一队蚂蚁，各举一小块碎饼干，合起来抬走一整块 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `owl` | 猫头鹰 | 墨绿的夜里一轮大月亮，房子都黑着灯，一只猫头鹰睁着眼 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `coffee` | 手冲咖啡 | 深咖啡底上一把手冲壶慢慢倒水，滤过滤纸，一滴滴落进玻璃壶 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `kangaroo` | 袋鼠 | 草绿底上一只袋鼠跳在半空，身后几道弧线，一道比一道长 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `parachute` | 降落伞 | 珊瑚粉底上一顶蓝黄白的降落伞，挂着木箱慢慢落向靶心 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `torn` | 撕海报 | 明黄海报被横着撕开，毛边露出白色纸芯，底下是另一张表情 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `opart` | 视幻 | 黑白格子铺满一页，被盯住的那一格鼓成一颗纯蓝的球 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `thermal` | 热成像 | 深紫的冷墙上两只还热着的手印，颜色一圈圈从紫到黄 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `pointillist` | 点彩 | 一页海、落日和红帆船，全是互不相叠的纯色圆点拼出来的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `scanner` | 安检机 | 一只箱子过安检机，里面的伞、水瓶、钥匙叠在一起也看得清 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `receipt` | 小票 | 翠绿台面上一张长长的收银小票，标题就是票面上最大的两行 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `lightroom` | 光室 | 一间空屋，墙上开一个口子，进来的光把整面墙染成桃色和玫红 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `constructivist` | 构成 | 一根红楔从中间打进斜放的黑块，把它劈成两半 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `memphis` | 孟菲斯 | 一块歪着的黄桌板，被五条花纹各不相同的腿稳稳顶住 | 得意黑 400 + Inter，说明思源黑体 700 | `claude` |
| `dotlink` | 连线画 | 六十二个带号码的点，刚连到一半，已经看得出是头大象 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `maze` | 迷宫 | 一座圆形的真迷宫，一条红线拐了一百多道弯，走到了正中间 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `origami` | 折纸 | 一张还带着折痕的方纸上，停着一只红色纸鹤 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `impossible` | 矛盾空间 | 一个看着结实、其实搭不起来的大三角，三根梁上写着快、好、省 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `kaleido` | 万花筒 | 深紫底上一朵二十四瓣的大花从页底开上来，碎片还是那一把 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `popups` | 老电脑弹窗 | 老电脑桌面上三十六个窗口一路弹下来，标题就写在最前面那个窗口里 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `doubleexp` | 双重曝光 | 一个人的侧脸里装着他走过的山和落日，头顶长着一排松树 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `clippings` | 剪报拼字 | 大红墙上，标题是一个字一个字剪下来、歪着贴上去的 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `exploded` | 爆炸图 | 一个汉堡沿着一根斜轴拆成六层，每一层都飘在自己的位置上 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `blackout` | 涂黑 | 一整页字被粗黑笔涂掉九成，没涂的几个大字连起来是一句话 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `clueboard` | 线索墙 | 软木墙上钉着照片和纸条，几根红线全拉到同一张黄卡上 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `tarot` | 塔罗牌 | 一叠深蓝的牌里翻开一张，是一个有脸的太阳 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `scratch` | 刮画 | 黑蜡底下是彩虹，一笔一笔刮出一头狮子 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `pipes` | 水管 | 满墙粗水管拐来拐去，只有一节接口在漏水 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `amphora` | 希腊陶瓶 | 陶土色的瓶身上，黑彩的长跑手一个跟着一个绕圈跑 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `opera` | 脸谱 | 一张脸画成两半，一半红一半蓝，像站在两边看同一件事 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `treering` | 年轮 | 一截老树的横切面，宽的是好年，窄的是旱年，都留在里面 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `coaster` | 过山车 | 一车人举着手冲过最高点，轨道就是这一年的曲线 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `butterflies` | 蝴蝶标本 | 木盒里钉着六只颜色不同的蝴蝶，一种一个样 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `rocket` | 火箭 | 甩掉两级空壳，最上面那一级才飞得出去 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `disco` | 迪斯科球 | 一束光打在镜面球上，每块小镜子都亮 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `zengarden` | 枯山水 | 一地耙好的沙，只放几块石头，空着的也是安排好的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `radarscope` | 雷达 | 绿光在圆屏上扫一圈，离得最近的那个亮成橙色 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `blackboard` | 黑板 | 粉笔在黑板上画一遍，边画边就讲明白了 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `stickies` | 便利贴 | 一人写一张，几十张便签贴成一颗心，还空着一格 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `fossil` | 恐龙骨架 | 展厅里一副骨架，是一块一块拼回原样的 | Source Serif 4 + 思源宋体 900，说明思源宋体 700 | `claude` |
| `mahjong` | 麻将 | 一副牌齐了十几张，就差手里这一张 | Inter + 思源黑体 900，说明思源黑体 700 | `claude` |
| `riso-duotone` | 孔版双色 | 米色纸上蓝、珊瑚两种油墨，叠印出的深色就是重点；网点、大块几何形 | `Smiley Sans`（得意黑）+ `Inter` / `Noto Sans SC` | `material` |

`engine.py authoring-brief` 会自动把所选风格的完整 DNA 文档、角色精确单引号 `font-family` 栈、对应 `archetype` 范例页（`references/exemplars/<style_id>/<archetype>.{svg,png,md}`）以及反模板清单注入 `authoring-prompt.md`。

### 开源字体拉取、截图加载与 PPTX 嵌入

- **一次拉取**：`python3 scripts/fetch_fonts.py` 按 `fonts.lock.json` 下载并校验 18 个静态 TrueType (`.ttf`, `glyf`) 字体至 `.fonts/`（`.gitignore` 忽略，不提交入 Git）；`--check` 可离线核验。
- **无头截图加载**：`snapshot.py` 自动扫描 `.fonts/` 向临时 HTML 注入 `@font-face`（`file://`），无需操作系统安装字体；对含数字/空格的字体名（如 `'Source Serif 4'`）强制单引号包裹防止 Chromium 静默丢弃。
- **PPTX 默认嵌入与随包**：`engine.py export` 导出后默认调用 `fonts.embed_pptx()`，自动回写只读引擎替换掉的 `Microsoft YaHei` / `SimSun` 主题与页面字体，并按全 deck 实际字符子集化封装为 W3C EOT 2.2（`.fntdata`）内嵌进 `.pptx`（传 `--no-embed-fonts` 跳过；Keynote 或深度中文编辑场景传 `--bundle-fonts` 额外输出 `exports/fonts/` 含完整 TTF + `OFL.txt` + `安装字体说明.md`）。`.fonts/` 缺失时优雅跳过不报错。

### 8 维视觉评审闭环（`visual_review.py`）

1. 运行 `engine.py g4-prepare "$DECK"`（依次执行 Layer 1 → `deck_lint.py` → `snapshot.py` → `visual_review.py packet`），在 `validation/review_packet/` 生成逐页“当前页 | 参考范例”并排对比图、25% 远看缩略图条和 `scores_template.json`。
2. 具视觉能力的 Agent 按 `references/visual-review.md` 的 8 维锚点（焦点/层级、留白、网格对齐、字体经营、色彩克制、图像质量与融合、风格一致性、远看可读性）与反注水硬规则（可见证据、高分自证、范例上限、SaaS/Programmer Art 封顶）填写 `scores.json`。
3. 执行 `visual_review.py record` 与 `visual_review.py check`（或 `engine.py g4-verify`）：需同时满足 **每页均分 ≥ 4.0、任意单维 ≥ 3、整套均分 ≥ 4.2** 方可放行；否则按 `owning_layer`（`outline` / `storyboard` / `style` / `authoring` / `image`）最多自动返工 2 轮，再交用户终审。

> `brief.delivery.software` 不是 `PowerPoint...` 时，Morph 会自动降级为所选动态
> 语言的 fade，并在编译 warnings 中记录。这是预期行为，不是导出失败。

---

## 目录结构

```text
youyang-ppt/
├── skill/youyang-ppt/                 # 可软链到 ~/.claude/skills/
│   ├── SKILL.md                         # 主流程：阶段、审核关、按需加载表
│   ├── schemas/                         # brief/style/storyboard/motion 契约
│   ├── scripts/
│   │   ├── engine.py                    # 只读桥接 ppt-master、DNA/范例注入、字体嵌入与 G4 门禁
│   │   ├── validate.py                  # JSON Schema + 语义校验
│   │   ├── style_samples.py             # G2 旗舰/兼容样稿 + 对比页
│   │   ├── fonts.py                     # 本地 OFL 字体解析、@font-face CSS、EOT 2.2 嵌入与随包
│   │   ├── image_pipeline.py            # 本地生图网关 + 2 候选择优 + 安全区/M8 透明抠图
│   │   ├── motion_compile.py            # 分镜 + 动态语言 → animations.json
│   │   ├── preview_motion.py            # G3 真实 SVG 动画预演
│   │   ├── deck_lint.py                 # 基础纪律 + 10 项反模板审美规则
│   │   ├── snapshot.py                  # 1280×720 本地字体截图 + 触点表
│   │   └── visual_review.py             # G4 8 维视觉评审闭环（packet / record / check）
│   ├── references/
│   │   ├── interview.md
│   │   ├── narrative-patterns.md
│   │   ├── archetypes.md
│   │   ├── typography.md                # 5 角色字阶与中文精细排版规范
│   │   ├── design-rules.md
│   │   ├── qa-checklist.md
│   │   ├── visual-review.md             # 8 维锚点与反打分膨胀规则
│   │   ├── motion/{apple,material,claude}.json
│   │   ├── styles/*.md                  # 147 套旗舰风格 DNA 文档
│   │   ├── style-presets/*.json         # 147 套旗舰 + 8 套 legacy 预设
│   │   └── exemplars/<style>/<arch>.*   # 旗舰风格参考范例库（SVG/PNG/MD）
│   └── ...
├── scripts/
│   ├── fetch_vendor.py                  # 拉取与校验只读引擎
│   └── fetch_fonts.py                   # 拉取与校验 18 个本地 OFL 静态 TTF
├── fonts.lock.json                      # 开源字体锁定与 SHA-256 清单
├── vendor/ppt-master/                   # v6.11.0，只读，禁止修改
├── samples/
│   ├── product-launch/                  # 样例 1：纯文字 → swiss-minimal + apple（6 页）
│   ├── web-article/                     # 样例 2：网页 HTML → warm-editorial + claude + AI 配图（4 页）
│   ├── pdf-report/                      # 样例 3：PDF 报告 → dark-tech + material + AI 配图（4 页）
│   ├── flowos-stage/                    # 旗舰样例：发布会文稿 → cn-launch-stage + apple（8 页）
│   └── async-essay/                     # 旗舰样例：文章 → editorial-magazine + claude + AI 摄影（8 页）
├── tests/                               # 单元测试 + 全链路集成测试
├── docs/
│   ├── blueprint.md
│   ├── implementation-design.md
│   └── m0-m6-execution-plan.md
├── .env.example                         # M7 本地生图网关模板（默认未启用）
└── pyproject.toml
```

一份 deck 的运行时产物：

```text
work/<deck>/
├── brief.json
├── outline.md
├── style.json
├── storyboard.json
├── authoring-prompt.md
├── animations.json
├── svg_output/*.svg
├── notes/*.md
├── exports/*.pptx
├── review/index.html              # engine.py review：看稿、对比、写意见并复制修改清单
├── preview/index.html
├── snapshots/contact_sheet.png
├── validation/deck_lint.json
└── qa-report.md
```

---

## 参考样例（3 份端到端矩阵）

仓库内置 3 份覆盖不同输入源、风格与动态语言的端到端参考样例：

| 样例目录 | 输入源 | 风格预设 | 动态语言 | AI 配图 | 页数 |
|---|---|---|---|---|---|
| `samples/product-launch/` | 纯文本 (`input-doc.md`) | `swiss-minimal` | `apple` | 无（纯矢量/数据图） | 6 |
| `samples/web-article/` | 网页 HTML (`input-article.html`) | `warm-editorial` | `claude` | `desk-notebook.png`（3:4） | 4 |
| `samples/pdf-report/` | PDF 报告 (`input-report.pdf`) | `dark-tech` | `material` | `edge-chip.png`（16:9） | 4 |

另有 2 份**旗舰风格样例**，由只读 `SKILL.md` 的冷启动 Agent 产出，经 M11 审美收尾返工后作为质量基准（`deck_lint` 必须 0 错误 0 警告，视觉评审结果见各自 `validation/visual_review.md`，总览图见 `snapshots/contact_sheet.png`）：

| 样例目录 | 输入源 | 风格 | 动态语言 | 配图 | 页数 |
|---|---|---|---|---|---|
| `samples/flowos-stage/` | 发布会文稿 (`input-doc.md`) | `cn-launch-stage` | `apple` | 3D 主视觉与抠图（内嵌于 SVG） | 8 |
| `samples/async-essay/` | 文章 (`input-article.md`) | `editorial-magazine` | `claude` | 编辑摄影（内嵌于 SVG） | 8 |

上面 3 份旧样例使用 `tier: legacy` 预设，保留为集成测试输入。

最小回归命令：

```bash
.venv/bin/pytest -v tests/test_integration_pipeline.py
```

---

## 测试与验收

运行全部测试：

```bash
.venv/bin/pytest -v
```

运行引擎完整性检查：

```bash
.venv/bin/python vendor/ppt-master/scripts/attribution_guard.py
```

**通过标准**：

- 全部测试通过，0 failure；
- 集成测试完整跑通 Stage 0 → ⑦b，并检查 `.pptx` 内部 OOXML；
- `deck_lint` 与 SVG `quality-check` 均为 0 error / 0 warning；
- 6 张快照均为 `(1280, 720)`，触点表存在；
- `attribution_guard.py` 退出码为 `0`。

集成测试会真实调用无头 Chrome，因此本机需要可用的 Chrome/Chromium。

---

## M0–M7 里程碑

| 里程碑 | 内容 | 状态 |
|---|---|---|
| M0 | ppt-master 试跑：Quick 路线、动画配置、Morph、原生导出 | ✅ 完成 |
| M1 | 骨架：vendor 固定版本、uv 环境、`engine.py`、schemas、`SKILL.md` | ✅ 完成 |
| M2 | 内容链路：访谈、叙事模式、大纲、G1 | ✅ 完成 |
| M3 | 风格：8 个预设、G2 三份样稿与并排对比 | ✅ 完成 |
| M4 | 分镜与画页：版式原型、storyboard、SVG 对齐 | ✅ 完成 |
| M5 | 动态语言：apple / material / claude、编译、G3 预演 | ✅ 完成 |
| M6 | 质量闭环：deck lint、截图触点表、G4、全链路集成测试 | ✅ 完成 |
| M7 | 本地生图网关 + 3 份 AI 插图端到端样例 + 集成测试（待用户 PowerPoint 365 真机播放确认） | ✅ 实现完成 |

### 本地生图管线（`image_pipeline.py`）

`.env.example` 已提供本地 OpenAI 兼容生图网关模板（默认 `http://localhost:8000/v1` + `gpt-image-2` + 2 候选择优）。常用命令：

```bash
.venv/bin/python skill/youyang-ppt/scripts/image_pipeline.py plan "$DECK" --json
.venv/bin/python skill/youyang-ppt/scripts/image_pipeline.py generate "$DECK" --candidates 2 --json
.venv/bin/python skill/youyang-ppt/scripts/image_pipeline.py select "$DECK" --choice <id>=<1|2> --update-storyboard --json
```

`vendor/ppt-master/` 继续保持未修改的只读依赖。

---

## 常见问题

**`export` 报 `requires a passing final SVG quality report`**

先运行 `engine.py quality-check "$DECK" --stage final`。只要 `svg_output/` 改过，
质量报告就会失效；重新质检后再导出。

**截图阶段找不到 Chrome**

安装 Chrome/Chromium，或设置 `CHROME_BIN` 指向可执行文件。没有浏览器时 G4 不能
完成“看图”这一层。

**Keynote / WPS 里没有平滑切换（Morph）**

这是设计预期。编译器只对 `PowerPoint...` 交付保留 Morph，其余软件自动降级为 fade。

**软链后引擎找不到 `vendor/ppt-master`**

确认软链指向仓库内的 `skill/youyang-ppt`，而不是只复制出来的子目录；也可以设置
`PPT_MASTER_DIR=/abs/path/to/youyang-ppt/vendor/ppt-master`。

**可以修改 `vendor/ppt-master` 吗？**

不可以。发现问题时改 `storyboard.json`、SVG 或 youyang-ppt 脚本；vendor 升级通过
替换固定版本完成，任何改动都会触发 attribution guard。
