"""M41: the mahjong style: a tile shows as many circles or sticks as its name says, and a stack is as high as its number."""

from __future__ import annotations

import json
import math
import re
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET

import mahjong_shapes as ma
import deck_lint
import pytest
import style_recommend
import style_registry
import style_samples
import texture_kit
from chart_kit import contrast
from cyanotype_shapes import Print
from page_visuals import text_width
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "skill/youyang-ppt/references"
PAGES = REFERENCES / "exemplars/mahjong"
CASE = ROOT / "evals/m14/mahjong/meeting-notes/svg_output"
STYLE = json.loads((REFERENCES / "style-presets/mahjong.json").read_text("utf-8"))
ORDER = {
    "cover-hero": "cover", "section-break": "section", "data-spotlight": "content", "big-kpi": "content",
    "two-column-compare": "content", "statement": "content", "process-flow": "content", "closing-cta": "ending",
}
SVG = "{http://www.w3.org/2000/svg}"


def _shapes(paper: Print, *colors: str) -> list:
    return [q for color, shapes in paper.layers if not colors or color in colors for q in shapes]


def _bounds(shapes) -> tuple[float, float, float, float]:
    points = [p for q in shapes for p in q]
    return min(p[0] for p in points), min(p[1] for p in points), max(p[0] for p in points), max(p[1] for p in points)


def _render(**raw) -> str:
    return texture_kit.render({"id": "texture-diagram", "box": [40, 40, 1200, 620], **raw}, STYLE)


def _items(*values: float) -> list[dict]:
    return [{"name": f"第{i}个", "value": v} for i, v in enumerate(values, 1)]


# ---------------------------------------------------------------- shapes

@pytest.mark.parametrize("n", range(1, 10))
def test_a_tile_has_as_many_as_its_name_says(n: int) -> None:
    for marks in (ma._DOTS, ma._STICKS):
        if n in marks:
            assert len(set(marks[n])) == len(marks[n]) == n
    count = []
    for face in (f"{n}筒", *([f"{n}条"] if n > 1 else [])):
        shapes = [s for _, s in ma._pattern(face)]
        assert all(-51 <= x <= 51 and -68 <= y <= 68 for s in shapes for q in s.rings() for x, y in q), face
        count.append(shapes)
    assert count


@pytest.mark.parametrize("face", ["中", "發", "白", "1万", "5万", "9万", "7条"])
def test_what_is_painted_stays_on_the_face(face: str) -> None:
    assert all(-51 <= x <= 51 and -68 <= y <= 68 for _, s in ma._pattern(face) for q in s.rings() for x, y in q)


def test_a_hand_can_lack_one(monkeypatch) -> None:
    tiles, gaps = [], []
    monkeypatch.setattr(ma, "tile", lambda paper, x, y, k, face, **more: tiles.append((x, face)))
    monkeypatch.setattr(ma, "missing", lambda paper, x, *rest: gaps.append(x))
    ma.hand(Print(), ["5筒", "6筒", None, "中"], 100, 300)
    assert tiles == [(100, "5筒"), (214, "6筒"), (442, "中")] and gaps == [328]


@pytest.mark.parametrize("values", [(1, 2, 3, 4), (11000, 5400), (3, 5, 2, 4, 3, 6, 2), (70, 64)])
def test_each_stack_is_as_high_as_its_number(values: tuple[float, ...]) -> None:
    paper = Print()
    spots = ma.walls(paper, values, (40, 100, 1200, 520), focus=1)
    x0, y0, x1, y1 = _bounds(_shapes(paper))
    assert x0 >= 39 and x1 <= 1241 and y0 >= 99.5 and y1 <= 620.5
    for (mid, top), v in zip(spots, values):
        mine = [p for q in _shapes(paper) for p in q if abs(p[0] - mid) < 1200 / len(values) / 2]
        assert min(p[1] for p in mine) == pytest.approx(top, abs=0.3) and 608 - top == pytest.approx(508 * v / max(values))


@pytest.mark.parametrize("count, lit, across", [(30, 26, 5), (1, 0, None), (1, 1, None), (100, 100, None), (9, 4, None), (46, 10, 7)])
def test_as_many_count_as_it_says(count: int, lit: int, across: int | None, monkeypatch) -> None:
    paper = Print()
    spots = ma.row(paper, count, lit, (100, 50, 800, 620), across=across)
    x0, y0, x1, y1 = _bounds(_shapes(paper))
    assert x0 >= 99 and x1 <= 901 and y0 >= 49 and y1 <= 671 and len(set(spots)) == count
    calls = []
    monkeypatch.setattr(ma, "small", lambda paper, x, y, high, *, on: calls.append(on))
    ma.row(Print(), count, lit, (100, 50, 800, 620), across=across)
    assert calls == [True] * lit + [False] * (count - lit)


