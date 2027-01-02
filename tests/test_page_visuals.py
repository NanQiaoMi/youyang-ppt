"""M13 PR G: visual carriers, repeated layouts and element spacing."""

from __future__ import annotations

import copy
import itertools
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import archetype_fit
import deck_lint
import engine
import page_visuals
import validate
import visual_review
from test_visual_review import BASE_STORYBOARD, _make_deck

ROOT = Path(__file__).resolve().parents[1]
EXEMPLARS = ROOT / "skill" / "youyang-ppt" / "references" / "exemplars"
CRAFT_CODES = {
    "VISUAL_CARRIER_MISSING",
    "TYPE_ONLY_RUN",
    "LAYOUT_REPEAT",
    "ELEMENT_CROWDING",
    "UNIT_DETACHED",
}


def _svg(body: str) -> ET.Element:
    return ET.fromstring(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" font-family="\'Inter\', sans-serif">'
        f'<rect data-pptx-role="background" width="1280" height="720" fill="#FFFFFF"/>{body}</svg>'
    )


def _craft(deck: Path, **kwargs) -> dict[str, list[deck_lint.LintFinding]]:
    out: dict[str, list[deck_lint.LintFinding]] = {}
    for finding in deck_lint.lint_deck(deck, craft=True, **kwargs).findings:
        if finding.code in CRAFT_CODES:
            out.setdefault(finding.code, []).append(finding)
    return out


# ---------------------------------------------------------------- calibration


def _limits(style: str) -> dict:
    preset = json.loads((EXEMPLARS.parent / "style-presets" / f"{style}.json").read_text(encoding="utf-8"))
    return {**deck_lint.DEFAULT_LINT_CONFIG, **preset.get("lint_overrides", {})}


def test_exemplars_trip_no_spacing_or_repeat_rule() -> None:
    files = sorted(EXEMPLARS.glob("*/*.svg"))
    assert len(files) == 1160
    signatures: dict[str, list] = {}
    for path in files:
        root, config = ET.parse(path).getroot(), _limits(path.parent.name)
        assert not page_visuals.crowded_pairs(
            root,
            label_ratio=config["crowding_label_ratio"],
            display_ratio=config["crowding_display_ratio"],
            display_px=config["crowding_display_px"],
        ), path
        assert not page_visuals.detached_units(
            root, max_gap_ratio=config["unit_gap_ratio"], min_number_px=config["unit_number_min_px"]
        ), path
        signatures.setdefault(path.parent.name, []).append((path.stem, page_visuals.layout_signature(root)))
    for pages in signatures.values():
        for (name_a, a), (name_b, b) in itertools.combinations(pages, 2):
            assert page_visuals.layout_similarity(a, b) < config["layout_repeat_similarity"], (name_a, name_b)


@pytest.mark.parametrize("name", ["flowos-stage", "async-essay"])
def test_flagship_samples_plan_visuals_and_pass(name: str) -> None:
    deck = ROOT / "samples" / name
    board = json.loads((deck / "storyboard.json").read_text(encoding="utf-8"))
    assert all(slide.get("visual") for slide in board["slides"])
    assert deck_lint.lint_deck(deck).findings == []


def test_baseline_repeat_is_found() -> None:
    found = _craft(ROOT / "evals" / "baseline" / "ops-review")
    pairs = [f.details["slides"] for f in found["LAYOUT_REPEAT"]]
    assert ["04_delivery_margin", "07_costs"] in pairs


def test_m12_spacing_defects_are_found() -> None:
    found = _craft(ROOT / "evals" / "m12" / "ops-review")
    assert "LAYOUT_REPEAT" not in found
    crowded = {f.slide_id: f.details["pairs"] for f in found["ELEMENT_CROWDING"]}
    assert any(p["a"] == "单均价（元）" and p["b"] == "41.0" for p in crowded["04_delivery_margin"])
    assert {f.slide_id for f in found["UNIT_DETACHED"]} == {"02_revenue", "04_delivery_margin"}


# ---------------------------------------------------------------- gating


def test_rules_stay_off_without_visual_field() -> None:
    codes = {f.code for f in deck_lint.lint_deck(ROOT / "evals" / "m12" / "ops-review").findings}
    assert not codes & CRAFT_CODES


