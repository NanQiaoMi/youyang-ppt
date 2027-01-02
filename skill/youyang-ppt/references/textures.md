# 画材（`scripts/texture_kit.py`）

把有手工感的画法做成可复用的矢量图形：同样的数据和 `seed` 每次画出同样的结果，颜色只取自 `style.json`。

```bash
$PY "$SKILL_DIR/scripts/texture_kit.py" render "$DECK/diagrams/01_x.json" --style "$DECK/style.json" --into "$DECK/svg_output/01_x.svg"
```

| `material` | 画面 | 必填 | 可选 |
|---|---|---|---|
| `halftone` | 网点，深浅由点的大小决定 | `box` | `shape`（`rect` / `circle`）、`fade`（`none` / `up` / `down` / `left` / `right` / `center`）、`cell` 点距 8–32 |
| `brush` | 一笔横画，圆头起笔、枯笔收尾 | `box`（宽 ≥ 高的 3 倍） | `share` 0.02–0.98：一浓一淡两笔，长度就是占比 |
| `wash` | 远山淡墨，底边化进纸里 | `box` | `peaks`：每座山 `[位置, 高度, 宽度]`，都是 0–1 |
| `carve` | 刀痕，中间粗、两头尖 | `box` | `pattern`：`rings` 年轮；`lines` 横刻；`light` 从一盏灯往外刻出光，可写 `from` [横, 纵] 和 `lit` 0.1–1（刻掉多少）；`tally` 一刀代表一个，写 `count` 3–100，`every` 是每几刀刻一道长的 |
| `scissor` | 一张手剪的色块 | `box` | `points`：3–12 个 0–1 的点；`amplitude` 0–12 |
| `scissor` + `items` | 一条纸剪成几段，每段长度等于数值 | `box`（高 ≥ 84）、`items`（2–6 项，`name`、`value` 必填） | 每项 `label` 显示文字；`focus` 重点项。短的一段放不下字时自动写到下面 |
| `scissor` + `share` | 一张圆纸剪掉一块，面积等于占比 | `box`、`share` 0.03–0.6 | `angle` 剪掉的朝向，0 为右，90 为下 |
| `isometric` | 叠层线稿，带引线和编号 | `box`、`layers`（2–5 层，`name` 必填、`note` 可选） | `focus`：重点层的名称 |
| `isometric` + `parts` | 用积木搭出真实的东西，可以拆开；谁挡住谁、引线怎么走由程序排 | `box`、`parts`（1–40 块，每块 `name`、`at` [x, y, z]、`size` [长, 宽, 高]，单位随意但要统一） | 每块 `move` 移开多少（留虚线）、`label` 引线文字；`focus` 一个名称或一组名称 |
| `dimension` | 用标注长度的画法比较数值，带标尺 | `box`、`items`（2–7 项，`name`、`value` 必填） | 每项 `repeat` 重复几段；`unit` 单位、`mark` 虚线位置、`focus` 重点项 |
| `drops` | 一排墨点，面积等于数值，带名称和标签 | `box`、`items`（2–6 项，`name`、`value` 必填） | 每项 `label` 显示文字、`dark` 是否浓墨 |
| `seal` | 一枚朱印，刻一个字 | `box`（边长 40–96 的正方形）、`text` | — |
| `overprint` | 两种墨叠印，重叠处变深 | `box` | `share` 0.05–0.95：两个圆，重叠面积占一个圆的比例；或 `items`（2–6 项，`name`、`a`、`b`）加 `left` / `right`：同一根条上深色是两数共有、露出的颜色是谁多 |
| `gearing` | 几只咬合的齿轮排成一串，一个齿是一个单位，数和名字写在下面 | `box`、`items` 2–6 个（`name`、`value`，8–120 齿） | `focus` 第几个用黄铜并标红；`per` 一齿代表几；`unit` 单位；`size` 字号 |
| `drivetrain` | 一只轮带着下一只，同一段时间里一头转得少、一头转得多，速比由齿数算出 | `box`、`items` 2–5 根轴（`name`、`value` 是圈数，从少到多，相邻快 1.5–13 倍） | `focus` 第几根标红；`unit` 单位；`size` 字号 |
| `handsweep` | 表盘上一根针依次走过几段，走过的角度就是数，右边写名字 | `box`、`items` 2–6 段（`name`、`value`） | `focus` 第几段标红；`whole` 一圈是多少，默认是总和；`unit` 单位；`size` 字号 |
| `tubes` | 横着的霓虹灯管，亮的长度就是数，灰的是还差的 | `box`、`items` 2–6 根（`name`、`value`，可加 `goal`） | `focus` 第几根用黄；`unit` 单位；`size` 字号 |
| `nightline` | 一根连着走的霓虹灯管，每段时间弯成一个形，等长就是等时 | `box`、`items` 2–6 段（`name`、`value` 是多久） | 每段可加 `shape`（`bulb`、`pot`、`skewers`、`bowl`、`cup`、`cat`、`hill`）和 `off`（没通电）；`focus` 第几段用黄；`unit` 单位；`size` 字号 |
| `signs` | 一片小霓虹招牌，一块是一个，没接上电的是灰玻璃管 | `box`、`count` 1–60 | `done` 亮着几块 |
| `trays` | 几只圆竹匾，匾边一个篾头是一个，每满十个染深一个，直径跟着走 | `box`、`items` 2–5 个（`name`、`value` 8–120 的整数） | `focus` 第几个标成青的；`unit` 单位；`size` 字号 |
| `baskets` | 几只一样粗的竹篮，编一圈是一个，篮子多高数就多大 | `box`、`items` 2–4 个（`name`、`value` 1–40 的整数） | `focus` 第几只用青篾；`unit` 单位；`size` 字号 |
| `mats` | 几块一样高的编片，一根竖篾是一个，编片多宽数就多大 | `box`、`items` 2–4 个（`name`、`value` 2–80 的整数） | `focus` 第几块用青篾；`unit` 单位；`size` 字号 |
| `flocks` | 几群落向地面的鸟，一只就是一个，每只占的天一样大，名字和数写在下面 | `box`、`items` 2–5 个（`name`、`value`），一共最多 700 只 | `each` 一只代表多少（会写在图下）；`focus` 第几群标红；`unit` 单位；`size` 字号 |
| `skein` | 一队排成人字的雁，一只是一个，后来加入的标红，跟在下面一列的末尾 | `box`、`count` 3–40 | `joined` 后来加入几只 |
| `perch` | 停在几根电线上的燕子，一只是一个，像乐谱一样数 | `box`、`count` 1–60 | `marked` 最后几只标红 |
| `vessels` | 一张桌上几件同宽的陶器，画出来多高数就多大，数和名字写在桌沿下 | `box`、`items` 2–5 个（`name`、`value`） | `focus` 第几个用砖红；`unit` 单位；`size` 字号 |
| `daylight` | 一只瓶子一天里的几道影子，长短和方向按秋分的太阳算，时刻写在影尖 | `box`、`items` 2–5 个（`name`、`value` 是几点，8–16，从早到晚） | `size` 字号 |
| `shelf` | 木架上一排排杯子，一只是一个，缺的只剩一圈印子 | `box`、`count` 一共几个（1–60） | `done` 做成几个，默认全部 |
| `lanes` | 俯视的泳道，指尖停在哪数就是几，名字在左，数在右 | `box`、`items` 1–6 个（`name`、`value`） | `total` 泳池全长（目标）；`focus` 第几个戴红泳帽；`unit` 单位；`size` 字号 |
| `depths` | 剖开的泳池，池底多深数就多深，一根坠绳量到底 | `box`、`items` 2–6 段（`name`、`value`） | `focus` 第几段标红；`unit` 单位；`size` 字号 |
| `floats` | 平水上一根绳子，一个浮标是一个，没做到的沉在池底 | `box`、`count` 1–100 | `done` 做完几个 |
| `summits` | 几座雪山站在同一条地平线上，山尖多高数就多大，名字和数写在山尖上 | `box`、`items` 2–6 个（`name`、`value`） | `focus` 第几座画成近山并插旗；`unit` 单位；`size` 字号 |
| `ropeway` | 一根索道通到山顶，缆车停的位置就是完成度，走过的那段索是红的 | `box`、`total` 全程、`done` 走到哪 | `stops` 沿途最多 4 站（`name`、`value`）；`unit` 单位；`size` 字号 |
| `pinewood` | 雪地里的一片松树，一棵是一个，少了的剩树桩 | `box`、`count` 1–120 | `standing` 还站着几棵 |
| `wedges` | 一个圆蛋糕切成几块，切多大就是占多少，名字和数写在旁边 | `box`、`items` 2–6 份（`name`、`value`） | `focus` 第几份是巧克力口味并拉出来；`unit` 单位；`size` 字号 |
| `sponge` | 切开的夹层蛋糕，一层多厚数就多大，第一层在最下面 | `box`、`items` 2–6 层（`name`、`value`） | `focus` 第几层标红；`unit` 单位；`size` 字号 |
| `candles` | 蛋糕上插蜡烛，一根是一个，做到的点着 | `box`、`count` 1–60 | `lit` 点着几根 |
| `burnt` | 横放的火柴，烧掉多长就是用了多少，火苗停在那里 | `box`、`items` 1–6 根（`name`、`value`） | `total` 整根是多少，默认 100；`focus` 第几根最亮；`unit` 单位；`size` 字号 |
| `matchbox` | 拉开的火柴匣，一根是一个，用掉的烧黑，最后用的那根亮着 | `box`、`count` 1–60 | `used` 用掉几根 |
| `kindle` | 一排火柴一根点着一根，先着的烧得多 | `box`、`steps` 2–5 步 | `focus` 第几步标亮；`size` 字号 |
| `paddies` | 一片坡上的田，一块是一个，做成的有水有秧，没做的干着 | `box`、`count` 1–100 | `done` 做成几块 |
| `stairfields` | 山坡切成一级级，一级多高数就多大，数写在田坎上 | `box`、`items` 2–6 级（`name`、`value`） | `focus` 第几级是成熟的谷子；`unit` 单位；`size` 字号 |
| `cascade` | 水从上一级落到下一级，水面多宽就是还剩多少 | `box`、`items` 2–5 层（`name`、`value`） | `focus` 第几层标红；`unit` 单位；`size` 字号 |
| `openfans` | 一排折扇，打开多大数就多大，最大的正好半个圆 | `box`、`items` 2–5 把（`name`、`value`） | `focus` 第几把是红的；`unit` 单位；`size` 字号 |
| `pleats` | 一把大扇子，一折是一个，做成的上了色，没做的是白纸 | `box`、`count` 2–100 | `done` 画好几折 |
| `foldscreen` | 一架折屏，一扇是一步，从左往右 | `box`、`items` 2–6 句短话 | `focus` 第几扇上色；`size` 字号 |
| `divebells` | 从水面挂下去的潜水钟，挂多深数就多大 | `box`、`items` 2–6 只（`name`、`value`） | `focus` 第几只亮灯；`unit` 单位；`size` 字号 |
| `shoal` | 一群鱼，一条是一个，亮着的掉头往另一边游 | `box`、`count` 1–120 | `lit` 亮几条 |
| `sounding` | 一根测深的绳子，浮标挂在各自的深度上，从浅到深 | `box`、`items` 2–6 处（`name`、`value`，从小到大） | `focus` 第几处亮；`unit` 写了才标深度；`size` 字号 |
| `bookspines` | 层板上立着的几本书，书多高数就多大 | `box`、`items` 2–7 本（`name`、`value`） | `focus` 第几本是红的；`unit` 单位；`size` 字号 |
| `bookpile` | 叠着的几本书，书多厚就占多少，名字写在书脊上 | `box`、`items` 2–7 本（`name`、`value`，第一本在最上面） | `focus` 第几本是红的；`unit` 单位；`size` 字号 |
| `bookrack` | 一架书，一本是一个，剩下的还包着，或者空着 | `box`、`count` 1–120 | `done` 有了几本；`rest` 剩下的 `wrapped` 包着（默认）或 `gap` 空着 |
| `brollies` | 从上往下看的一群伞，一把是一个人 | `box`、`count` 1–120 | `lit` 有颜色的几把，其余褪色 |
| `canopyshares` | 一把大伞，伞面按数切成几份，字写在两边 | `box`、`items` 2–6 份（`name`、`value`） | `focus` 第几份是红的；`unit` 单位；`size` 字号 |
| `raingauges` | 并排的雨量筒，水多高数就多大 | `box`、`items` 2–7 个（`name`、`value`） | `focus` 第几个是红的；`unit` 单位；`size` 字号 |
| `boardsquares` | 从正上方看的棋盘，一格是一个，标红的是要看的 | `box`、`count` 4–120 | `marked` 标红几格（少的时候散开，多的时候排在最后） |
| `boardlanes` | 几条格子道，棋子走多远数就多大 | `box`、`items` 2–6 条（`name`、`value`） | `focus` 第几条是红的；`unit` 单位；`size` 字号 |
| `chesslineup` | 站成一排的棋子，一枚子一个角色 | `box`、`items` 2–6 枚（`name`、`piece`） | `focus` 第几枚是红的；`piece` 可选 `pawn`、`rook`、`knight`、`bishop`、`queen`、`king`；`size` 字号 |
| `stampsheet` | 一整版邮票，一枚是一件事，盖戳的办完了，撕掉的没了 | `box`、`count` 1–100 | `done` 盖戳几枚；`gone` 撕掉几枚 |
| `stampstrips` | 几条连着的邮票，一条多长数就多大 | `box`、`items` 2–7 条（`name`、`value`） | `focus` 第几条是红边的；`unit` 单位；`size` 字号 |
| `postroute` | 一封信的路线，从一个邮戳到下一个邮戳 | `box`、`items` 2–6 站 | `focus` 第几站是红的；`size` 字号 |
| `kiteheights` | 几只风筝，飞多高数就多大，线连到草地 | `box`、`items` 2–7 只（`name`、`value`） | `focus` 第几只是红黄的；`unit` 单位；`size` 字号 |
| `kiteflock` | 一群小风筝，一只是一个，没飞起来的还是白纸 | `box`、`count` 1–100 | `lit` 有颜色的几只 |
| `kitetail` | 一只风筝拖着长尾巴，一个结是一步 | `box`、`items` 2–6 步 | `focus` 第几步是红的；`size` 字号 |
| `vinylstacks` | 几摞唱片，多高数就多大 | `box`、`items` 2–7 摞（`name`、`value`） | `focus` 第几摞是彩色的；`unit` 单位；`size` 字号 |
| `vinylcrate` | 一墙唱片封套，一张是一个，没有的只剩空框 | `box`、`count` 1–100 | `lit` 有封面的几张 |
| `vinylsongs` | 一张唱片，从外圈到里圈一圈是一步，名字引在右边 | `box`、`items` 2–6 步 | `focus` 第几步是黄的；`size` 字号 |
| `flapstrips` | 几排翻牌，亮多长数就多大 | `box`、`items` 2–6 行（`name`、`value`） | `focus` 第几行是黄的；`unit` 单位；`size` 字号 |
| `flapwall` | 一墙翻牌，一块是一个，翻过的是黄的 | `box`、`count` 1–100 | `lit` 翻过的几块 |
| `flaptable` | 一块车站大屏，一行是一件事，写着时间、事情、状态 | `box`、`items` 2–6 行（`time`、`name`，可加 `state`） | `focus` 第几行是黄的；`size` 字号 |
| `tangramshare` | 一个方块斜着切开，切多大就占多少，右边写名字和百分数 | `box`、`items` 2–7 块（`name`、`value`） | `focus` 第几块是红的；`size` 字号 |
| `tangrambars` | 几根三角拼成的柱子，多高数就多大 | `box`、`items` 2–7 根（`name`、`value`） | `focus` 第几根是红黄的；`unit` 单位；`size` 字号 |
| `tangramcount` | 一片小方块，每块两个三角，一块是一个，没有的只剩空位 | `box`、`count` 1–100 | `lit` 有颜色的几块 |
| `harborstacks` | 几摞集装箱，多高数就多大 | `box`、`items` 2–7 摞（`name`、`value`） | `focus` 第几摞是红黄的；`unit` 单位；`size` 字号 |
| `harboryard` | 一片堆场，一箱是一个，没到的只剩画好的空位 | `box`、`count` 1–100 | `lit` 到了的几箱 |
| `harborroute` | 一条航线，一个浮标是一步，船停在要看的一步 | `box`、`items` 2–6 步 | `focus` 船在第几步；`size` 字号 |
| `lampstrings` | 几串灯笼从一根梁上挂下来，多长数就多大 | `box`、`items` 2–7 串（`name`、`value`） | `focus` 只亮第几串；`unit` 单位；`size` 字号 |
| `lampwall` | 一面灯墙，一盏是一个，没亮的是灰蓝色 | `box`、`count` 1–100 | `lit` 亮着的几盏 |
| `lamprope` | 一根绳上几盏灯，一盏是一步，亮到要看的一步 | `box`、`items` 2–6 步 | `focus` 亮到第几盏；`size` 字号 |
| `flasklevels` | 几个一样大的量杯，液面多高数就多大 | `box`、`items` 2–7 个（`name`、`value`） | `focus` 第几个是红的；`unit` 单位；`size` 字号 |
| `flaskrack` | 一排排试管架，一支是一个，没成的空着 | `box`、`count` 1–100 | `lit` 装了的几支 |
| `flaskchain` | 几个烧瓶用弯管连着，一瓶是一步，装到要看的一步 | `box`、`items` 2–6 步 | `focus` 装到第几步；`size` 字号 |
| `steampiles` | 几摞蒸笼，多高数就多大，点心露在数的高度以上 | `box`、`items` 2–7 摞（`name`、`value`） | `focus` 只有第几摞是热的；`unit` 单位；`size` 字号 |
| `steamspread` | 从上往下看一桌蒸笼，一笼是一个，没好的是空圈 | `box`、`count` 1–100 | `lit` 好了的几笼 |
| `steamcourse` | 一张桌上几笼，一笼是一步，盖子揭到要看的一步 | `box`、`items` 2–6 步 | `focus` 揭到第几步；`size` 字号 |
| `herbjars` | 几只一样大的药罐，多满数就多大 | `box`、`items` 2–7 罐（`name`、`value`） | `focus` 第几罐是红的；`unit` 单位；`size` 字号 |
| `drawerwall` | 一面药柜，一格是一个，拉开的是要讲的 | `box`、`count` 1–100 | `lit` 最后几格拉开（不写就都关着） |
| `herbpackets` | 柜台上几包药，一包是一步，扎到要看的一步 | `box`、`items` 2–6 步 | `focus` 扎到第几步；`size` 字号 |
| `pianostrings` | 几组立着的琴弦，弦多长数就多大 | `box`、`items` 2–7 根（`name`、`value`） | `focus` 第几根是重点；`unit` 单位；`size` 字号 |
| `pianokeys` | 几排琴键，一个白键是一个，按下的是红的 | `box`、`count` 1–100 | `lit` 按下几个（不写就都没按） |
| `melody` | 五线谱上几个音，一个音是一步，一步比一步高 | `box`、`items` 2–6 步 | `focus` 第几步是红的；`size` 字号 |
| `honeyjars` | 几只一样大的蜜罐，蜜多高数就多大 | `box`、`items` 2–7 罐（`name`、`value`） | `focus` 第几罐是重点；`unit` 单位；`size` 字号 |
| `combfill` | 一片巢脾，一格是一个，装了蜜的是有的，深色空格是还差的 | `box`、`count` 1–100 | `lit` 装满几格（不写就全满） |
| `beeline` | 一排红三叶，一朵是一步，蜜蜂飞过来停在重点那朵，没到的是灰的 | `box`、`items` 2–6 步 | `focus` 停在第几步（不写就停在最后）；`size` 字号 |
| `wheelturns` | 几座小摩天轮，转过的角度就是占一圈的几成 | `box`、`items` 2–5 座（`name`、`value`） | `total` 转满一圈是多少（不写是 100）；`focus` 第几座是重点；`unit` 单位；`size` 字号 |
| `gondolas` | 几排挂起来的座舱，一个是一个，挑出来的是橙的 | `box`、`count` 1–100 | `lit` 挑出来几个（不写就都不挑） |
| `ferrisrim` | 一段轮圈挂着几个座舱，一舱是一步 | `box`、`items` 2–6 步 | `focus` 第几步是橙的；`size` 字号 |
| `capsulejar` | 一个玻璃罐，几种颜色的扭蛋混在一起，一颗是一个，旁边写各有几颗 | `box`、`items` 2–4 种（`name`、`value` 整数，合起来 1–100） | `focus` 第几种是重点；`unit` 单位；`size` 字号 |
| `capsuletubes` | 几个一样大的罐子，一颗扭蛋代表几个，数颗数比多少 | `box`、`items` 2–7 罐（`name`、`value`） | `each` 一颗代表多少（默认 1，要能除尽）；`focus` 第几罐是重点；`unit` 单位；`size` 字号 |
| `capsuleslide` | 一条往下的滑道，一颗扭蛋是一步，重点那颗打开着 | `box`、`items` 2–6 步 | `focus` 第几步是重点；`size` 字号 |
| `dominolanes` | 几列一样长的骨牌，倒下几张就是几 | `box`、`items` 2–5 列（`name`、`value`，0–24 的整数） | `total` 每列几张；`focus` 第几列是重点；`unit` 单位；`size` 字号 |
| `dominorun` | 一长列骨牌来回排开，一张是一个，倒下的是要讲的 | `box`、`count` 1–100 | `lit` 倒下几张（不写就都站着） |
| `knockon` | 一排骨牌，一张是一步，朱红的一张拦住，前面的都倒了 | `box`、`items` 2–6 步 | `focus` 拦在第几步；`size` 字号 |
| `ballroll` | 几颗球从同一条线滚出去，滚多远数就多大 | `box`、`items` 2–6 颗（`name`、`value`） | `focus` 第几颗是重点；`unit` 单位；`size` 字号 |
| `tenrack` | 木三角框里的球，一颗是一个，十颗一框 | `box`、`count` 1–100 | `lit` 挑出来几颗；`gone` 为真时那几颗只剩空圈 |
| `cushionroute` | 一颗球来回碰库，碰一次是一步，最后一步进袋 | `box`、`items` 2–6 步 | `focus` 第几步是重点；`size` 字号 |
| `beamreach` | 夜海上几座灯塔，光束多长数就多大 | `box`、`items` 2–6 道（`name`、`value`） | `focus` 第几道是重点；`unit` 单位；`size` 字号 |
| `beamsweep` | 俯视的一圈海，光扫过的角度是占比，照到几条船就是几个 | `box`、`count` 1–100 | `lit` 照到几条（不写就都在暗处） |
| `lampstairs` | 一道往上的楼梯，一级平台是一步，重点那盏灯亮着 | `box`、`items` 2–6 步 | `focus` 第几步的灯亮；`size` 字号 |
| `zipbars` | 几条一样长的拉链竖着排，拉头有多高数就多大 | `box`、`items` 2–7 条（`name`、`value`） | `focus` 第几条是重点（拉片换成米白）；`unit` 单位；`size` 字号 |
| `ziprun` | 一条横着的拉链，一对牙是一个，合上的是做完的，敞着的露出里衬 | `box`、`count` 1–100 | `lit` 合上几对（不写就全合上） |
| `zipsteps` | 一条拉链分几步，拉头停在重点那步的末尾，走到的铜扣是亮的 | `box`、`items` 2–6 步 | `focus` 拉到第几步（不写就拉到头）；`size` 字号 |
| `pencilbars` | 几支竖着的铅笔，有多长数就多大 | `box`、`items` 2–7 支（`name`、`value`） | `focus` 第几支是重点（红的，其余蓝的）；`unit` 单位；`size` 字号 |
| `pencilrun` | 一支横着的铅笔压在原来的轮廓上，下面有刻度，用掉一成刨花转一圈 | `box`、`count` 1–100 | `lit` 还剩几份（不写就一点没用） |
| `pencilsteps` | 一条手画的线连起几步，画到重点那步，铅笔停在那里 | `box`、`items` 2–6 步 | `focus` 画到第几步（不写就画到头）；`size` 字号 |
| `platestack` | 几摞碟子，叠多高数就多大；整数不超过 12 时一只就是一个 | `box`、`items` 2–7 摞（`name`、`value`） | `focus` 第几摞是重点（红的，其余蓝的）；`unit` 单位；`size` 字号 |
| `beltseats` | 一条或几条寿司带，有碟的摆着，没碟的留一个圈 | `box`、`count` 1–100 | `lit` 几个位子有碟（不写就都有） |
| `beltsteps` | 带子上一步一个位子，走到的摆着碟，重点那步是红碟，后面的只有圈 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就走到头）；`size` 字号 |
| `sandtubes` | 几根玻璃管里的沙，多高数就多大 | `box`、`items` 2–7 管（`name`、`value`） | `focus` 第几管是重点（青的，其余米白）；`unit` 单位；`size` 字号 |
| `sandglass` | 一只木架沙漏，每层沙面积一样，上面几层就是还剩几份 | `box`、`count` 1–30 | `lit` 上面还剩几层（不写就都在上面） |
| `sandsteps` | 一步一只沙漏：做完的漏空了，正在做的漏到一半，没做的还满着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都漏完）；`size` 字号 |
| `targetstrips` | 几条靶纸，箭离靶心（最下面）多远数就多大 | `box`、`items` 2–7 条（`name`、`value`） | `focus` 第几条是重点（数字用深红）；`unit` 单位；`size` 字号 |
| `targethits` | 一只箭靶，上靶的扎在靶上，没上靶的一支支插在旁边草里 | `box`、`count` 1–60 | `lit` 上靶几支（不写就都上靶） |
| `targetsteps` | 一步一只箭靶：越往后箭离靶心越近，没做到的靶是空的 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都做完）；`size` 字号 |
| `balloonclimb` | 几只热气球，吊篮离地多高数就多大，绳子上的节是刻度 | `box`、`items` 2–7 只（`name`、`value`） | `focus` 第几只是重点（红的，其余绿的）；`unit` 单位；`size` 字号 |
| `ballast` | 一只热气球，篮上还挂几袋、地上扔了几袋都数得出来；扔几袋升几节 | `box`、`count` 1–12 | `lit` 还挂几袋（不写就都挂着） |
| `balloonsteps` | 一步一只热气球：每步少一袋沙、高一节，没做到的还在地上 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都做完）；`size` 字号 |
| `blocktowers` | 几座木块塔，一层是一格，塔多高数就多大，余下的零头是薄一点的一层 | `box`、`items` 2–7 座（`name`、`value`，都大于 0） | `focus` 第几座是重点（金黄的）；`unit` 单位；`size` 字号 |
| `blockcount` | 一座木块塔，抽掉的留下空洞、摆在旁边，加起来不变 | `box`、`count` 3–54 | `lit` 塔里还留几根（不写就一根没抽）；抽太多会提示塔要倒 |
| `blocksteps` | 一步一座塔：每步多抽一根，没做到的还是整座 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都做完）；`size` 字号 |
| `dollrow` | 几只套娃排成一排，套娃有多高数就多大 | `box`、`items` 2–7 只（`name`、`value`，都大于 0） | `focus` 第几只是重点（穿红衣）；`unit` 单位；`size` 字号 |
| `dollcount` | 一排排小套娃，一只就是一个 | `box`、`count` 1–80 | `lit` 其中穿红衣的几只（不写就全是） |
| `dollsteps` | 一步一只，一只比一只小：问到的打开着，没问到的还合着 | `box`、`items` 2–6 步 | `focus` 问到第几步（不写就都打开）；`size` 字号 |
| `scarfrow` | 几条围巾挂在一根棒针上，垂得多长数就多大 | `box`、`items` 2–7 条（`name`、`value`，都大于 0） | `focus` 第几条是重点（红线织的）；`unit` 单位；`size` 字号 |
| `stitchcount` | 一片毛线，一针就是一个，十针一行，从下往上织 | `box`、`count` 1–100 | `lit` 其中红的几针（不写就全是） |
| `knitsteps` | 一步一片，一片比一片长；没做到的只有针上的线圈 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都织出来）；`size` 字号 |
| `carqueue` | 几行首尾相接的车，一格一辆，排得多长数就多大，余下的零头是半格空地 | `box`、`items` 2–7 行（`name`、`value`，都大于 0） | `focus` 第几行是重点（黄车）；`unit` 单位；`size` 字号 |
| `lotcount` | 一片停车场，一个位就是一个，空位只有白线 | `box`、`count` 1–100 | `lit` 停着车的几个（不写就停满） |
| `lotsteps` | 一步一个车位：走完的空了，正在做的那辆开出来一半，没到的还停着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就是最后一步）；`size` 字号 |
| `lollyrow` | 几根冰棍，冰有多高数就多大，木棍一样长 | `box`、`items` 2–7 根（`name`、`value`，都大于 0） | `focus` 第几根是重点（红色的）；`unit` 单位；`size` 字号 |
| `lollycount` | 一排排冰棍，一根就是一个，用掉的只剩木棍 | `box`、`count` 1–100 | `lit` 还没化的几根（不写就全在） |
| `lollysteps` | 一步一根，一步比一步少一层；没到的只有虚线 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都画出来）；`size` 字号 |
| `tuberow` | 几支横放的牙膏，印着颜色的管身有多长数就多大，上面一格一道刻度 | `box`、`items` 2–7 支（`name`、`value`，都大于 0） | `focus` 第几支是重点（红色的）；`unit` 单位；`size` 字号 |
| `tubecount` | 一排排立着的小牙膏，一支就是一项，压过的卷到了头 | `box`、`count` 1–100 | `lit` 还没压的几支（不写就都没压） |
| `tubesteps` | 一步一支，一步多卷一格；没到的是灰白色 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都画成蓝的，最后一支也算做完）；`size` 字号 |
| `beadrow` | 几串算盘珠，串多高数就多大，最上面一颗按零头变薄 | `box`、`items` 2–7 串（`name`、`value`，都大于 0） | `focus` 第几串是重点（红色的）；`unit` 单位；`size` 字号 |
| `beadcount` | 一副计数架，一根杆十颗，算进去的拨到左边 | `box`、`count` 1–100 | `lit` 拨过去的几颗（不写就全算） |
| `beadsteps` | 一步一个小框，一步多拨上去一颗；没到的还没拨 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都拨好）；`size` 字号 |
| `pinrow` | 几个球瓶，瓶子多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0） | `focus` 第几个是重点（粉红的）；`unit` 单位；`size` 字号 |
| `pincount` | 一排排球瓶，办完的倒下，没办的站着 | `box`、`count` 1–100 | `lit` 倒了的几个（不写就全倒） |
| `pinsteps` | 一步一个瓶：做完的倒下，正在做的刚被球撞上，没到的站着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就全倒）；`size` 字号 |
| `towelrow` | 几条毛巾挂在一根绳上，垂得多长数就多大 | `box`、`items` 2–7 条（`name`、`value`，都大于 0） | `focus` 第几条是重点（玫红的）；`unit` 单位；`size` 字号 |
| `sockcount` | 一排排袜子，干了的橙色，没干的蓝色还滴水 | `box`、`count` 1–100 | `lit` 干了的几只（不写就全干） |
| `drysteps` | 一步一件，一步少滴一滴；没到的只有夹子 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都挂上）；`size` 字号 |
| `caserow` | 几只立着的箱子，箱子多高数就多大 | `box`、`items` 2–7 只（`name`、`value`，都大于 0） | `focus` 第几只是重点（红的）；`unit` 单位；`size` 字号 |
| `rollcount` | 一只箱子分成格子，装了的有一卷衣服，没装的空着 | `box`、`count` 1–100 | `lit` 装了几格（不写就全满） |
| `packsteps` | 一步一只箱子，一步多放一层；没到的还空着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都放上）；`size` 字号 |
| `eggrow` | 几个鸡蛋，鸡蛋多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0） | `focus` 第几个是重点（红的）；`unit` 单位；`size` 字号 |
| `broodcount` | 一排排鸡蛋，孵出来的变成小鸡 | `box`、`count` 1–100 | `lit` 孵出来的几个（不写就全孵出来） |
| `hatchsteps` | 一步一个窝，从完整的蛋到小鸡出壳；没到的窝空着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就到出壳）；`size` 字号 |
| `shaftrow` | 几部电梯，升多高数就多大 | `box`、`items` 2–7 部（`name`、`value`，都大于 0） | `focus` 第几部是重点（红框、亮灯）；`unit` 单位；`size` 字号 |
| `buttoncount` | 一块黄铜按钮面板，亮着的是算数的 | `box`、`count` 1–100 | `lit` 亮着几个（不写就全亮） |
| `ridesteps` | 一步一扇门：走过的开着，猫坐在正在做的那扇里，没到的关着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都开着）；`size` 字号 |
| `piecerow` | 几摞拼图块，摞多高数就多大，最上面一块按零头变矮 | `box`、`items` 2–7 摞（`name`、`value`，都大于 0） | `focus` 第几摞是重点（红色的）；`unit` 单位；`size` 字号 |
| `piececount` | 一片咬在一起的拼图，没拼上的是空位 | `box`、`count` 1–100 | `lit` 拼好几块（不写就全拼好） |
| `piecesteps` | 一步一幅小拼图，一步多拼上一块；没到的还空着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都拼上）；`size` 字号 |
| `cargorow` | 几节平板车，货箱摞多高数就多大，最上面一箱按零头变矮 | `box`、`items` 2–7 节（`name`、`value`，都大于 0） | `focus` 第几节是重点（红箱子）；`unit` 单位；`size` 字号 |
| `wagoncount` | 一排排小货车，装了货的是红的 | `box`、`count` 1–100 | `lit` 装好几节（不写就全装好） |
| `couplesteps` | 一步一节车厢：做完的挂上了、装着货，没到的空着停在后面 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都挂上）；`size` 字号 |
| `boardrow` | 几块木板并排，板多高数就多大，常把最短的标红 | `box`、`items` 2–7 块（`name`、`value`，都大于 0） | `focus` 第几块是重点（红色的）；`unit` 单位；`size` 字号 |
| `pailcount` | 一排排小水桶，装满的有水 | `box`、`count` 1–100 | `lit` 装满几只（不写就全满） |
| `mendsteps` | 一步一只桶，短板补高一截、水跟着涨一截；没到的还是干的 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都补上）；`size` 字号 |
| `keyrow` | 几把钥匙头朝下立着，多长数就多大 | `box`、`items` 2–7 把（`name`、`value`，都大于 0，相差别太多） | `focus` 第几把是重点（金色的）；`unit` 单位；`size` 字号 |
| `keycount` | 一排排挂着的钥匙，能用的是金色 | `box`、`count` 1–100 | `lit` 能用几把（不写就全能用） |
| `locksteps` | 一步一把锁：做完的开着，钥匙插在正在做的那把上，没到的锁着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都开着）；`size` 字号 |
| `postrow` | 几盏路灯，灯多高数就多大 | `box`、`items` 2–7 盏（`name`、`value`，都大于 0，相差别太多） | `focus` 第几盏是重点（亮着的）；`unit` 单位；`size` 字号 |
| `bulbcount` | 一排排挂着的灯泡，接通的亮着 | `box`、`count` 1–100 | `lit` 亮几盏（不写就全亮） |
| `lightsteps` | 一根电线上一步一盏灯：做完的亮着，正在做的放光，没到的黑着 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都亮）；`size` 字号 |
| `neckrow` | 树篱后面几只长颈鹿，头顶多高数就多大 | `box`、`items` 2–7 只（`name`、`value`，都大于 0，相差别太多） | `focus` 第几只是重点（系蓝围巾）；`unit` 单位；`size` 字号 |
| `birdcount` | 一排排小鸟停在线上，算数的是蓝的 | `box`、`count` 1–100 | `lit` 算数的几只（不写就全算） |
| `tallsteps` | 一步一只长颈鹿，一只比一只高；没到的只有影子 | `box`、`items` 2–6 步 | `focus` 做到第几步（系蓝围巾；不写就都画出来）；`size` 字号 |
| `ballrow` | 一排雪球，球的面有多大数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点（白的，其余冰蓝）；`unit` 单位；`size` 字号 |
| `snowmen` | 一排排雪人，算数的戴帽子、围红围巾 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `rollsteps` | 一步一个雪球，一个比一个大；没到的只有影子 | `box`、`items` 2–6 步 | `focus` 做到第几步（企鹅站在上面；不写就都画出来）；`size` 字号 |
| `coinrow` | 桌上几摞硬币，摞多高数就多大 | `box`、`items` 2–7 摞（`name`、`value`，都大于 0，相差别太多） | `focus` 第几摞是重点（金的，其余银的）；`unit` 单位；`size` 字号 |
| `coincount` | 一排排硬币，算数的是金的，没有的只留空位 | `box`、`count` 1–100 | `lit` 算数的几枚（不写就全算） |
| `fillsteps` | 一步一只存钱罐，一只比一只满；没到的只有影子 | `box`、`items` 2–6 步 | `focus` 做到第几步（硬币正落进去；不写就都画出来）；`size` 字号 |
| `lamprow` | 几个灯箱，箱多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点（亮绿灯，其余不亮）；`unit` 单位；`size` 字号 |
| `lampcount` | 一排排灯，算数的亮绿灯，其余不亮 | `box`、`count` 1–100 | `lit` 算数的几盏（不写就全算） |
| `gosteps` | 一步一组灯：过了的绿、正在的黄、没到的红 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就全绿）；`size` 字号 |
| `armrow` | 几只伸出水面的手，伸多高数就多大 | `box`、`items` 2–7 只（`name`、`value`，都大于 0，相差别太多） | `focus` 第几只是重点（珊瑚色，其余浅蓝）；`unit` 单位；`size` 字号 |
| `pupcount` | 一排排小章鱼，算数的是珊瑚色 | `box`、`count` 1–100 | `lit` 算数的几只（不写就全算） |
| `holdsteps` | 一步一只章鱼，手里一次比一次多；没到的只有影子 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都画出来）；`size` 字号 |
| `barrow` | 几根立着的条形磁铁，多高数就多大 | `box`、`items` 2–7 根（`name`、`value`，都大于 0，相差别太多） | `focus` 第几根是重点（红蓝，其余灰）；`unit` 单位；`size` 字号 |
| `clipcount` | 一排排回形针，算数的是蓝的 | `box`、`count` 1–100 | `lit` 算数的几枚（不写就全算） |
| `pullsteps` | 一步一块磁铁，吸住的一次比一次多；没到的只有影子 | `box`、`items` 2–6 步 | `focus` 做到第几步（不写就都画出来）；`size` 字号 |
| `climbrow` | 几只爬到顶的蜗牛，爬多高数就多大 | `box`、`items` 2–7 只（`name`、`value`，都大于 0，相差别太多） | `focus` 第几只是重点（橘红壳，其余灰紫）；`unit` 单位；`size` 字号 |
| `snailcount` | 一排排蜗牛，算数的露着头，不算的缩在壳里 | `box`、`count` 1–100 | `lit` 算数的几只（不写就全算） |
| `crawlsteps` | 一根树枝上走几步，蜗牛爬到正在做的那一步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `groundrow` | 几块高低不同的色块，上面各站一只同色的变色龙 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `chameleoncount` | 一格一只变色龙，变了色的算数，灰的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `groundsteps` | 几块颜色并排，变色龙走到正在做的那一块，走过的留个影子 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `antpiles` | 几只蚂蚁各举一摞，摞多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `antcount` | 一排排蚂蚁，举着东西的算数，空手的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `antsteps` | 一路上几块，走到哪一步就举起哪一块，最后是蚁窝 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `owlposts` | 几根高低不同的木桩，上面各站一只猫头鹰，重点那只醒着 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `owlcount` | 一排排猫头鹰，睁眼的算数，睡着的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `moonsteps` | 月亮一步步走过树枝，走到正在做的那一步就圆了，猫头鹰站在前面 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `coffeefunnel` | 一只漏斗，一层多宽数就多大，名字在左、数在右 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `beancount` | 一排排咖啡豆，留下的是亮的，滤掉的是暗的 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `poursteps` | 一排杯子，壶正倒到做着的那一步，后面的还空着 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `leaprow` | 几只跳在半空的袋鼠，脚离地多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `kangaroocount` | 一排排袋鼠，有颜色的算数，暗影不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `hopsteps` | 一步一道弧线，袋鼠跳在正在做的那一步上 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `cratepiles` | 几摞箱子，摞多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `parachutecount` | 一排排降落伞，有颜色的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `landsteps` | 降落伞一步步往下，最后一步落在靶心上 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `tornstrips` | 几条海报，撕到多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `tornscraps` | 一排排撕下来的纸片，有脸的算数，空白的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `tornlayers` | 同一张海报，一步比一步撕得深 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `opartbulges` | 条纹里鼓起几颗球，面积多大数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `opartdiscs` | 一排排圆点，鼓起来的算数，瘪的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `opartswell` | 同一片条纹，球一步比一步大 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `heatspots` | 几处热斑，面积多大数就多大，越大越亮 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `heatcount` | 一排排热斑，还热的算数，凉了的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `heatsteps` | 同一处热斑，一步比一步热 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `dottrees` | 几棵树，树冠上的点越多数就越大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `dotflowers` | 一排排七个点拼的小花，有颜色的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `dotsteps` | 同一幅圆画，点越来越多，到这一步成形 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `scanbottles` | 几只水瓶，瓶子多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `scanthings` | 一排排小东西，看得见的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `scanbelt` | 传送带上一串包，轮到的那只看得见里面 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `receiptslips` | 几张小票从机器里吐出来，多长数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `receiptcount` | 一排排小票，白的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `receiptprint` | 一张票越打越长，每步多一行 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `lightdoors` | 几扇门，门多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `lightpanes` | 一排排窗，开着的算数，关着的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `lightopening` | 同一扇窗，帘子一步比一步高 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `cowedges` | 几根楔子，立多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `cosplits` | 一排排方块，劈开的算数，整块的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `codriving` | 同一块黑的，楔子一步比一步深 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `memphistowers` | 几块歪积木，积木多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `memphistiles` | 一排排小积木，有花纹的算数，没花纹的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `memphisstack` | 一步叠一块，叠到第几步看高矮 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `linkclimbs` | 几条往上爬的连线，爬多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `linkstars` | 一排排星星，连成的算数，还是点的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `linkboat` | 同一条船，一步比一步完整 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `mazetowers` | 几座立着的迷宫，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `mazeknots` | 一排排小迷宫，走通的算数，没走通的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `mazewalk` | 同一座迷宫，红线一步比一步深 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `foldstrips` | 几条折起来的纸，立多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `foldplanes` | 一排排纸，折成飞机的算数，没折的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `foldsteps` | 同一张纸，一步多折一下 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `impossiblepillars` | 几根柱子，多高数就多大，横梁前后乱穿 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `impossiblecount` | 一排排小三角，有颜色的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `impossiblestairs` | 一级比一级高，球停在正做的那级 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `kaleidoflowers` | 几朵花，占多大地方数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `kaleidocount` | 一排排小花，有颜色的算数，暗的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `kaleidoopen` | 一朵花越开越满，每步多三瓣 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `popupstacks` | 几摞窗口，摞多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `popupcount` | 一排排小窗口，亮的算数，暗的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `popuploading` | 同一个窗口，进度条一步比一步满 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `headhorizons` | 几个头像，里面的地平线多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `headcount` | 一排排小头像，里面有风景的算数，空的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `headfilling` | 同一个头像，每步里面多一重山 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `clipsizes` | 几张手剪的纸片，占多大地方数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `cutoutcount` | 一排排小纸片，有颜色的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `clippasting` | 一张纸越贴越满，每步多一片 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `explodedlayers` | 一层层圆饼，每层多厚数就多大，名字写在右边 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `burgercount` | 一排排小汉堡，有颜色的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `burgerbuilding` | 一个汉堡越叠越高，每步多一层 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `blackoutbars` | 几栏涂黑的字，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `blackoutpages` | 一排排稿纸，黄的算数，涂黑的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `blackoutdrafts` | 同一页纸，一步比一步划得多 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `cluestrips` | 几张纸条，多长数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `cluepins` | 一排排图钉，红的算数、串在一根线上，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `cluetrail` | 几张照片，红线拉到第几张就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `tarotcards` | 几张从桌边抽出来的牌，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `tarotcount` | 一排排小牌，翻开的算数，扣着的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `tarotspread` | 一步一张牌，翻到第几张就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `scratchpiles` | 几堆刮痕，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `scratchcount` | 一排排刮开的圆，有颜色的算数，灰的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `scratchsteps` | 同一个圆窗，一步比一步刮得多 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `pipetowers` | 几根立在总管上的水管，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `dropcount` | 一排排水滴，蓝的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `pipesteps` | 一条水管几节接口，水流到第几节就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `greekcolumns` | 几根石柱，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `runnercount` | 一排排长跑手，黑的算数，淡的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `torchrelay` | 几个人接力，火把在谁手里就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `facepaint` | 几张一样大的脸，油彩画到多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `facecount` | 一排排小脸，画好的算数，空着的不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `facesteps` | 一步一张脸，画到第几张就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `treestumps` | 几截木桩，锯多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `treecount` | 一排排小圆木，空印子不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `treegrow` | 一步多一圈，长到第几截就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `coasterheights` | 几座架子架着轨道，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `coastercount` | 一排排小车，坐着人的算数，空车不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `coasterride` | 一步一个坡，小车开到第几个就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `butterflycases` | 几只标本盒，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `butterflycount` | 一排排小蝴蝶，淡影子不算 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `butterflygrow` | 从卵到蝴蝶，长到哪一样就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `rocketlaunch` | 几枚拖着烟的火箭，飞多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `rocketcount` | 一排排小火箭，点着火的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `rocketvoyage` | 一步一颗星，火箭停在第几颗就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `discocolumns` | 几根格子灯柱，爬多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `discocount` | 一排排小镜面球，亮着的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `discolamps` | 一步一盏灯，亮到第几盏就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `zenstones` | 几块立着的石头，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `zenpebbles` | 一排排沙圈，里面有石头的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `zenpath` | 一步一块踏脚石，红的是现在这一步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `radarheights` | 几个升起来的亮点，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `radarcount` | 一排排小屏，亮着的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `radarsweep` | 一步一块屏，扫到第几块就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `chalkbars` | 几根粉笔涂满的柱子，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `chalkstars` | 一排排粉笔星，涂满的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `chalkhouse` | 一步添几笔，画到第几步就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `notepiles` | 几摞贴起来的便签，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `notecount` | 一排排便签，写了字的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `notelanes` | 一步一栏，便签挪到第几栏就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `bonelength` | 几根立着的骨头，多长数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `shellcount` | 一排排螺形化石，完整的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `bonerebuilt` | 一步多拼几块，拼到第几步就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `tilewalls` | 几摞平放的牌，多高数就多大 | `box`、`items` 2–7 个（`name`、`value`，都大于 0，相差别太多） | `focus` 第几个是重点；`unit` 单位；`size` 字号 |
| `tilecount` | 一排排牌，翻开的算数 | `box`、`count` 1–100 | `lit` 算数的几个（不写就全算） |
| `tileturns` | 一步翻一张，翻到第几张就是第几步 | `box`、`items` 2–6 步 | `focus` 走到第几步（不写就到头了）；`size` 字号 |
| `rays` | 半圆放射线，一根对应一格 | `box` | `count` 8–120、`lit` 亮起几根、`full` 画整圈（从十二点顺时针亮起） |
| `seats` | 扇形座位，一格代表一个；没亮的在后排两端 | `box`、`count` 40–2000 | `lit` 亮起几格 |
| `heap` | 一颗一个的球堆：左边靠墙堆成三角（被挡住），右边排成方（过去了） | `box`、`count` 3–300 | `passed` 0–100、`color` 球、`wall` 墙的颜色 |
| `gauge` | 半圆按比例切开 | `box`、`share` 0.01–0.99 | `color` 这一份、`rest` 其余 |
| `peaks` | 一座山一个数，山脚同线，高度就是数值 | `box`、`items` 1–10 个（`value`，可写 `name`、`label`） | `focus` 石青金边的那座；某一项 `bare: true` 画成秃山；`spread` 0.8–3 山脚重叠多少 |
| `river` | 从左到右一条水，每段的宽度就是数值 | `box`、`items` 1–6 段（`value`） | 每段 `color`，`mud` 是浊水、`line` 是石绿；`sway` 0–80 起伏 |
| `track` | 一条线路，从左到右的长度就是数值，每段换一条线 | `box`、`items` 1–7 段（`value`，可写 `name`、`label`、`line` 1–5） | `unit` 单位；`ticks` 一个白点一个单位（要整数、每单位至少 22px）；`scale` 整条线代表多少，两条线比长短要写一样；`rest` 没走的部分画成虚线，`rest_end` 是否画终点站；`climb` 上下错开多少 |
| `merge` | 几条线并进主线，只表示合并，不表示数值 | `box`、`items` 2–7 条（`name`、`line`） | `main` 主线是哪条；`stops` 并线后的站，0–1 从小到大，最多 6 个；`lead` 并线前走多长 |
| `bricks` | 一堆一堆的砖，一块就是一个人或一次 | `box`、`items` 1–8 堆（`value` 整数 1–400，合计 ≤ 600；可写 `name`、`label`、`lit`、`columns`） | `columns` 每排几块；`gap` 堆间隔几块；`focus` 整堆变重点色，`lit` 只变其中几块；`hero` 小人站在哪一堆上 |
| `level` | 一段横版关卡，坑宽严格等于格数 | `box`、`items` 1–24 段，每段写 `land` 或 `pit`（格数） | `tile` 每格多大；`depth` 地面几格厚；`cell` 像素大小；`land` 可加 `hero`、`flag`（`"off"` 是没走到）；`pit` 可加 `jump` 能跳几格、`pad` 垫几格、`bricks` 填几块、`hero` |
| `panes` | 一扇铅条窗切成几份，露出来的玻璃面积就是份额 | `box`、`items` 2–6 份（`value`；可写 `name`、`label`、`pieces` 1–6 块、`todo` 还没着落的灰玻璃、`color` 1–5） | `focus` 重点那份用重点色和最大的数字；`lead` 粗铅条宽；`size` 重点数字最大字号；`light` 要不要斜光带；`seed` 换一种切法 |
| `window` | 同一扇窗分几段，一块玻璃就是一个：散的、灰的、亮的 | `box`、`items` 1–5 段（`panes` 整数，合计 ≤ 120；`lit` 亮了几块，或 `[{color, count}]`；`loose` 还散着） | `fill` 先亮哪一边（`scatter`、`left`、`right`）；`lead` 段与段的铅条，`thin` 段内的铅条；`light` 要不要斜光带；`seed` 换一种切法 |
| `panels` | 一排分镜格，每格面积严格等于数值 | `box`、`items` 2–8 格（`value` 大于 0；可写 `name`、`label`、`dark`、`cut`、`scene`、`count`） | `unit` 单位；`focus` 哪一格变重点色；`gap` 格缝；`rows` 每行几格（不写就自动排成 1–3 行）；`min_width` 最窄多少；`cut` 让这一格左边的格线斜切；`scene` 可选 `cup`、`grip`、`point`、`button`、`envelope`、`person`、`clock` |
| `burst` | 一件主体冲出格子上沿，速度线围着它 | `box`、`subject`（同上面的 `scene`） | `out` 冲出主体高度的几成（0.05–0.5）；`slant` 左边线斜多少；`at` 主体的左右位置；`lines` 速度线几条；`fill` 格子底色 `accent`、`bg`、`ink` |
| `patches` | 几块补丁，一个叉就是一次；没做到的只剩针眼 | `box`、`items` 1–6 块（`value` 正整数；可写 `name`、`label`、`done` 已经缝好的） | `each` 一针代表几个（必须除得尽）；`unit` 单位；`focus` 重点那块用重点色；`columns` 每排几针；`size`、`name_size` 字号；`seed` 换一种手抖 |
| `darn` | 布上一个横贯的洞，从一边补到另一边，织满的面积就是完成度 | `box`（至少 360×180）、`share` 0–1 织满的比例 | `strung` 搭好线的比例（不小于 `share`）；`from` 从 `left` 或 `right` 开始补；`cloth: false` 不画周围的布；`needle: false` 不画针；`seed` 换一个洞形 |
| `leaves` | 一根枝上的叶子，一片就是一个：绿的留下，枯的流失 | `box`、`items` 1–6 段（`green`、`withered` 整数，合计 ≤ 90；可写 `name`、`label`） | `species` 辣椒 `chilli` 或咖啡 `coffee`；`fruit` 枝头要不要果；`clear` 给文字让开的一块；`size` 字号；`seed` 换一种长法 |
| `plant` | 一株标本，每条枝的长度就是数值 | `box`、`items`（`name`、`value`；可写 `label`、`withered` 枯枝、`fruit` 几颗果） | `focus` 重点那条枝；`species` 同上；`root`、`leaf` 要不要画根和叶；`size` 重点数字字号，`name_size` 名称字号 |
| `layers` | 地面以下的土层，上面的最近 | `box`、`items` 1–5 层（`value`；可写 `name`、`label`） | `unit` 单位；`focus` 重点那层的名字；`size` 字号；`scale` 一份多少像素 |
| `shaft` | 同一条地面线往下挖的几口井 | `box`、`items` 1–4 口（`value`；可写 `name`、`label`） | `each` 梯子一级代表多少；`unit` 单位；`focus` 桶停在哪口井；`size` 字号；`scale` 一份多少像素 |
| `mobile` | 一根平着的杆挂几个圆，支点按重量算好 | `box`、`items` 2–5 项（`name`、大于 0 的 `value`） | `unit` 单位；`focus` 重点色那一项，空字符串为不标；`size` 字号 |
| `counterweight` | 两边各挂几样，杆往重的一边倒 | `box`、`sides` 两边（`name`、`items` 1–4 项） | `unit` 单位；`focus` 重点色那一项；`size` 字号 |
| `offset` | 一件东西切成几条，按数值推开 | `box`、`object`（`clock`、`parcel`、`person`、`truck`、`shirt`、`paper`、`chair`）、`items` 2–6 条（`name`、`value`，负数往左） | `unit` 单位；`size` 字号；`key` 图例文字 |
| `realign` | 同一件东西，推开和合上 | `box`、`object`、`items` 2–6 条（`name`、`before`、`after`）、`titles` 两个词 | `unit` 单位；`size` 字号；`key` 图例文字 |
| `stream` | 一条越流越窄的宽河 | `box`、`total` 总数、`lost` 1–5 项（`name`、`value`）、`rest`（`name`、`value`） | `name` 源头写什么；`unit` 单位；`size` 字号；`bend` 内圈半径 |
| `confluence` | 几股水并排汇成一条河 | `box`、`items` 2–6 项（`name`、`value`） | `focus` 重点那股；`unit` 单位；`size` 字号；`bend` 内圈半径 |
| `doors` | 一道套一道的门洞，面积就是数值，最里面亮灯 | `box`、`items` 2–5 项（`name`、`value`，从外到里一道比一道少） | `unit` 单位；`size` 字号；`shadow` 页面里纸影的名字，不写就是平的 |
| `litwindows` | 一栋屋，一扇窗是一个，没做到的关着 | `box`、`count` 一共几扇（2–120）、`dark` 关着几扇 | `which` 关着的是第几扇；`columns` 每排几扇；`shadow` 同上 |
| `weave` | 一条越织越宽的带子，一根线是一个单位 | `box`、`items` 3–24 项（`name`、`value`，只增不减） | `per` 一根线代表几个；`unit` 单位；`focus` 从头到尾标红的前几根；`show` 标哪几项的数；`size` 字号 |
| `stamps` | 一枚花是一个，没做到的是红虚线圈 | `box`、`count` 一共几枚（2–120）、`missing` 没做到几枚 | `which` 没做到的是第几枚；`columns` 每排几枚 |
| `galaxy` | 一颗星是一个，每段时间一样宽，越来越密 | `box`、`items` 2–24 项（`name`、`value`） | `per` 一颗代表几个；`first` 给第一颗写名字并标成重点色；`show` 写哪几段的名字；`size` 字号 |
| `constellation` | 有名字的星，线是它们之间的关系 | `box`、`items` 3–16 项（`name`、`at` [左右, 上下] 0–1）、`links` 真有关系的两两名字 | `focus` 重点的那一颗；`size` 字号 |
| `moons` | 月亮亮着的面积就是百分之几 | `box`、`items` 1–6 项（`name`、`value` 1–100） | `focus` 重点的那一个；`size` 字号 |
| `vase` | 几份叠在一只瓶上，花纹带的高度就是数，瓶颈留白 | `box`（至少 300 高）、`items` 1–5 项（`name`、`value`），从瓶底往上 | `focus` 重点的那一圈；`unit` 单位；`size` 字号 |
| `sea` | 一片海水纹是一个 | `box`、`count` 1–400 | `last` 最后几片用重点色 |
| `bowl` | 一只碗，裂缝是出过的事，锔钉是补过的地方 | `box`、`staples` 每道裂缝几枚钉（最多 3 道，每道 1–6） | 没碎过写 `[]` |
| `rooms` | 一栋切开的楼，一间房是一份，面积就是数 | `box`、`items` 2–8 项（`name`、`value`），从大到小 | 每项可写 `scene`：`sofa`、`cook`、`bath`、`desk`、`read`、`dinner`、`cat`、`paint`、`repair`、`meet`、`tv`、`plant`、`store`，要和内容对得上；`focus` 亮灯的那间；`unit` 单位；`shape` 每层几间，如 `[1, 2, 2]`；`size` 字号；`wall` 白天用 `ink` |
| `households` | 一格是一户，亮灯的是做到的 | `box`、`count` 1–60、`lit` 亮着几户 | `which` 亮的是第几户（从 1 数）；`columns` 每层几户；`wall` 白天用 `ink` |
| `lid` | 盒盖上一圈花瓣，一瓣是一个 | `box`（至少 300 高，左右留出名字）、`items` 1–6 组（`name`、整数 `value`），合计 6–60 | `focus` 金色的那组；`unit` 单位；`size` 字号 |
| `polish` | 同一只蝴蝶 96 片，磨出来百分之几就亮几片 | `box`、`items` 1–3 项（`name`、`value` 0–100） | `size` 字号 |
| `tesserae` | 一片贝是一个，铺满一块 | `box`、`count` 1–1500 | `last` 最后几片用金色 |
| `waves` | 几道翻卷的浪，从水面量起，浪高就是数 | `box`、`items` 2–5 道（`name`、`value`），最小的至少是最大的十分之一 | `focus` 朱红的那道；`unit` 单位；`size` 字号 |
| `draught` | 同一条船，吃水多深就是数 | `box`、`items` 1–3 条（`name`、`value`、`load` 甲板上 0–15 箱） | `unit` 单位；`size` 字号 |
| `adrift` | 海里漂着的箱子，一箱是一个 | `box`、`count` 1–40 | — |
| `bloom` | 按占比滴成一圈套一圈，再拨成一朵花，颜色的面积就是占比 | `box`、`items` 2–5 份（`name`、`value`），最小的不低于 3% | `unit` 单位；`legend` `right` 或 `none`；`size` 字号 |
| `combed` | 同一张纸梳到百分之几，左边就整齐到哪里 | `box`、`items` 1–3 张（`name`、`value` 0–100） | `size` 字号 |
| `papers` | 一张小花纸是一个，没做的是空框 | `box`、`count` 1–40 | `done` 做好几张 |
| `beam` | 一根梁分几段，木头多长数就多大，红的是交接 | `box`、`items` 2–5 段（`name`、`value`），最短的不低于 7% | `unit` 单位；`focus` 重点那段的名字；`size` 字号 |
| `fit` | 榫头插进卯眼百分之几，露多少红就差多少 | `box`、`items` 1–3 处（`name`、`value` 0–100） | `size` 字号 |
| `pegs` | 一根销是一个，没做的是空孔 | `box`、`count` 1–60 | `done` 做好几个 |
| `troupe` | 几个皮影角色站在一个台上，身量多高数就多大 | `box`、`items` 2–4 个（`name`、`value`），最小的不低于最大的十分之一 | `unit` 单位；`focus` 重点那个的名字；`as` 指定角色（`chick`、`hen`、`rooster`、`general`、`elder`、`keeper`）；`size` 字号 |
| `lanterns` | 一盏灯笼是一个，没做的不亮 | `box`、`count` 1–40 | `done` 亮了几盏 |
| `audience` | 一个人头是一个人 | `box`、`count` 1–1500 | — |
| `exposure` | 一张蓝晒分几格晒，一格多宽就是多少，越久越蓝，一枝蕨横过去 | `box`、`items` 2–5 格（`value`，`name` 可不写） | `unit` 单位；`focus` 重点那格的名字；`size` 字号 |
| `fronds` | 几样东西压在一张蓝纸上，影子多高数就多大 | `box`、`items` 2–5 个（`name`、`value`），最小的不低于最大的百分之十二 | `unit` 单位；`focus` 最白的那个；`as` 换东西（`fern`、`umbel`、`ginkgo`、`sprig`、`feather`、`shirt`、`key`、`bottle`、`bulb`、`cup`）；`size` 字号 |
| `pressed` | 一枚白影子是一个，没做的只剩淡影 | `box`、`count` 1–60 | `done` 晒好几枚；`as` 全用同一样东西 |
| `nest` | 一口藻井，方套方，一个方的面积就是一个数，名字写在右边 | `box`、`items` 2–6 层（`name`、`value`），从大到小 | `unit` 单位；`size` 字号 |
| `coffers` | 一格天花是一个，没做的是空格 | `box`、`count` 1–100 | `done` 画好几格；`fallen` 为真时没画的是掉了的黑洞 |
| `petals` | 一朵大花，一瓣是一个，没做的没上色 | `box`、`count` 3–24 | `done` 上了色的几瓣 |
| `gates` | 白墙上的几道圆门，门洞的面积就是数，数在门上，名字在地面 | `box`、`items` 2–5 个（`name`、`value`） | `focus` 第几个标红；`unit` 单位；`size` 字号 |
| `passage` | 门套着门，离得越远画得越小，名字写在右边 | `box`、`items` 2–5 道（`name`、`value` 是离起点多远，从近到远） | `unit` 单位；`size` 字号 |
| `windows` | 一墙漏窗，一扇是一个，没开的是空窗洞 | `box`、`count` 1–60 | `done` 开了几扇 |
| `size_words` | 几个词，字号就是数值 | `box`、`items` 2–6 项（`name`、`value`；可写 `label`） | `focus` 重点那个词；`unit` 单位；`way` 一行 `row`、一大带几小 `lead`、下楼梯 `stairs`；`size` 标签字号；`gap` 间距；`scale` 一个单位多少像素（两页要比就写成一样） |
| `word_wall` | 几行字各自撑满同一个宽度，拼成一面墙 | `box`、`rows` 几行文字 | `lead` 和整面墙一样高的一个词；`focus` 用重点色的那一行；`gap` 行距 |
| `split` | 一块面积分成深浅两边，深色正好占这么多 | `box`、`share` 0–1 | `edge` 交界线：`cup` 杯子和月亮（50%–78%）、`fingers` 咬合的圆齿（20%–80%）、`sun` 太阳和月亮（25%–75%）、`swell` 海面（8%–92%）、`roofs` 屋顶（12%–88%）、`plain` 直线（3%–97%）；`dark`、`light` 两边的字（`name`、`label`）；`size`、`name_size` 字号 |
| `tide` | 一期一行，深色从左往右推 | `box`、`items` 2–6 期（`value`；可写 `name`、`label`） | `total` 整体（默认 100）；`unit` 单位；`rest` 亮的那边叫什么；`size` 字号 |
| `shadows` | 同一件小东西的几条影子，影长就是数值 | `box`、`items` 1–6 项（`name`、`value`；可写 `label`、`thing`） | `thing` 物件；`form` 楼 `tower` 或一整条 `post`；`each` 一层是多少；`focus` 重点那项的名字；`unit` 单位；`size` 字号；`scale` 一个单位多少像素；`wide` 影宽；`lean` 斜度 |
| `gnomon` | 一条横过全页的长影，切成几段当时间轴或占比 | `box`、`items` 1–6 段（`value`；可写 `name`、`label`、`note`） | `thing` 物件；`end` 影子的头 `pencil`／`cup`／`flat`；`thick` 影厚；`size` 字号；`thing_size` 物件大小；`focus` 重点那段的名字；`unit` 单位；`total` 目标总数；`goal` 目标处的字 |
| `shade` | 一件小东西，影子是另一件东西（不表示数值） | `box`、`thing`、`shadow` | `small` 物件高占 `box` 的几成；`lean` 斜度 |
| `tiles` | 一堆一堆的方格，几格就是几份 | `box`、`items` 1–6 堆（`value`；可写 `name`、`label`、总数 `of`） | `per` 一格代表多少；`unit` 单位；`focus` 重点那堆的名字；`about` 允许取整并在图例注明；`legend` 图例开关；`size` 字号；`on` 底色 `dark`、`pink`、`cream` |
| `assemble` | 用方块、四分之一圆和三角拼出的物件 | `box`、`rows` 几行字，一字一格 | `marks` 每格颜色 `a`、`b`、`f`；`count` 应有的块数，对不上报错；`loose` 把同一批积木拆散；`eye` 眼睛在哪一格；`on` 底色 |
| `glyph_count` | 一个字代表一个人或一件事，个数严格等于数值；排成数字、填满一个字，或像“众”一样往上堆 | `box`、`char`（一个字）；单个数写 `value`，几个数写 `items` 1–6 堆（`value` 正整数；可写 `name`、`label`、`lit`） | `shape` 排成的字或数字；`lit` 重点色的字数；`each` 一个字代表几个（必须除得尽，同时写 `unit`）；`arrange` `pile` 或 `rows`（配 `columns`）；`legend` 图例文字或 `false`；`gap`、`size` |
| `glyph_giant` | 一个大到冲出画面的字，标题自动住进笔画的空处 | `box`、`char`（一个字） | `scale` 字高是画面高的几倍（默认 1.5）；`at` 字的中心位置；`title` 1–4 行；`room` `blank` 空处或 `stroke` 反白写在笔画上；`lit` 用重点色的笔画编号；`size`、`smallest` 标题最大、最小字号 |
| `core` | 一件东西和它里面那块，里面的面积等于占比 | `box`（至少 240×180）、`share` 0.03–0.8 | `body` 外形：`egg`、`pebble`、`capsule`、`puddle`；`side` 里面那块靠 `left`、`right` 或 `center`；`inner`、`rest` 两块的字 `{name, label}`；`size`、`name_size` 字号 |
| `slices` | 一件东西竖着切成几段、上下错开，每段面积等于数值 | `box`、`items` 2–6 段（`value` 大于 0；可写 `name`、`label`） | `body` 外形；`focus` 重点那段用重点色；`gap` 缝宽；`lift` 错开多少；`size`、`name_size` 字号 |
| `ribbon_length` | 一条折纸带，每段多长就是多少 | `box`、`items` 1–8 段（`value`；可写 `name`、`label`） | `focus` 重点那段的名字；`unit` 单位；`way` 来回折 `fold` 或一级一级 `steps`；`size` 字号；`thick` 带宽；`scale` 一个单位多少像素（两条带子要比就写成一样） |
| `ribbon_digits` | 用带子折出来的数字 | `box`、`text` 1–4 位数字 | `focus` 第几位用重点色；`thick` 带宽；`gap` 字距 |
| `ridges` | 一组一组的平行线，拱多高就是多少，前面的遮住后面的 | `box`、`items` 2–14 组（`value`；可写 `at` 0–1 的位置、`name`、`label`） | `lines` 每组 3–12 条；`reach` 最高的拱多少像素；`wide` 拱宽；`ticks` 横轴刻度；`focus` 重点那组；`clear` 留给文字的框；`night` 深色反转；`size` 字号 |
| `calm` | 同一片线从左走到右，每一段抖得多大就是多少 | `box`、`items` 2–5 段（`value`；可写 `name`、`label`、`y`） | `unit` 单位；`pitch` 线距；`swing` 最大的抖动多少像素；`focus` 重点那段；`clear` 留给文字的框；`night` 深色反转；`size`、`name_size` 字号 |