@pytest.mark.parametrize("steps, focus", [(2, None), (4, 3), (6, 6), (5, 1), (2, 1)])
def test_it_is_at_the_step_that_matters(steps: int, focus: int | None, monkeypatch) -> None:
    paper = Print()
    spots = ma.turns(paper, steps, (60, 100, 1160, 420), focus=focus)
    assert [x for x, _ in spots] == pytest.approx([60 + 1160 / steps * (i + 0.5) for i in range(steps)])
    x0, y0, x1, y1 = _bounds(_shapes(paper))
    assert x0 >= 59 and x1 <= 1221 and y0 >= 99 and y1 <= 521.5
    calls = []
    monkeypatch.setattr(ma, "tile", lambda paper, x, y, k, face, *, shadow, back: calls.append((face, back, y)))
    ma.turns(Print(), steps, (60, 100, 1160, 420), focus=focus)
    now = focus or steps
    assert [(f, b) for f, b, _ in calls] == [(f"{i}筒", i > now) for i in range(1, steps + 1)] and min(y for *_, y in calls) == calls[now - 1][2]


@pytest.mark.parametrize("draw", [
    lambda p: ma.walls(p, (1,), (0, 0, 800, 600)), lambda p: ma.walls(p, (0, 2), (0, 0, 800, 600)), lambda p: ma.walls(p, (1, 2), (0, 0, 40, 600)), lambda p: ma.walls(p, (1, 900), (0, 0, 800, 600)),
    lambda p: ma.turns(p, 1, (0, 0, 800, 300)), lambda p: ma.turns(p, 7, (0, 0, 800, 300)), lambda p: ma.turns(p, 3, (0, 0, 800, 50)), lambda p: ma.turns(p, 3, (0, 0, 800, 300), focus=4),
    lambda p: ma.row(p, 0, 0, (0, 0, 800, 600)), lambda p: ma.row(p, 101, 5, (0, 0, 800, 600)), lambda p: ma.row(p, 5, 6, (0, 0, 800, 600)), lambda p: ma.row(p, 60, 0, (0, 0, 90, 90)),
    lambda p: ma.tile(p, 0, 0, 1, "10筒"), lambda p: ma.tile(p, 0, 0, 1, "1条"), lambda p: ma.tile(p, 0, 0, 1, "0筒"), lambda p: ma.tile(p, 0, 0, 1, ""),
])
def test_impossible_drawings_are_explained(draw) -> None:
    with pytest.raises(ma.TableError, match=r"[\u4e00-\u9fff]"):
        draw(Print())


# ---------------------------------------------------------------- materials


def test_every_number_has_its_name_and_one_is_marked() -> None:
    words = {w.text: w.get("fill") for w in ET.fromstring(_render(material="tilewalls", focus=1, items=_items(1200, 800))).iter("text")}
    assert set(words) == {"第1个", "1,200", "第2个", "800"} and words["1,200"] != words["800"]


@pytest.mark.parametrize("raw", [
    {"material": "tilecount"}, {"material": "tilecount", "count": 0}, {"material": "tilecount", "count": 101}, {"material": "tilecount", "count": True}, {"material": "tilecount", "count": 5, "lit": 6}, {"material": "tilecount", "count": 9, "box": [0, 0, 40, 40]},
    {"material": "tilewalls"}, {"material": "tilewalls", "items": _items(3)}, {"material": "tilewalls", "items": _items(2, 3), "focus": 3}, {"material": "tilewalls", "items": _items(12345678, 23456789, 3000000), "box": [0, 0, 400, 400]},
    {"material": "tileturns"}, {"material": "tileturns", "items": ["甲"]}, {"material": "tileturns", "items": ["甲", ""]}, {"material": "tileturns", "items": ["甲", "乙"], "focus": 0}, {"material": "tileturns", "items": ["一个特别特别特别特别长的名字", "乙"], "box": [0, 0, 500, 300]}, {"material": "tileturns", "items": ["甲", "乙"], "box": [0, 0, 200, 70]},
])
def test_impossible_materials_are_explained(raw: dict) -> None:
    with pytest.raises(texture_kit.TextureError, match=r"[\u4e00-\u9fff]"):
        _render(**raw)


# ---------------------------------------------------------------- exemplars and the case


def test_exemplars_are_complete() -> None:
    assert {p.stem for p in PAGES.glob("*.svg")} == set(ORDER)
    for name in ORDER:
        with Image.open(PAGES / f"{name}.png") as image:
            assert image.size == (1280, 720)
        assert "不要照抄" in (PAGES / f"{name}.md").read_text("utf-8")


