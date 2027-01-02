# 风格预设库

这里保存 `youyang-ppt` 的全部风格预设，分为两层：

1. **旗舰风格（`tier: "flagship"`，147 套）**：具备完整设计系统（风格 DNA 文档 `references/styles/<id>.md`、1280×720 网格、`type.roles` 角色字号阶梯、标志性构图母题与明确禁用清单）。**G2 默认从旗舰 147 套中选择候选**，每套在对比页展示 **封面 + 数据/KPI 页 + 图文页** 3 张样稿。
2. **经典兼容预设（`tier: "legacy"`，8 套）**：保留用于向后兼容与历史样例回归；如显式指定仍可生成 2 张样稿并落盘为 `style.json`。

风格不是简单换色板，而是一套有明确设计立场的网格、字排、图像与禁用规则系统。选择前先完成 `outline.md`，否则样稿会漂亮但没有内容。

---

## 1. 旗舰风格索引（`tier: "flagship"`，G2 默认首选）

| 文件 | 名称 | 风格 DNA 文档 | `visual_style` / `mode` | 动态语言 | 开源字体配对 | 最适合 |
|---|---|---|---|---|---|---|
| `keynote-apple.json` | 苹果发布会式 | `references/styles/keynote-apple.md` | `photo-editorial` / `showcase` | `apple` | Inter Display + 思源黑体 SC | 产品发布、愿景演讲、极简高留白叙事 |
| `editorial-magazine.json` | 杂志编辑风 | `references/styles/editorial-magazine.md` | `editorial` / `narrative` | `claude` | Source Serif 4 / 思源宋体 SC + 思源黑体 SC | 观点长文、品牌故事、研究专题、人物案例 |
| `swiss-data.json` | 瑞士极简 / 数据新闻 | `references/styles/swiss-data.md` | `data-journalism` / `pyramid` | `material` | Inter + 思源黑体 SC | 经营复盘、数据报告、技术基准、结论先行提案 |
| `cn-launch-stage.json` | 国内大厂发布会 | `references/styles/cn-launch-stage.md` | `dark-tech` / `showcase` | `apple` | Inter Display + 思源黑体 SC Heavy | 旗舰新品发布、大会主屏、强冲击数据与 3D 硬件 |
| `ink-space.json` | 东方留白 | `references/styles/ink-space.md` | `ink-notes` / `narrative` | `claude` | 霞鹜文楷轻便版 + Source Serif 4 | 文化、手艺、品牌故事、安静的演讲；不主动推荐给董事会、财务、合规与数据密集的汇报 |
| `woodcut.json` | 木刻版画 | `references/styles/woodcut.md` | `vintage-poster` / `narrative` | `claude` | 思源宋体黑 + Inter / 思源黑体 | 人物、历史、口述、行业故事、周年；不主动推荐给董事会、财务、合规与多系列数据 |
| `clear-manual.json` | 清晰手册 | `references/styles/clear-manual.md` | `blueprint` / `instructional` | `material` | Inter / 思源黑体 | 培训、操作指南、产品说明、安装维修；不主动推荐给煽情的发布会、人物与文化题材 |
| `papercut.json` | 剪纸拼贴 | `references/styles/papercut.md` | `paper-cut` / `narrative` | `material` | 思源黑体 900 | 教育、公益、社区活动、品牌故事、内部活动；不主动推荐给融资路演、经营复盘与合规材料 |
| `art-deco.json` | 装饰艺术 | `references/styles/art-deco.md` | `vintage-poster` / `showcase` | `apple` | 思源宋体 900 + Source Serif 4 | 年会、颁奖、周年庆、开幕首演、高端品牌；不主动推荐给培训、技术分享、经营复盘与合规材料 |
| `bauhaus.json` | 包豪斯几何 | `references/styles/bauhaus.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 设计、建筑、方法论、工作坊、流程改进；不主动推荐给董事会、合规、人物历史与抒情内容 |
| `qinglv.json` | 青绿长卷 | `references/styles/qinglv.md` | `ink-wash` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 文旅、城市、环保、国潮品牌、年度回顾；不主动推荐给董事会、技术分享与操作手册 |
| `metro.json` | 线路图 | `references/styles/metro.md` | `soft-rounded` / `narrative` | `material` | Inter + 思源黑体 900 | 流程优化、跨部门协作、路线图、客户旅程；不主动推荐给董事会、合规与抒情文化题材 |
| `pixel.json` | 像素游戏 | `references/styles/pixel.md` | `pixel-art` / `narrative` | `material` | Inter + 思源黑体 900 | 互联网产品、用户增长、新手引导、游戏、闯关式教学；不主动推荐给董事会、合规、融资路演与文化抒情 |
| `glass.json` | 彩窗 | `references/styles/glass.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 占比构成、预算、募资、共建、进度完成度；不主动推荐给董事会、合规与抒情文化题材 |
| `comic.json` | 漫画分镜 | `references/styles/comic.md` | `brutalist` / `narrative` | `material` | Inter + 思源黑体 900 | 流程复盘、用户体验、服务改进、时间与效率、故事开场；不主动推荐给董事会、合规与融资路演 |
| `stitch.json` | 十字绣 | `references/styles/stitch.md` | `sketch-notes` / `narrative` | `material` | 思源宋体 900 + 霞鹜文楷 | 长期改进、维修售后、社区互助、传承；不主动推荐给董事会、合规、产品发布与游戏 |
| `botanic.json` | 植物图谱 | `references/styles/botanic.md` | `editorial` / `narrative` | `material` | Source Serif 4 + 思源宋体 900，霞鹜文楷 | 客户留存、品牌与团队成长、农业食品、教育培养；不主动推荐给董事会、财务与合规题材 |
| `hanzi.json` | 汉字造像 | `references/styles/hanzi.md` | `brutalist` / `showcase` | `apple` | Inter + 思源黑体 900 | 社群与招募、团队文化、宣言倡议、观点演讲、汉字题材；不主动推荐给董事会、合规、路演与操作说明 |
| `colossus.json` | 一物巨像 | `references/styles/colossus.md` | `vintage-poster` / `showcase` | `apple` | Source Serif 4 + 思源宋体 900 | 单品发布、餐饮、消费品、只讲一件事；不主动推荐给董事会、财务、合规和操作指南 |
| `ribbon.json` | 折带 | `references/styles/ribbon.md` | `paper-cut` / `showcase` | `material` | Inter + 思源黑体 900 | 时间或预算去向、改版转型、分步计划、前后对比；不主动推荐给董事会、合规与抒情文化题材 |
| `linefield.json` | 线场 | `references/styles/linefield.md` | `swiss-minimal` / `narrative` | `apple` | Source Serif 4 + 思源宋体 900 | 健康睡眠、声音、监测、长期变化、从乱到稳的客户故事；不主动推荐给董事会、财务与合规 |
| `typescale.json` | 字号 | `references/styles/typescale.md` | `brutalist` / `showcase` | `apple` | Inter + 思源黑体 900 | 投票、排名、调研结果、话语权、观点与培训金句；不主动推荐给董事会、合规与操作说明 |
| `figureground.json` | 图底 | `references/styles/figureground.md` | `vintage-poster` / `showcase` | `material` | Inter + 思源黑体 900 | 取舍两难、合作共赢、前后对比、客户案例；不主动推荐给董事会、合规与操作指南 |
| `longshadow.json` | 长影 | `references/styles/longshadow.md` | `vintage-poster` / `showcase` | `apple` | 得意黑 + 思源黑体 | 预测展望、风险提示、长期投入、小事的大影响；不主动推荐给董事会、合规与抒情文化题材 |
| `modular.json` | 拼格 | `references/styles/modular.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 组件化与平台、团队协作、品牌识别、共同搭建；不主动推荐给董事会、合规与抒情文化题材 |
| `strata.json` | 地层 | `references/styles/strata.md` | `vintage-poster` / `showcase` | `material` | 思源宋体 900 | 来历、根因、复盘、技术债、观点长文；不主动推荐给董事会、合规与欢快的发布 |
| `balance.json` | 悬挂 | `references/styles/balance.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 客户集中度、取舍、预算、风险与依赖、分工；不主动推荐给操作步骤与文化题材 |
| `slip.json` | 错位 | `references/styles/slip.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 延误、偏差、错误率、返工、前后对比与客户案例；不主动推荐给文化、培训与构成占比 |
| `taper.json` | 宽流 | `references/styles/taper.md` | `swiss-minimal` / `showcase` | `material` | Inter + 思源黑体 900 | 漏斗、留存、去向、损耗、经营复盘；不主动推荐给文化、培训与操作指南 |
| `paperlight.json` | 纸雕光影 | `references/styles/paperlight.md` | `paper-cut` / `narrative` | `material` | Source Serif 4 + 思源宋体 900 | 品牌故事、阅读与公益、绘本亲子、夜间与居住、温暖的发布；不主动推荐给董事会、合规与操作指南 |
| `guilloche.json` | 钞纹细刻 | `references/styles/guilloche.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 信用与口碑、银行保险、百年老店、长期积累、客户案例；不主动推荐给操作指南与游戏 |
| `starchart.json` | 星图 | `references/styles/starchart.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 700 | 天文与探索、转介绍与关系网、知识脉络、安静的观点；不主动推荐给操作指南与正式汇报 |
| `porcelain.json` | 青花 | `references/styles/porcelain.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 瓷器与器物、家族与代际、文物修复、坏了又补好的故事；不主动推荐给操作指南与正式汇报 |
| `cutaway.json` | 剖面楼 | `references/styles/cutaway.md` | `vintage-poster` / `narrative` | `material` | Inter + 思源黑体 900 | 住户与物业、用电与家庭开支、办公空间、部门分工、一天做了什么；不主动推荐给董事会与数据密集的汇报 |
| `nacre.json` | 螺钿漆器 | `references/styles/nacre.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 慢工细活、珠宝钟表与器物、收藏与高定、花了很久才做成的东西；不主动推荐给操作指南与正式汇报 |
| `surge.json` | 海浪 | `references/styles/surge.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 出海与航运、大促旺季、风险与危机应对、起落很大的经历；不主动推荐给操作指南与正式汇报 |
| `marble.json` | 湖染纸 | `references/styles/marble.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 书籍与出版、文具文创、印染手工、构成占比、把一堆零碎理出头绪；不主动推荐给操作指南与正式汇报 |
| `tenon.json` | 榫卯 | `references/styles/tenon.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 团队分工与协作、流程交接、系统对接与上线、家具建筑与手工；不主动推荐给密集数据与正式汇报 |
| `puppet.json` | 皮影 | `references/styles/puppet.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 讲故事、人物与角色登场、民俗戏曲、文化活动；不主动推荐给密集数据与正式汇报 |
| `cyanotype.json` | 蓝晒 | `references/styles/cyanotype.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 标本与档案、摄影影像、田野手记、慢慢积累的成果；不主动推荐给多类别数据与正式汇报 |
| `caisson.json` | 藻井 | `references/styles/caisson.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 战略聚焦、层层筛选、年度取舍、石窟壁画与古建；不主动推荐给长清单与密集数据 |
| `garden.json` | 园林 | `references/styles/garden.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 参观路线与动线、展览文旅、服务入口与访客体验、改版前后；不主动推荐给密集数据与正式汇报 |
| `movement.json` | 机芯 | `references/styles/movement.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 精密制造与装配、交付节拍、工时与准时、工序协同；不主动推荐给文化温情题材与密集数据 |
| `neon.json` | 霓虹 | `references/styles/neon.md` | `vintage-poster` / `narrative` | `claude` | 得意黑 + Inter / 思源黑体 | 夜间经济、餐饮街区与夜市、门店开业与招牌、酒吧和演出、目标与完成；不主动推荐给密集数据与正式汇报 |
| `bamboo.json` | 竹编 | `references/styles/bamboo.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 社区互助与志愿、合作社与众人出力、手工艺与非遗、一起凑成一件事；不主动推荐给密集数据与正式汇报 |
| `flock.json` | 鸟群 | `references/styles/flock.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 人数与规模、观鸟与生态志愿、聚集与迁徙、团队扩张；不主动推荐给密集数据与正式汇报 |
| `still.json` | 静物 | `references/styles/still.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 手作、餐具与食器、家居与生活方式、小店四季、慢生活；不主动推荐给正式财务汇报、技术分享和多系列数据 |
| `pool.json` | 泳池 | `references/styles/pool.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 运动与健身、训练计划、夏季活动、场馆与会员、距离目标；不主动推荐给密集数据与正式汇报 |
| `alpine.json` | 雪山 | `references/styles/alpine.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 年度目标与里程碑、登山户外、滑雪与旅行、团队挑战；不主动推荐给密集数据与正式汇报 |
| `cake.json` | 蛋糕 | `references/styles/cake.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 占比与分成、甜品餐饮、庆生与周年、合伙方案；不主动推荐给密集数据与正式汇报 |
| `matchstick.json` | 火柴 | `references/styles/matchstick.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 点子与灵感、预算消耗、倒计时、试错复盘；不主动推荐给密集数据、消防安全与正式汇报 |
| `terrace.json` | 梯田 | `references/styles/terrace.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 乡村与粮食、长期积累、分层分级、年度复盘；不主动推荐给密集数据与技术架构 |
| `fan.json` | 折扇 | `references/styles/fan.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 老手艺与老字号、品牌焕新、逐步展开的计划；不主动推荐给密集数据与技术架构 |
| `deepsea.json` | 深海 | `references/styles/deepsea.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 用户调研、市场分析、追问原因、风险排查；不主动推荐给密集数据与财务报表 |
| `bookshelf.json` | 书架 | `references/styles/bookshelf.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 读书会与图书馆、培训与课程、知识整理、年度书单；不主动推荐给密集数据与技术架构 |
| `umbrella.json` | 雨伞 | `references/styles/umbrella.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 客流与门店、天气与季节、保险与保障、团队分工；不主动推荐给密集数据与技术架构 |
| `chess.json` | 棋局 | `references/styles/chess.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 竞争策略、价格战、谈判与取舍、角色分工；不主动推荐给密集数据与技术架构 |
| `stamp.json` | 邮票 | `references/styles/stamp.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 里程碑与年度计划、客户来信、城市与旅行、纪念与回顾；不主动推荐给密集数据与技术架构 |
| `kite.json` | 风筝 | `references/styles/kite.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 新业务与试点、目标、教育与亲子、春季活动；不主动推荐给密集数据与技术架构 |
| `vinyl.json` | 唱片 | `references/styles/vinyl.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 文化活动、品牌故事、音乐与播客、年度回顾；不主动推荐给密集数据与技术架构 |
| `flapboard.json` | 翻牌屏 | `references/styles/flapboard.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 时间表与排期、发布计划、项目进度、出行与城市服务；不主动推荐给长篇文字与文艺题材 |
| `tangram.json` | 七巧板 | `references/styles/tangram.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 人手与资源分配、业务组合、组织调整、亲子与教学；不主动推荐给密集数据与长时间轴 |
| `harbor.json` | 港口 | `references/styles/harbor.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 跨境与外贸、供应链与物流、仓储交付、销售出货；不主动推荐给文艺题材与纯概念讲解 |
| `lantern.json` | 灯笼 | `references/styles/lantern.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 老街与灯会、元宵与节庆、社区点亮、小店夜里开门；不主动推荐给经营汇报与科技发布 |
| `flask.json` | 烧瓶 | `references/styles/flask.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 研发与试错、配方与新品打样、实验结果、科普讲解；不主动推荐给文艺题材与节庆 |
| `steamer.json` | 蒸笼 | `references/styles/steamer.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 餐饮与菜单、新品上桌、后厨与出餐、讲趁热做完的事；不主动推荐给科技发布与严肃汇报 |
| `cabinet.json` | 药柜 | `references/styles/cabinet.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 问题诊断与客诉整改、中医药与养生、流程体检、对症下药的复盘；不主动推荐给科技发布与儿童内容 |
| `piano.json` | 钢琴 | `references/styles/piano.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 团队磨合与协作、音乐与艺术教育、练习和成长的故事、演奏会介绍；不主动推荐给硬核科技与财务细账 |
| `honeycomb.json` | 蜂巢 | `references/styles/honeycomb.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 人人出一份的集体成果、清单还差几格、蜜蜂与养蜂、一件一件攒出来的故事；不主动推荐给硬核科技与财务细账 |
| `ferris.json` | 摩天轮 | `references/styles/ferris.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 一年一轮、四季与十二个月、循环往复、游乐园与文旅夜场；不主动推荐给财务细账和制造交付 |
| `gacha.json` | 扭蛋机 | `references/styles/gacha.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 抽样与抽检、概率与分布、扭蛋与盲盒、玩具与潮玩、把一批东西拆开看；不主动推荐给财务细账，也不拿来鼓动多抽几次 |
| `domino.json` | 多米诺 | `references/styles/domino.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 连锁反应、上下游影响、及时止损、牵一发动全身的故事；不主动推荐给财务细账与轻松喜庆的场合 |
| `billiards.json` | 台球 | `references/styles/billiards.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 先做哪件后做哪件、换个角度绕过去、连续得分的故事、台球与运动休闲；不主动推荐给财务细账和庄重场合 |
| `lighthouse.json` | 灯塔 | `references/styles/lighthouse.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 值守与预警、照亮盲区、看得见多远、长期守望；不主动推荐给出海航运与年度战略聚焦 |
| `zipper.json` | 拉链 | `references/styles/zipper.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 两边合并、逐项对齐、整合进度、服装与缝纫；不主动推荐给财务细账与硬核科技 |
| `pencil.json` | 铅笔 | `references/styles/pencil.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 额度与余量、用掉多少还剩多少、省着用、美术与写作；不主动推荐给硬核科技与人物故事 |
| `sushi.json` | 回转寿司 | `references/styles/sushi.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 挑选与取舍、需求池、一共几个拿了几个、餐饮与日料；不主动推荐给严肃财报与人物故事 |
| `hourglass.json` | 沙漏 | `references/styles/hourglass.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 工期与截止日、还剩几周、时间不够怎么排、节奏与耐心；不主动推荐给增长故事与硬核科技 |
| `archery.json` | 射箭 | `references/styles/archery.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 预测准不准、偏差与校准、命中率、一轮轮往目标上靠；不主动推荐给只讲规模增长的故事与严肃公文 |
| `balloon.json` | 热气球 | `references/styles/balloon.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 做减法、停掉老项目、减负与轻装上阵、精简流程；不主动推荐给硬核科技与严肃公文 |
| `blocktower.json` | 叠叠木 | `references/styles/blocktower.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 精简流程、去掉多余环节、拆依赖、讲“少了它也站得住”；不主动推荐给金融合规与严肃公文 |
| `dolls.json` | 套娃 | `references/styles/dolls.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 追根问底、原因分析、层层拆解、讲“问题下面还有问题”；不主动推荐给讣告与严肃公文 |
| `knit.json` | 毛线 | `references/styles/knit.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 返工、质量复盘、补漏、慢慢攒出来的事；不主动推荐给金融合规与严肃公文 |
| `parking.json` | 停车场 | `references/styles/parking.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 同时在做的事太多、资源占满、先停后开、名额与席位；不主动推荐给情感故事与严肃公文 |
| `ice.json` | 冰棍 | `references/styles/ice.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 限时活动、窗口期、快到期的券和名额、讲“越放越少”；不主动推荐给金融合规与严肃公文 |
| `toothpaste.json` | 牙膏 | `references/styles/toothpaste.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 降本、省钱、把剩下的用足；不主动推荐给裁员通报、情感故事与严肃公文 |
| `abacus.json` | 算盘 | `references/styles/abacus.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 账目、对账、收支明细和逐笔核对；不主动推荐给感情类和发布会 |
| `bowling.json` | 保龄球 | `references/styles/bowling.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 目标收尾、逐个攻下、销售拜访进度和冲刺复盘；不主动推荐给裁员、事故和悼念类内容 |
| `laundry.json` | 晾衣绳 | `references/styles/laundry.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 分批交付、等待与验收、排期和进度盘点；不主动推荐给金融合规与严肃公文 |
| `suitcase.json` | 行李箱 | `references/styles/suitcase.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 版本范围、取舍、打包清单、出行和搬迁准备；不主动推荐给裁员、事故和悼念类内容 |
| `eggs.json` | 鸡蛋 | `references/styles/eggs.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 孵化项目、试点、点子筛选和需要耐心等的事；不主动推荐给金融合规与严肃公文 |
| `elevator.json` | 电梯 | `references/styles/elevator.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 分阶段进展、升级路线、走到哪一步和还剩几步；不主动推荐给裁员、事故和职级比较类内容 |
| `jigsaw.json` | 拼图 | `references/styles/jigsaw.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 完成度、收尾清单、还缺哪一块；人手和业务怎么组合用七巧板 |
| `train.json` | 小火车 | `references/styles/train.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 模块对接、接口联调、上线前还差哪一节；时刻和排期用翻牌屏，换乘路线用线路图 |
| `bucket.json` | 木桶 | `references/styles/bucket.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 找短板、找瓶颈、流程诊断、哪一环拖了后腿；不主动推荐给点名批评个人的内容 |
| `keys.json` | 钥匙 | `references/styles/keys.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 试方案、找答案、找对办法、逐个解锁；不主动推荐给门禁和入室安全类内容 |
| `plug.json` | 插线板 | `references/styles/plug.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 系统接通、上线启用、谁接上了谁还没有；不主动推荐给触电、火灾和停电事故 |
| `giraffe.json` | 长颈鹿 | `references/styles/giraffe.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 增长、一年长了多少、前后对比、目标还差多高；不主动推荐给体重、身材和疾病 |
| `snowball.json` | 雪球 | `references/styles/snowball.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 口碑、复利、老客带新客、从小做大、滚动扩张；不主动推荐给气候灾害和裁员 |
| `piggy.json` | 存钱罐 | `references/styles/piggy.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 省钱、攒钱、预算、积分、离目标还差几成；不主动推荐给亏损和欠款 |
| `lights.json` | 红绿灯 | `references/styles/lights.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 优先级、审批、项目状态、谁先谁后、放行；不主动推荐给事故和处罚 |
| `octopus.json` | 章鱼 | `references/styles/octopus.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 分工、多线并行、一人多职、谁负责什么；不主动推荐给监控、垄断和裁员 |
| `magnet.json` | 磁铁 | `references/styles/magnet.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 获客、招人、老带新、社群聚拢、吸引力；不主动推荐给强制和裁员 |
| `snail.json` | 蜗牛 | `references/styles/snail.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 长期坚持、进度、习惯养成、慢工出细活；不主动推荐给催促和批评拖延 |
| `chameleon.json` | 变色龙 | `references/styles/chameleon.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 因地制宜、不同市场不同打法、本地化、适应变化；不主动推荐给讲诚信和原则的场合 |
| `ants.json` | 蚂蚁 | `references/styles/ants.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 众人合力、分工、把大目标拆小、搬家和清库存；不主动推荐给讲个人成就的场合 |
| `owl.json` | 猫头鹰 | `references/styles/owl.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 夜班、值守、监控、安全、有人看着；不主动推荐给夸人熬夜加班 |
| `coffee.json` | 手冲咖啡 | `references/styles/coffee.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 转化漏斗、筛选、线索、去粗取精；不主动推荐给裁员和淘汰人的场合 |
| `kangaroo.json` | 袋鼠 | `references/styles/kangaroo.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 增长加快、跨越、先蓄力再冲刺、季度目标；不主动推荐给讲稳健和收缩的场合 |
| `parachute.json` | 降落伞 | `references/styles/parachute.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 上线、交付、分批放量、平稳过渡；不主动推荐给和战争、坠落有关的场合 |
| `torn.json` | 撕海报 | `references/styles/torn.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 用户洞察、满意度背后的真话、表面与真相、复盘；不主动推荐给喜庆、致敬类场合 |
| `opart.json` | 视幻 | `references/styles/opart.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 聚焦、只押一个、从一堆里挑一个、战略取舍；不主动推荐给字很多、要细读的文档 |
| `thermal.json` | 热成像 | `references/styles/thermal.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 关注度、活动后的回响、哪里最热、用户点击热图；不主动推荐给和发烧、疫情、监控有关的题材 |
| `pointillist.json` | 点彩 | `references/styles/pointillist.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 积累、长期主义、很多小事合成一件大事、退一步看全局；不主动推荐给当天就要出结果的急事 |
| `scanner.json` | 安检机 | `references/styles/scanner.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 自查、审计、问题排查、成本构成、把里面讲清楚；不主动推荐给和违禁品、抓人、监控员工有关的事 |
| `receipt.json` | 小票 | `references/styles/receipt.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 花费明细、时间花在哪、成本构成、预算复盘；不主动推荐给要显得高贵、抒情的场合 |
| `lightroom.json` | 光室 | `references/styles/lightroom.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 专注、只做一件事、留白、年度决心、品牌自述；不主动推荐给数据密、栏目多的汇报 |
| `constructivist.json` | 构成 | `references/styles/constructivist.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 砍流程、攻坚、打破僵局、从中间突破；不主动推荐给安抚、慰问和需要温和语气的场合 |
| `memphis.json` | 孟菲斯 | `references/styles/memphis.md` | `vintage-poster` / `narrative` | `claude` | 得意黑 400 + 思源黑体 | 创意提案、头脑风暴、好玩的团队、不按常理的方案；不主动推荐给严肃的财务和合规汇报 |
| `dotlink.json` | 连线画 | `references/styles/dotlink.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 进度汇报、一步步拼出全貌、把散着的事连成一件；不主动推荐给已经完结、只看结果的总结 |
| `maze.json` | 迷宫 | `references/styles/maze.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 流程太绕、排查路径、办事指南、讲怎么找到办法；不主动推荐给只有结论、没有过程的汇报 |
| `origami.json` | 折纸 | `references/styles/origami.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 同样的资源换个做法、转型、手艺、一步步成形；不主动推荐给数据很密的报告 |
| `impossible.json` | 矛盾空间 | `references/styles/impossible.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 取舍、自相矛盾的要求、绕回原地的流程、项目三角；不主动推荐给报喜和抒情的场合 |
| `kaleido.json` | 万花筒 | `references/styles/kaleido.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 换个问法、同一份资料的另一种看法、旧功能重新组合、访谈发现；不主动推荐给要冷静严谨的场合 |
| `popups.json` | 老电脑弹窗 | `references/styles/popups.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 被打断、通知太多、分心、开工前清场、工具和信息过载；不主动推荐给庄重、抒情的场合 |
| `doubleexp.json` | 双重曝光 | `references/styles/doubleexp.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 去现场、换位思考、人物故事、用户走访、经历分享；不主动推荐给纯数字的快报 |
| `clippings.json` | 剪报拼字 | `references/styles/clippings.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 用户原话、差评、评论汇总、访谈摘录；不主动推荐给正式公文和要显得安静的场合 |
| `exploded.json` | 爆炸图 | `references/styles/exploded.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 报价构成、成本拆分、产品由什么组成、方案分层；不主动推荐给抒情和致敬的场合 |
| `blackout.json` | 涂黑 | `references/styles/blackout.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 精简材料、删稿、提炼重点、写作培训、减少汇报；不主动推荐给喜庆、温情的场合 |
| `clueboard.json` | 线索墙 | `references/styles/clueboard.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 查原因、事故复盘、讲来龙去脉、把零散的事连起来；不主动推荐给喜庆、发布的场合 |
| `tarot.json` | 塔罗牌 | `references/styles/tarot.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 展望明年、几件事各有几成把握、先做哪一件、创意提案；不主动推荐给严肃的财务、医疗场合 |
| `scratch.json` | 刮画 | `references/styles/scratch.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 深挖需求、用户访谈、没说出口的话、发掘潜力、艺术教育；不主动推荐给正式的财务、公文场合 |
| `pipes.json` | 水管 | `references/styles/pipes.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 流程堵点、注册和转化流失、跑冒滴漏、先补漏再加量；不主动推荐给抒情、致敬的场合 |
| `amphora.json` | 希腊陶瓶 | `references/styles/amphora.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 长期坚持、接力交棒、留存、周年和传承、运动精神；不主动推荐给科技发布、快节奏促销 |
| `opera.json` | 脸谱 | `references/styles/opera.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 换位思考、角色分工、几个部门怎么看同一件事、谁满意谁不满意；不拿来取笑人 |
| `treering.json` | 年轮 | `references/styles/treering.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 周年、公司历史、一年年长起来、哪年好哪年难；不拿来讲三五天的事 |
| `coaster.json` | 过山车 | `references/styles/coaster.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 业绩起伏、先跌后涨、淡季旺季、从谷底爬上来；不拿来讲出事故 |
| `butterflies.json` | 蝴蝶标本 | `references/styles/butterflies.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 用户分群、分门别类、几种人几种办法、先分清再行动；不拿来给真人贴坏标签 |
| `rocket.json` | 火箭 | `references/styles/rocket.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 发布上线、冲刺、做取舍、只留一件事、一站一站往前走；不拿来讲武器 |
| `disco.json` | 迪斯科球 | `references/styles/disco.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 年会、颁奖、庆功、答谢、介绍一大群人；不拿来讲坏消息 |
| `zengarden.json` | 枯山水 | `references/styles/zengarden.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 取舍、战略聚焦、只做几件事、给团队减负；不拿来讲热闹的促销 |
| `radarscope.json` | 雷达 | `references/styles/radarscope.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 风险扫描、盯对手、排优先级、提前看见问题；不拿来讲轻松的生活话题 |
| `blackboard.json` | 黑板 | `references/styles/blackboard.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 新人培训、讲课、教程、把一个道理画出来；不拿来做正式的财报 |
| `stickies.json` | 便利贴 | `references/styles/stickies.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 共创会、收集意见、整理需求、分工认领；不拿来讲严肃的法律文件 |
| `fossil.json` | 恐龙骨架 | `references/styles/fossil.md` | `vintage-poster` / `narrative` | `claude` | Source Serif 4 + 思源宋体 900 | 复盘、调研、翻旧账、把当年的事弄清楚；不拿来讲人的生老病死 |
| `mahjong.json` | 麻将 | `references/styles/mahjong.md` | `vintage-poster` / `narrative` | `claude` | Inter + 思源黑体 900 | 季度冲刺、团队配合、凑齐最后一环、战报；不拿来讲钱的输赢 |
| `riso-duotone.json` | 孔版双色 | `references/styles/riso-duotone.md` | `zine` / `narrative` | `material` | 得意黑 + Inter / 思源黑体 | 社区活动、市集、公益、校园、年轻品牌；不主动推荐给董事会、财务、合规与数据密集的汇报 |

