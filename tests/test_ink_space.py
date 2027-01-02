"""M14 PR N2: the ink-space style, its materials and editable vertical titles."""

from __future__ import annotations

import json
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import chart_kit
import deck_lint
import pytest
import style_recommend
import style_registry
import style_samples
import texture_kit
import vertical_text
from lxml import etree
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "skill/youyang-ppt/references/exemplars/ink-space"
STYLE = style_registry.read_preset("ink-space")
RED = STYLE["palette"]["accent"]
ORDER = {
    "cover-hero": "cover", "section-break": "section", "statement": "content", "big-kpi": "content",
    "data-spotlight": "content", "two-column-compare": "content", "process-flow": "content", "closing-cta": "ending",
}
SVG = "{http://www.w3.org/2000/svg}"


# ---------------------------------------------------------------- exemplars


def test_exemplars_are_complete_and_light() -> None:
    assert {p.stem for p in PAGES.glob("*.svg")} == set(ORDER)
    for name in ORDER:
        with Image.open(PAGES / f"{name}.png") as image:
            assert image.size == (1280, 720)
        assert "不要照抄" in (PAGES / f"{name}.md").read_text("utf-8")
        root = ET.parse(PAGES / f"{name}.svg").getroot()
        shapes = [e for e in root.iter() if e.tag.removeprefix(SVG) in {"path", "rect", "circle", "line", "polygon"}]
        assert len(shapes) <= 60, name


def test_only_the_seal_is_red_and_there_is_one() -> None:
    red = [p.stem for p in PAGES.glob("*.svg") if RED in p.read_text("utf-8").upper()]
    assert red == ["cover-hero"]


def test_exemplar_deck_has_no_findings(tmp_path: Path) -> None:
    (tmp_path / "svg_output").mkdir()
    (tmp_path / "style.json").write_text(json.dumps(STYLE, ensure_ascii=False), "utf-8")
    slides = []
    for number, (name, role) in enumerate(ORDER.items(), 1):
        slide = f"{number:02d}_{name}"
        shutil.copy(PAGES / f"{name}.svg", tmp_path / "svg_output" / f"{slide}.svg")
        root = ET.parse(PAGES / f"{name}.svg").getroot()
        ids = [g.get("id") for g in root.findall(f"{SVG}g") if g.get("data-pptx-role") != "footer"]
        slides.append({
            "id": slide, "role": role, "archetype": name, "message": name, "content": {}, "hierarchy": ids, "images": [],
            "density": "anchor" if role != "content" else "breathing",
            "motion": {"units": [{"id": i, "role": "hero" if not n else "secondary"} for n, i in enumerate(ids)], "transition": "default"},
        })
    board = {"deck": "ink", "canvas": "ppt169", "language": "zh-CN", "motion_language": "claude", "slides": slides}
    (tmp_path / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False), "utf-8")
    assert [f.to_dict() for f in deck_lint.lint_deck(tmp_path, craft=True).findings] == []


# ---------------------------------------------------------------- materials and charts


def test_drop_area_stands_for_the_value() -> None:
    items = [{"name": "砍竹", "value": 4}, {"name": "沤竹", "value": 60, "dark": True}, {"name": "抄纸", "value": 16}]
    group = ET.fromstring(texture_kit.render({"material": "drops", "box": [84, 150, 840, 440], "items": items}, STYLE))
    areas = []
    for path in group.iter("path"):
        if path.get("fill-opacity"):
            continue  # the soaked rings
        points = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+) (-?[\d.]+)", path.get("d"))]
        areas.append(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2)
    assert areas[1] / areas[0] == pytest.approx(15, rel=0.05) and areas[2] / areas[0] == pytest.approx(4, rel=0.05)
    labels = [(t.text, float(t.get("x"))) for t in group.iter("text")]
    assert [t for t, _ in labels] == ["砍竹", "4", "沤竹", "60", "抄纸", "16"]


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ({"material": "drops", "box": [0, 0, 800, 400], "items": [{"name": "一", "value": 0}, {"name": "二", "value": 3}]}, "大于 0"),
        ({"material": "drops", "box": [0, 0, 800, 400], "items": [{"name": "一", "value": 1}, {"name": "二", "value": 9000}]}, "相差太大"),
        ({"material": "seal", "box": [0, 0, 60, 60], "text": "等一"}, "一个字"),
        ({"material": "seal", "box": [0, 0, 90, 60], "text": "等"}, "正方形"),
    ],
)
def test_impossible_ink_requests_are_explained(raw: dict, message: str) -> None:
    with pytest.raises(texture_kit.TextureError, match=message):
        texture_kit.render(raw, STYLE)


