"""M13 PR K: compositions of the eight most used archetypes, their suggestion and exemplars."""

from __future__ import annotations

import copy
import itertools
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import archetype_fit
import composition
import deck_lint
import engine
import pytest
import validate
import visual_review
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "skill" / "youyang-ppt" / "references"
EXEMPLARS = REFS / "exemplars"
STYLES = ("keynote-apple", "editorial-magazine", "swiss-data", "cn-launch-stage", "ink-space", "riso-duotone", "woodcut", "clear-manual", "papercut", "art-deco", "bauhaus", "qinglv", "metro", "pixel", "glass", "comic", "stitch", "botanic", "hanzi", "colossus", "ribbon", "linefield", "typescale", "figureground", "longshadow", "modular", "strata", "balance", "slip", "taper", "paperlight", "guilloche", "starchart", "porcelain", "cutaway", "nacre", "surge", "marble", "tenon", "puppet", "cyanotype", "caisson", "garden", "movement", "neon", "bamboo", "flock", "still", "pool", "alpine", "cake", "matchstick", "terrace", "fan", "deepsea", "bookshelf", "umbrella", "chess", "stamp", "kite", "vinyl", "flapboard", "tangram", "harbor", "lantern", "flask", "steamer", "cabinet", "piano", "honeycomb", "ferris", "gacha", "domino", "billiards", "lighthouse", "zipper", "pencil", "sushi", "hourglass", "archery", "balloon", "blocktower", "dolls", "knit", "parking", "ice", "toothpaste", "abacus", "bowling", "laundry", "suitcase", "eggs", "elevator", "jigsaw", "train", "bucket", "keys", "plug", "giraffe", "snowball", "piggy", "lights", "octopus", "magnet", "snail", "chameleon", "ants", "owl", "coffee", "kangaroo", "parachute", "torn", "opart", "thermal", "pointillist", "scanner", "receipt", "lightroom", "constructivist", "memphis", "dotlink", "maze", "origami", "impossible", "kaleido", "popups", "doubleexp", "clippings", "exploded", "blackout", "clueboard", "tarot", "scratch", "pipes", "amphora", "opera", "treering", "coaster", "butterflies", "rocket", "disco", "zengarden", "radarscope", "blackboard", "stickies", "fossil", "mahjong")
ALL = [(a, c) for a, options in composition.CATALOG.items() for c in options]
NEW_PAGES = {
    "keynote-apple": ["three-pillar--lead", "two-column-compare--tilted", "big-kpi--bottom-number", "data-spotlight--chart-left"],
    "cn-launch-stage": ["three-pillar", "two-column-compare--versus", "big-kpi--right-number", "closing-cta--action-band"],
    "editorial-magazine": ["three-pillar--rows", "two-column-compare--stacked", "cover-hero--half-bleed", "pull-quote--portrait"],
    "swiss-data": ["three-pillar--steps", "data-spotlight--chart-wide", "statement--margin-note", "closing-cta--next-steps"],
}


def _style(name: str) -> dict:
    return json.loads((REFS / "style-presets" / f"{name}.json").read_text(encoding="utf-8"))


def _unit(shape: str, weight: str = "support", items: list[str] | None = None, numbers: int = 0) -> dict:
    return {"id": "u01", "shape": shape, "weight": weight, "items": items or [], "numbers": ["1"] * numbers}


def test_every_archetype_has_three_or_four_really_different_compositions() -> None:
    schema = json.loads((ROOT / "skill/youyang-ppt/schemas/storyboard.schema.json").read_text(encoding="utf-8"))
    known = set(schema["$defs"]["slide"]["properties"]["archetype"]["enum"])
    for archetype, options in composition.CATALOG.items():
        assert archetype in known
        assert 3 <= len(options) <= 4
        for a, b in itertools.combinations(options, 2):
            assert composition.similarity(a, b) < 0.6, (archetype, a.id, b.id)
            assert (a.title, a.weight, a.ratio, a.bleed) != (b.title, b.weight, b.ratio, b.bleed)