### 气质速查（给用户介绍候选时用）

| 旗舰 ID | 气质与定位 | 字体配对（OFL） | 默认动效 |
|---|---|---|---|
| `keynote-apple` | 苹果发布会式：浅银灰画廊、极大留白、零卡片零边框 | Inter Display + 思源黑体 SC | `apple` |
| `editorial-magazine` | 杂志编辑风：暖棉纸底、衬线大标题、细线分栏、零圆角阴影 | Source Serif 4 / 思源宋体 SC + 思源黑体 SC | `claude` |
| `swiss-data` | 瑞士极简 / 数据新闻：严格 12 栏左对齐、黑白+信号红、直接标注图表 | Inter（数值列 `text-anchor="end"`）+ 思源黑体 SC | `material` |
| `cn-launch-stage` | 国内大厂发布会：深邃曜石舞台、中心大字报、136px 数字与 3D 抠图 | Inter Display + 思源黑体 SC Heavy | `apple` |
| `ink-space` | 东方留白：纸色大留白、右侧竖排标题、浓淡两笔墨、一枚朱印 | 霞鹜文楷轻便版 + Source Serif 4（数字） | `claude` |
| `woodcut` | 木刻版画：大块实黑里刻出光，每页一处朱红 | 思源宋体黑（标题、数字）+ Inter / 思源黑体 | `claude` |
| `clear-manual` | 清晰手册：立体线稿拆开讲，橙色只给该动的那一块 | Inter / 思源黑体 | `material` |
| `papercut` | 剪纸拼贴：手剪的大色块，缺口、长度和面积都说明问题 | 思源黑体 900 | `material` |
| `art-deco` | 装饰艺术：墨绿、纯色金、酒红，左右对称，光从一点放射 | 思源宋体 900 | `apple` |
| `bauhaus` | 包豪斯几何：圆、方、三角和三原色，每种形状只有一个意思 | Inter / 思源黑体 900 | `material` |
| `qinglv` | 青绿长卷：绢色底上的石青石绿山水，山高就是数值 | 思源宋体 900 | `claude` |
| `metro` | 线路图：粗线、圆站和换乘环，线长就是时间，换乘就是交接 | 思源黑体 900 | `material` |
| `pixel` | 像素游戏：夜空底上的横版闯关，坑是难点，一块砖就是一个人 | 思源黑体 900 | `material` |
| `glass` | 彩窗：粗铅条切开的几何玻璃，面积就是份额，灰的还没做到 | 思源黑体 900 | `material` |
| `comic` | 漫画分镜：纸白底粗黑框，格子面积就是时间，洋红只给重点 | 思源黑体 900 | `material` |
| `stitch` | 十字绣：亚麻底、藏蓝针织布，一针就是一次，砖红只给补上去的部分 | 思源宋体 900 + 霞鹜文楷 | `material` |
| `botanic` | 植物图谱：一片绿叶是一个，枯叶是流失，平口断枝是取舍，红果是结果 | 思源宋体 900 + 霞鹜文楷 | `material` |
| `hanzi` | 汉字造像：荧光黄绿底、墨色大字冲出页边，一个字代表一个人，深红只给“那一个” | Inter + 思源黑体 900 | `apple` |
| `colossus` | 一物巨像：正红底、三档奶白平涂，黄只给里面那块，物件冲出页边 | Source Serif 4 + 思源宋体 900 | `apple` |
| `ribbon` | 折带：一条折纸带贯穿全套，长度就是数值，相邻页的带子能接上 | 思源黑体 900 | `material` |
| `linefield` | 线场：满页平行线拱起、抖动、推开，幅度就是数值，字住在线让开的空处 | 思源宋体 900 | `apple` |
| `typescale` | 字号：没有图形，字号严格等于数值，竖排、转向、字墙都是真文字 | 思源黑体 900 | `apple` |
| `figureground` | 图底：两块颜色一条线，正着看是一样、反着看是另一样，深浅面积就是占比 | 思源黑体 900 | `material` |
| `longshadow` | 长影：东西很小、影子很大，影长就是数值，影形是它将来或背后的样子 | 得意黑 + 思源黑体 | `apple` |
| `modular` | 拼格：大方格上的积木拼成物件、数字和脸，格子数就是数值，字也占格子 | 思源黑体 900 | `material` |
| `strata` | 地层：一口井往下挖，层厚就是数值，旧东西埋在它那一年 | 思源宋体 900 | `material` |
| `balance` | 悬挂：大块天蓝里悬着几样东西，圆多大就多重，支点按重量算，断一根绳就歪 | Inter + 思源黑体 900 | `material` |
| `slip` | 错位：一件实物被横着切开推开，推多远就是差多少，合上就是改好了 | Inter + 思源黑体 900 | `material` |
| `taper` | 宽流：一条宽河越流越窄，宽度就是还剩多少，珊瑚色是流走的 | Inter + 思源黑体 900 | `material` |
| `paperlight` | 纸雕光影：很多层纸叠出深度，有光有影，越往里越亮 | Source Serif 4 + 思源宋体 900 | `material` |
| `guilloche` | 钞纹细刻：细线织成花、织成带、刻出实物，线数就是数量 | Source Serif 4 + 思源宋体 900 | `claude` |
| `starchart` | 星图：一颗星是一个，线是关系，亮着的面积就是数 | Source Serif 4 + 思源宋体 700 | `claude` |
| `porcelain` | 青花：花纹绕着器物走，一圈的高度就是数，红色只给补过的 | Source Serif 4 + 思源宋体 900 | `claude` |
| `cutaway` | 剖面楼：一间房是一件事，多大就占多少，亮灯的是重点 | Inter + 思源黑体 900 | `material` |
| `nacre` | 螺钿漆器：一片贝是一个，磨到哪里亮到哪里 | Source Serif 4 + 思源宋体 900 | `claude` |
| `surge` | 海浪：浪多高数就多大，船吃多深担子就多重 | Source Serif 4 + 思源宋体 900 | `claude` |
| `marble` | 湖染纸：颜色有多少数就有多大，花纹越整齐事情理得越顺 | Source Serif 4 + 思源宋体 900 | `claude` |
| `tenon` | 榫卯：木头多长数就多大，朱红只涂两边要对上的地方 | Source Serif 4 + 思源宋体 900 | `claude` |
| `puppet` | 皮影：身量多高数就多大，灯亮了颜色才出来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `cyanotype` | 蓝晒：压过的地方留白，晒得越久蓝得越深 | Source Serif 4 + 思源宋体 900 | `claude` |
| `caisson` | 藻井：里面的方正好是外面的一半大，正中那朵花就是结论 | Source Serif 4 + 思源宋体 900 | `claude` |
| `garden` | 园林：门开多大数就多大，门套着门就是一步步走进去 | Source Serif 4 + 思源宋体 900 | `claude` |
| `movement` | 机芯：一个齿是一个单位，轮子真的咬得上，快几倍由齿数算出来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `neon` | 霓虹：亮着的灯管多长数就多大，没做到的是灰玻璃管 | 得意黑 + Inter / 思源黑体 | `claude` |
| `bamboo` | 竹编：一根篾是一个，一圈是一个，青的是新编的 | Source Serif 4 + 思源宋体 900 | `claude` |
| `flock` | 鸟群：画一只就是一只，群有多大数就有多大 | Inter + 思源黑体 900 | `claude` |
| `still` | 静物：器物多高数就多大，影子多长就是几点钟，一只杯子是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `pool` | 泳池：指尖停在几米数就是几，一个浮标是一个 | Inter + 思源黑体 900 | `claude` |
| `alpine` | 雪山：山多高数就多大，缆车停在哪就是走到哪 | Source Serif 4 + 思源宋体 900 | `claude` |
| `cake` | 蛋糕：切下几成就是几成，一根蜡烛是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `matchstick` | 火柴：烧掉多长就是用了多少，一根火柴是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `terrace` | 梯田：一块田是一个，一级多高数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `fan` | 折扇：打开多大数就多大，一折是一份 | Source Serif 4 + 思源宋体 900 | `claude` |
| `deepsea` | 深海：挂多深数就多大，一条鱼是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `bookshelf` | 书架：一本是一本，多高多厚就是多少 | Source Serif 4 + 思源宋体 900 | `claude` |
| `umbrella` | 雨伞：一把伞是一个人，伞面分几份就占多少 | Source Serif 4 + 思源宋体 900 | `claude` |
| `chess` | 棋局：一格是一个，棋子走多远数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `stamp` | 邮票：一枚是一件事，盖了戳就是办完了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `kite` | 风筝：飞多高数就多大，一只是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `vinyl` | 唱片：一圈是一首，一摞多高数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `flapboard` | 翻牌屏：一字一牌，一行是一班车 | Source Serif 4 + 思源宋体 900 | `claude` |
| `tangram` | 七巧板：切多大就占多少，七块换个拼法 | Source Serif 4 + 思源宋体 900 | `claude` |
| `harbor` | 港口：一箱是一单，一摞多高数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `lantern` | 灯笼：一盏灯是一家，一串多长数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `flask` | 烧瓶：液面多高数就多大，一支试管是一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `steamer` | 蒸笼：一笼是一份，一摞多高数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `cabinet` | 药柜：一格是一个，拉开的就是要讲的 | Source Serif 4 + 思源宋体 900 | `claude` |
| `piano` | 钢琴：一个键是一个，弦多长数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `honeycomb` | 蜂巢：一格是一个，空格是还差的，蜜多高数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `ferris` | 摩天轮：一个座舱是一个，转过多少就是走了多少 | Source Serif 4 + 思源宋体 900 | `claude` |
| `gacha` | 扭蛋机：一颗扭蛋是一个，颜色的比例就是占的份 | Source Serif 4 + 思源宋体 900 | `claude` |
| `domino` | 多米诺：一张牌是一个，倒下几张就是几 | Source Serif 4 + 思源宋体 900 | `claude` |
| `billiards` | 台球：一颗球是一件，走多远数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `lighthouse` | 灯塔：光扫过多大角就是覆盖多少，光多长数就多大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `zipper` | 拉链：一对牙是一个，拉头走到哪就合上到哪 | Source Serif 4 + 思源宋体 900 | `claude` |
| `pencil` | 铅笔：剩多长就是还剩多少，刨花一圈是用掉一成 | Source Serif 4 + 思源宋体 900 | `claude` |
| `sushi` | 回转寿司：一碟是一个，拿走的留一个圈 | Source Serif 4 + 思源宋体 900 | `claude` |
| `hourglass` | 沙漏：一层沙是一份，上面剩几层就是还剩几份 | Source Serif 4 + 思源宋体 900 | `claude` |
| `archery` | 射箭：一支箭是一次，离靶心几环就是偏了多少 | Source Serif 4 + 思源宋体 900 | `claude` |
| `balloon` | 热气球：扔掉一袋沙升高一节，挂着几袋就是还剩几件 | Source Serif 4 + 思源宋体 900 | `claude` |
| `blocktower` | 叠叠木：抽掉几根，塔上空几处，抽出来的摆在旁边 | Source Serif 4 + 思源宋体 900 | `claude` |
| `dolls` | 套娃：打开一只，里面还有一只 | Source Serif 4 + 思源宋体 900 | `claude` |
| `knit` | 毛线：漏一针要退几行，一行一行数得出来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `parking` | 停车场：满了，先开走一辆，空位数得出来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `ice` | 冰棍：一层层化掉，趁没化先用 | Source Serif 4 + 思源宋体 900 | `claude` |
| `toothpaste` | 牙膏：从后往前，再挤一挤 | Source Serif 4 + 思源宋体 900 | `claude` |
| `abacus` | 算盘：一颗一颗，算得清楚 | Source Serif 4 + 思源宋体 900 | `claude` |
| `bowling` | 保龄球：还剩两个，再补一球 | Source Serif 4 + 思源宋体 900 | `claude` |
| `laundry` | 晾衣绳：干了的，先收回来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `suitcase` | 行李箱：装不下，就留一件 | Source Serif 4 + 思源宋体 900 | `claude` |
| `eggs` | 鸡蛋：十二个里，先出来一个 | Source Serif 4 + 思源宋体 900 | `claude` |
| `elevator` | 电梯：到了三楼，还有三层 | Source Serif 4 + 思源宋体 900 | `claude` |
| `jigsaw` | 拼图：只差一块，就拼完了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `train` | 小火车：再挂一节，就能开车 | Source Serif 4 + 思源宋体 900 | `claude` |
| `bucket` | 木桶：哪块最短，先补哪块 | Source Serif 4 + 思源宋体 900 | `claude` |
| `keys` | 钥匙：试到第四把，锁就开了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `plug` | 插线板：插上这头，那头就亮 | Source Serif 4 + 思源宋体 900 | `claude` |
| `giraffe` | 长颈鹿：半年时间，长高一截 | Source Serif 4 + 思源宋体 900 | `claude` |
| `snowball` | 雪球：推一把，越滚越大 | Source Serif 4 + 思源宋体 900 | `claude` |
| `piggy` | 存钱罐：每周一枚，攒出一年 | Source Serif 4 + 思源宋体 900 | `claude` |
| `lights` | 红绿灯：绿灯的，先走一步 | Source Serif 4 + 思源宋体 900 | `claude` |
| `octopus` | 章鱼：八只手，各忙一件 | Source Serif 4 + 思源宋体 900 | `claude` |
| `magnet` | 磁铁：一靠近，都过来了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `snail` | 蜗牛：慢一点，一直在走 | Source Serif 4 + 思源宋体 900 | `claude` |
| `chameleon` | 变色龙：站到哪，就是哪的颜色 | Source Serif 4 + 思源宋体 900 | `claude` |
| `ants` | 蚂蚁：一只一点，搬走一整块 | Source Serif 4 + 思源宋体 900 | `claude` |
| `owl` | 猫头鹰：都睡了，它还醒着 | Source Serif 4 + 思源宋体 900 | `claude` |
| `coffee` | 手冲咖啡：滤到最后，才是精华 | Source Serif 4 + 思源宋体 900 | `claude` |
| `kangaroo` | 袋鼠：一跳，比一跳远 | Source Serif 4 + 思源宋体 900 | `claude` |
| `parachute` | 降落伞：慢慢降，稳稳落 | Source Serif 4 + 思源宋体 900 | `claude` |
| `torn` | 撕海报：都说满意，其实是将就 | Inter + 思源黑体 900 | `claude` |
| `opart` | 视幻：盯住一格，它就变大 | Inter + 思源黑体 900 | `claude` |
| `thermal` | 热成像：手拿开了，余温还在 | Inter + 思源黑体 900 | `claude` |
| `pointillist` | 点彩：退一步，就看见海 | Source Serif 4 + 思源宋体 900 | `claude` |
| `scanner` | 安检机：不用打开，也看得清 | Inter + 思源黑体 900 | `claude` |
| `receipt` | 小票：上班一年，半年在开会 | Inter + 思源黑体 900 | `claude` |
| `lightroom` | 光室：开一扇窗，满屋都亮 | Source Serif 4 + 思源宋体 900 | `claude` |
| `constructivist` | 构成：从中间，劈开它 | Inter + 思源黑体 900 | `claude` |
| `memphis` | 孟菲斯：歪一点，才好玩 | 得意黑 400 + 思源黑体 | `claude` |
| `dotlink` | 连线画：才连一半，你已猜到了 | Inter + 思源黑体 900 | `claude` |
| `maze` | 迷宫：弯再多，也有出口 | Inter + 思源黑体 900 | `claude` |
| `origami` | 折纸：还是那张纸，已经会飞了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `impossible` | 矛盾空间：三样都要，图上才有 | Inter + 思源黑体 900 | `claude` |
| `kaleido` | 万花筒：同一把碎片，转一下就开花 | Source Serif 4 + 思源宋体 900 | `claude` |
| `popups` | 老电脑弹窗：先关掉这 37 个窗口 | Inter + 思源黑体 900 | `claude` |
| `doubleexp` | 双重曝光：先走一趟，再拿主意 | Source Serif 4 + 思源宋体 900 | `claude` |
| `clippings` | 剪报拼字：用户的原话，一字没改 | Inter + 思源黑体 900 | `claude` |
| `exploded` | 爆炸图：拆开看，贵在哪一层 | Inter + 思源黑体 900 | `claude` |
| `blackout` | 涂黑：删掉九成，剩下的才是重点 | Inter + 思源黑体 900 | `claude` |
| `clueboard` | 线索墙：线拉起来，都指向它 | Inter + 思源黑体 900 | `claude` |
| `tarot` | 塔罗牌：明年的牌，先翻这张 | Source Serif 4 + 思源宋体 900 | `claude` |
| `scratch` | 刮画：刮开表面，底下有料 | Inter + 思源黑体 900 | `claude` |
| `pipes` | 水管：水没到，先找漏的 | Inter + 思源黑体 900 | `claude` |
| `amphora` | 希腊陶瓶：长跑的人，不看第一圈 | Source Serif 4 + 思源宋体 900 | `claude` |
| `opera` | 脸谱：换到对面，再看一遍 | Source Serif 4 + 思源宋体 900 | `claude` |
| `treering` | 年轮：一年一圈，都记着 | Source Serif 4 + 思源宋体 900 | `claude` |
| `coaster` | 过山车：冲下去，才翻得上来 | Inter + 思源黑体 900 | `claude` |
| `butterflies` | 蝴蝶标本：先分清，再下手 | Source Serif 4 + 思源宋体 900 | `claude` |
| `rocket` | 火箭：甩掉两级，才上得去 | Inter + 思源黑体 900 | `claude` |
| `disco` | 迪斯科球：灯一打，都在发光 | Inter + 思源黑体 900 | `claude` |
| `zengarden` | 枯山水：少放一块，刚刚好 | Source Serif 4 + 思源宋体 900 | `claude` |
| `radarscope` | 雷达：先看见，再转舵 | Inter + 思源黑体 900 | `claude` |
| `blackboard` | 黑板：画一遍，就懂了 | Source Serif 4 + 思源宋体 900 | `claude` |
| `stickies` | 便利贴：还差一张，贴你的 | Inter + 思源黑体 900 | `claude` |
| `fossil` | 恐龙骨架：一块一块，拼回来 | Source Serif 4 + 思源宋体 900 | `claude` |
| `mahjong` | 麻将：就差这一张，别拆牌 | Inter + 思源黑体 900 | `claude` |
| `riso-duotone` | 孔版双色：两种油墨叠印、网点、大块几何形，重叠处就是重点 | 得意黑（标题、数字）+ Inter / 思源黑体 | `material` |

