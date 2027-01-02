"""PR N0: one place lists the flagship styles, and a new style is a new file, not new code."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "youyang-ppt"
sys.path.insert(0, str(SKILL / "scripts"))

import style_recommend  # noqa: E402
import style_registry  # noqa: E402
import style_samples  # noqa: E402
import validate  # noqa: E402

FAKE = "test-riso"


@pytest.fixture()
def presets(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """A private copy of the presets that a test may damage."""
    folder = tmp_path / "presets"
    shutil.copytree(style_registry.PRESET_DIR, folder)
    monkeypatch.setattr(style_registry, "PRESET_DIR", folder)
    style_registry._kits.cache_clear()
    yield folder
    style_registry._kits.cache_clear()


def _edit(path: Path, change) -> None:
    data = json.loads(path.read_text("utf-8"))
    change(data)
    path.write_text(json.dumps(data, ensure_ascii=False), "utf-8")


def test_order_and_neutral_defaults() -> None:
    assert style_registry.flagships()[:147] == ("keynote-apple", "editorial-magazine", "swiss-data", "cn-launch-stage", "ink-space", "riso-duotone", "woodcut", "clear-manual", "papercut", "art-deco", "bauhaus", "qinglv", "metro", "pixel", "glass", "comic", "stitch", "botanic", "hanzi", "colossus", "ribbon", "linefield", "typescale", "figureground", "longshadow", "modular", "strata", "balance", "slip", "taper", "paperlight", "guilloche", "starchart", "porcelain", "cutaway", "nacre", "surge", "marble", "tenon", "puppet", "cyanotype", "caisson", "garden", "movement", "neon", "bamboo", "flock", "still", "pool", "alpine", "cake", "matchstick", "terrace", "fan", "deepsea", "bookshelf", "umbrella", "chess", "stamp", "kite", "vinyl", "flapboard", "tangram", "harbor", "lantern", "flask", "steamer", "cabinet", "piano", "honeycomb", "ferris", "gacha", "domino", "billiards", "lighthouse", "zipper", "pencil", "sushi", "hourglass", "archery", "balloon", "blocktower", "dolls", "knit", "parking", "ice", "toothpaste", "abacus", "bowling", "laundry", "suitcase", "eggs", "elevator", "jigsaw", "train", "bucket", "keys", "plug", "giraffe", "snowball", "piggy", "lights", "octopus", "magnet", "snail", "chameleon", "ants", "owl", "coffee", "kangaroo", "parachute", "torn", "opart", "thermal", "pointillist", "scanner", "receipt", "lightroom", "constructivist", "memphis", "dotlink", "maze", "origami", "impossible", "kaleido", "popups", "doubleexp", "clippings", "exploded", "blackout", "clueboard", "tarot", "scratch", "pipes", "amphora", "opera", "treering", "coaster", "butterflies", "rocket", "disco", "zengarden", "radarscope", "blackboard", "stickies", "fossil", "mahjong")
    for unknown in (None, {}, "", "my-brand", {"preset": "swiss-minimal"}):
        assert style_registry.kit(unknown) == style_registry.NEUTRAL


def test_a_deck_cannot_carry_its_own_kit() -> None:
    style = {"preset": "swiss-data", "kit": {"order": 1, "summary": "x", "max_cutouts": 9}}
    assert style_registry.kit(style).max_cutouts == 0
    assert "kit" not in style_samples.load_preset("swiss-data")
    assert "kit" not in style_registry.read_preset("swiss-data")


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d.pop("kit"), "needs a `kit`"),
        (lambda d: d["kit"].update(sparkle=True), "unknown `kit` fields: sparkle"),
        (lambda d: d["kit"].update(order=1), "same `kit.order`"),
        (lambda d: d.update(preset="other"), "must equal the file name"),
    ],
)
def test_broken_presets_are_named(presets: Path, change, message: str) -> None:
    _edit(presets / "swiss-data.json", change)
    with pytest.raises(style_registry.StyleRegistryError, match=re.escape(message)):
        style_registry.flagships()


def test_schema_and_rules_agree_on_the_signals() -> None:
    schema = json.loads((SKILL / "schemas" / "style.schema.json").read_text("utf-8"))
    kit = schema["$defs"]["kit"]["properties"]
    ids = [rule.id for rule in style_recommend.RULES]
    assert len(set(ids)) == len(ids)
    assert set(kit["recommend"]["properties"]) == set(ids)
    assert set(kit) == style_registry._FIELDS
    data = json.loads((style_registry.PRESET_DIR / "swiss-data.json").read_text("utf-8"))
    data["kit"]["recommend"]["dense-dta"] = 3
    assert not validate.validate_data("style", data).ok


def test_scripts_do_not_name_styles_in_code() -> None:
    """Only the hand-drawn G2 samples and prompt wording may name a flagship."""
    pictures = {"pencil", "jigsaw", "coffee"}  # also plain words: the shadow kit drew a pencil, "tangram" knew the topic "jigsaw" and the plants had a "coffee" branch before there were styles of that name
    names = "|".join(map(re.escape, sorted({*style_registry.flagships()} - pictures)))
    named = re.compile(rf"""(?<=["',])(?:{names})(?=["',])""")  # as a value or in a list: "pixel" is also a plain word
    found = {p.name for p in (SKILL / "scripts").glob("*.py") if named.search(p.read_text("utf-8"))}
    assert found <= {"style_samples.py", "engine.py", "stamp_shapes.py"}  # a stamp may show a "lighthouse": a picture, not the style


def test_a_new_style_works_without_touching_any_script(tmp_path: Path) -> None:
    skill = tmp_path / "skill" / "youyang-ppt"
    for part in ("scripts", "schemas", "references/style-presets"):
        shutil.copytree(SKILL / part, skill / part, ignore=shutil.ignore_patterns("__pycache__"))
    data = json.loads((SKILL / "references/style-presets/editorial-magazine.json").read_text("utf-8"))
    data.update(preset=FAKE, name="测试孔版")
    data["palette"]["accent"] = "#0B5FA5"
    data["kit"] = {
        "order": 9999, "summary": "两种油墨叠印，适合社区活动",
        "chart": {"context": "#AABBCC"}, "diagram": {"marker": "square"},
        "recommend": {"training": 50},
    }
    (skill / f"references/style-presets/{FAKE}.json").write_text(json.dumps(data, ensure_ascii=False), "utf-8")

    def run(script: str, *args: str) -> str:
        done = subprocess.run(
            [sys.executable, str(skill / "scripts" / script), *args], capture_output=True, text=True, cwd=tmp_path, check=False
        )
        assert done.returncode == 0, done.stderr
        return done.stdout

    for kit in ("chart_kit", "diagram_kit", "type_kit"):
        run(f"{kit}.py", "specimens", "--out", str(tmp_path / kit))
        pages = sorted((tmp_path / kit / FAKE).rglob("*.svg"))
        reference = sorted((tmp_path / kit / "swiss-data").rglob("*.svg"))
        assert [p.name for p in pages] == [p.name for p in reference] and pages
    drawn = "".join(p.read_text("utf-8") for p in (tmp_path / "chart_kit" / FAKE).rglob("*.svg"))
    assert "#AABBCC" in drawn and "#0B5FA5" in drawn

    deck = tmp_path / "deck"
    deck.mkdir()
    (deck / "brief.json").write_text(json.dumps({"purpose": "training"}), "utf-8")
    ranked = json.loads(run("style_recommend.py", str(deck), "--json"))
    assert (ranked[0]["preset"], ranked[0]["summary"]) == (FAKE, "两种油墨叠印，适合社区活动")
    assert FAKE in run("style_samples.py", "--list-presets")
