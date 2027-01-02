# 范例页库：`mahjong`（麻将）

- **风格 DNA**：[`references/styles/mahjong.md`](../../styles/mahjong.md) ｜ **预设**：[`references/style-presets/mahjong.json`](../../style-presets/mahjong.json)
- **虚拟连贯题材**：《就差这一张，别拆牌：一支销售队季度最后两周怎么打》（团队和数字均为虚构）。
- **核心设计示范**：封面牌里空着一格；结尾从上往下看牌桌，空着的是一个座位。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 一排麻将牌空着一格，右上一张七筒落下来 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 六张歪斜的散牌 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 五张筒子牌：6、4、9、3、5 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 十四张牌里前 11 张翻开 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边五张散牌，右边七八九筒 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 中、發、白三张大牌 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四张牌，第三张抽高，第四张没翻 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 从上往下看的牌桌，右边空着一个座位 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页牌上几个圈，就是签了几单。