---

## 2. 经典兼容预设（`tier: "legacy"`）

| 文件 | 名称 | ppt-master `visual_style` | `mode` | 动态语言 | 最适合 |
|---|---|---|---|---|---|
| `swiss-minimal.json` | 瑞士极简 | `swiss-minimal` | `pyramid` | `apple` | 战略汇报、经营分析、结论先行 |
| `warm-editorial.json` | 暖色编辑 | `editorial` | `narrative` | `claude` | 品牌故事、观点长文、人物叙事 |
| `dark-tech.json` | 深色科技 | `dark-tech` | `showcase` | `apple` | 产品发布、技术方案、平台能力 |
| `soft-modern.json` | 柔和现代 | `soft-rounded` | `instructional` | `material` | 培训、上手教程、产品说明 |
| `photo-magazine.json` | 杂志大图 | `photo-editorial` | `showcase` | `apple` | 品牌发布、视觉提案、人物故事 |
| `academic-clarity.json` | 学术清爽 | `data-journalism` | `pyramid` | `claude` | 研究报告、数据复盘、政策解读 |
| `keynote-launch.json` | 发布会揭幕 | `glassmorphism` | `showcase` | `apple` | 新品揭幕、主题演讲、愿景发布 |
| `warm-humanist.json` | 温暖人文 | `ink-notes` | `narrative` | `claude` | 文化、教育、价值观与长期主义 |

