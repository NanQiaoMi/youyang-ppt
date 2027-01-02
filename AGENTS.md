# AGENTS.md — 有样（`youyang-ppt`）仓库地图

## 1. 项目定位

`youyang-ppt` 是一个面向 Claude Code 的演示文稿设计师 Skill：将文档、笔记、网页或主题转化为设计感强、可编辑的原生 `.pptx`。

- **设计层（本项目维护）**：`skill/youyang-ppt/` — 负责访谈（`brief.json`）、叙事大纲（`outline.md` / G1）、旗舰风格 DNA 与样稿对比（`style.json` / G2）、分镜（`storyboard.json`）、三套动态语言编译（`apple` / `material` / `claude` → `animations.json`）与浏览器动画预演（G3）、生图与透明抠图（`image_pipeline.py`）、OFL 字体子集嵌入/回写（`fonts.py`）、反模板设计规则检查（`deck_lint.py`）、无头 Chrome 截图（`snapshot.py`）与 8 维视觉评审闭环（`visual_review.py` / G4）。
- **渲染与导出引擎（只读依赖）**：`vendor/ppt-master/`（固定版本 `hugohe3/ppt-master@v6.11.0`，commit `f2f03da8f81bea8eec6ab680809fcf106cb20041`）— 通过 `scripts/fetch_vendor.py` 拉取与校验，负责文档解析、SVG 技术质检、写入原生 `<p:timing>` 动画与 Morph、导出原生 `.pptx`。

## 2. 技术栈与目录结构