- `color` 可选 `ink`、`accent`、`muted`、`context`、`border`，不接受色值。
- `id` 默认 `texture-diagram`，自定义须以 `-diagram` 结尾；分镜里 `visual.carrier` 写 `diagram`。
- 换 `seed` 就换一只手：形状大小不变，只有手工痕迹不同。
- 画材是画法，不是装饰。先按 `references/visual-ideas.md` 想清楚这页要说什么，再选画材。
- `ink-space` 用 `brush`、`wash`、`drops`、`seal`；`riso-duotone` 用 `halftone`、`overprint`；`woodcut` 用 `carve`；`clear-manual` 用 `isometric`、`dimension`；`papercut` 用 `scissor`；`art-deco` 用 `seats`、`rays`；`bauhaus` 用 `heap`、`gauge`；`qinglv` 用 `peaks`、`river`；`metro` 用 `track`、`merge`；`pixel` 用 `bricks`、`level`；`glass` 用 `panes`、`window`；`comic` 用 `panels`、`burst`；`stitch` 用 `patches`、`darn`；`botanic` 用 `leaves`、`plant`；`hanzi` 用 `glyph_count`、`glyph_giant`；`colossus` 用 `core`、`slices`；`ribbon` 用 `ribbon_length`、`ribbon_digits`；`linefield` 用 `ridges`、`calm`；`strata` 用 `layers`、`shaft`；`balance` 用 `mobile`、`counterweight`；`mahjong` 用 `tilewalls`、`tilecount`、`tileturns`；`fossil` 用 `bonelength`、`shellcount`、`bonerebuilt`；`stickies` 用 `notepiles`、`notecount`、`notelanes`；`blackboard` 用 `chalkbars`、`chalkstars`、`chalkhouse`；`radarscope` 用 `radarheights`、`radarcount`、`radarsweep`；`zengarden` 用 `zenstones`、`zenpebbles`、`zenpath`；`disco` 用 `discocolumns`、`discocount`、`discolamps`；`rocket` 用 `rocketlaunch`、`rocketcount`、`rocketvoyage`；`butterflies` 用 `butterflycases`、`butterflycount`、`butterflygrow`；`coaster` 用 `coasterheights`、`coastercount`、`coasterride`；`treering` 用 `treestumps`、`treecount`、`treegrow`；`opera` 用 `facepaint`、`facecount`、`facesteps`；`amphora` 用 `greekcolumns`、`runnercount`、`torchrelay`；`pipes` 用 `pipetowers`、`dropcount`、`pipesteps`；`scratch` 用 `scratchpiles`、`scratchcount`、`scratchsteps`；`tarot` 用 `tarotcards`、`tarotcount`、`tarotspread`；`clueboard` 用 `cluestrips`、`cluepins`、`cluetrail`；`blackout` 用 `blackoutbars`、`blackoutpages`、`blackoutdrafts`；`exploded` 用 `explodedlayers`、`burgercount`、`burgerbuilding`；`clippings` 用 `clipsizes`、`cutoutcount`、`clippasting`；`doubleexp` 用 `headhorizons`、`headcount`、`headfilling`；`popups` 用 `popupstacks`、`popupcount`、`popuploading`；`kaleido` 用 `kaleidoflowers`、`kaleidocount`、`kaleidoopen`；`impossible` 用 `impossiblepillars`、`impossiblecount`、`impossiblestairs`；`origami` 用 `foldstrips`、`foldplanes`、`foldsteps`；`maze` 用 `mazetowers`、`mazeknots`、`mazewalk`；`dotlink` 用 `linkclimbs`、`linkstars`、`linkboat`；`memphis` 用 `memphistowers`、`memphistiles`、`memphisstack`；`constructivist` 用 `cowedges`、`cosplits`、`codriving`；`lightroom` 用 `lightdoors`、`lightpanes`、`lightopening`；`receipt` 用 `receiptslips`、`receiptcount`、`receiptprint`；`scanner` 用 `scanbottles`、`scanthings`、`scanbelt`；`pointillist` 用 `dottrees`、`dotflowers`、`dotsteps`；`thermal` 用 `heatspots`、`heatcount`、`heatsteps`；`opart` 用 `opartbulges`、`opartdiscs`、`opartswell`；`torn` 用 `tornstrips`、`tornscraps`、`tornlayers`；`parachute` 用 `cratepiles`、`parachutecount`、`landsteps`；`kangaroo` 用 `leaprow`、`kangaroocount`、`hopsteps`；`coffee` 用 `coffeefunnel`、`beancount`、`poursteps`；`owl` 用 `owlposts`、`owlcount`、`moonsteps`；`ants` 用 `antpiles`、`antcount`、`antsteps`；`chameleon` 用 `groundrow`、`chameleoncount`、`groundsteps`；`snail` 用 `climbrow`、`snailcount`、`crawlsteps`；`magnet` 用 `barrow`、`clipcount`、`pullsteps`；`octopus` 用 `armrow`、`pupcount`、`holdsteps`；`lights` 用 `lamprow`、`lampcount`、`gosteps`；`piggy` 用 `coinrow`、`coincount`、`fillsteps`；`snowball` 用 `ballrow`、`snowmen`、`rollsteps`；`giraffe` 用 `neckrow`、`birdcount`、`tallsteps`；`plug` 用 `postrow`、`bulbcount`、`lightsteps`；`keys` 用 `keyrow`、`keycount`、`locksteps`；`bucket` 用 `boardrow`、`pailcount`、`mendsteps`；`train` 用 `cargorow`、`wagoncount`、`couplesteps`；`jigsaw` 用 `piecerow`、`piececount`、`piecesteps`；`elevator` 用 `shaftrow`、`buttoncount`、`ridesteps`；`eggs` 用 `eggrow`、`broodcount`、`hatchsteps`；`suitcase` 用 `caserow`、`rollcount`、`packsteps`；`laundry` 用 `towelrow`、`sockcount`、`drysteps`；`bowling` 用 `pinrow`、`pincount`、`pinsteps`；`abacus` 用 `beadrow`、`beadcount`、`beadsteps`；`toothpaste` 用 `tuberow`、`tubecount`、`tubesteps`；`ice` 用 `lollyrow`、`lollycount`、`lollysteps`；`parking` 用 `carqueue`、`lotcount`、`lotsteps`；`knit` 用 `scarfrow`、`stitchcount`、`knitsteps`；`dolls` 用 `dollrow`、`dollcount`、`dollsteps`；`blocktower` 用 `blocktowers`、`blockcount`、`blocksteps`；`balloon` 用 `balloonclimb`、`ballast`、`balloonsteps`；`archery` 用 `targetstrips`、`targethits`、`targetsteps`；`hourglass` 用 `sandtubes`、`sandglass`、`sandsteps`；`sushi` 用 `platestack`、`beltseats`、`beltsteps`；`pencil` 用 `pencilbars`、`pencilrun`、`pencilsteps`；`zipper` 用 `zipbars`、`ziprun`、`zipsteps`；`lighthouse` 用 `beamreach`、`beamsweep`、`lampstairs`；`billiards` 用 `ballroll`、`tenrack`、`cushionroute`；`domino` 用 `dominolanes`、`dominorun`、`knockon`；`gacha` 用 `capsulejar`、`capsuletubes`、`capsuleslide`；`ferris` 用 `wheelturns`、`gondolas`、`ferrisrim`；`honeycomb` 用 `honeyjars`、`combfill`、`beeline`；`piano` 用 `pianostrings`、`pianokeys`、`melody`；`cabinet` 用 `herbjars`、`drawerwall`、`herbpackets`；`steamer` 用 `steampiles`、`steamspread`、`steamcourse`；`flask` 用 `flasklevels`、`flaskrack`、`flaskchain`；`lantern` 用 `lampstrings`、`lampwall`、`lamprope`；`harbor` 用 `harborstacks`、`harboryard`、`harborroute`；`tangram` 用 `tangramshare`、`tangrambars`、`tangramcount`；`flapboard` 用 `flapstrips`、`flapwall`、`flaptable`；`vinyl` 用 `vinylstacks`、`vinylcrate`、`vinylsongs`；`kite` 用 `kiteheights`、`kiteflock`、`kitetail`；`stamp` 用 `stampsheet`、`stampstrips`、`postroute`；`chess` 用 `boardsquares`、`boardlanes`、`chesslineup`；`umbrella` 用 `brollies`、`canopyshares`、`raingauges`；`bookshelf` 用 `bookspines`、`bookpile`、`bookrack`；`deepsea` 用 `divebells`、`shoal`、`sounding`；`fan` 用 `openfans`、`pleats`、`foldscreen`；`terrace` 用 `paddies`、`stairfields`、`cascade`；`matchstick` 用 `burnt`、`matchbox`、`kindle`；`cake` 用 `wedges`、`sponge`、`candles`；`alpine` 用 `summits`、`ropeway`、`pinewood`；`pool` 用 `lanes`、`depths`、`floats`；`still` 用 `vessels`、`daylight`、`shelf`；`flock` 用 `flocks`、`skein`、`perch`；`bamboo` 用 `trays`、`baskets`、`mats`；`neon` 用 `tubes`、`nightline`、`signs`；`movement` 用 `gearing`、`drivetrain`、`handsweep`；`garden` 用 `gates`、`passage`、`windows`；`caisson` 用 `nest`、`coffers`、`petals`；`cyanotype` 用 `exposure`、`fronds`、`pressed`；`puppet` 用 `troupe`、`lanterns`、`audience`；`tenon` 用 `beam`、`fit`、`pegs`；`marble` 用 `bloom`、`combed`、`papers`；`surge` 用 `waves`、`draught`、`adrift`；`nacre` 用 `lid`、`polish`、`tesserae`；`cutaway` 用 `rooms`、`households`；`porcelain` 用 `vase`、`sea`、`bowl`；`starchart` 用 `galaxy`、`constellation`、`moons`；`guilloche` 用 `weave`、`stamps`；`paperlight` 用 `doors`、`litwindows`；`slip` 用 `offset`、`realign`；`taper` 用 `stream`、`confluence`；`typescale` 用 `size_words`、`word_wall`；`figureground` 用 `split`、`tide`；`longshadow` 用 `shadows`、`gnomon`、`shade`；`modular` 用 `tiles`、`assemble`；其余 4 套旗舰风格不用画材铺底，它们的禁用清单仍然有效。
- 自己画叠印时，用 `texture_kit.overlap(形状, 另一个凸多边形)` 求真正重叠的部分，颜色用 `chart_kit.overprint(蓝, 红, 纸)`。
- `seal` 只给 `ink-space` 用，全套一枚。
- 立体积木：x 朝右下，y 朝左下，z 朝上；两块不能占同一处地方。同一件东西要画几页时，直接用 `iso_kit.py` 的 `picture()` 和 `merge()`，每页共用一份零件表。
- `panes` 的铅条不算面积，露出来的玻璃误差小于 0.5%；灰玻璃在所有风格里都只表示“还没做到”。
- `panels` 的格子窄得放不下主体时会自动换行，还放不下就报错并说明最窄多宽；别为了好看改格子大小。
- 两种都是真文字，没有图形，导出后直接改字；改了数要重新生成，字号不会自己变。
- 比的是字号，不是墨迹高度；放不下、差距太小、最小的字低于 28px 时报错，不会悄悄改比例。
- 面积严格按数值，超出一条交界线能画的范围时报错并建议换一条，不会悄悄改比例。
- `box` 铺满全页时亮面就是页面底色，占比按整页算，注脚写“深色占整页 …”；没有铺满时亮面换成 `surface`。
- 影子只按垂直高度（斜影）或水平长度（贴地影）读数，严格按数值；放不下时报错，不会悄悄缩短。
- 一页只有一个光向：`gnomon` 是低太阳，不和 `shadows`、`shade` 放在同一页。
- 除不尽默认报错；写 `about: true` 才取整，图例会自动注明“四舍五入到整格”。
- 重点色不能放在粉底或奶白底上，写了会报错。
- 拼出来的数字和物件是图形，不可直接改字，同一个数要用真文字再写一遍。
- 字形从 `.fonts/NotoSansSC-Black.ttf` 里取，画出来是图形，**不可直接改字**；没装字体或缺这个字会用中文报错，不换别的字体。
- `glyph_giant` 放不下标题时会报错，并写出最大的空处有多大；换笔画少的字，或改 `scale`、`at`。
- 封面挑字的次序写在 `styles/hanzi.md` 的“选哪个字”。
- 两种都按真实轮廓的面积算，不按宽度。里面那块装不下、字放不下或某段不到 5% 时直接报错，并说出该换什么。
- 手画别的物件时用 `scripts/slice_shapes.py`：明暗、切口、断口和裁到页内都有现成函数。
- 画完量一遍：`layer_shapes.py depth <deck>`：层厚、井深和标的数值是否一致；`hang_shapes.py moments <page.svg> 支点X`：量平着的杆两边力矩是否相等；`house_shapes.py rooms <page.svg>`：量每间房的面积是不是按数值画的、亮着几户；`glaze_shapes.py scales <page.svg>`：数每一组里有几片水纹；`sky_shapes.py count <page.svg>`：数每一组里有几颗星；`engrave_shapes.py threads <page.svg> X [X …]`：数织带在某个横坐标上有几根线；`paper_shapes.py areas <page.svg>`：量每个洞是最大那个的百分之几；`slip_shapes.py measure <page.svg> Y [Y …]`：量每一条从哪里开始；`stream_shapes.py measure <page.svg> X0 Y0 X1 Y1`：量河在一条线上有多宽。
- 中心线长度严格按数值；放不下时报错，不会悄悄缩短。短的一段把字放在折角外侧。
- 折出来的数字是图形，不可直接改字，标题里要用真文字再写一遍。
- 线自动绕开 `clear` 和各段的字，框内一条线也没有；放不下时报错，不会让线穿过字。
- 平放时线距太密会报错；最小的一段不到最大的二十分之一时看起来就是平线，数字要写出来。
- `patches` 除不尽或超过 600 针会直接报错，并说出一针至少要代表几个，不会偷偷取整。
- `darn` 按面积算，不按宽度算：洞的两头窄，补到一半时分界线不一定在正中间。
- 叶子的大小、角度和位置有变化，但数量严格等于数据，叶子互不相碰。
- 叶、果、根只作示意时，注脚要写明；一套只画一种植物。
- 在 `cn-launch-stage` 上枯叶和绿叶的差别较小，那套不建议用 `leaves` 讲流失。
- 自己剪形状：光滑轮廓用 `texture_kit.snip()` 剪成短直线，叶子形的洞用 `leaf()`，和主体放进同一个 `<path fill-rule="evenodd">`；要按份量剪时用 `area()` 核对面积。

## 图表

预设的 `kit.chart.texture` 可设为 `halftone`、`brush`、`carve`、`scissor` 或 `flute`（几道竖槽），柱图、条图和瀑布图会自动用上。

- 柱条仍是精确的矩形，画材只在矩形内部留白，代表数值的那一端保持完整。
- `halftone` 时，重点项印实色，其余项印网点。
- 堆叠图各段相邻，不用画材。
- 用 `--native-charts` 导出可编辑图表时，画材会丢失，导出结果里会写明。