---

## 3. 怎么选 G2 候选（默认从旗舰 147 套选 3 套）

G2 默认只给 3 个差异显著的候选，避免把选择变成逛画廊。`style_samples.py` 不传 `--presets` 时默认生成：

```text
keynote-apple, editorial-magazine, swiss-data
```

（发布会 / 硬件 / 强舞台场景可把其中一个替换为 `cn-launch-stage`，或一次展示全部 147 套旗舰）。推荐选型逻辑：

1. **稳妥主选**：最贴合 `brief.purpose` 与内容密度的一套——例如数据复盘选 `swiss-data`，深度观点/品牌故事选 `editorial-magazine`，旗舰发布选 `cn-launch-stage` 或 `keynote-apple`。
2. **表达型备选**：拉开叙事气质的第二套——例如从 `editorial-magazine` 与 `keynote-apple` 之间对比「温润纸媒」与「画廊极简」。
3. **反差候选**：用明暗或密度反差测试用户真实偏好——例如在亮底方案旁加入深色舞台 `cn-launch-stage`。

选择时优先核对四件事：

- **读完对应 DNA 文档**：决定候选前查看 `references/styles/<id>.md` 的禁用清单（`forbidden`）与 20 原型适配表。
- **内容密度匹配**：`keynote-apple` 与 `cn-launch-stage` 坚持「一页一事、正文 ≥ 22px」，信息极密集的表格报告优先选 `swiss-data`。
- **图文比例匹配**：`editorial-magazine` 与 `keynote-apple` 擅长摄影级图文跨页；`cn-launch-stage` 擅长深色舞台 + M8 透明抠图；`swiss-data` 以直接标注图表为主视觉。
- **动态语言一致**：最终 `style.json` 与 `storyboard.motion_language` 必须一致。