- **语言与环境**：Python 3.11+（`uv` 管理 `.venv`）、`pytest`、`jsonschema`、`python-pptx`、`Pillow`、`PyMuPDF`、`lxml`、`fontTools`、无头 Google Chrome / Chromium。
- **目录地图**：
  - `skill/youyang-ppt/`：Skill 主体
    - `SKILL.md`：7 阶段 + 审核关主控编排说明
    - `schemas/`：`brief`、`content_map`、`style`、`motion`、`storyboard`、`visual_review` JSON Schema
    - `scripts/`：`validate.py`、`content_analyze.py`（阶段 ②b 内容地图）、`archetype_fit.py`（内容形状 → 原型适配，`engine.py suggest-archetypes`）、`composition.py`（8 个常用原型的构图变体、推荐与模块位置）、`chart_kit.py`（数据 JSON + `style.json` → 8 种图表 SVG、图型推荐）、`diagram_kit.py`（节点 JSON → 6 种示意图 SVG）、`type_kit.py`（4 种整页文字画面）、`visual_idea.py`（`engine.py suggest-ideas`：按原文关系建议画面立意）、`idea_kit.py`（5 种有寓意的画法）、`iso_kit.py`（立体积木：排遮挡、合并图形、排引线）、`texture_kit.py`（401 种画材，图表经 `kit.chart.texture` 使用）、`cut_shapes.py`（形状的合并、剪切，以及只留看得见的部分，给下面各模块用）、`glyph_shapes.py`、`slice_shapes.py`、`ribbon_shapes.py`、`field_shapes.py`、`size_shapes.py`、`figure_shapes.py`、`shadow_shapes.py`、`grid_shapes.py`、`layer_shapes.py`、`hang_shapes.py`、`slip_shapes.py`、`stream_shapes.py`、`paper_shapes.py`、`engrave_shapes.py`、`sky_shapes.py`、`glaze_shapes.py`、`house_shapes.py`、`nacre_shapes.py`、`surge_shapes.py`、`marble_shapes.py`、`tenon_shapes.py`、`puppet_shapes.py`、`cyanotype_shapes.py`、`caisson_shapes.py`、`garden_shapes.py`、`movement_shapes.py`、`neon_shapes.py`、`basket_shapes.py`、`flock_shapes.py`、`still_shapes.py`、`pool_shapes.py`、`alpine_shapes.py`、`cake_shapes.py`、`match_shapes.py`、`terrace_shapes.py`、`fan_shapes.py`、`deepsea_shapes.py`、`bookshelf_shapes.py`、`umbrella_shapes.py`、`chess_shapes.py`、`stamp_shapes.py`、`kite_shapes.py`、`vinyl_shapes.py`、`flap_shapes.py`、`tangram_shapes.py`、`harbor_shapes.py`、`lantern_shapes.py`、`flask_shapes.py`、`steamer_shapes.py`、`cabinet_shapes.py`、`piano_shapes.py`、`honeycomb_shapes.py`、`ferris_shapes.py`、`gacha_shapes.py`、`domino_shapes.py`、`billiards_shapes.py`、`lighthouse_shapes.py`、`zipper_shapes.py`、`pencil_shapes.py`、`sushi_shapes.py`、`hourglass_shapes.py`、`archery_shapes.py`、`balloon_shapes.py`、`blocks_shapes.py`、`dolls_shapes.py`、`knit_shapes.py`、`parking_shapes.py`、`ice_shapes.py`、`toothpaste_shapes.py`、`abacus_shapes.py`、`bowling_shapes.py`、`laundry_shapes.py`、`suitcase_shapes.py`、`eggs_shapes.py`、`elevator_shapes.py`、`jigsaw_shapes.py`、`train_shapes.py`、`bucket_shapes.py`、`keys_shapes.py`、`plug_shapes.py`、`giraffe_shapes.py`、`snowball_shapes.py`、`piggy_shapes.py`、`lights_shapes.py`、`octopus_shapes.py`、`magnet_shapes.py`、`snail_shapes.py`、`chameleon_shapes.py`、`ants_shapes.py`、`owl_shapes.py`、`coffee_shapes.py`、`kangaroo_shapes.py`、`parachute_shapes.py`、`torn_shapes.py`、`opart_shapes.py`、`thermal_shapes.py`、`pointillist_shapes.py`、`scanner_shapes.py`、`receipt_shapes.py`、`lightroom_shapes.py`、`constructivist_shapes.py`、`memphis_shapes.py`、`dotlink_shapes.py`、`maze_shapes.py`、`origami_shapes.py`、`impossible_shapes.py`、`kaleido_shapes.py`、`popups_shapes.py`、`doubleexp_shapes.py`、`clippings_shapes.py`、`exploded_shapes.py`、`blackout_shapes.py`、`clueboard_shapes.py`、`tarot_shapes.py`、`scratch_shapes.py`、`pipes_shapes.py`、`amphora_shapes.py`、`opera_shapes.py`、`treering_shapes.py`、`coaster_shapes.py`、`butterflies_shapes.py`、`rocket_shapes.py`、`disco_shapes.py`、`zengarden_shapes.py`、`radarscope_shapes.py`、`blackboard_shapes.py`、`stickies_shapes.py`、`fossil_shapes.py`、`mahjong_shapes.py`（大字、整件物体、折纸带、线场、按值定字号、图底交界线、影子、拼格、土层、悬挂、错位、宽河、层叠纸、刻线、星图、瓷器花纹、切开的房间、贝片、海浪、湖染纸、木构件、皮影、蓝晒影子、藻井、园林门洞、齿轮与机芯零件、霓虹灯管、竹编器物、鸟群、桌上静物、泳池、雪山、蛋糕、火柴、梯田、折扇、深海、书架、雨伞、棋局、邮票、风筝、唱片、翻牌屏、七巧板、港口、灯笼、烧瓶、蒸笼、药柜、钢琴、巢脾、摩天轮、扭蛋机、骨牌、台球、灯塔、拉链、铅笔、寿司带、沙漏、箭靶、热气球、叠叠木、套娃、毛线、停车场、冰棍、牙膏、算盘、保龄球瓶、晾衣绳、行李箱、鸡蛋、老电梯、拼图、小火车、木桶、钥匙与挂锁、插线板与灯、长颈鹿与尺子、雪球与企鹅、存钱罐与硬币、红绿灯与小汽车、章鱼与它手里的东西、磁铁与回形针、蜗牛与树枝、变色龙与它脚下的色块、蚂蚁与它们举的饼干、猫头鹰、月亮与树枝、手冲壶、滤杯与咖啡豆、袋鼠与它跳过的弧线、降落伞、箱子与靶心、撕口、纸芯和小脸、黑白格、条纹和鼓起来的球、手印、脚印和一圈圈的热斑、互不相叠的圆点、半透的物件、包和红角框、小票、虚线和条形码、开了口子的墙、窗和染了色的光、黑块、红楔和斜放的条、歪积木和它们的花纹、带号码的点和连起来的线、走得通的迷宫和那条红线、折起来的纸：每个面一种深浅、搭不起来的三角、柱子和绕回原地的楼梯、镜子里一圈圈的花瓣和散开的碎片、老电脑的窗口、进度条、按钮和箭头、侧脸轮廓和里面的山、松林、落日和城、手剪的纸片、挖了洞的报纸、剪刀和胶带、拆成一层层、排在一根轴上的汉堡、涂黑的字行和划过的稿纸、软木墙、照片、图钉和红线、牌面上的太阳、月亮、星星和高塔、黑蜡上一笔笔刮出来的颜色、水管、接口、阀门和水滴、黑彩长跑手、回纹、陶瓶和石柱、脸谱、油彩、眉眼和绒球、年轮、树皮、木桩和小苗、轨道、架子、小车和举着手的人、蝴蝶、标本盒、毛虫和捕虫网、火箭、空箭体、烟柱和星球、镜面球、光束、舞台灯和跳舞地板、石头、沙纹、立石和踏脚石、雷达屏、扫描线、亮点和锁定框、粉笔线、黑板框、涂满的柱子和小人、便签、空位、大心和分栏的墙、骨架、长骨、螺形化石和凹印、麻将牌、牌摞、空位和牌桌的取形与裁切，折带另查相邻页接缝）、`vertical_text.py`（导出后把竖排标题的一列字合成一个可编辑的竖排文本框）、`solid_paths.py`（导出前在临时副本里把同一条路径中相叠的图形合成一块，免得 PowerPoint 挖空）、`chart_native.py`（`engine.py export --native-charts`：在临时副本里换成可编辑数据的原生图表）、`page_visuals.py`（画面载体识别与建议、版式重复与元素间距测量）、`style_registry.py`（旗舰风格名单与 `kit` 参数的唯一入口）、`style_recommend.py`（内容驱动的风格推荐）、`engine.py`、`slide_selector.py`、`style_samples.py`、`motion_plan.py`（按页面关系建议切换、核对导出动画）、`motion_compile.py`、`preview_motion.py`、`brand_apply.py`（品牌套用：从旧 PPT 提取、换重点色与可嵌入字体、放标志、检查）、`review_desk.py` + `review_desk.html`（`engine.py review`：看稿页面，翻页、对比、选稿、写意见并复制清单）、`page_variants.py`（`engine.py page-variants`：关键页一页多稿，比构图或比立意、对比页、选稿写回）、`image_pipeline.py`、`asset_kit.py`（透明素材 6 种摆放配方）、`asset_plan.py`（网关体检、配图建议、提示词防泄漏、失败回退）、`fonts.py`、`deck_lint.py`、`snapshot.py`、`visual_review.py`
    - `references/`：访谈/叙事/版式/排版/装饰/规则/自检规范；`styles/*.md` 与 `style-presets/{keynote-apple,editorial-magazine,swiss-data,cn-launch-stage,ink-space,riso-duotone,woodcut,clear-manual,papercut,art-deco,bauhaus,qinglv,metro,pixel,glass,comic,stitch,botanic,hanzi,colossus,ribbon,linefield,typescale,figureground,longshadow,modular,strata,balance,slip,taper,paperlight,guilloche,starchart,porcelain,cutaway,nacre,surge,marble,tenon,puppet,cyanotype,caisson,garden,movement,neon,bamboo,flock,still,pool,alpine,cake,matchstick,terrace,fan,deepsea,bookshelf,umbrella,chess,stamp,kite,vinyl,flapboard,tangram,harbor,lantern,flask,steamer,cabinet,piano,honeycomb,ferris,gacha,domino,billiards,lighthouse,zipper,pencil,sushi,hourglass,archery,balloon,blocktower,dolls,knit,parking,ice,toothpaste,abacus,bowling,laundry,suitcase,eggs,elevator,jigsaw,train,bucket,keys,plug,giraffe,snowball,piggy,lights,octopus,magnet,snail,chameleon,ants,owl,coffee,kangaroo,parachute,torn,opart,thermal,pointillist,scanner,receipt,lightroom,constructivist,memphis,dotlink,maze,origami,impossible,kaleido,popups,doubleexp,clippings,exploded,blackout,clueboard,tarot,scratch,pipes,amphora,opera,treering,coaster,butterflies,rocket,disco,zengarden,radarscope,blackboard,stickies,fossil,mahjong}.json`（147 套旗舰风格 DNA）及 legacy 预设；`exemplars/`（`keynote-apple` 13 张、`editorial-magazine` 16 张、`swiss-data` 14 张、`cn-launch-stage` 13 张 + `ink-space`、`riso-duotone`、`woodcut`、`clear-manual`、`papercut`、`art-deco`、`bauhaus`、`qinglv`、`metro`、`pixel`、`glass`、`comic`、`stitch`、`botanic`、`hanzi`、`colossus`、`ribbon`、`linefield`、`typescale`、`figureground`、`longshadow`、`modular`、`strata`、`balance`、`slip`、`taper`、`paperlight`、`guilloche`、`starchart`、`porcelain`、`cutaway`、`nacre`、`surge`、`marble`、`tenon`、`puppet`、`cyanotype`、`caisson`、`garden`、`movement`、`neon`、`bamboo`、`flock`、`still`、`pool`、`alpine`、`cake`、`matchstick`、`terrace`、`fan`、`deepsea`、`bookshelf`、`umbrella`、`chess`、`stamp`、`kite`、`vinyl`、`flapboard`、`tangram`、`harbor`、`lantern`、`flask`、`steamer`、`cabinet`、`piano`、`honeycomb`、`ferris`、`gacha`、`domino`、`billiards`、`lighthouse`、`zipper`、`pencil`、`sushi`、`hourglass`、`archery`、`balloon`、`blocktower`、`dolls`、`knit`、`parking`、`ice`、`toothpaste`、`abacus`、`bowling`、`laundry`、`suitcase`、`eggs`、`elevator`、`jigsaw`、`train`、`bucket`、`keys`、`plug`、`giraffe`、`snowball`、`piggy`、`lights`、`octopus`、`magnet`、`snail`、`chameleon`、`ants`、`owl`、`coffee`、`kangaroo`、`parachute`、`torn`、`opart`、`thermal`、`pointillist`、`scanner`、`receipt`、`lightroom`、`constructivist`、`memphis`、`dotlink`、`maze`、`origami`、`impossible`、`kaleido`、`popups`、`doubleexp`、`clippings`、`exploded`、`blackout`、`clueboard`、`tarot`、`scratch`、`pipes`、`amphora`、`opera`、`treering`、`coaster`、`butterflies`、`rocket`、`disco`、`zengarden`、`radarscope`、`blackboard`、`stickies`、`fossil`、`mahjong` 各 8 张 = 1200 张范例页，构图变体名为 `<原型>--<构图>`）；`motion/{apple,material,claude}.json`；`visual-review.md`、`typography.md`
  - `scripts/`：`fetch_vendor.py`（固定版本引擎拉取与校验）、`fetch_fonts.py`（按 `fonts.lock.json` 拉取并校验 OFL 字体到 `.fonts/`）
  - `fonts.lock.json`：Inter、Source Serif 4、Noto Sans SC、Noto Serif SC、霞鹜文楷轻便版、得意黑等 OFL 字体锁定清单
  - `.fonts/` / `vendor/ppt-master/`：本地字体与只读引擎（均被 `.gitignore` 忽略，不提交入 Git）
  - `samples/`：`product-launch/`（纯文本+apple+抠图）、`web-article/`（HTML+claude+配图+抠图）、`pdf-report/`（PDF+material+配图+抠图）；旗舰基准 `flowos-stage/`（cn-launch-stage）、`async-essay/`（editorial-magazine），lint 须 0 告警
  - `evals/`：M12 评测集（6 份虚构材料）、`run_eval.py` 评分与盲选脚本、`cold_start.py` 冷启动验收（隔离文件夹、匿名打分材料、对回名字）、M12 前基线（`baseline/`）、M12 结果（`m12/`）与结论 `report.md`、M13 素材与动效验收（`m13/`，结论见其 `README.md`）、M14 新画风整套实测与品牌套用验收（`m14/`）
  - `tests/`：单元与全链路集成测试（含反模板 lint、字体嵌入、范例页与视觉评审测试）
  - `docs/`：`blueprint.md`、`implementation-design.md`、`m0-m6-execution-plan.md`、`m9-aesthetic-plan.md`、`DECISIONS.md`、`spikes/`
  - `.github/workflows/ci.yml`：PR 与 `main` 分支 CI 门禁