def test_charts_focus_in_ink_not_red() -> None:
    theme = chart_kit.build_theme(STYLE)
    assert theme.accent == STYLE["palette"]["text"] and theme.texture == "brush"
    assert RED not in chart_kit.render(chart_kit.specimen_data("column", STYLE), STYLE).svg.upper()
    assert RED in texture_kit.render({"material": "seal", "box": [0, 0, 60, 60], "text": "等"}, STYLE).upper()


def test_marks_on_a_short_column_still_run_upwards() -> None:
    marks = texture_kit.bar_texture("brush", (100, 100, 120, 60), "x", standing=True)
    for x1, y1, x2, y2 in re.findall(r"M([\d.]+) ([\d.]+)Q[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)Q", marks):
        assert abs(float(y2) - float(y1)) > abs(float(x2) - float(x1))


# ---------------------------------------------------------------- recommendation


def test_recommended_for_crafts_but_never_for_the_board() -> None:
    def rank(**facts) -> list[str]:
        return [s.preset for s in style_recommend.recommend(style_recommend.Facts(**facts))]

    assert rank(purpose="keynote", topic="青溪竹纸：一门手艺的一百天", tone_text="安静")[0] == "ink-space"
    assert set(rank(purpose="exec-report", topic="董事会成员", tone_text="克制", data_density=70)[-137:]) == {"ink-space", "riso-duotone", "woodcut", "papercut", "art-deco", "bauhaus", "qinglv", "pixel", "glass", "comic", "stitch", "botanic", "hanzi", "colossus", "ribbon", "linefield", "typescale", "figureground", "longshadow", "modular", "strata", "paperlight", "starchart", "porcelain", "cutaway", "nacre", "surge", "marble", "tenon", "puppet", "cyanotype", "caisson", "garden", "movement", "neon", "bamboo", "flock", "still", "pool", "alpine", "cake", "matchstick", "terrace", "fan", "deepsea", "bookshelf", "umbrella", "chess", "stamp", "kite", "vinyl", "flapboard", "tangram", "harbor", "lantern", "flask", "steamer", "cabinet", "piano", "honeycomb", "ferris", "gacha", "domino", "billiards", "lighthouse", "zipper", "pencil", "sushi", "hourglass", "archery", "balloon", "blocktower", "dolls", "knit", "parking", "ice", "toothpaste", "abacus", "bowling", "laundry", "suitcase", "eggs", "elevator", "jigsaw", "train", "bucket", "keys", "plug", "giraffe", "snowball", "piggy", "lights", "octopus", "magnet", "snail", "chameleon", "ants", "owl", "coffee", "kangaroo", "parachute", "torn", "opart", "thermal", "pointillist", "scanner", "receipt", "lightroom", "constructivist", "memphis", "dotlink", "maze", "origami", "impossible", "kaleido", "popups", "doubleexp", "clippings", "exploded", "blackout", "clueboard", "tarot", "scratch", "pipes", "amphora", "opera", "treering", "coaster", "butterflies", "rocket", "disco", "zengarden", "radarscope", "blackboard", "stickies", "fossil", "mahjong"}
    assert "ink-space" not in rank(purpose="keynote", topic="合规与审计培训", tone_text="安静")[:2]


# ---------------------------------------------------------------- vertical titles


def test_english_keywords_match_whatever_their_capitals() -> None:
    def signals(title: str) -> set[str]:
        facts = style_recommend.facts_from({"title": title, "tone": "Warm"}, None)
        return {rule.id for rule in style_recommend.RULES if rule.test(facts)}

    assert {"formal", "tone-warm"} <= signals("Audit Committee Priorities")
    assert "culture" in signals("Cultural Heritage")


def test_a_full_vertical_title_stays_on_the_page_and_a_longer_one_is_not_cut() -> None:
    def drawn(title: str) -> tuple[str, list[float]]:
        sample = style_samples.SampleContent(title, "副标题", "", "要点", ("一", "二", "三"), "zh-CN")
        block, _ = style_samples._ink_title(STYLE, sample, title, 72)
        group = ET.fromstring(block)
        return "".join(group.itertext()).replace("\n", "").replace(" ", ""), [float(y) for y in re.findall(r'y="([\d.]+)"', block)]

    full = "山里的茶在等一阵春风和雨水落下"[:16]
    text, ys = drawn("一二三四五六七八")
    assert text == "一二三四五六七八" and max(ys) < 656
    assert sorted(drawn(full)[0]) == sorted(full)
    longer = "山里的茶在等一阵春风和雨水落下来之后再开始"
    assert drawn(longer)[0] == longer