---

## 4. 参考图提取规范

用户给参考图时，不要照抄品牌资产，也不要凭印象写颜色。按下面的顺序提取，输出结构符合 `schemas/style.schema.json` 的 `style.json`。

### 4.1 先看结构，再看颜色

1. **画布与留白**：判断是满幅、窄边距还是大留白；记录内容区大约占画布的比例与 1280×720 `grid`（`columns` / `margin_x` / `margin_y` / `gutter` / `baseline`）。
2. **网格与对齐**：判断是严格 12 栏左对齐、报刊不对称 8+4/5+7、还是中心对称舞台；观察标题、正文、图注的基线关系。
3. **形状语言与禁用手法**：记录直角/圆角上限、线宽、是否无卡片、阴影规则，并显式列出至少 3 条 `forbidden` 禁用手法。
4. **层级与角色**：提取 `display / heading / body / numeric / caption` 五个角色的字号与字重，保证 `body >= 22px`、`caption >= 16px`。
5. **图像方向**：写出可直接交给 `image_pipeline.py` 的英文/中文拍摄与光线说明（色调、景深、主体安全区、避免事项）。
6. **动态气质**：从参考图的静态线索推断节奏（`apple` / `material` / `claude`）；不要从单张图推断复杂动画。

### 4.2 提取色板