@pytest.mark.parametrize("style", STYLES)
def test_zones_stay_on_the_page_and_apart(style: str) -> None:
    for archetype, comp in ALL:
        zones = composition.zones_px(comp, _style(style))
        for x, y, w, h in zones.values():
            assert w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= 1280 and y + h <= 720, (archetype, comp.id)
        for (name_a, a), (name_b, b) in itertools.combinations(zones.items(), 2):
            assert composition._iou(a, b) == 0, (archetype, comp.id, name_a, name_b)


def test_content_decides_the_composition() -> None:
    def pick(archetype: str, *units: dict, style: str = "swiss-data") -> str:
        return composition.suggest(archetype, list(units), _style(style))[0].id

    even = [_unit("parallel", items=["快", "稳", "省"])]
    assert pick("three-pillar", *even) == "columns"
    assert pick("three-pillar", _unit("parallel", "core"), _unit("parallel"), _unit("parallel")) == "lead"
    mixed = [_unit("trend", numbers=2), _unit("causal", numbers=3), _unit("definition")]
    assert pick("three-pillar", *mixed) == "lead"
    assert composition.crowding_advice("big-kpi", mixed) and not composition.crowding_advice("big-kpi", mixed[1:])
    assert pick("three-pillar", _unit("sequence", items=["一", "二", "三"])) == "steps"
    assert pick("three-pillar", _unit("parallel", items=["每一条都有一句完整的说明文字需要读"] * 3)) == "rows"
    assert pick("data-spotlight", _unit("trend", numbers=8)) == "chart-wide"


def test_suggestion_avoids_what_the_last_two_pages_look_like() -> None:
    units = [_unit("quantity", numbers=1)]
    recent: list = []
    picked = []
    for _ in range(3):
        comp, _why = composition.suggest("big-kpi", units, _style("swiss-data"), recent, [])
        recent.append(("big-kpi", comp))
        picked.append(comp.id)
    assert len(set(picked)) == 3
    assert "center-number" not in picked  # left-aligned style


def test_eval_decks_get_no_lookalike_neighbours() -> None:
    decks = sorted(p.parent for p in (ROOT / "evals" / "m12").glob("*/storyboard.json"))
    assert len(decks) == 6
    for deck in decks:
        pages = archetype_fit.suggest(deck)
        chosen = [composition.get(p.top[0].archetype, p.composition[0]) if p.composition else None for p in pages]
        assert any(chosen)
        for gap in (1, 2):
            for a, b in zip(chosen, chosen[gap:]):
                assert not a or not b or composition.similarity(a, b) < composition.RECENT_SIMILARITY, deck.name
        assert "构图" in archetype_fit.render_markdown(pages)


def test_storyboard_rejects_a_composition_of_another_archetype() -> None:
    deck = json.loads((ROOT / "evals" / "m12" / "launch" / "storyboard.json").read_text(encoding="utf-8"))
    slide = next(s for s in deck["slides"] if s["archetype"] in composition.CATALOG)
    options = composition.CATALOG[slide["archetype"]]
    baseline = validate.validate_data("storyboard", copy.deepcopy(deck)).errors
    slide["composition"] = options[1].id
    assert validate.validate_data("storyboard", copy.deepcopy(deck)).errors == baseline
    slide["composition"] = "nope"
    errors = validate.validate_data("storyboard", deck).errors
    assert any("composition 'nope'" in e and options[0].id in e for e in errors)


def test_exemplar_lookup_prefers_the_composition_then_falls_back() -> None:
    def brief(style: str, *key: str) -> str:
        return engine._find_exemplar_bundle(EXEMPLARS, [style], *key)["archetype"]

    def review(style: str, *key: str) -> str:
        return visual_review._find_exemplar(EXEMPLARS, [style], *key)[1].split("/")[1]

    for find in (brief, review):
        assert find("keynote-apple", "big-kpi", "bottom-number") == "big-kpi--bottom-number"
        assert find("keynote-apple", "big-kpi", "left-number") == "big-kpi"
        assert find("keynote-apple", "big-kpi") == "big-kpi"
        assert find("keynote-apple", "big-kpi", "right-number") == "big-kpi"
        assert find("keynote-apple", "three-pillar") == "three-pillar--lead"  # no default page there
    assert engine._find_exemplar_bundle(EXEMPLARS, ["swiss-data"], "pull-quote") is None


