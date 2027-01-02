"""M12 PR C: content-shape → archetype fit (suggest-archetypes + ARCHETYPE_CONTENT_FIT)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import archetype_fit
import content_analyze
import deck_lint
import engine
import validate

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals" / "cases"


def _unit(uid: str, shape: str, *, weight: str = "core", items: int = 0, numbers: int = 0, excerpt: str = "x") -> dict:
    return {
        "id": uid,
        "source": "s1",
        "lines": [1, 1],
        "excerpt": excerpt,
        "shape": shape,
        "items": [f"item {i}" for i in range(items)] if items else None,
        "weight": weight,
        "emotion": "neutral",
        "numbers": [{"raw": f"{i + 2}%", "value": str(i + 2), "unit": "%", "context": "c"} for i in range(numbers)],
        "must_keep": [],
    }


# ---------------------------------------------------------------- rules


def test_item_count_single_list_unit_counts_items() -> None:
    assert archetype_fit.item_count([_unit("u01", "parallel", items=3)]) == 3


def test_item_count_ignores_framing_claim() -> None:
    units = [_unit("u01", "claim"), *(_unit(f"u0{i}", "parallel") for i in range(2, 5))]
    assert archetype_fit.item_count(units) == 3


@pytest.mark.parametrize(
    "archetype, units, fragment",
    [
        ("three-pillar", [_unit("u01", "parallel", items=2)], "恰好 3 个并列点，这页是 2 个（改用 two-column-compare）"),
        ("three-pillar", [_unit("u01", "parallel", items=5)], "改用 feature-grid"),
        ("feature-grid", [_unit("u01", "parallel", items=3)], "改用 three-pillar"),
        ("big-kpi", [_unit("u01", "claim")], "没有任何数字"),
        ("timeline", [_unit("u01", "sequence", items=2)], "至少 3 个"),
        ("two-column-compare", [_unit("u01", "claim")], "两侧可一一对应"),
        ("pull-quote", [_unit("u01", "claim", excerpt="普通的一句话")], "真实的引语"),
        ("statement", [_unit(f"u0{i}", "parallel") for i in range(1, 4)], "只承载一个判断"),
    ],
)
def test_hard_violations(archetype: str, units: list[dict], fragment: str) -> None:
    problems = archetype_fit.hard_violations(archetype, units)
    assert problems and fragment in problems[0]


@pytest.mark.parametrize(
    "archetype, units",
    [
        ("three-pillar", [_unit("u01", "parallel", items=3)]),
        ("big-kpi", [_unit("u01", "quantity", numbers=1)]),
        ("process-flow", [_unit("u01", "process", items=5)]),
        ("two-column-compare", [_unit("u01", "claim"), _unit("u02", "case"), _unit("u03", "case")]),
        ("pull-quote", [_unit("u01", "claim", excerpt="她说：“摩擦不是敌人。”")]),
        ("cover-hero", []),
    ],
)
def test_feasible_archetypes_have_no_hard_violation(archetype: str, units: list[dict]) -> None:
    assert archetype_fit.hard_violations(archetype, units) == []


def test_soft_mismatch_and_numeric_exception() -> None:
    assert archetype_fit.soft_mismatch("timeline", [_unit("u01", "quote")])
    assert archetype_fit.soft_mismatch("big-kpi", [_unit("u01", "comparison", numbers=2)]) is None
    assert archetype_fit.soft_mismatch("two-column-compare", [_unit("u01", "causal"), _unit("u02", "trend")]) is None


def test_check_slide_skips_non_content_and_honours_fit_reason() -> None:
    units = {"u01": _unit("u01", "quote")}
    cover = {"id": "01", "role": "cover", "archetype": "timeline", "content_units": ["u01"]}
    assert archetype_fit.check_slide(cover, units) == ([], None)
    slide = {"id": "02", "role": "content", "archetype": "callout-focus", "content_units": ["u01"]}
    assert archetype_fit.check_slide(slide, units)[1]
    slide["fit_reason"] = "引语只有一句，用强调框突出"
    assert archetype_fit.check_slide(slide, units) == ([], None)


def test_every_fit_entry_is_a_schema_archetype() -> None:
    schema = json.loads((ROOT / "skill/youyang-ppt/schemas/storyboard.schema.json").read_text(encoding="utf-8"))
    allowed = set(schema["$defs"]["slide"]["properties"]["archetype"]["enum"])
    named = set(archetype_fit.FITS)
    for options in (*archetype_fit.PRIMARY.values(), *archetype_fit.ROLE_DEFAULTS.values()):
        named.update(options)
    assert named <= allowed


def test_dna_preferences_parse_all_flagship_styles(tmp_path: Path) -> None:
    for name in ("keynote-apple", "editorial-magazine", "swiss-data", "cn-launch-stage", "ink-space", "riso-duotone", "woodcut", "clear-manual", "papercut", "art-deco", "bauhaus", "qinglv", "metro", "pixel", "glass", "comic", "stitch", "botanic", "hanzi", "colossus", "ribbon", "linefield", "typescale", "figureground", "longshadow", "modular", "strata", "balance", "slip", "taper", "paperlight", "guilloche", "starchart", "porcelain", "cutaway", "nacre", "surge", "marble", "tenon", "puppet", "cyanotype", "caisson", "garden", "movement", "neon", "bamboo", "flock", "still", "pool", "alpine", "cake", "matchstick", "terrace", "fan", "deepsea", "bookshelf", "umbrella", "chess", "stamp", "kite", "vinyl", "flapboard", "tangram", "harbor", "lantern", "flask", "steamer", "cabinet", "piano", "honeycomb", "ferris", "gacha", "domino", "billiards", "lighthouse", "zipper", "pencil", "sushi", "hourglass", "archery", "balloon", "blocktower", "dolls", "knit", "parking", "ice", "toothpaste", "abacus", "bowling", "laundry", "suitcase", "eggs", "elevator", "jigsaw", "train", "bucket", "keys", "plug", "giraffe", "snowball", "piggy", "lights", "octopus", "magnet", "snail", "chameleon", "ants", "owl", "coffee", "kangaroo", "parachute", "torn", "opart", "thermal", "pointillist", "scanner", "receipt", "lightroom", "constructivist", "memphis", "dotlink", "maze", "origami", "impossible", "kaleido", "popups", "doubleexp", "clippings", "exploded", "blackout", "clueboard", "tarot", "scratch", "pipes", "amphora", "opera", "treering", "coaster", "butterflies", "rocket", "disco", "zengarden", "radarscope", "blackboard", "stickies", "fossil", "mahjong"):
        style = json.loads(
            (ROOT / f"skill/youyang-ppt/references/style-presets/{name}.json").read_text(encoding="utf-8")
        )
        prefs = archetype_fit.dna_preferences(style, tmp_path)
        assert prefs["首选"] and prefs["避用"], name
        assert not prefs["首选"] & prefs["避用"], name
    swiss = json.loads((ROOT / "skill/youyang-ppt/references/style-presets/swiss-data.json").read_text(encoding="utf-8"))
    prefs = archetype_fit.dna_preferences(swiss, tmp_path)
    assert "data-spotlight" in prefs["首选"] and "pull-quote" in prefs["避用"]


# ---------------------------------------------------------------- suggest on a real eval case


def _eval_deck(tmp_path: Path, case: str, refs: dict[str, str], style: str | None = None) -> Path:
    deck = tmp_path / case
    (deck / "sources").mkdir(parents=True)
    (deck / "sources" / "input.md").write_text((EVALS / case / "input.md").read_text(encoding="utf-8"), encoding="utf-8")
    brief = json.loads((EVALS / case / "case.json").read_text(encoding="utf-8"))["brief"]
    cmap = content_analyze.build_content_map(deck, brief)
    (deck / "content_map.json").write_text(json.dumps(cmap, ensure_ascii=False), encoding="utf-8")
    lines = ["# 大纲", ""]
    for index, (role, units) in refs.items():
        lines += [f"## {index} 页{index}｜breathing", "", f"- 角色：{role}", f"- 内容单元：{units}", ""]
    (deck / "outline.md").write_text("\n".join(lines), encoding="utf-8")
    if style:
        preset = (ROOT / f"skill/youyang-ppt/references/style-presets/{style}.json").read_text(encoding="utf-8")
        (deck / "style.json").write_text(preset, encoding="utf-8")
    return deck


def _units_by_shape(deck: Path, shape: str) -> list[dict]:
    data = json.loads((deck / "content_map.json").read_text(encoding="utf-8"))
    return [u for u in data["units"] if u["shape"] == shape]


def test_suggest_training_process_page_prefers_process_flow(tmp_path: Path) -> None:
    probe = _eval_deck(tmp_path / "probe", "training", {"01": ("cover", "u01")})
    process = _units_by_shape(probe, "process")[0]["id"]
    deck = _eval_deck(tmp_path, "training", {"01": ("cover", "u01"), "02": ("content", process)})
    pages = archetype_fit.suggest(deck)
    assert pages[0].top[0].archetype == "cover-hero"
    assert pages[1].top[0].archetype == "process-flow"
    assert all(c.archetype != "three-pillar" for c in pages[1].top)


def test_suggest_essay_quote_and_parallel(tmp_path: Path) -> None:
    probe = _eval_deck(tmp_path / "probe", "essay", {"01": ("cover", "u01")})
    quote = _units_by_shape(probe, "quote")[0]["id"]
    parallel = next(u for u in _units_by_shape(probe, "parallel") if len(u.get("items") or []) == 3)["id"]
    deck = _eval_deck(
        tmp_path,
        "essay",
        {"01": ("content", quote), "02": ("content", parallel)},
        style="editorial-magazine",
    )
    pages = archetype_fit.suggest(deck)
    assert pages[0].top[0].archetype == "pull-quote"
    assert pages[1].top[0].archetype == "three-pillar"
    assert any(a == "feature-grid" for a, _ in pages[1].rejected)


def test_suggest_ops_numbers_and_dna(tmp_path: Path) -> None:
    probe = _eval_deck(tmp_path / "probe", "ops-review", {"01": ("cover", "u01")})
    trend = _units_by_shape(probe, "trend")[0]["id"]
    deck = _eval_deck(tmp_path, "ops-review", {"01": ("content", trend)}, style="swiss-data")
    top = archetype_fit.suggest(deck)[0].top
    assert top[0].archetype in {"data-spotlight", "big-kpi"}
    assert "风格 DNA 首选" in top[0].reasons


def test_rhythm_penalty_breaks_third_repeat() -> None:
    prefs = {"首选": set(), "可用": set(), "避用": set()}
    units = [_unit("u01", "quote")]
    top, _ = archetype_fit._score_page("content", units, prefs, ["pull-quote", "pull-quote"])
    assert top[0].archetype != "pull-quote"


def test_engine_suggest_archetypes_cli(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    deck = _eval_deck(tmp_path, "launch", {"01": ("cover", "u01"), "02": ("content", "u02, u03")})
    assert engine.main(["suggest-archetypes", str(deck), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert [p["index"] for p in data] == ["01", "02"] and data[1]["top"]
    out = tmp_path / "suggest.md"
    assert engine.main(["suggest-archetypes", str(deck), "-o", str(out)]) == 0
    assert "| 页 | 角色 |" in out.read_text(encoding="utf-8")


def test_engine_suggest_archetypes_requires_unit_refs(tmp_path: Path) -> None:
    deck = _eval_deck(tmp_path, "launch", {})
    (deck / "outline.md").write_text("## 01 封面\n\n- 角色：cover\n", encoding="utf-8")
    assert engine.main(["suggest-archetypes", str(deck)]) == 2


# ---------------------------------------------------------------- lint + schema


STYLE = {
    "preset": "swiss-minimal",
    "engine": {"visual_style": "swiss-minimal", "mode": "pyramid"},
    "palette": {"bg": "#FAFAF7", "text": "#111111", "muted": "#575753", "accent": "#E4572E"},
    "type": {"latin": "Segoe UI", "cjk": "Microsoft YaHei", "scale": 1.333, "body_px": 24},
    "shape_language": "直角",
    "image_direction": "摄影",
    "motion_language": "apple",
    "reference_images": [],
}


def _lint_deck(tmp_path: Path, archetype: str, units: list[dict], **extra) -> Path:
    deck = tmp_path / "deck"
    deck.mkdir(parents=True)
    slide = {
        "id": "02_body",
        "role": "content",
        "archetype": archetype,
        "message": "m",
        "content": {"headline": "h"},
        "hierarchy": ["headline"],
        "density": "breathing",
        "images": [],
        "motion": {"units": [{"id": "headline", "role": "hero"}], "transition": "default"},
        "content_units": [u["id"] for u in units],
        "notes": "n",
        **extra,
    }
    board = {"deck": "d", "canvas": "ppt169", "language": "zh-CN", "motion_language": "apple", "slides": [slide]}
    (deck / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False), encoding="utf-8")
    (deck / "style.json").write_text(json.dumps(STYLE), encoding="utf-8")
    cmap = {"version": 1, "status": "draft", "sources": [], "deck": {}, "units": units}
    (deck / "content_map.json").write_text(json.dumps(cmap, ensure_ascii=False), encoding="utf-8")
    return deck


def _fit(deck: Path) -> list[deck_lint.LintFinding]:
    report = deck_lint.lint_deck(deck, include_deck_rules=False)
    return [f for f in report.findings if f.code == "ARCHETYPE_CONTENT_FIT"]


def test_lint_hard_fit_is_error(tmp_path: Path) -> None:
    findings = _fit(_lint_deck(tmp_path, "three-pillar", [_unit("u01", "parallel", items=2)]))
    assert len(findings) == 1 and findings[0].severity == "error" and findings[0].owning_layer == "storyboard"


def test_lint_soft_fit_is_warning_and_fit_reason_silences(tmp_path: Path) -> None:
    findings = _fit(_lint_deck(tmp_path / "a", "callout-focus", [_unit("u01", "trend", numbers=2)]))
    assert len(findings) == 1 and findings[0].severity == "warning"
    assert _fit(_lint_deck(tmp_path / "b", "callout-focus", [_unit("u01", "trend", numbers=2)], fit_reason="只强调一个结论")) == []


def test_lint_fit_inactive_without_content_map(tmp_path: Path) -> None:
    deck = _lint_deck(tmp_path, "three-pillar", [_unit("u01", "parallel", items=2)])
    (deck / "content_map.json").unlink()
    assert _fit(deck) == []


def test_schema_accepts_fit_reason_and_brief_shows_it() -> None:
    slide = {
        "id": "02_pillars",
        "role": "content",
        "archetype": "three-pillar",
        "message": "m",
        "content": {"headline": "h"},
        "hierarchy": ["headline"],
        "density": "breathing",
        "images": [],
        "motion": {"units": [{"id": "headline", "role": "hero"}], "transition": "default"},
        "content_units": ["u03"],
        "fit_reason": "恰好三个并列特征",
        "notes": "n",
    }
    board = {"deck": "d", "canvas": "ppt169", "language": "zh-CN", "motion_language": "apple", "slides": [slide]}
    assert validate.validate_data("storyboard", board).errors == []
    assert "- Why this archetype: 恰好三个并列特征" in engine._copy_spec_lines(slide)
