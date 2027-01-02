# 范例页库：`blackboard`（黑板）

- **风格 DNA**：[`references/styles/blackboard.md`](../../styles/blackboard.md) ｜ **预设**：[`references/style-presets/blackboard.json`](../../style-presets/blackboard.json)
- **虚拟连贯题材**：《画一遍，就懂了：新人培训第一课》（题目和数字均为虚构）。
- **核心设计示范**：封面是讲的人在画；结尾粉笔停在半道，换听的人来画。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 黑板上一个小人投篮，虚线弧落向篮筐 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 圆规画着一个快合上的大圆 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 四根粉笔柱子，自己画的那根最高 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 二十四颗星里前 17 颗涂满 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边小人在念，右边小人在画房子 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 一个粉笔画的发光灯泡 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四座房子一步步画完，第四座是虚线 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 一支大粉笔停在画了一半的线上 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页柱子多高，就是一百个里有几个答得对。