def test_missing_carrier_and_partial_scope(tmp_path: Path) -> None:
    deck = tmp_path / "deck"
    shutil.copytree(ROOT / "evals" / "baseline" / "ops-review", deck)
    path = deck / "storyboard.json"
    board = json.loads(path.read_text(encoding="utf-8"))
    board["slides"][3]["visual"] = {"carrier": "image", "job": "看见差距"}
    path.write_text(json.dumps(board, ensure_ascii=False), encoding="utf-8")
    report = deck_lint.lint_deck(deck)
    missing = [f for f in report.findings if f.code == "VISUAL_CARRIER_MISSING"]
    assert [f.slide_id for f in missing] == ["04_delivery_margin"]
    # A pair is reported whichever of its two slides is selected.
    for selected in ("04", "07"):
        partial = deck_lint.lint_deck(deck, slides=selected)
        assert any(f.code == "LAYOUT_REPEAT" and "07_costs" in f.details["slides"] for f in partial.findings)


# ---------------------------------------------------------------- detection


@pytest.mark.parametrize(
    "body, expected, absent",
    [
        ('<text x="64" y="100" font-size="24">只有一句话</text>', set(), {"chart", "image", "type-art"}),
        ('<text x="64" y="300" font-size="160">68%</text>', {"type-art"}, {"chart"}),
        ('<g data-pptx-role="decoration"><image x="800" y="100" width="400" height="400" href="a.png"/></g>', {"image"}, {"chart"}),
        ('<rect x="64" y="200" width="500" height="40"/><rect x="64" y="260" width="300" height="40"/>', {"chart"}, {"image"}),
        ('<rect x="64" y="200" width="1152" height="1"/><rect x="64" y="300" width="1152" height="1"/>', set(), {"chart", "diagram"}),
    ],
)
def test_detect_visuals(body: str, expected: set[str], absent: set[str]) -> None:
    found = page_visuals.detect_visuals(_svg(body))
    assert expected <= found and not absent & found


def test_path_points_handles_relative_commands() -> None:
    assert page_visuals.path_points("M10 10 l20 0 v30 h-20 z") == [(10, 10), (30, 10), (30, 40), (10, 40)]
    assert page_visuals.path_points("M0 0 A5 5 0 0 1 10 10")[-1] == (10, 10)


def test_unit_in_tspan_is_attached_and_far_unit_is_not() -> None:
    near = _svg('<g><text x="64" y="300" font-size="200">1.86<tspan font-size="44">亿元</tspan></text></g>')
    far = _svg('<g><text x="64" y="300" font-size="200">1.86</text><text x="560" y="300" font-size="44">亿元</text></g>')
    kwargs = {"max_gap_ratio": 1.0, "min_number_px": 40.0}
    assert page_visuals.detached_units(near, **kwargs) == []
    assert page_visuals.detached_units(far, **kwargs)[0]["unit"] == "亿元"


# ---------------------------------------------------------------- suggestions, brief, review


def test_suggest_carriers_needs_numbers_for_charts_and_respects_style() -> None:
    numbers = [{"raw": "3%", "value": "3"}]
    trend = {"id": "u01", "shape": "trend", "weight": "core", "numbers": numbers}
    assert page_visuals.suggest_carriers([trend])[0][0] == "chart"
    assert page_visuals.suggest_carriers([{**trend, "numbers": []}])[0][0] == "type-art"
    parallel = {"id": "u02", "shape": "parallel", "weight": "core"}
    assert page_visuals.suggest_carriers([parallel])[0][0] == "icon-set"
    swiss = json.loads(
        (ROOT / "skill/youyang-ppt/references/style-presets/swiss-data.json").read_text(encoding="utf-8")
    )
    assert page_visuals.suggest_carriers([parallel], swiss)[0][0] == "table"
    assert set(page_visuals.SHAPE_CARRIERS) == set(archetype_fit.PRIMARY)


def test_suggest_archetypes_lists_carriers() -> None:
    pages = archetype_fit.suggest(ROOT / "samples" / "async-essay")
    assert all(page.carriers for page in pages)
    assert "画面载体" in archetype_fit.render_markdown(pages)


def test_validate_visual_field() -> None:
    board = json.loads((ROOT / "samples/async-essay/storyboard.json").read_text(encoding="utf-8"))
    assert validate.validate_data("storyboard", board).warnings == []
    board["slides"][1]["visual"]["source_units"] = ["u99"]
    del board["slides"][2]["visual"]
    warnings = "\n".join(validate.validate_data("storyboard", board).warnings)
    assert "u99" in warnings and "has no `visual`" in warnings
    board["slides"][1]["visual"]["carrier"] = "sticker"
    assert not validate.validate_data("storyboard", board).ok


def test_brief_and_packet_show_the_planned_visual(tmp_path: Path) -> None:
    visual = {"carrier": "chart", "job": "三分之二的会可以取消", "source_units": ["u02"]}
    assert any("三分之二的会可以取消" in line for line in engine._copy_spec_lines({"visual": visual}))
    board = copy.deepcopy(BASE_STORYBOARD)
    board["slides"][1]["visual"] = visual
    packet = visual_review.build_review_packet(_make_deck(tmp_path, storyboard=board))
    assert packet.ok and "三分之二的会可以取消" in packet.packet_md.read_text(encoding="utf-8")