def test_authoring_brief_gives_zones_and_the_matching_exemplar(tmp_path: Path) -> None:
    deck = tmp_path / "deck"
    shutil.copytree(ROOT / "evals" / "m12" / "launch", deck)
    path = deck / "storyboard.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    plain = engine.authoring_brief(deck).read_text(encoding="utf-8")
    assert "**Composition**" not in plain
    slide = next(s for s in data["slides"] if s["archetype"] in composition.CATALOG)
    comp = composition.CATALOG[slide["archetype"]][1]
    slide["composition"] = comp.id
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    text = engine.authoring_brief(deck).read_text(encoding="utf-8")
    assert f"**Composition**: `{comp.id}`" in text
    assert f"composition `{comp.id}` (used by: `{slide['id']}`)" in text


def test_reference_table_lists_every_composition() -> None:
    text = (REFS / "archetypes.md").read_text(encoding="utf-8")
    section = text.split("### 21.6", 1)[1].split("\n## ", 1)[0]
    listed = set(re.findall(r"^\| `([a-z-]+)` \| `([a-z-]+)`", section, re.M))
    assert listed == {(a, c.id) for a, c in ALL}


def _build(tmp_path: Path, style: str) -> Path:
    deck = tmp_path / style
    out = deck / "svg_output"
    out.mkdir(parents=True)
    shutil.copy2(REFS / "style-presets" / f"{style}.json", deck / "style.json")
    for target in (out / "images", deck / "images"):
        shutil.copytree(EXEMPLARS / style / "images", target)
    slides = []
    for index, name in enumerate(NEW_PAGES[style], start=1):
        archetype, _, comp = name.partition("--")
        slide_id = f"{index:02d}_{name.replace('--', '_').replace('-', '_')}"
        shutil.copy2(EXEMPLARS / style / f"{name}.svg", out / f"{slide_id}.svg")
        root = ET.parse(out / f"{slide_id}.svg").getroot()
        ids = [c.get("id") for c in root if c.tag.endswith("}g") and not c.get("data-pptx-role")]
        hero = next(i for i in ("metric", "quote", "headline") if i in ids)
        slides.append(
            {
                "id": slide_id,
                "role": root.get("data-pptx-page-role"),
                "archetype": archetype,
                **({"composition": comp} if comp else {}),
                "message": name,
                "content": {},
                "hierarchy": ids,
                "density": "breathing",
                "images": [],
                "motion": {
                    "units": [{"id": i, "role": "hero" if i == hero else "secondary"} for i in ids],
                    "transition": "default",
                },
            }
        )
    board = {
        "deck": style,
        "canvas": "ppt169",
        "language": "zh-CN",
        "motion_language": _style(style)["motion_language"],
        "slides": slides,
    }
    (deck / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False), encoding="utf-8")
    return deck


@pytest.mark.parametrize("style", NEW_PAGES)
def test_new_exemplars_are_complete_and_lint_clean(style: str, tmp_path: Path) -> None:
    for name in NEW_PAGES[style]:
        archetype, _, comp = name.partition("--")
        assert not comp or not composition.is_default(archetype, comp) and composition.get(archetype, comp), name
        assert (EXEMPLARS / style / f"{name}.md").read_text(encoding="utf-8").count("- **") >= 5
        assert f"({name}.md)" in (EXEMPLARS / style / "README.md").read_text(encoding="utf-8")
        with Image.open(EXEMPLARS / style / f"{name}.png") as image:
            assert image.size == (1280, 720)
    report = deck_lint.lint_deck(_build(tmp_path, style), craft=True)
    bad = [f.to_dict() for f in report.findings if f.severity in {"error", "warning"}]
    assert bad == []


def test_colour_ground_off_the_page_is_not_a_card(tmp_path: Path) -> None:
    deck = _build(tmp_path, "cn-launch-stage")
    page = next((deck / "svg_output").glob("*versus.svg"))
    inset = page.read_text(encoding="utf-8")
    inset = inset.replace('<rect x="0" y="0" width="640" height="432"', '<rect x="4" y="4" width="632" height="560"')
    inset = inset.replace('<rect x="640" y="0" width="640" height="432"', '<rect x="644" y="4" width="632" height="560"')
    page.write_text(inset, encoding="utf-8")
    assert "WHITESPACE_RATIO" in {f.code for f in deck_lint.lint_deck(deck).findings}