至少提取 6 个角色，并全部写成大写 6 位 `#RRGGBB`：

| 角色 | 取色规则 |
|---|---|
| `bg` | 页面最大面积的底色，不要取白色文字 |
| `text` | 最主要正文/标题的颜色，必须与 `bg` 达到 4.5:1 |
| `muted` | 次级说明、图注、页码；与 `bg` 至少 3.0:1 |
| `accent` | 品牌强调色或参考图里最醒目的单一色；不要选多个强调色 |
| `surface` | 辅助承托底色或表格/引语底带；无卡片风格可取比 `bg` 略亮/略暗的一档，并与 `text` 保持 4.5:1 |
| `border` | 印刷细线或基线颜色；通常低对比，不要用来承载正文 |

如果参考图有渐变，先取渐变两端和中间调，选一个能代表整体气质的实色作为 `bg` 或 `surface`；受控舞台渐变留给 `<defs>` 处理，不写进色板。

### 4.3 映射字体与风格 ID

- 旗舰风格使用开源 OFL 字体族（`Inter` / `Inter Display`、`Source Serif 4`、`Source Han Sans SC`、`Source Han Serif SC`），并在 `type.roles.*.fallback` 中为每个角色提供完整的跨平台回退栈（如 `Segoe UI, Microsoft YaHei, sans-serif` 或 `Georgia, SimSun, serif`）。
- 若需无随包字体的纯 legacy 交付，可在 `type.latin` / `type.cjk` 使用 PowerPoint 安全字体（西文：`Segoe UI`、`Arial`、`Calibri`、`Cambria`、`Georgia`、`Consolas`；中文：`Microsoft YaHei`、`SimSun`、`KaiTi`）。
- 从参考图的结构选 `engine.visual_style`：
  - 画廊大留白 + 实物主视觉 → `photo-editorial`
  - 纸张底 + 衬线 + 不对称报刊分栏 → `editorial`
  - 严格网格 + 直接标注图表 + 三线表 → `data-journalism`
  - 深色舞台 + 聚光 + 3D 透明抠图 → `dark-tech`

