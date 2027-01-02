# 示意图工具箱（`scripts/diagram_kit.py`）

位置、连线、箭头和断行由脚本计算。你只决定三件事：画哪种关系、突出哪个节点、标题说什么。

## 1. 用法

```bash
DK="$SKILL_DIR/scripts/diagram_kit.py"
$PY "$DK" render "$DECK/diagrams/03_launch.json" --style "$DECK/style.json" \
    --into "$DECK/svg_output/03_launch.svg"      # 写入页面；同 id 的旧图会被替换
```

改内容后重跑 `render`，不要改生成的 SVG。文字放不下、节点挤在一起、连线穿过文字时会报错并说明改法。

## 2. 数据格式

```json
{
  "type": "process",
  "id": "launch-diagram",
  "box": [64, 192, 1152, 392],
  "focus": "门店试点",
  "nodes": [
    {"name": "需求调研", "note": "访谈店长和老顾客"},
    {"name": "门店试点", "note": "先开两座城市"},
    {"name": "全国推广"}
  ]
}
```

- `id`：只能是 `diagram` 或以 `-diagram` 结尾，并与分镜 `motion.units[].id` 一致。
- `box`：`[x, y, 宽, 高]`，整张图连同文字都在框内。
- `nodes`：3–6 个，`name` 不能重名，`note` 可省。节点更多时拆页或合并。
- `focus`：证明页面标题的那一个节点，只有它用强调色。

## 3. 选哪种图

| 类型 | 表达的关系 | 另外要写的字段 |
|---|---|---|
| `process` 流程 | 有先后，走完为止 | — |
| `cycle` 循环 | 最后一步回到第一步 | `center`（可选，环中央的名字） |
| `hierarchy` 层级 | 总分、归因，最多 3 层 | `root`；节点用 `parent` 指明上级，不写就直属 `root` |
| `hub` 中心辐射 | 多个来源与一个中心 | `center`；`flow`：`in` 汇入、`out` 发出、不写则不画箭头 |
| `quadrant` 2×2 定位 | 按两个标准取舍 | `x_axis` / `y_axis` 各写 `[低, 高]`；节点 `x` / `y` 取 0–1；`quadrants` 依次为左上、右上、左下、右下的名字 |
| `before-after` 前后变化 | 同一件事，前后不同 | `before` / `after` 栏名；节点各写 `before` / `after` |

- 最后一步不通向第一步，就不要画成循环。
- 没有先后关系的并列要点不要画成流程，用列表或表格。
- `quadrant` 的位置只表示相对判断。材料没给依据时，在页面上注明「示意」。
- 层级图最下一层超过 5 项时去掉说明。

## 4. 风格与动画

