# 范例页库：`fossil`（恐龙骨架）

- **风格 DNA**：[`references/styles/fossil.md`](../../styles/fossil.md) ｜ **预设**：[`references/style-presets/fossil.json`](../../style-presets/fossil.json)
- **虚拟连贯题材**：《一块一块，拼回来：一个拖了三年的项目怎么复盘》（项目和数字均为虚构）。
- **核心设计示范**：封面是拼好的整副骨架；结尾它站在围栏后面，请知道情况的人来补最后十八块。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 一副很大的恐龙骨架，尾巴伸出右边 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 土里露出的大头骨和一把刷子 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 四根横放的骨头，等审批最长 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 八十枚化石里前 62 枚完整 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边骨架缺头和肋骨，右边完整 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 一根斜放的金色大骨头 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四副小骨架一步步拼全，第三副头是金的 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 围栏后面展台上的骨架 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页骨头多长就是多少天。