### 4.4 校验自定义风格

提取完成后必须用 `validate.py` 校验，而不是「看起来差不多」：

```bash
python skill/youyang-ppt/scripts/validate.py style my-style.json
```

硬性门槛：

- `text` vs `bg` ≥ 4.5:1
- `text` vs `surface` ≥ 4.5:1（写了 `surface` 时）
- `muted` vs `bg` ≥ 3.0:1（低于 2.5:1 直接报错）
- 所有颜色是大写 6 位 `#RRGGBB`
- `tier: "flagship"` 必须提供 `type.roles`、`grid`、`forbidden`，且 `body.size_px >= 22`、`caption.size_px >= 16`、`type.body_px >= 22`

---

## 5. G2 样稿与落盘

用 `style_samples.py` 生成默认 3 套旗舰并排样稿（每套 3 张：封面 `01_cover.svg` + 数据/KPI 页 `02_data.svg` + 图文页 `03_media.svg`）：

```bash
python skill/youyang-ppt/scripts/style_samples.py work/my-deck
```

或显式指定全部 147 套旗舰 / 自定义组合：

```bash
python skill/youyang-ppt/scripts/style_samples.py work/my-deck \
  --presets keynote-apple,editorial-magazine,swiss-data,cn-launch-stage,ink-space,riso-duotone,woodcut,clear-manual,papercut,art-deco,bauhaus,qinglv,metro,pixel,glass,comic,stitch,botanic,hanzi,colossus,ribbon,linefield,typescale,figureground,longshadow,modular,strata,balance,slip,taper,paperlight,guilloche,starchart,porcelain,cutaway,nacre,surge,marble,tenon,puppet,cyanotype,caisson,garden,movement,neon,bamboo,flock,still,pool,alpine,cake,matchstick,terrace,fan,deepsea,bookshelf,umbrella,chess,stamp,kite,vinyl,flapboard,tangram,harbor,lantern,flask,steamer,cabinet,piano,honeycomb,ferris,gacha,domino,billiards,lighthouse,zipper,pencil,sushi,hourglass,archery,balloon,blocktower,dolls,knit,parking,ice,toothpaste,abacus,bowling,laundry,suitcase,eggs,elevator,jigsaw,train,bucket,keys,plug,giraffe,snowball,piggy,lights,octopus,magnet,snail,chameleon,ants,owl,coffee,kangaroo,parachute,torn,opart,thermal,pointillist,scanner,receipt,lightroom,constructivist,memphis,dotlink,maze,origami,impossible,kaleido,popups,doubleexp,clippings,exploded,blackout,clueboard,tarot,scratch,pipes,amphora,opera,treering,coaster,butterflies,rocket,disco,zengarden,radarscope,blackboard,stickies,fossil,mahjong
```