@pytest.mark.parametrize("page", [*PAGES.glob("*.svg"), *CASE.glob("*.svg")], ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_pages_are_flat_and_can_be_projected(page: Path) -> None:
    source = page.read_text("utf-8")
    root = ET.fromstring(source)
    assert len(source.encode()) <= 480_000
    assert sum(e.tag.removeprefix(SVG) in {"path", "rect", "circle"} for e in root.iter()) <= 300
    assert not any(e.tag.removeprefix(SVG) in {"filter", "image", "clipPath", "radialGradient", "linearGradient"} for e in root.iter())
    assert all(float(t.get("font-size")) >= 22 for t in root.iter(f"{SVG}text"))


@pytest.mark.parametrize("page", [*PAGES.glob("*.svg"), *CASE.glob("*.svg")], ids=lambda p: f"{p.parent.name}-{p.stem}")
def test_the_accent_stays_rare(page: Path) -> None:
    area = 0.0
    for e in ET.parse(page).getroot().iter(f"{SVG}path"):
        if e.get("fill") in {"#A3131F"}:
            for ring in re.findall(r"M([^MZ]+)Z", e.get("d")):
                q = [tuple(map(float, p.split())) for p in ring.split("L")]
                area += abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, [*q[1:], q[0]]))) / 2
    assert area <= 0.005 * 1280 * 720


def test_exemplar_deck_has_no_findings(tmp_path: Path) -> None:
    (tmp_path / "svg_output").mkdir()
    (tmp_path / "style.json").write_text(json.dumps(STYLE, ensure_ascii=False), "utf-8")
    slides = []
    for number, (name, role) in enumerate(ORDER.items(), 1):
        slide = f"{number:02d}_{name}"
        shutil.copy(PAGES / f"{name}.svg", tmp_path / "svg_output" / f"{slide}.svg")
        ids = [g.get("id") for g in ET.parse(PAGES / f"{name}.svg").getroot().findall(f"{SVG}g") if g.get("data-pptx-role") is None]
        slides.append({
            "id": slide, "role": role, "archetype": name, "message": name, "content": {}, "hierarchy": ids, "images": [],
            "density": "anchor" if role != "content" else "breathing",
            "motion": {"units": [{"id": i, "role": "hero" if not n else "secondary"} for n, i in enumerate(ids)], "transition": "default"},
        })
    board = {"deck": "mahjong", "canvas": "ppt169", "language": "zh-CN", "motion_language": STYLE["motion_language"], "slides": slides}
    (tmp_path / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False), "utf-8")
    assert [f.to_dict() for f in deck_lint.lint_deck(tmp_path, craft=True).findings] == []


# ---------------------------------------------------------------- samples and recommendation


@pytest.mark.parametrize("title", ["一层一层来", "声屿 Aria", "急诊分诊", "错误率，千分之一", "老城区供水管网改造的三年账本与下一步安排", "What a Night Shift Taught Us About Asking for Help", "Internationalization Responsibilities Characteristics Telecommunications Misunderstandings Counterrevolutionary"])
def test_cover_titles_are_whole_and_stay_in_their_place(title: str) -> None:
    sample = style_samples.SampleContent(language="zh-CN", title=title, subtitle="副题", kicker="", content_heading="三件事", points=("一", "二", "三"))
    root = ET.fromstring(style_samples._flagship_mahjong_cover(STYLE, sample))
    line = next(t for t in root.iter(f"{SVG}text") if "".join(t.itertext()).replace(" ", "").replace("\n", "") == title.replace(" ", ""))
    size, left = float(line.get("font-size")), float(line.get("x"))
    assert all(left + text_width(part, size, bold=True) <= 660 for part in (line.text, *(t.text for t in line)) if part and part.strip())


def test_words_can_be_read() -> None:
    colors = STYLE["palette"]
    assert all(contrast(colors[c], colors[g]) >= 4.5 for c in ("text", "muted", "accent") for g in ("bg", "surface"))
    assert contrast(ma.INK, ma.PEACH) >= 7


def _rank(**facts) -> list[str]:
    return [s.preset for s in style_recommend.recommend(style_recommend.Facts(**facts))]


@pytest.mark.parametrize("topic", ["别拆牌，再等一张", "麻将桌上的五个组", "五个组的团队战报", "One tile short of a full hand"])
def test_recommended_for_its_own_topics(topic: str) -> None:
    assert _rank(purpose="keynote", topic=topic)[0] == "mahjong"


def test_does_not_push_others_aside() -> None:
    assert "mahjong" in style_registry.flagships()
    for topic, first in (("森林与湿地的一年", "qinglv"), ("一座园子改了参观路线", "garden"), ("年度战略聚焦：只做一件", "caisson"), ("一栋老楼的用电账本", "cutaway"), ("办事大厅的流程优化", "metro"), ("出海第一年的风浪", "surge"), ("一个午间游泳班的八个星期", "pool")):
        assert _rank(purpose="keynote", topic=topic)[0] == first
    for facts in ({"purpose": "exec-report", "topic": "董事会季度经营复盘"}, {"purpose": "tech-talk", "topic": "数据清洗与打磨"}):
        assert "mahjong" not in _rank(**facts)[:5]