def test_large_drops_leave_room_for_the_line_between_them() -> None:
    items = [{"name": "一", "value": 5}, {"name": "二", "value": 5}]
    group = ET.fromstring(texture_kit.render({"material": "drops", "box": [0, 0, 1280, 720], "items": items}, STYLE))
    assert [float(r.get("width")) for r in group.iter() if r.tag.endswith("rect")] == [36.0]


def _box(number: int, text: str, x: int, y: int, size: int = 58, align: str = "ctr") -> str:
    e = vertical_text.EMU
    return (
        f'<p:sp><p:nvSpPr><p:cNvPr id="{number}" name="t{number}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm>'
        f'<a:off x="{x * e}" y="{y * e}"/><a:ext cx="{size * e}" cy="{round(1.3 * size) * e}"/></a:xfrm></p:spPr><p:txBody>'
        f'<a:bodyPr wrap="none"/><a:p><a:pPr algn="{align}"/><a:r><a:rPr sz="{size * 75}"/><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>'
    )


def _slide(*shapes: str, animated: int | None = None) -> bytes:
    timing = f'<p:timing><p:spTgt spid="{animated}"/></p:timing>' if animated else ""
    names = " ".join(f'xmlns:{k}="{v}"' for k, v in vertical_text.NS.items())
    return f"<p:sld {names}><p:cSld><p:spTree>{''.join(shapes)}</p:spTree></p:cSld>{timing}</p:sld>".encode()


def _texts(xml: bytes) -> list[str]:
    return [t.text for t in etree.fromstring(xml).iter(f"{{{vertical_text.NS['a']}}}t")]


def test_a_column_becomes_one_editable_vertical_box() -> None:
    xml, joined = vertical_text.join_slide(_slide(*(_box(i + 2, c, 1000, 72 + 70 * i) for i, c in enumerate("七成时间在等"))))
    assert joined == 1 and _texts(xml) == ["七成时间在等"]
    root = etree.fromstring(xml)
    assert root.find(".//a:bodyPr", vertical_text.NS).get("vert") == "eaVert"
    assert int(root.find(".//a:rPr", vertical_text.NS).get("spc")) == (70 - 58) * 75
    assert int(root.find(".//a:ext", vertical_text.NS).get("cy")) == pytest.approx(6 * 70 * vertical_text.EMU, abs=1)


@pytest.mark.parametrize(
    "shapes",
    [
        [_box(2, "竹", 100, 100, 28), _box(3, "纸", 100, 140, 28)],  # two small labels
        [_box(2, "一", 100, 100), _box(3, "二", 200, 100), _box(4, "三", 300, 100)],  # a row
        [_box(2, "一", 100, 100, 28), _box(3, "二", 100, 134, 28), _box(4, "三", 100, 190, 28)],  # uneven steps
        [_box(2, "砍竹", 100, 100), _box(3, "沤竹", 100, 170), _box(4, "蒸煮", 100, 240)],  # words
        [_box(2, "一", 100, 100, align="l"), _box(3, "二", 100, 170, align="l"), _box(4, "三", 100, 240, align="l")],
    ],
)
def test_other_text_is_left_alone(shapes: list[str]) -> None:
    source = _slide(*shapes)
    assert vertical_text.join_slide(source) == (source, 0)


def test_two_large_characters_are_a_title_and_animated_ones_stay() -> None:
    pair = [_box(2, "沤", 1000, 72, 96), _box(3, "竹", 1000, 183, 96)]
    assert _texts(vertical_text.join_slide(_slide(*pair))[0]) == ["沤竹"]
    assert vertical_text.join_slide(_slide(*pair, animated=3))[1] == 0


def test_file_without_columns_is_not_rewritten(tmp_path: Path) -> None:
    path = tmp_path / "a.pptx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("ppt/slides/slide1.xml", _slide(_box(2, "横排标题", 100, 100)))
        archive.writestr("ppt/media/a.bin", b"\x00" * 9)
    before = path.read_bytes()
    assert vertical_text.join_columns(path) == 0 and path.read_bytes() == before
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("ppt/slides/slide1.xml", _slide(*(_box(i + 2, c, 100, 72 + 70 * i) for i, c in enumerate("等一张纸"))))
        archive.writestr("ppt/media/a.bin", b"\x00" * 9)
    assert vertical_text.join_columns(path) == 1
    with zipfile.ZipFile(path) as archive:
        assert archive.namelist() == ["ppt/slides/slide1.xml", "ppt/media/a.bin"] and archive.read("ppt/media/a.bin") == b"\x00" * 9
