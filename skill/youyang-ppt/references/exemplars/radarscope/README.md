# 范例页库：`radarscope`（雷达）

- **风格 DNA**：[`references/styles/radarscope.md`](../../styles/radarscope.md) ｜ **预设**：[`references/style-presets/radarscope.json`](../../style-presets/radarscope.json)
- **虚拟连贯题材**：《先看见，再转舵：一家物流公司下半年的风险扫描》（公司和数字均为虚构）。
- **核心设计示范**：封面屏上锁住一个亮点；结尾换成舵轮，最上面那根橙色的把手就是要转的那一下。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 右边一块大雷达屏，橙色亮点被锁住 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 从页底升起的半块雷达屏，圈外三个暗圈 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 一块屏上五个亮点，仓库离圆心最近 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 十二块小屏里前 3 块亮着橙点 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边一块关着的屏，右边一块在扫描 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 一个被锁住的橙色大亮点 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四块屏，扫描线转到第三块 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 一只舵轮，最上面的把手是橙色 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页离圆心的距离按还剩几天算，一圈三十天。
