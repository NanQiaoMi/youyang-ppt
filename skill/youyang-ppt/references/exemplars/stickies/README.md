# 范例页库：`stickies`（便利贴）

- **风格 DNA**：[`references/styles/stickies.md`](../../styles/stickies.md) ｜ **预设**：[`references/style-presets/stickies.json`](../../style-presets/stickies.json)
- **虚拟连贯题材**：《还差一张，贴你的：一家连锁健身房的共创会》（公司和数字均为虚构）。
- **核心设计示范**：封面的心空着一格；结尾是一本没写过的便签和一支刚落笔的笔。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 一颗由便签贴成的心，空着一格 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 一张很大的黄便签和一张小粉便签 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 四摞便签，嫌慢的最高 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 三十张便签里 27 张写了字 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边一张便签，右边十二张 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 一墙空白便签，右下角一张珊瑚红的 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四栏的墙，便签停在第三栏 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 一本黄便签和一支莓红的笔 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页一张便签就是一条意见，数得出来。