def test_repeat_and_text_runs_cap_every_slide_involved(tmp_path: Path) -> None:
    deck = tmp_path / "deck"
    shutil.copytree(ROOT / "evals" / "baseline" / "ops-review", deck)
    path = deck / "storyboard.json"
    board = json.loads(path.read_text(encoding="utf-8"))
    board["slides"][2]["visual"] = {"carrier": "chart", "job": "渠道占比"}
    path.write_text(json.dumps(board, ensure_ascii=False), encoding="utf-8")
    caps, note = visual_review._lint_score_caps(deck)
    assert note is None
    for slide_id in ("04_delivery_margin", "07_costs"):
        assert ("style_consistency", 3, "LAYOUT_REPEAT") in caps[slide_id]
    for slide_id in ("07_costs", "08_q4_actions", "09_decision"):
        assert ("image_integration", 3, "TYPE_ONLY_RUN") in caps[slide_id]


# ---------------------------------------------------------------- whitespace and rhythm (M14 PR V)

M13_OPS = ROOT / "evals" / "m13" / "ops-review"
RED = '<rect x="0" y="288" width="1280" height="432" fill="#D92B2B"/>'


def _word(x: float, y: float, size: float, text: str, fill: str = "#0F0F10") -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{text}</text>'


def _pages(tmp_path: Path, *pages: tuple[str, str]) -> list[deck_lint.LintFinding]:
    """Lint bare pages: (role, svg body) each."""
    findings: list[deck_lint.LintFinding] = []
    board = [({"id": f"{n:02d}", "role": role}, _svg(body)) for n, (role, body) in enumerate(pages, 1)]
    deck_lint._check_visual_craft(board, dict(deck_lint.DEFAULT_LINT_CONFIG), findings, "#FFFFFF")
    return [f for f in findings if f.code in {"COLUMN_CROWDING", "BLEED_PAGE_BUDGET", "CONTENT_VERTICAL_BALANCE"}]


def test_exemplars_trip_no_whitespace_rule() -> None:
    presets = EXEMPLARS.parent / "style-presets"
    for path in sorted(EXEMPLARS.glob("*/*.svg")):
        paper = json.loads((presets / f"{path.parent.name}.json").read_text(encoding="utf-8"))["palette"]["bg"]
        findings: list[deck_lint.LintFinding] = []
        slide = {"id": path.stem, "role": "content", "archetype": path.stem.split("--")[0]}
        deck_lint._check_visual_craft(
            [(slide, ET.parse(path).getroot())], _limits(path.parent.name), findings, paper
        )
        assert findings == [], path


def test_a_row_inside_one_chart_has_no_gap_to_judge(tmp_path: Path) -> None:
    graphic = '<rect x="800" y="290" width="300" height="130" fill="#2222AA"/>'
    chart = f'<g id="sales-chart">{_word(84, 400, 120, "12")}{_word(420, 400, 120, "34")}{graphic}</g>'
    assert not [f for f in _pages(tmp_path, ("content", chart)) if f.code == "COLUMN_CROWDING"]


def test_known_crowded_pages_are_found() -> None:
    report = deck_lint.lint_deck(M13_OPS, craft=True)
    crowded = {f.slide_id: f.details for f in report.findings if f.code == "COLUMN_CROWDING"}
    assert set(crowded) == {"06_retention", "07_costs"}
    assert all(len(d["blocks"]) == 3 and min(d["gaps_px"]) < 64 for d in crowded.values())


def test_content_high_on_a_colour_block_is_found(tmp_path: Path) -> None:
    """ops-review 09 at the M13 checkpoint: 58px above the words, 176px below them."""
    words = _word(58, 470, 144, "暂停", "#FFFFFF") + _word(64, 540, 36, "Q4 新开直营门店", "#FFFFFF")
    [finding] = _pages(tmp_path, ("ending", RED + words))
    assert finding.code == "CONTENT_VERTICAL_BALANCE" and finding.details["kind"] == "colour_block"
    centred = _word(58, 530, 144, "暂停", "#FFFFFF") + _word(64, 600, 36, "Q4 新开直营门店", "#FFFFFF")
    assert _pages(tmp_path, ("ending", RED + centred)) == []


