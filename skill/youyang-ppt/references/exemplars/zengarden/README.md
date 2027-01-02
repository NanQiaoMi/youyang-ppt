# 范例页库：`zengarden`（枯山水）

- **风格 DNA**：[`references/styles/zengarden.md`](../../styles/zengarden.md) ｜ **预设**：[`references/style-presets/zengarden.json`](../../style-presets/zengarden.json)
- **虚拟连贯题材**：《少放一块，刚刚好：十八个人的公司明年只做三件事》（公司和数字均为虚构）。
- **核心设计示范**：封面是摆好的沙地；结尾换成一盏亮着的石灯笼，提醒周一先搬走九块。

| # | 原型 ID | 文件 | 教学要点 | 浓度 |
|---|---|---|---|---|
| 01 | `cover-hero` | [SVG](cover-hero.svg) · [PNG](cover-hero.png) · [说明](cover-hero.md) | 沙地上三处石头，最大那块外面九圈沙纹 | 满 |
| 02 | `section-break` | [SVG](section-break.svg) · [PNG](section-break.png) · [说明](section-break.md) | 空着的半页下面一块石头 | 满 |
| 03 | `data-spotlight` | [SVG](data-spotlight.svg) · [PNG](data-spotlight.png) · [说明](data-spotlight.md) | 四块小石头绕着 3、2、9、4 圈沙纹 | 中 |
| 04 | `big-kpi` | [SVG](big-kpi.svg) · [PNG](big-kpi.png) · [说明](big-kpi.md) | 十二个沙圈里前 3 个有石头 | 中 |
| 05 | `two-column-compare` | [SVG](two-column-compare.svg) · [PNG](two-column-compare.png) · [说明](two-column-compare.md) | 左边十块石头挤在一起，右边只有两块 | 中 |
| 06 | `statement` | [SVG](statement.svg) · [PNG](statement.png) · [说明](statement.md) | 一把木耙停在耙到一半的沙地上 | 轻 |
| 07 | `process-flow` | [SVG](process-flow.svg) · [PNG](process-flow.png) · [说明](process-flow.md) | 四块踏脚石，第三块是红的 | 中 |
| 08 | `closing-cta` | [SVG](closing-cta.svg) · [PNG](closing-cta.png) · [说明](closing-cta.md) | 一盏亮着的石灯笼 | 满 |

自动化检查：`deck_lint.py`（含 `--craft`）0 error / 0 warning；`engine.py quality-check --stage final` 0 error。 数据页一圈就是一个人。