## 3. 常用命令

```bash
# 拉取并校验只读引擎与 OFL 字体
python3 scripts/fetch_vendor.py
python3 scripts/fetch_vendor.py --check
python3 scripts/fetch_fonts.py

# 环境与引擎完整性检查
.venv/bin/python vendor/ppt-master/scripts/attribution_guard.py
.venv/bin/python skill/youyang-ppt/scripts/engine.py check-env

# 画页时每 2–4 页查一次；没通过的页不能进入视觉评审
.venv/bin/python skill/youyang-ppt/scripts/engine.py check-pages <deck>

# 运行全部测试
.venv/bin/pytest -v

# 仅跑全链路集成回归
.venv/bin/pytest -v tests/test_integration_pipeline.py
```

## 4. 禁止事项（Red Lines）

1. **严禁修改 `vendor/ppt-master/`**：不得修改、新增或删除其中任何文件；任何修改都会导致官方 `attribution_guard.py` 校验失败。
2. **严禁提交运行产物与密钥**：不得把 `.venv/`、`work/`、`vendor/ppt-master/`、`.fonts/`、`.env`、真实 API Key 或 `__pycache__/` 提交进 Git（环境变量只提供 `.env.example`）。
3. **严禁直推主分支或擅自合并 PR**：所有代码、配置和文档改动通过功能分支与 PR 交付，CI 全绿并经用户确认后再合并。
4. **保持两层文件边界**：所有对页面、样式、动画的修复都在 `outline.md` / `style.json` / `storyboard.json` / `svg_output/*.svg` 层完成，不要手改 `animations.json` 或绕过 `engine.py` 直接改动 `vendor/`。