- 节点样式跟随 `style.json`：keynote-apple 圆形、editorial-magazine 衬线数字、swiss-data 方块、cn-launch-stage 描边圆、ink-space 墨色圆点、riso-duotone 淡蓝圆（重点为叠印深色）、woodcut 方块（重点为朱红）、clear-manual 圆形编号（重点为橙）、papercut 墨蓝方块、art-deco 居中方块（重点为金）、bauhaus 黑色圆（重点为红）、qinglv 圆形（重点为石青）、metro 白心圆环配粗连线（重点为红）、pixel 方块（重点为红）、glass 方块配粗连线（重点为琥珀）、comic 方块（重点为洋红，粗连线）、stitch 藏蓝方块（重点为砖红）、botanic 圆点配细枝线、hanzi 墨色方块（重点为深红）、colossus 圆形标记（重点为黄）、ribbon 方块（重点为橙）、linefield 方块（重点为砖红）、typescale 方块（重点为黄）、figureground 方块（重点为朱红）、longshadow 圆点（重点为薄荷绿）、modular 方块（重点为橙）、strata 圆点（重点为青绿）、balance 圆点（重点为正红）、slip 方点（重点为橙红）、taper 圆点（重点为珊瑚）、paperlight 砖红圆点、guilloche 小团花、starchart 圆点、porcelain 圆点、cutaway 方块（重点为黄）、nacre 圆点（重点为金）、surge 圆点（重点为朱红）、marble 圆点（重点为朱红）、tenon 方点（重点为朱红）、puppet 圆点（重点为正红）、cyanotype 圆环（重点为深蓝）、caisson 方点（重点为土红）、garden 圆点（重点为朱红）、movement 圆点（重点为宝石红）、neon 圆点（重点为灯黄）、bamboo 圆点（重点为竹青）、flock 圆点（重点为深红）、still 圆点（重点为砖红）、pool 圆点（重点为泳帽红）、alpine 圆点（重点为旗子红）、cake 圆点（重点为草莓红）、matchstick 圆点（重点为火光黄）、terrace 圆点（重点为砖红）、fan 圆点（重点为朱红）、deepsea 圆点（重点为灯黄）、bookshelf 圆点（重点为砖红）、umbrella 圆点（重点为砖红）、chess 圆点（重点为砖红）、stamp 圆点（重点为砖红）、kite 圆点（重点为砖红）、vinyl 圆点（重点为砖红）、flapboard 方点（重点为黄）、tangram 方点（重点为砖红）、harbor 方点（重点为砖红）、lantern 圆点（重点为暖黄）、flask 圆点（重点为砖红）、steamer 圆点（重点为蛋黄）、cabinet 方点（重点为朱砂红）、piano 圆点（重点为红）、honeycomb 圆点（重点为莓红）、ferris 圆点（重点为橙）、gacha 圆点（重点为紫）、domino 方块（重点为朱红）、billiards 圆点（重点为巧粉蓝）、lighthouse 圆点（重点为红）、zipper 圆点（重点为橙黄）、pencil 圆点（重点为红）、sushi 圆点（重点为橙）、hourglass 圆点（重点为深青）、archery 圆点（重点为深红）、balloon 圆点（重点为朱红）、blocktower 方点（重点为金黄）、dolls 圆点（重点为酒红）、knit 圆点（重点为深红）、parking 方点（重点为明黄）、ice 圆点（重点为酒红）、toothpaste 圆点（重点为酒红）、abacus 圆点（重点为暖黄）、bowling 圆点（重点为暖黄）、laundry 圆点（重点为深红）、suitcase 圆点（重点为深红）、eggs 圆点（重点为深红）、elevator 圆点（重点为暖黄）、jigsaw 方块（重点为暖黄）、train 圆点（重点为砖红）、bucket 方块（重点为暖黄）、keys 圆点（重点为暖黄）、plug 圆点（重点为暖黄）、giraffe 圆点（重点为深蓝）、snowball 圆点（重点为深红）、piggy 圆点（重点为深红）、lights 圆点（重点为浅绿）、octopus 圆点（重点为浅黄）、magnet 圆点（重点为深红）、snail 圆点（重点为深红）、chameleon 圆点（重点为深红）、ants 圆点（重点为深红）、owl 圆点（重点为金黄）、coffee 圆点（重点为蜜色）、kangaroo 圆点（重点为亮黄）、parachute 圆点（重点为深红）、torn 圆点（重点为深红）、opart 圆点（重点为蓝）、thermal 圆点（重点为亮黄）、pointillist 圆点（重点为深红）、scanner 圆点（重点为深红）、receipt 圆点（重点为亮黄）、lightroom 圆点（重点为玫红）、constructivist 圆点（重点为砖红）、memphis 圆点（重点为深紫）、dotlink 圆点（重点为蓝）、maze 圆点（重点为深红）、origami 圆点（重点为红）、impossible 圆点（重点为深红）、kaleido 圆点（重点为金黄）、popups 圆点（重点为亮黄）、doubleexp 圆点（重点为深赭）、clippings 圆点（重点为亮黄）、exploded 圆点（重点为深红）、blackout 方块（重点为深红）、clueboard 圆点（重点为深红）、tarot 圆点（重点为亮金）、scratch 圆点（重点为亮黄）、pipes 圆角方块（重点为深红）、amphora 方块（重点为深红）、opera 圆点（重点为深红）、treering 圆点（重点为珊瑚橙）、coaster 圆点（重点为深红）、butterflies 圆点（重点为砖红）、rocket 圆点（重点为酒红）、disco 圆点（重点为亮黄）、zengarden 圆点（重点为赭红）、radarscope 圆点（重点为橙）、blackboard 圆点（重点为粉笔黄）、stickies 圆点（重点为莓红）、fossil 圆点（重点为金黄）、mahjong 圆点（重点为深红）。
- 有名字的站和换乘用画材 `track`，几件事合成一件用 `merge`（见 `textures.md`）。
- 同一件事从没做到做完，用画材 `window` 分段画，一块玻璃一个；一步一步讲、每步时长不同，用 `panels`（见 `textures.md`）。
- 压在底下的原因、一层一层往下问，用 `layer_shapes.band` 画台阶坑或坑道；层厚不表示数量时注脚写明是示意。
- 分工和依赖用挂着的牌子：一人一根绳，绳断了谁会掉下来要看得出；普通步骤不要挂。
- 每一步都在赶同一个日子的流程，用 `slip_shapes.cut` 让一条比一条靠近竖线；没有期限的流程不要切。
- 一步比一步更靠近一个地方的流程，用 `paper_shapes.slope` 一步画一道坡，字写在坡上，最多五步。
- 有人数或金额一路减少的流程，用 `stream_shapes.flow` 和 `split` 画一条河；没有数量的流程不要画成河。
- 几步同样重要用等大的竖排列，一步比一步小用 `size_words` 的 `stairs`；字号不表示数值时注脚写明。
- 先后几步用 `figureground` 画成台阶或一排屋顶，高度或宽度对应数值并在注脚写明；一份最多两页。
- “今天是这个、将来是那个”用画材 `shade`，或用 `shadow_shapes.cast` 投一个影子；影子大小不表示数值时注脚写“示意”。
- 由几部分拼成、缺哪一部分，用 `grid_shapes.read` 把画面写成几行字来拼；格子数不表示数量时注脚写明。
- 一件东西由什么组成、分几个阶段，用画材 `slices` 把它切开，不要另画流程框（见 `textures.md`）。
- 先后几步、在哪里掉头，用 `ribbon_shapes.fold` 折一条带子，一段一步；长短不表示数值时注脚写明。
- 先后几步可以用一片线场从左走到右：每一步线的样子变一次，字用 `field_shapes.Gap` 让线绕开；幅度不表示数值时注脚写“示意”。
- 一件事从坏到补好的几步，用画材 `darn` 画一个横贯的洞，不要画成几个等大的圆（见 `textures.md`）。
- 讲原因用根，主根深度可以按占比画；讲取舍用平口断枝，讲合作用嫁接。
- 三种处理办法并列时，画在同一根枝上，比画三幅一样大的图更清楚。
- 图标不是示意图的必需品。`editorial-magazine` 和 `swiss-data` 不用图标，用数字和线条。
- `process` 按步骤依次出现，`before-after` 逐行出现、重点行最后；其余类型整体入场。只需在分镜里写这张图的 `id`。
- 导出后文字是文本框，连线和箭头是 PowerPoint 原生形状，可以直接改。