def test_colour_pages_have_a_budget_and_keep_apart(tmp_path: Path) -> None:
    full = ("content", '<rect width="1280" height="720" fill="#0B0B0D"/>' + _word(400, 390, 90, "停下来", "#FFFFFF"))
    plain = ("content", _word(80, 390, 90, "继续"))
    cover, ending = ("cover", full[1]), ("ending", full[1])
    assert _pages(tmp_path, cover, full, plain, full, ending) == []
    [adjacent] = _pages(tmp_path, plain, full, full)
    assert adjacent.details["adjacent"] == [["02", "03"]]
    [over] = _pages(tmp_path, full, plain, full, plain, full)
    assert over.code == "BLEED_PAGE_BUDGET" and over.details["slides"] == ["01", "03", "05"]
    assert over.owning_layer == "storyboard"


def test_pale_grounds_and_dark_paper_are_not_colour_blocks() -> None:
    pale, dark = (
        ET.fromstring(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">'
            f'<rect data-pptx-role="background" width="1280" height="720" fill="{fill}"/></svg>'
        )
        for fill in ("#F4F4F5", "#07090F")
    )
    assert page_visuals.colour_blocks(pale, "#FFFFFF") == []
    assert page_visuals.colour_blocks(dark, "#07090F") == []
    assert page_visuals.colour_blocks(dark, "#FFFFFF")


def test_whitespace_findings_cap_the_review(tmp_path: Path) -> None:
    deck = tmp_path / "deck"
    shutil.copytree(M13_OPS, deck)
    path = deck / "storyboard.json"
    board = json.loads(path.read_text(encoding="utf-8"))
    board["slides"][1]["visual"] = {"carrier": "chart", "job": "完成率"}
    path.write_text(json.dumps(board, ensure_ascii=False), encoding="utf-8")
    caps, _note = visual_review._lint_score_caps(deck)
    assert ("whitespace_breathing", 3, "COLUMN_CROWDING") in caps["07_costs"]


def test_archetype_advice_warns_before_drawing() -> None:
    pages = {p.index: p for p in archetype_fit.suggest(M13_OPS)}
    advised = [p for p in pages.values() if p.advice]
    assert advised and "拆成两页" in archetype_fit.render_markdown(advised)


def _vertical(text: str, x: int, size: int = 60, split: bool = False) -> str:
    if split:  # what finalize leaves behind
        return "".join(
            f'<text x="{x}" y="{120 + i * 72}" font-size="{size}" text-anchor="middle">{c}</text>'
            for i, c in enumerate(text)
        )
    spans = "".join(f'<tspan x="{x}" y="{120 + i * 72}">{c}</tspan>' for i, c in enumerate(text))
    return f'<text font-size="{size}" text-anchor="middle">{spans}</text>'


@pytest.mark.parametrize("split", [False, True])
def test_vertical_columns_are_one_title_not_one_block_per_character(split):
    root = ET.fromstring(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">'
        '<g id="media"><rect x="80" y="80" width="760" height="460" fill="#111111"/></g>'
        f'<g id="headline">{_vertical("十年只求", 1130, split=split)}{_vertical("一个快", 1030, split=split)}</g></svg>'
    )
    joined = page_visuals.join_vertical(page_visuals.text_lines(root))
    assert [line.text for line in joined] == ["十年只求一个快"]
    assert len(page_visuals.widest_row(page_visuals.page_blocks(root))) == 2
    assert "table" not in page_visuals.detect_visuals(root)


def test_horizontal_lines_are_left_alone():
    root = ET.fromstring(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720"><g id="body">'
        '<text x="80" y="200" font-size="28">第一行<tspan x="80" y="240">第二行</tspan></text></g></svg>'
    )
    lines = page_visuals.text_lines(root)
    assert page_visuals.join_vertical(lines) == lines


def test_many_marks_merged_into_one_path_are_a_diagram_only_when_named_so():
    dots = "".join(f"M{100 + i * 20},300h8v8h-8Z" for i in range(30))
    page = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720">'
            '<g id="{}"><path d="' + dots + '" fill="#111111"/></g></svg>')
    assert "diagram" in page_visuals.detect_visuals(ET.fromstring(page.format("people-diagram")))
    assert "diagram" not in page_visuals.detect_visuals(ET.fromstring(page.format("media")))


@pytest.mark.parametrize("group,gap,found", [("wall-words", 16, 0), ("wall-words", 4, 1), ("words", 16, 1)])
def test_rows_of_a_word_wall_may_stand_close(group: str, gap: int, found: int) -> None:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg"><g id="{group}"><text x="60" y="200" font-size="200" font-weight="900">先说</text>'
        f'<text x="60" y="{200 + 0.12 * 200 + gap + 0.88 * 100:.0f}" font-size="100" font-weight="900">下次周会</text></g></svg>'
    )
    pairs = page_visuals.crowded_pairs(ET.fromstring(svg), label_ratio=0.4, display_ratio=0.2, display_px=72)
    assert len(pairs) == found