浏览器打开 `work/my-deck/style_samples/index.html`（或用 `snapshot.py` 渲染 PNG 联系表查看）。确认后落盘：

```bash
python skill/youyang-ppt/scripts/style_samples.py work/my-deck --select <chosen-or-index>
```

脚本仅写入并校验 `work/my-deck/style.json`，**不会覆盖**已生成的 3 套并排对比页 `style_samples/index.html`。不要把未校验的自定义色板直接交给分镜阶段；样式层的错误会在每一页 SVG 里被放大。

---

## 6. 新增一套旗舰风格

风格名单只有一处：`scripts/style_registry.py` 读取本目录里 `tier: "flagship"` 的预设。图表、示意图、文字画面、配图、构图和推荐都从预设的 `kit` 取参数，不在脚本里写风格名。

1. 新建 `<id>.json`，`preset` 与文件名相同，写好 `kit`。`order` 和 `summary` 必填，其余字段不写就用中性默认值；每个字段的含义见 `schemas/style.schema.json` 的 `$defs/kit`。
2. 写 `references/styles/<id>.md`，并画 `references/exemplars/<id>/` 范例页。
3. 在 `style_samples.py` 的 `_FLAGSHIP_BUILDERS` 里登记 3 张 G2 样稿的画法。**这一步仍要写代码**；没登记时会按 `visual_style` 借用现有风格的版式。
4. 运行 `style_recommend.py --table`，更新 `recommend.md` 里的表。

`kit` 只属于预设：写进 deck 的 `style.json` 时会去掉，手工加进去也不生效。

---

## 7. 边界

- 预设只学习设计原则，不复制任何品牌的商标、图标、专有字体或独特版式资产。
- 参考图只用于提取色板、字体气质、网格与构图规则；不要直接把参考图当页面背景使用，除非用户明确拥有版权并同意。
- 同一份 deck 只用一套风格与一套动态语言。混用会让整份演示失去节奏。
