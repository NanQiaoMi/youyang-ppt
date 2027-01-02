#!/usr/bin/env python3
"""Stage 4 / Gate G2 style sample generator.

The module renders canonical ppt-master Quick SVGs per style candidate
(three slides per flagship style: cover, data/KPI, image+text; two slides
per legacy style: cover + content), writes a self-contained side-by-side
comparison board, and can persist the selected style as ``<deck>/style.json``.
"""

from __future__ import annotations

import argparse
import copy
import functools
import html
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence
from xml.sax.saxutils import escape as xml_escape

import brand_apply
import chart_kit
from engine import canonical_font_stack
from style_registry import PRESET_DIR, flagships
from validate import validate_data, validate_file, wcag_contrast_ratio

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPTS_DIR.parent
FLAGSHIP_PRESETS = flagships()

LEGACY_PRESETS = (
    "swiss-minimal",
    "warm-editorial",
    "dark-tech",
    "soft-modern",
    "photo-magazine",
    "academic-clarity",
    "keynote-launch",
    "warm-humanist",
)

DEFAULT_PRESETS = FLAGSHIP_PRESETS[:3]

ALL_PRESETS = FLAGSHIP_PRESETS + LEGACY_PRESETS

SAMPLE_FILES = ("01_cover.svg", "02_content.svg")
FLAGSHIP_SAMPLE_FILES = ("01_cover.svg", "02_data.svg", "03_media.svg")

PURPOSE_LABELS = {
    "product-launch": "产品发布",
    "pitch": "融资路演",
    "exec-report": "经营复盘",
    "training": "培训课程",
    "tech-talk": "技术分享",
    "case-study": "客户案例",
    "status-briefing": "进展汇报",
    "keynote": "主题演讲",
}

ENGLISH_PURPOSE_LABELS = {
    "product-launch": "Product launch",
    "pitch": "Pitch",
    "exec-report": "Executive review",
    "training": "Training",
    "tech-talk": "Tech talk",
    "case-study": "Case study",
    "status-briefing": "Status briefing",
    "keynote": "Keynote",
}

OUTLINE_GENERIC_HEADINGS = {
    "封面",
    "目录",
    "章节",
    "章节页",
    "收尾",
    "结尾",
    "g1 自检",
    "g1 审核问题",
}

FALLBACK_POINTS_ZH = (
    "统一的目标与语言",
    "更少的会议与切换",
    "可复用的决策记录",
)

FALLBACK_POINTS_EN = (
    "One clear entry point",
    "Fewer meetings, faster decisions",
    "Reusable records by default",
)


class StyleSampleError(ValueError):
    """A style candidate, deck, or selection cannot be resolved."""


@dataclass(frozen=True)
class SampleContent:
    """Visible copy used by every candidate sample."""

    title: str
    subtitle: str
    kicker: str
    content_heading: str
    points: tuple[str, str, str]
    language: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "subtitle": self.subtitle,
            "kicker": self.kicker,
            "content_heading": self.content_heading,
            "points": list(self.points),
            "language": self.language,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SampleContent":
        points = list(data.get("points") or [])
        while len(points) < 3:
            points.append("")
        return cls(
            title=str(data.get("title") or ""),
            subtitle=str(data.get("subtitle") or ""),
            kicker=str(data.get("kicker") or ""),
            content_heading=str(data.get("content_heading") or ""),
            points=(str(points[0]), str(points[1]), str(points[2])),
            language=str(data.get("language") or "zh-CN"),
        )


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _slugify(value: str, fallback: str = "style") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return slug or fallback


def _clean_inline(value: Any) -> str:
    text = str(value or "").strip()
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"^[#>\-*+\s]+", "", text)
    text = re.sub(
        r"^(?:标题|副标题|核心观点|一句话主张|一句话|支撑|备注|屏幕文字|"
        r"角色|版式原型|密度|用途|观众|时长|目标页数|叙事框架|语言)\s*[:：]\s*",
        "",
        text,
    )
    text = re.sub(r"^\d{1,3}[.、)]\s*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip(" \t-—–·|｜")


def _clean_heading(value: str) -> str:
    text = _clean_inline(value)
    text = re.split(r"\s*[｜|]\s*", text, maxsplit=1)[0]
    text = re.sub(r"^\d{1,3}\s+", "", text)
    return text.strip()


def _strip_point_label(value: str) -> str:
    text = _clean_inline(value)
    text = re.sub(
        r"^(?:问题|洞察|方案|证据|行动|结论|发现|风险|建议|下一步|核心观点|要点)"
        r"\s*[:：]\s*",
        "",
        text,
    )
    return text.strip(" \t\"'“”‘’")


def _shorten(value: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) <= limit:
        return text
    return text[: max(1, limit - 1)].rstrip(" ,，、;；:：") + "…"


def _language_from_brief(brief: dict[str, Any] | None) -> str:
    language = str((brief or {}).get("language") or "").strip()
    if re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", language):
        return language
    return "zh-CN"


def _is_english(language: str) -> bool:
    return language.casefold().startswith("en")


def _purpose_label(purpose: str, language: str) -> str:
    key = str(purpose or "").strip()
    labels = ENGLISH_PURPOSE_LABELS if _is_english(language) else PURPOSE_LABELS
    if key in labels:
        return labels[key]
    return _clean_inline(key) if key else ("Design proposal" if _is_english(language) else "设计提案")


def _fallback_points(language: str) -> tuple[str, str, str]:
    return FALLBACK_POINTS_EN if _is_english(language) else FALLBACK_POINTS_ZH


def _parse_outline(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}

    title = ""
    blockquotes: list[str] = []
    core_points: list[str] = []
    page_headings: list[str] = []
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("# ") and not title:
            title = _clean_heading(line[2:])
            continue
        if line.startswith("## "):
            heading = _clean_heading(line[3:])
            if heading and heading.casefold() not in OUTLINE_GENERIC_HEADINGS:
                page_headings.append(heading)
            continue
        if line.startswith("> "):
            blockquotes.append(line[2:].strip())
            continue
        if line.startswith(("- ", "* ")):
            raw_item = line[2:].strip()
            if re.match(r"^(?:核心观点|结论|要点|洞察)\s*[:：]", raw_item):
                point = _strip_point_label(raw_item)
                if point:
                    core_points.append(point)

    subtitle = ""
    for quote in blockquotes:
        if re.match(
            r"^(?:叙事框架|用途|观众|时长|目标页数|语言|\d+\s*分钟)\b",
            quote,
        ):
            continue
        if quote:
            subtitle = quote
            break

    return {
        "title": title,
        "subtitle": subtitle,
        "core_points": core_points,
        "page_headings": page_headings,
        "blockquotes": blockquotes,
    }


def _coerce_text_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"\s*(?:\||\n)\s*", value)
    elif isinstance(value, Iterable):
        parts = [str(item) for item in value]
    else:
        parts = [str(value)]
    result: list[str] = []
    for part in parts:
        cleaned = _strip_point_label(part)
        if cleaned:
            result.append(cleaned)
    return result


def extract_sample_text(
    deck_dir: Path | str,
    *,
    title: str | None = None,
    subtitle: str | None = None,
    points: Sequence[str] | str | None = None,
) -> SampleContent:
    """Resolve realistic sample copy from outline.md / brief.json."""

    deck = Path(deck_dir).expanduser().resolve()
    brief = _read_json(deck / "brief.json") or {}
    outline = _parse_outline(deck / "outline.md")
    language = _language_from_brief(brief)
    english = _is_english(language)

    purpose = str(brief.get("purpose") or "")
    label = _purpose_label(purpose, language)
    fallback_title = (
        "Make complex work feel simple"
        if english
        else "让复杂的事情变得简单"
    )
    fallback_subtitle = (
        "A clearer structure for every decision, every meeting, every story."
        if english
        else "一套更清晰的结构，让每个观点都被看见"
    )

    resolved_title = _clean_inline(
        title or outline.get("title") or brief.get("title") or fallback_title
    )
    if not resolved_title:
        resolved_title = fallback_title

    resolved_subtitle = _clean_inline(subtitle or "")
    if not resolved_subtitle:
        for quote in outline.get("blockquotes", []):
            if re.match(
                r"^(?:叙事框架|用途|场景|观众|时长|目标页数|语言|"
                r"\d+\s*(?:分钟|min))",
                quote,
            ):
                continue
            candidate = _clean_inline(quote)
            if candidate:
                resolved_subtitle = candidate
                break
    if not resolved_subtitle:
        audience = _clean_inline(brief.get("audience"))
        tone = _clean_inline(brief.get("tone"))
        if audience and tone:
            resolved_subtitle = f"{audience} · {tone}"
        elif audience:
            resolved_subtitle = audience
    if not resolved_subtitle:
        resolved_subtitle = fallback_subtitle

    kicker = ""
    for quote in outline.get("blockquotes", []):
        match = re.search(r"(?:用途|场景)\s*[:：]\s*([^｜|]+)", quote)
        if match:
            kicker = _clean_inline(match.group(1))
            break
    if not kicker:
        kicker = label

    raw_points: list[str] = []
    if points is not None:
        raw_points.extend(_coerce_text_list(points))
    else:
        raw_points.extend(outline.get("core_points", []))
        for heading in outline.get("page_headings", []):
            lowered = heading.casefold()
            if any(token in lowered for token in ("g1", "自检", "审核", "模板")):
                continue
            if heading == outline.get("title"):
                continue
            raw_points.append(heading)
        raw_points.extend(_coerce_text_list(brief.get("must_keep")))

    shaped: list[str] = []
    seen: set[str] = set()
    for raw_point in raw_points:
        point = _strip_point_label(raw_point)
        point = re.sub(r"[。；;，,]\s*$", "", point).strip()
        if len(point) < 2:
            continue
        point = _shorten(point, 42)
        key = point.casefold()
        if key in seen:
            continue
        seen.add(key)
        shaped.append(point)
        if len(shaped) == 3:
            break

    for fallback in _fallback_points(language):
        if len(shaped) >= 3:
            break
        if fallback.casefold() not in seen:
            shaped.append(fallback)
            seen.add(fallback.casefold())

    content_heading = "Three key takeaways" if english else "三条关键结论"
    return SampleContent(
        title=resolved_title,
        subtitle=resolved_subtitle,
        kicker=kicker,
        content_heading=content_heading,
        points=(shaped[0], shaped[1], shaped[2]),
        language=language,
    )


def list_presets() -> list[str]:
    """Return the built-in preset names in curated order."""

    names = [
        name for name in ALL_PRESETS
        if (PRESET_DIR / f"{name}.json").is_file()
    ]
    if PRESET_DIR.is_dir():
        extras = sorted(
            path.stem
            for path in PRESET_DIR.glob("*.json")
            if path.stem not in names
        )
        names.extend(extras)
    return names


def is_flagship_style(style: dict[str, Any]) -> bool:
    """Return True when a style dictionary declares tier == 'flagship'."""

    return str(style.get("tier") or "legacy").casefold() == "flagship"


def preset_info(name: str) -> dict[str, Any]:
    style = load_preset(name)
    return {
        "name": name,
        "display_name": style.get("name") or name,
        "description": style.get("description") or "",
        "tier": str(style.get("tier") or "legacy"),
        "dna_doc": style.get("dna_doc"),
        "visual_style": style.get("engine", {}).get("visual_style"),
        "mode": style.get("engine", {}).get("mode"),
        "motion_language": style.get("motion_language"),
    }


def _normalize_style(style: dict[str, Any]) -> dict[str, Any]:
    normalized = copy.deepcopy(style)
    palette = normalized.get("palette")
    if isinstance(palette, dict):
        for key, value in list(palette.items()):
            if isinstance(value, str):
                palette[key] = value.strip().upper()
    return normalized


def _validate_style_dict(style: dict[str, Any], label: str) -> dict[str, Any]:
    normalized = _normalize_style(style)
    result = validate_data("style", normalized)
    if not result.ok:
        detail = "\n".join(f"- {error}" for error in result.errors)
        raise StyleSampleError(f"{label} is not a valid style:\n{detail}")
    return normalized


def _find_preset_file(name: str) -> Path | None:
    direct = PRESET_DIR / f"{name}.json"
    if direct.is_file():
        return direct
    target = name.casefold()
    for path in sorted(PRESET_DIR.glob("*.json")):
        if path.stem.casefold() == target:
            return path
    for path in sorted(PRESET_DIR.glob("*.json")):
        data = _read_json(path)
        if data and str(data.get("preset") or "").casefold() == target:
            return path
    return None


def load_preset(name_or_path: str | Path) -> dict[str, Any]:
    """Load one built-in preset by name or any style JSON by path."""

    raw = str(name_or_path)
    expanded = Path(raw).expanduser()
    path: Path | None = None
    if expanded.is_file():
        path = expanded.resolve()
    else:
        preset = _find_preset_file(raw)
        if preset:
            path = preset.resolve()
    if path is None:
        available = ", ".join(list_presets())
        raise StyleSampleError(
            f"unknown style preset or path {raw!r}; available presets: {available}"
        )
    data = _read_json(path)
    if data is None:
        raise StyleSampleError(f"cannot read style JSON: {path}")
    style = _validate_style_dict(data, str(path))
    style.pop("kit", None)  # belongs to the preset; a deck's style.json only names it
    return style


def _resolve_candidates(
    candidates: Sequence[Any] | str | Path | None,
    deck: Path,
) -> list[dict[str, Any]]:
    if candidates is None:
        raw_items: list[Any] = list(DEFAULT_PRESETS)
    elif isinstance(candidates, (str, Path)):
        value = str(candidates)
        local = Path(value).expanduser()
        if isinstance(candidates, str) and "," in value and not local.exists():
            raw_items = [item.strip() for item in value.split(",") if item.strip()]
        else:
            raw_items = [candidates]
    else:
        raw_items = list(candidates)
    if not raw_items:
        raise StyleSampleError("at least one style candidate is required")

    resolved: list[dict[str, Any]] = []
    seen_slugs: set[str] = set()
    for index, item in enumerate(raw_items, start=1):
        source: Path | None = None
        if isinstance(item, dict):
            style = _validate_style_dict(item, f"candidate {index}")
        else:
            value = str(item)
            candidate_path = Path(value).expanduser()
            if not candidate_path.is_absolute() and not candidate_path.is_file():
                deck_relative = deck / candidate_path
                if deck_relative.is_file():
                    candidate_path = deck_relative
            if candidate_path.is_file():
                source = candidate_path.resolve()
                style = load_preset(source)
            else:
                style = load_preset(value)
        preset = str(style.get("preset") or "").strip()
        base_slug = _slugify(
            preset
            or (source.stem if source else "")
            or str(style.get("name") or "")
            or f"style-{index}"
        )
        slug = base_slug
        counter = 2
        while slug in seen_slugs:
            slug = f"{base_slug}-{counter}"
            counter += 1
        seen_slugs.add(slug)
        resolved.append(
            {
                "index": index,
                "slug": slug,
                "preset": preset or slug,
                "name": str(style.get("name") or preset or slug),
                "source": str(source) if source else None,
                "style": style,
            }
        )
    return resolved


def _palette(style: dict[str, Any]) -> dict[str, str]:
    palette = style.get("palette")
    if not isinstance(palette, dict):
        palette = {}

    def color(key: str, fallback: str) -> str:
        value = palette.get(key)
        return str(value).strip().upper() if isinstance(value, str) and value else fallback

    background = color("bg", "#FFFFFF")
    text = color("text", "#111111")
    muted = color("muted", "#666666")
    accent = color("accent", "#2563EB")
    surface = color("surface", background)
    border = color("border", muted)
    return {
        "bg": background,
        "text": text,
        "muted": muted,
        "accent": accent,
        "surface": surface,
        "border": border,
    }


def _bounds_disjoint(bounds: Sequence[tuple[int, int, int, int]]) -> None:
    for index, (x, y, width, height) in enumerate(bounds):
        if width <= 0 or height <= 0:
            raise StyleSampleError(f"sample group {index + 1} has non-positive bounds")
        if x < 0 or y < 0 or x + width > 1280 or y + height > 720:
            raise StyleSampleError(
                f"sample group {index + 1} falls outside the 1280x720 canvas: "
                f"{x} {y} {width} {height}"
            )
    for index, first in enumerate(bounds):
        x1, y1, w1, h1 = first
        for second in bounds[index + 1 :]:
            x2, y2, w2, h2 = second
            overlap_x = min(x1 + w1, x2 + w2) - max(x1, x2)
            overlap_y = min(y1 + h1, y2 + h2) - max(y1, y2)
            if overlap_x > 1 and overlap_y > 1:
                raise StyleSampleError(
                    "sample group bounds overlap: "
                    f"{first} and {second}"
                )


def _group(
    group_id: str,
    bounds: Sequence[float],
    body: str,
    *,
    extra_attrs: str = "",
) -> str:
    values = tuple(int(round(value)) for value in bounds)
    if len(values) != 4:
        raise StyleSampleError(f"group {group_id!r} needs four bounds values")
    x, y, width, height = values
    indented = "\n".join(
        f"    {line}" if line.strip() else line
        for line in body.strip("\n").splitlines()
    )
    suffix = f" {extra_attrs}" if extra_attrs else ""
    return (
        f'  <g id="{group_id}" data-pptx-bounds="{x} {y} {width} {height}"{suffix}>\n'
        f"{indented}\n"
        f"  </g>"
    )


def _rect(
    x: float,
    y: float,
    width: float,
    height: float,
    fill: str,
    *,
    rx: float | None = None,
    stroke: str | None = None,
    stroke_width: float | None = None,
    fill_opacity: float | None = None,
    stroke_opacity: float | None = None,
) -> str:
    attributes = [
        f'x="{int(round(x))}"',
        f'y="{int(round(y))}"',
        f'width="{int(round(width))}"',
        f'height="{int(round(height))}"',
        f'fill="{fill}"',
    ]
    if rx is not None:
        attributes.append(f'rx="{int(round(rx))}"')
    if stroke is not None:
        attributes.append(f'stroke="{stroke}"')
    if stroke_width is not None:
        attributes.append(f'stroke-width="{stroke_width:g}"')
    if fill_opacity is not None:
        attributes.append(f'fill-opacity="{fill_opacity:g}"')
    if stroke_opacity is not None:
        attributes.append(f'stroke-opacity="{stroke_opacity:g}"')
    return f"<rect {' '.join(attributes)}/>"


def _circle(
    cx: float,
    cy: float,
    radius: float,
    fill: str,
    *,
    stroke: str | None = None,
    stroke_width: float | None = None,
    fill_opacity: float | None = None,
    stroke_opacity: float | None = None,
) -> str:
    attributes = [
        f'cx="{int(round(cx))}"',
        f'cy="{int(round(cy))}"',
        f'r="{int(round(radius))}"',
        f'fill="{fill}"',
    ]
    if stroke is not None:
        attributes.append(f'stroke="{stroke}"')
    if stroke_width is not None:
        attributes.append(f'stroke-width="{stroke_width:g}"')
    if fill_opacity is not None:
        attributes.append(f'fill-opacity="{fill_opacity:g}"')
    if stroke_opacity is not None:
        attributes.append(f'stroke-opacity="{stroke_opacity:g}"')
    return f"<circle {' '.join(attributes)}/>"


def _text(
    x: float,
    y: float,
    size: float,
    fill: str,
    value: str,
    *,
    weight: str | int | None = None,
    anchor: str | None = None,
    italic: bool = False,
    letter_spacing: float | None = None,
    font_family: str | None = None,
    opacity: float | None = None,
) -> str:
    attributes = [
        f'x="{int(round(x))}"',
        f'y="{int(round(y))}"',
        f'font-size="{int(round(size))}"',
        f'fill="{fill}"',
    ]
    if font_family:
        escaped_family = xml_escape(font_family, {'"': "&quot;"})
        attributes.append(f'font-family="{escaped_family}"')
    if weight is not None:
        attributes.append(f'font-weight="{weight}"')
    if anchor:
        attributes.append(f'text-anchor="{anchor}"')
    if italic:
        attributes.append('font-style="italic"')
    if letter_spacing is not None and abs(letter_spacing) > 1e-6:
        attributes.append(f'letter-spacing="{letter_spacing:g}"')
    if opacity is not None:
        attributes.append(f'opacity="{opacity:g}"')
    return f"<text {' '.join(attributes)}>{xml_escape(str(value))}</text>"


def _text_lines(
    x: float,
    y: float,
    size: float,
    fill: str,
    lines: Sequence[str],
    *,
    line_step: float | None = None,
    weight: str | int | None = None,
    anchor: str | None = None,
    italic: bool = False,
    letter_spacing: float | None = None,
    font_family: str | None = None,
) -> str:
    visible = [line for line in lines if line]
    if not visible:
        visible = [" "]
    step = int(round(line_step if line_step is not None else size * 1.24))
    attributes = [
        f'x="{int(round(x))}"',
        f'y="{int(round(y))}"',
        f'font-size="{int(round(size))}"',
        f'fill="{fill}"',
    ]
    if font_family:
        escaped_family = xml_escape(font_family, {'"': "&quot;"})
        attributes.append(f'font-family="{escaped_family}"')
    if weight is not None:
        attributes.append(f'font-weight="{weight}"')
    if anchor:
        attributes.append(f'text-anchor="{anchor}"')
    if italic:
        attributes.append('font-style="italic"')
    if letter_spacing is not None and abs(letter_spacing) > 1e-6:
        attributes.append(f'letter-spacing="{letter_spacing:g}"')
    spans = "".join(
        f'<tspan x="{int(round(x))}" dy="{step}">{xml_escape(line)}</tspan>'
        for line in visible[1:]
    )
    return (
        f"<text {' '.join(attributes)}>"
        f"{xml_escape(visible[0])}{spans}</text>"
    )


def _is_cjk(character: str) -> bool:
    return ord(character) >= 0x2E80


def _text_width(value: str, size: float) -> float:
    width = 0.0
    for character in value:
        if character.isspace():
            width += size * 0.34
        elif _is_cjk(character):
            width += size * 1.08
        else:
            width += size * 0.58
    return width


def _truncate_to_width(value: str, width: float, size: float) -> str:
    text = value.rstrip()
    if _text_width(text, size) <= width:
        return text
    ellipsis = "…"
    result = ""
    for character in text:
        if _text_width(result + character + ellipsis, size) > width:
            break
        result += character
    return result.rstrip(" ,，、;；:：") + ellipsis


_WORD_TOKEN_RE = re.compile(
    r"[A-Za-z0-9]+(?:[._/+%#-][A-Za-z0-9]+)*|\s+|.",
    re.UNICODE,
)
_NO_LINE_START_PUNCT = frozenset("。，、；：！？）》」』）】.,;:!?%‰")


def _needs_css_font_quotes(name: str) -> bool:
    tokens = name.split()
    if not tokens:
        return False
    for token in tokens:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", token):
            return True
    return False


def _rebalance_two_lines(
    text: str,
    tokens: list[str],
    width: float,
    size: float,
) -> list[str] | None:
    total_w = _text_width(text, size)
    # 1. Prefer a clean punctuation split when both halves fit and look balanced.
    for sep in ("：", ":", "，", "、", "—", " · "):
        idx = text.find(sep)
        if 2 <= idx <= len(text) - 3:
            left = text[: idx + len(sep)].strip()
            right = text[idx + len(sep) :].strip()
            if not left or not right or right[0] in _NO_LINE_START_PUNCT:
                continue
            lw = _text_width(left, size)
            rw = _text_width(right, size)
            if (
                lw <= width
                and rw <= width
                and min(lw, rw) >= total_w * 0.24
            ):
                return [left, right]

    # 2. Otherwise search for a balanced split avoiding orphans & line-start punctuation.
    non_space_indices = [i for i, tok in enumerate(tokens) if not tok.isspace()]
    best_pair: tuple[str, str] | None = None
    best_diff = float("inf")
    for split_pos in non_space_indices[1:]:
        left = "".join(tokens[:split_pos]).strip()
        right = "".join(tokens[split_pos:]).strip()
        if not left or not right:
            continue
        if right[0] in _NO_LINE_START_PUNCT:
            continue
        if len(right) <= 2 or len(left) <= 2:
            continue
        lw = _text_width(left, size)
        rw = _text_width(right, size)
        if lw <= width and rw <= width and abs(lw - rw) < best_diff:
            best_diff = abs(lw - rw)
            best_pair = (left, right)
    if best_pair is not None:
        return [best_pair[0], best_pair[1]]
    return None


def _wrap_text(
    value: str,
    width: float,
    size: float,
    *,
    max_lines: int = 2,
) -> list[str]:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if not text:
        return [""]
    if _text_width(text, size) <= width:
        return [text]

    tokens = _WORD_TOKEN_RE.findall(text)

    # For 2-line blocks, prefer clean punctuation breaks immediately.
    if max_lines == 2 and _text_width(text, size) <= width * 1.96:
        for sep in ("：", ":", "，", "—", " · "):
            idx = text.find(sep)
            if 2 <= idx <= len(text) - 3:
                left = text[: idx + len(sep)].strip()
                right = text[idx + len(sep) :].strip()
                if (
                    left
                    and right
                    and right[0] not in _NO_LINE_START_PUNCT
                    and _text_width(left, size) <= width
                    and _text_width(right, size) <= width
                ):
                    return [left, right]

    lines: list[str] = []
    current = ""
    for token in tokens:
        if token.isspace():
            if current and not current.endswith(" "):
                current += " "
            continue
        candidate = (current + token).strip()
        # Allow tiny punctuation overhang so closing punctuation never orphans onto the next line.
        if token in _NO_LINE_START_PUNCT and current and _text_width(candidate, size) <= width + size * 0.6:
            current = candidate
            continue
        if not current or _text_width(candidate, size) <= width:
            current = candidate
            continue
        if token in _NO_LINE_START_PUNCT and len(current) >= 2:
            # Pull the preceding character down with the punctuation instead of starting with punctuation.
            carry = current[-1]
            lines.append(current[:-1].strip())
            current = carry + token
        else:
            lines.append(current.strip())
            current = token
        if len(lines) == max_lines:
            current = (lines[-1] + " " + current).strip()
            lines[-1] = _truncate_to_width(current, width, size)
            current = ""
            break
    if current:
        if len(lines) < max_lines:
            lines.append(current.strip())
        elif lines:
            lines[-1] = _truncate_to_width(
                (lines[-1] + " " + current).strip(),
                width,
                size,
            )
    if not lines:
        lines = [text]

    # Rebalance 2-line wraps when the second line is an orphan or starts mid-phrase awkwardly.
    if len(lines) == 2 and not lines[-1].endswith("…"):
        second = lines[1].strip()
        if len(second) <= 3 or (second and second[0] in _NO_LINE_START_PUNCT):
            rebalanced = _rebalance_two_lines(text, tokens, width, size)
            if rebalanced is not None:
                lines = rebalanced

    return [
        _truncate_to_width(line, width, size)
        for line in lines[:max_lines]
    ]


def _fit_wrapped_lines(
    value: str,
    width: float,
    max_size: int,
    *,
    min_size: int,
    max_lines: int = 2,
) -> tuple[int, list[str]]:
    """Step font size down gently (never below min_size) to avoid mid-word ellipsis truncation."""

    size = max_size
    while size >= min_size:
        lines = _wrap_text(value, width, size, max_lines=max_lines)
        if not any(line.endswith("…") for line in lines):
            return size, lines
        size -= 2
    return min_size, _wrap_text(value, width, min_size, max_lines=max_lines)


def _one_line(value: str, width: float, size: float) -> str:
    return _truncate_to_width(
        re.sub(r"\s+", " ", str(value or "")).strip(),
        width,
        size,
    )


def _path_underline(x1: int, y1: int, x2: int, y2: int, color: str, width: int) -> str:
    middle = (x1 + x2) // 2
    return (
        f'<path d="M{x1} {y1} C {middle} {y1 - 10}, '
        f'{middle + (x2 - x1) // 6} {y2 + 8}, {x2} {y2}" '
        f'fill="none" stroke="{color}" stroke-width="{width}" '
        'stroke-linecap="round"/>'
    )


def _role_spec(style: dict[str, Any], role_name: str) -> dict[str, Any]:
    type_spec = style.get("type") if isinstance(style.get("type"), dict) else {}
    roles = type_spec.get("roles") if isinstance(type_spec.get("roles"), dict) else {}
    spec = roles.get(role_name)
    return spec if isinstance(spec, dict) else {}


def _join_font_faces(*parts: Any) -> str:
    faces: list[str] = []
    seen: set[str] = set()
    for part in parts:
        if isinstance(part, list):
            raw_items = [str(item) for item in part]
        elif isinstance(part, str):
            raw_items = part.split(",")
        else:
            raw_items = []
        for raw in raw_items:
            cleaned = raw.strip().strip("'\"")
            if not cleaned:
                continue
            key = cleaned.casefold()
            if key in seen:
                continue
            seen.add(key)
            formatted = f"'{cleaned}'" if _needs_css_font_quotes(cleaned) else cleaned
            faces.append(formatted)
    return ", ".join(faces)


def _role_font_stack(style: dict[str, Any], role_name: str) -> str:
    spec = _role_spec(style, role_name)
    stack = _join_font_faces(spec.get("family"), spec.get("fallback"))
    if stack:
        return stack
    return canonical_font_stack(style)


def _role_size(style: dict[str, Any], role_name: str, fallback: int) -> int:
    spec = _role_spec(style, role_name)
    value = spec.get("size_px")
    return int(value) if isinstance(value, int) and value > 0 else fallback


def _role_weight(style: dict[str, Any], role_name: str, fallback: str | int) -> str | int:
    spec = _role_spec(style, role_name)
    value = spec.get("weight")
    if isinstance(value, (int, str)) and value != "":
        return value
    return fallback


def _role_tracking_px(style: dict[str, Any], role_name: str, size_px: float) -> float | None:
    spec = _role_spec(style, role_name)
    tracking = spec.get("tracking")
    if isinstance(tracking, (int, float)):
        px = round(float(tracking) * float(size_px), 2)
        return px if abs(px) >= 0.05 else None
    return None


def _role_line_step(style: dict[str, Any], role_name: str, size_px: float, fallback_ratio: float = 1.3) -> int:
    spec = _role_spec(style, role_name)
    ratio = spec.get("line_height")
    effective = float(ratio) if isinstance(ratio, (int, float)) and ratio > 0 else fallback_ratio
    return int(round(size_px * effective))


_STRUCTURAL_ROLE_RE = re.compile(
    r'data-pptx-role="(?:background|decoration|header|footer|page-number|watermark|logo|chrome)"'
)


def _svg_document(
    style: dict[str, Any],
    sample: SampleContent,
    role: str,
    body: str,
    *,
    defs: str = "",
    font_stack: str | None = None,
) -> str:
    palette = _palette(style)
    resolved_stack = font_stack or (
        _role_font_stack(style, "body")
        if is_flagship_style(style)
        else canonical_font_stack(style)
    )
    font_attribute = xml_escape(resolved_stack, {'"': "&quot;"})
    bounds_values: list[tuple[int, int, int, int]] = []
    for match in re.finditer(r"<g\b[^>]*>", body):
        tag = match.group(0)
        if _STRUCTURAL_ROLE_RE.search(tag):
            continue
        bounds_match = re.search(
            r'data-pptx-bounds="(-?\d+) (-?\d+) (\d+) (\d+)"',
            tag,
        )
        if bounds_match:
            bounds_values.append(tuple(int(value) for value in bounds_match.groups()))
    _bounds_disjoint(bounds_values)
    language = sample.language if re.fullmatch(
        r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*",
        sample.language,
    ) else "zh-CN"
    defs_block = f"  <defs>\n{defs.rstrip()}\n  </defs>\n" if defs.strip() else ""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" '
        f'lang="{xml_escape(language)}" data-pptx-page-role="{role}" '
        f'font-family="{font_attribute}">\n'
        f"{defs_block}"
        f'  <rect id="bg" data-pptx-role="background" x="0" y="0" '
        f'width="1280" height="720" fill="{palette["bg"]}"/>\n'
        f"{body}\n"
        "</svg>\n"
    )


def _footer(
    palette: dict[str, str],
    *,
    x: int = 80,
    y: int = 632,
    width: int = 1100,
    baseline: int = 660,
    label: str = "Deck Designer · G2 Style Sample",
) -> str:
    return _group(
        "footer",
        (x, y, width, 40),
        _text(x, baseline, 14, palette["muted"], label),
    )


def _swiss_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 760, 62, max_lines=2)
    body = "\n".join(
        [
            _group(
                "brand-mark",
                (80, 56, 520, 44),
                _text(80, 84, 16, p["accent"], "SWISS / STUDIO 2026", weight="bold"),
            ),
            _group(
                "kicker",
                (80, 128, 840, 56),
                _rect(80, 140, 48, 6, p["accent"])
                + "\n"
                + _text(148, 164, 21, p["muted"], _one_line(sample.kicker, 720, 21)),
            ),
            _group(
                "title",
                (80, 196, 820, 260),
                _rect(80, 204, 90, 6, p["accent"])
                + "\n"
                + _text_lines(80, 300, 62, p["text"], title_lines, line_step=76, weight="bold"),
            ),
            _group(
                "subtitle",
                (80, 488, 800, 84),
                _text(80, 536, 24, p["muted"], _one_line(sample.subtitle, 740, 24)),
            ),
            _group(
                "folio",
                (930, 150, 270, 380),
                _rect(930, 150, 2, 300, p["border"])
                + "\n"
                + _text(962, 400, 150, p["accent"], "01", weight="bold"),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _swiss_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    columns = (80, 470, 860)
    for index, (x, point) in enumerate(zip(columns, sample.points), start=1):
        y = 240
        bar_w = (220, 178, 250)[index - 1]
        point_lines = _wrap_text(point, 284, 22, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 290),
                "\n".join(
                    [
                        _rect(x, y, 340, 290, p["surface"], rx=12, stroke=p["border"]),
                        _rect(x + 28, y + 28, 44, 26, p["bg"], rx=13, stroke=p["border"]),
                        _text(x + 50, y + 46, 14, p["accent"], f"{index:02d}", weight="bold", anchor="middle"),
                        _text_lines(
                            x + 28,
                            y + 112,
                            22,
                            p["text"],
                            point_lines,
                            line_step=32,
                            weight="bold",
                        ),
                        _rect(x + 28, y + 236, 284, 8, p["bg"], rx=4),
                        _rect(x + 28, y + 236, bar_w, 8, p["accent"], rx=4),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 144),
                "\n".join(
                    [
                        _rect(80, 64, 40, 6, p["accent"]),
                        _text(136, 82, 18, p["accent"], _one_line(sample.kicker, 720, 18)),
                        _text(80, 152, 40, p["text"], _one_line(sample.content_heading, 1040, 40), weight="bold"),
                        _rect(80, 176, 1120, 1, p["border"]),
                    ]
                ),
            ),
            *cards,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _editorial_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 760, 58, max_lines=2)
    body = "\n".join(
        [
            _group(
                "masthead",
                (80, 48, 1120, 58),
                "\n".join(
                    [
                        _text(80, 74, 15, p["accent"], "THE WARM REVIEW", weight="bold", letter_spacing=2),
                        _text(1200, 74, 13, p["muted"], "ISSUE 04 — 2026", anchor="end"),
                        _rect(80, 94, 1120, 1, p["border"]),
                    ]
                ),
            ),
            _group(
                "kicker",
                (80, 132, 760, 52),
                _rect(80, 148, 36, 2, p["accent"])
                + "\n"
                + _text(128, 164, 18, p["muted"], _one_line(sample.kicker, 620, 18)),
            ),
            _group(
                "title",
                (80, 196, 820, 250),
                _text_lines(80, 280, 58, p["text"], title_lines, line_step=70)
                + "\n"
                + _rect(80, 412, 120, 4, p["accent"]),
            ),
            _group(
                "subtitle",
                (80, 470, 760, 90),
                _text(80, 520, 23, p["muted"], _one_line(sample.subtitle, 690, 23), italic=True),
            ),
            _group(
                "sidebar",
                (940, 150, 260, 360),
                "\n".join(
                    [
                        _rect(940, 150, 2, 300, p["border"]),
                        _text(980, 190, 15, p["accent"], "VOL. 04", weight="bold"),
                        _text(980, 224, 13, p["muted"], "FIELD / NOTES"),
                        _text(980, 402, 110, p["muted"], "01"),
                    ]
                ),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _editorial_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    rows: list[str] = []
    for index, (y, point) in enumerate(
        zip((238, 362, 486), sample.points),
        start=1,
    ):
        rows.append(
            _group(
                f"point-{index:02d}",
                (80, y, 1120, 112),
                "\n".join(
                    [
                        _text(80, y + 58, 18, p["accent"], f"{index:02d}"),
                        _text(
                            150,
                            y + 52,
                            26,
                            p["text"],
                            _one_line(point, 940, 26),
                        ),
                        _rect(150, y + 92, 1030, 1, p["border"]),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 164),
                "\n".join(
                    [
                        _text(80, 82, 16, p["accent"], _one_line(sample.kicker, 720, 16), letter_spacing=1),
                        _text(80, 148, 38, p["text"], _one_line(sample.content_heading, 1030, 38)),
                        _rect(80, 180, 1120, 2, p["accent"]),
                    ]
                ),
            ),
            *rows,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _dark_tech_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 720, 58, max_lines=2)
    body = "\n".join(
        [
            _group(
                "brand",
                (80, 52, 600, 44),
                _circle(92, 76, 6, p["accent"])
                + "\n"
                + _text(112, 82, 15, p["text"], "NEXUS // 2026", weight="bold", letter_spacing=2),
            ),
            _group(
                "kicker",
                (80, 130, 760, 56),
                _rect(80, 132, 260, 36, p["surface"], rx=18, stroke=p["border"])
                + "\n"
                + _text(100, 156, 14, p["accent"], _one_line(sample.kicker, 220, 14)),
            ),
            _group(
                "title",
                (80, 196, 760, 260),
                _rect(80, 204, 90, 6, p["accent"])
                + "\n"
                + _text_lines(80, 300, 58, p["text"], title_lines, line_step=72, weight="bold"),
            ),
            _group(
                "subtitle",
                (80, 486, 720, 84),
                _text(80, 530, 24, p["muted"], _one_line(sample.subtitle, 660, 24)),
            ),
            _group(
                "telemetry",
                (900, 140, 300, 420),
                "\n".join(
                    [
                        _rect(900, 140, 300, 420, p["surface"], rx=16, stroke=p["border"]),
                        _rect(900, 140, 300, 4, p["accent"]),
                        _text(928, 190, 13, p["muted"], "SYSTEM STATUS", letter_spacing=1),
                        _text(928, 244, 30, p["accent"], "ONLINE", weight="bold"),
                        _rect(928, 276, 244, 1, p["border"]),
                        _rect(928, 306, 176, 8, p["accent"]),
                        _rect(928, 330, 220, 8, p["border"]),
                        _rect(928, 354, 132, 8, p["border"]),
                    ]
                ),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _dark_tech_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    for index, (x, point) in enumerate(zip((80, 470, 860), sample.points), start=1):
        y = 240
        point_lines = _wrap_text(point, 284, 23, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 280),
                "\n".join(
                    [
                        _rect(x, y, 340, 280, p["surface"], rx=16, stroke=p["border"]),
                        _rect(x, y, 64, 4, p["accent"]),
                        _text(x + 28, y + 56, 16, p["accent"], f"{index:02d}", weight="bold"),
                        _text_lines(
                            x + 28,
                            y + 136,
                            23,
                            p["text"],
                            point_lines,
                            line_step=30,
                            weight="bold",
                        ),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 142),
                "\n".join(
                    [
                        _text(80, 82, 16, p["accent"], _one_line(sample.kicker, 720, 16), letter_spacing=1),
                        _text(80, 148, 40, p["text"], _one_line(sample.content_heading, 1040, 40), weight="bold"),
                        _rect(80, 172, 120, 4, p["accent"]),
                    ]
                ),
            ),
            *cards,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _soft_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 740, 62, max_lines=2)
    body = "\n".join(
        [
            _group(
                "brand-pill",
                (80, 52, 360, 48),
                _rect(80, 52, 360, 48, p["surface"], rx=24, stroke=p["border"])
                + "\n"
                + _text(106, 82, 14, p["accent"], "SOFT / WORKSPACE", weight="bold", letter_spacing=1),
            ),
            _group(
                "kicker",
                (80, 130, 760, 44),
                _text(80, 160, 20, p["muted"], _one_line(sample.kicker, 700, 20)),
            ),
            _group(
                "title",
                (80, 200, 800, 270),
                _text_lines(80, 288, 62, p["text"], title_lines, line_step=78, weight="bold")
                + "\n"
                + _rect(80, 430, 120, 8, p["accent"], rx=4),
            ),
            _group(
                "subtitle",
                (80, 486, 760, 84),
                _text(80, 534, 24, p["muted"], _one_line(sample.subtitle, 700, 24)),
            ),
            _group(
                "ornament",
                (900, 120, 300, 320),
                _circle(1050, 280, 110, p["surface"], stroke=p["border"], stroke_width=2)
                + "\n"
                + _circle(1050, 280, 56, p["bg"], stroke=p["accent"], stroke_width=2)
                + "\n"
                + _circle(1050, 280, 10, p["accent"]),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _soft_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    for index, (x, point) in enumerate(zip((80, 470, 860), sample.points), start=1):
        y = 230
        point_lines = _wrap_text(point, 284, 23, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 300),
                "\n".join(
                    [
                        _rect(x, y, 340, 300, p["surface"], rx=20, stroke=p["border"]),
                        _circle(x + 52, y + 56, 24, p["accent"]),
                        _text(x + 52, y + 64, 14, "#FFFFFF", f"{index:02d}", weight="bold", anchor="middle"),
                        _text_lines(
                            x + 28,
                            y + 140,
                            23,
                            p["text"],
                            point_lines,
                            line_step=30,
                            weight="bold",
                        ),
                        _text(x + 28, y + 268, 13, p["muted"], "关键结论"),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 132),
                "\n".join(
                    [
                        _text(80, 88, 18, p["accent"], _one_line(sample.kicker, 720, 18)),
                        _text(80, 150, 40, p["text"], _one_line(sample.content_heading, 1040, 40), weight="bold"),
                    ]
                ),
            ),
            *cards,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _photo_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 600, 52, max_lines=2)
    body = "\n".join(
        [
            _group(
                "masthead",
                (80, 48, 580, 52),
                _text(80, 78, 14, p["accent"], "FIELD NOTES", weight="bold", letter_spacing=3)
                + "\n"
                + _rect(80, 94, 560, 1, p["border"]),
            ),
            _group(
                "kicker",
                (80, 140, 600, 50),
                _text(80, 172, 18, p["muted"], _one_line(sample.kicker, 560, 18)),
            ),
            _group(
                "title",
                (80, 200, 640, 240),
                _text_lines(80, 270, 52, p["text"], title_lines, line_step=66, weight="bold")
                + "\n"
                + _rect(80, 420, 80, 6, p["accent"]),
            ),
            _group(
                "subtitle",
                (80, 460, 600, 90),
                _text(80, 510, 22, p["muted"], _one_line(sample.subtitle, 550, 22)),
            ),
            _group(
                "photo",
                (740, 0, 540, 720),
                "\n".join(
                    [
                        _rect(740, 0, 540, 720, p["surface"], stroke=p["border"]),
                        _rect(740, 0, 8, 720, p["accent"]),
                        _circle(1010, 350, 150, "none", stroke=p["border"], stroke_width=2),
                        _text(780, 60, 13, p["accent"], "PORTRAIT / 2026", letter_spacing=2),
                        _text(780, 656, 14, p["muted"], "PHOTO DIRECTION"),
                    ]
                ),
            ),
            _footer(p, width=560),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _photo_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    for index, (x, point) in enumerate(zip((80, 470, 860), sample.points), start=1):
        y = 230
        point_lines = _wrap_text(point, 292, 22, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 330),
                "\n".join(
                    [
                        _rect(x, y, 340, 330, p["surface"], stroke=p["border"]),
                        _rect(x, y, 340, 120, p["bg"]),
                        _rect(x, y, 340, 4, p["accent"]),
                        _text(x + 24, y + 160, 16, p["accent"], f"{index:02d}", weight="bold"),
                        _text_lines(
                            x + 24,
                            y + 214,
                            22,
                            p["text"],
                            point_lines,
                            line_step=28,
                            weight="bold",
                        ),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 152),
                "\n".join(
                    [
                        _text(80, 82, 16, p["accent"], _one_line(sample.kicker, 720, 16), letter_spacing=1),
                        _text(80, 152, 38, p["text"], _one_line(sample.content_heading, 1030, 38), weight="bold"),
                        _rect(80, 178, 1120, 2, p["border"]),
                    ]
                ),
            ),
            *cards,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _academic_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 660, 56, max_lines=2)
    body = "\n".join(
        [
            _group(
                "masthead",
                (80, 48, 1120, 54),
                "\n".join(
                    [
                        _text(80, 74, 13, p["accent"], "JOURNAL OF DECISIONS", weight="bold", letter_spacing=1),
                        _text(1200, 74, 13, p["muted"], "FIG. 01", anchor="end"),
                        _rect(80, 92, 1120, 1, p["border"]),
                    ]
                ),
            ),
            _group(
                "kicker",
                (80, 140, 700, 50),
                _text(80, 172, 18, p["muted"], _one_line(sample.kicker, 640, 18)),
            ),
            _group(
                "title",
                (80, 200, 720, 250),
                _text_lines(80, 272, 56, p["text"], title_lines, line_step=68, weight="bold")
                + "\n"
                + _rect(80, 410, 80, 4, p["accent"]),
            ),
            _group(
                "subtitle",
                (80, 472, 700, 84),
                _text(80, 518, 22, p["muted"], _one_line(sample.subtitle, 640, 22)),
            ),
            _group(
                "figure",
                (840, 130, 360, 410),
                "\n".join(
                    [
                        _rect(840, 130, 360, 410, p["surface"], stroke=p["border"]),
                        _text(868, 172, 12, p["muted"], "FIG. 01 / SIGNAL", letter_spacing=1),
                        _rect(892, 410, 40, 90, p["border"]),
                        _rect(964, 350, 40, 150, p["accent"]),
                        _rect(1036, 290, 40, 210, p["text"]),
                        _text(868, 520, 13, p["muted"], "样本 = 3 项关键发现"),
                    ]
                ),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _academic_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    for index, (x, point) in enumerate(zip((80, 470, 860), sample.points), start=1):
        y = 230
        point_lines = _wrap_text(point, 292, 23, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 300),
                "\n".join(
                    [
                        _rect(x, y, 340, 300, p["surface"], stroke=p["border"]),
                        _rect(x, y, 340, 4, p["accent"]),
                        _text(x + 24, y + 56, 16, p["accent"], f"{index:02d}", weight="bold"),
                        _text_lines(
                            x + 24,
                            y + 120,
                            23,
                            p["text"],
                            point_lines,
                            line_step=30,
                            weight="bold",
                        ),
                        _text(x + 24, y + 268, 13, p["muted"], "关键发现"),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 150),
                "\n".join(
                    [
                        _text(80, 82, 16, p["accent"], "摘要 / 01", letter_spacing=1),
                        _text(80, 152, 40, p["text"], _one_line(sample.content_heading, 1040, 40), weight="bold"),
                        _rect(80, 180, 1120, 1, p["border"]),
                    ]
                ),
            ),
            *cards,
            _footer(p, label="资料：访谈与内部复盘 · Deck Designer"),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _keynote_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 880, 58, max_lines=2)
    body = "\n".join(
        [
            _group(
                "brand",
                (460, 48, 360, 40),
                _text(640, 74, 14, p["muted"], "KEYNOTE / 2026", anchor="middle", letter_spacing=2),
            ),
            _group(
                "kicker",
                (470, 120, 340, 50),
                _rect(470, 120, 340, 40, p["surface"], rx=20, stroke=p["border"])
                + "\n"
                + _text(640, 146, 14, p["accent"], _one_line(sample.kicker, 280, 14), anchor="middle"),
            ),
            _group(
                "hero",
                (140, 190, 1000, 330),
                "\n".join(
                    [
                        _rect(140, 190, 1000, 330, p["surface"], rx=32, stroke=p["border"]),
                        _text_lines(
                            640,
                            300,
                            58,
                            p["text"],
                            title_lines,
                            line_step=72,
                            weight="bold",
                        ),
                        _text(
                            640,
                            420,
                            24,
                            p["muted"],
                            _one_line(sample.subtitle, 860, 24),
                        ),
                    ]
                ),
                extra_attrs='text-anchor="middle"',
            ),
            _group(
                "glow-left",
                (80, 540, 260, 100),
                _rect(80, 570, 220, 8, p["accent"], rx=4)
                + "\n"
                + _circle(110, 600, 5, p["muted"]),
            ),
            _group(
                "glow-right",
                (940, 540, 260, 100),
                _rect(940, 570, 220, 8, p["accent"], rx=4)
                + "\n"
                + _circle(1170, 600, 5, p["muted"]),
            ),
            _footer(p, x=460, width=360, baseline=660, label="STYLE SAMPLE / 02"),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _keynote_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    cards: list[str] = []
    for index, (x, point) in enumerate(zip((80, 470, 860), sample.points), start=1):
        y = 220
        point_lines = _wrap_text(point, 284, 23, max_lines=2)
        cards.append(
            _group(
                f"point-{index:02d}",
                (x, y, 340, 320),
                "\n".join(
                    [
                        _rect(x, y, 340, 320, p["surface"], rx=20, stroke=p["border"]),
                        _rect(x + 28, y + 28, 64, 28, p["bg"], rx=14, stroke=p["border"]),
                        _text(x + 60, y + 47, 12, p["accent"], f"{index:02d}", weight="bold", anchor="middle"),
                        _text_lines(
                            x + 28,
                            y + 128,
                            23,
                            p["text"],
                            point_lines,
                            line_step=30,
                            weight="bold",
                        ),
                        _text(x + 28, y + 270, 12, p["muted"], "KEY IDEA", letter_spacing=1),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (140, 52, 1000, 120),
                _text(
                    640,
                    86,
                    16,
                    p["accent"],
                    _one_line(sample.kicker, 820, 16),
                    letter_spacing=1,
                )
                + "\n"
                + _text(
                    640,
                    148,
                    40,
                    p["text"],
                    _one_line(sample.content_heading, 900, 40),
                    weight="bold",
                ),
                extra_attrs='text-anchor="middle"',
            ),
            *cards,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _humanist_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title_lines = _wrap_text(sample.title, 760, 56, max_lines=2)
    body = "\n".join(
        [
            _group(
                "brand",
                (80, 48, 500, 44),
                _circle(92, 70, 5, p["accent"])
                + "\n"
                + _text(110, 78, 14, p["text"], "HUMAN / NOTES", weight="bold", letter_spacing=2),
            ),
            _group(
                "kicker",
                (80, 130, 760, 46),
                _text(80, 162, 20, p["muted"], _one_line(sample.kicker, 700, 20)),
            ),
            _group(
                "title",
                (80, 196, 820, 250),
                _text_lines(80, 276, 56, p["text"], title_lines, line_step=70)
                + "\n"
                + _path_underline(80, 408, 520, 404, p["accent"], 4),
            ),
            _group(
                "subtitle",
                (80, 472, 760, 84),
                _text(80, 518, 23, p["muted"], _one_line(sample.subtitle, 700, 23)),
            ),
            _group(
                "mark",
                (940, 160, 260, 320),
                _circle(1070, 300, 104, p["surface"], stroke=p["border"], stroke_width=2)
                + "\n"
                + _text(1070, 332, 90, p["accent"], "01", anchor="middle"),
            ),
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _humanist_content(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    rows: list[str] = []
    for index, (y, point) in enumerate(
        zip((244, 370, 496), sample.points),
        start=1,
    ):
        rows.append(
            _group(
                f"point-{index:02d}",
                (80, y, 1120, 112),
                "\n".join(
                    [
                        _circle(108, y + 52, 24, p["surface"], stroke=p["border"], stroke_width=2),
                        _text(108, y + 60, 16, p["accent"], f"{index:02d}", weight="bold", anchor="middle"),
                        _text(156, y + 58, 25, p["text"], _one_line(point, 960, 25)),
                        _path_underline(156, y + 88, 1160, y + 86, p["border"], 2),
                    ]
                ),
            )
        )
    body = "\n".join(
        [
            _group(
                "header",
                (80, 52, 1120, 160),
                _text(80, 82, 16, p["accent"], _one_line(sample.kicker, 720, 16), letter_spacing=1)
                + "\n"
                + _text(80, 150, 38, p["text"], _one_line(sample.content_heading, 1030, 38))
                + "\n"
                + _path_underline(80, 180, 520, 176, p["accent"], 3),
            ),
            *rows,
            _footer(p),
        ]
    )
    return _svg_document(style, sample, "content", body)


# ---------------------------------------------------------------------------
# Flagship DNA sample builders (3 slides per style: cover, data/KPI, media+text)
# ---------------------------------------------------------------------------


def _flagship_apple_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_display = _role_font_stack(style, "display")
    f_body = _role_font_stack(style, "body")
    f_caption = _role_font_stack(style, "caption")
    s_display = min(_role_size(style, "display", 88), 84)
    s_body = max(_role_size(style, "body", 24), 24)
    s_caption = max(_role_size(style, "caption", 16), 16)
    w_display = _role_weight(style, "display", 700)
    w_body = _role_weight(style, "body", 400)
    w_caption = _role_weight(style, "caption", 500)

    title_lines = _wrap_text(sample.title, 960, s_display, max_lines=2)
    title_step = _role_line_step(style, "display", s_display, 1.12)
    title_y = 304 if len(title_lines) == 1 else 264
    sub_y = 452 if len(title_lines) == 1 else 456
    subtitle_lines = _wrap_text(sample.subtitle, 760, s_body, max_lines=2)

    footer_label = "KEYNOTE · GALLERY STAGE" if english else "苹果发布会式 · 画廊极简舞台"
    body = "\n".join(
        [
            _group(
                "kicker",
                (280, 124, 720, 40),
                _text(
                    640,
                    152,
                    s_caption,
                    p["muted"],
                    _one_line(sample.kicker, 640, s_caption),
                    weight=w_caption,
                    anchor="middle",
                    font_family=f_caption,
                    letter_spacing=_role_tracking_px(style, "caption", s_caption),
                ),
            ),
            _group(
                "headline",
                (100, 184, 1080, 224),
                _text_lines(
                    640,
                    title_y,
                    s_display,
                    p["text"],
                    title_lines,
                    line_step=title_step,
                    weight=w_display,
                    anchor="middle",
                    font_family=f_display,
                    letter_spacing=_role_tracking_px(style, "display", s_display),
                ),
            ),
            _group(
                "subtitle",
                (200, 420, 880, 104),
                _text_lines(
                    640,
                    sub_y,
                    s_body,
                    p["muted"],
                    subtitle_lines,
                    line_step=_role_line_step(style, "body", s_body, 1.48),
                    weight=w_body,
                    anchor="middle",
                    font_family=f_body,
                ),
            ),
            _group(
                "accent-anchor",
                (580, 540, 120, 24),
                _rect(608, 550, 64, 3, p["accent"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "meta",
                (280, 608, 720, 44),
                _text(
                    640,
                    636,
                    s_caption,
                    p["muted"],
                    footer_label,
                    weight=w_caption,
                    anchor="middle",
                    font_family=f_caption,
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _flagship_apple_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 48), 44)
    s_body = max(_role_size(style, "body", 24), 22)
    s_numeric = min(_role_size(style, "numeric", 128), 124)
    s_caption = max(_role_size(style, "caption", 16), 16)

    headline = _one_line(sample.points[0] or sample.content_heading, 1040, s_heading)
    takeaway = _wrap_text(
        sample.points[1]
        or (
            "Measured end-to-end throughput on identical hardware workloads."
            if english
            else "同等真实工作负载下，核心决策与交付效率跃升。"
        ),
        440,
        s_body,
        max_lines=2,
    )
    bar_rows = (
        ("新一代架构" if not english else "Next-Gen", "3.2×", 380, p["accent"], p["text"], p["accent"]),
        ("上一代基线" if not english else "Previous Gen", "1.0×", 120, p["border"], p["muted"], p["muted"]),
        ("传统流程" if not english else "Legacy Flow", "0.7×", 84, p["border"], p["muted"], p["muted"]),
    )
    chart_lines: list[str] = []
    for idx, (label, val, bar_w, bar_fill, lbl_fill, val_fill) in enumerate(bar_rows):
        row_y = 228 + idx * 108
        chart_lines.extend(
            [
                _text(
                    652,
                    row_y,
                    22,
                    lbl_fill,
                    label,
                    weight=600 if idx == 0 else 400,
                    font_family=f_body,
                ),
                _rect(652, row_y + 18, bar_w, 12, bar_fill),
                _text(
                    652 + bar_w + 18,
                    row_y + 32,
                    26 if idx == 0 else 22,
                    val_fill,
                    val,
                    weight=700 if idx == 0 else 500,
                    font_family=f_numeric,
                ),
            ]
        )

    source_text = (
        "Benchmark · Internal lab measurement, n = 420 workflows"
        if english
        else "实测口径 · 同等任务集基准测试（n = 420，无卡片直接标注）"
    )
    body = "\n".join(
        [
            _group(
                "heading",
                (100, 72, 1080, 96),
                _text(
                    100,
                    128,
                    s_heading,
                    p["text"],
                    headline,
                    weight=_role_weight(style, "heading", 600),
                    font_family=f_heading,
                    letter_spacing=_role_tracking_px(style, "heading", s_heading),
                ),
            ),
            _group(
                "metric",
                (100, 208, 480, 184),
                _text(
                    100,
                    336,
                    s_numeric,
                    p["accent"],
                    "3.2×",
                    weight=_role_weight(style, "numeric", 700),
                    font_family=f_numeric,
                    letter_spacing=_role_tracking_px(style, "numeric", s_numeric),
                ),
            ),
            _group(
                "insight",
                (100, 396, 480, 136),
                _text_lines(
                    100,
                    436,
                    s_body,
                    p["text"],
                    takeaway,
                    line_step=_role_line_step(style, "body", s_body, 1.5),
                    weight=_role_weight(style, "body", 400),
                    font_family=f_body,
                ),
            ),
            _group(
                "chart",
                (652, 196, 528, 356),
                "\n".join(chart_lines),
            ),
            _group(
                "source",
                (100, 608, 1080, 44),
                _rect(100, 608, 1080, 1, p["border"])
                + "\n"
                + _text(
                    100,
                    640,
                    s_caption,
                    p["muted"],
                    source_text,
                    weight=_role_weight(style, "caption", 500),
                    font_family=f_caption,
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _flagship_apple_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 48), 46)
    s_body = max(_role_size(style, "body", 24), 22)
    s_caption = max(_role_size(style, "caption", 16), 16)

    s_heading, media_title = _fit_wrapped_lines(
        sample.points[2] or sample.title,
        480,
        s_heading,
        min_size=36,
        max_lines=2,
    )
    media_body = _wrap_text(
        sample.subtitle,
        460,
        s_body,
        max_lines=3,
    )
    defs = """    <radialGradient id="appleStageLight" cx="50%" cy="44%" r="54%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.98"/>
      <stop offset="64%" stop-color="#ECECF0" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#F5F5F7" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="appleAluminumBody" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="35%" stop-color="#E8E8ED"/>
      <stop offset="72%" stop-color="#D2D2D7"/>
      <stop offset="100%" stop-color="#AEAEB2"/>
    </linearGradient>
    <linearGradient id="appleDarkGlass" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1D1D1F"/>
      <stop offset="55%" stop-color="#27272B"/>
      <stop offset="100%" stop-color="#111113"/>
    </linearGradient>
    <linearGradient id="appleScreenSheen" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0066CC" stop-opacity="0.28"/>
      <stop offset="45%" stop-color="#60A5FA" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#1D1D1F" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="appleStandNeck" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#C7C7CC"/>
      <stop offset="42%" stop-color="#F2F2F7"/>
      <stop offset="78%" stop-color="#D1D1D6"/>
      <stop offset="100%" stop-color="#AEAEB2"/>
    </linearGradient>"""
    # Minimalist milled-aluminum studio display resting seamlessly on the #F5F5F7 cyclorama (no card!)
    sculpture = "\n".join(
        [
            _circle(928, 344, 268, "url(#appleStageLight)"),
            '<ellipse cx="928" cy="540" rx="188" ry="12" fill="#1D1D1F" fill-opacity="0.08"/>',
            # Precision aluminum stand foot & tapered neck
            '<path d="M846 534 L1010 534 L1022 540 L834 540 Z" fill="url(#appleAluminumBody)"/>',
            '<path d="M902 448 L954 448 L962 534 L894 534 Z" fill="url(#appleStandNeck)"/>',
            # Ultra-thin unibody aluminum studio display profile
            '<rect x="692" y="168" width="472" height="292" rx="10" fill="url(#appleAluminumBody)" stroke="#D2D2D7" stroke-width="1"/>',
            '<rect x="702" y="178" width="452" height="272" rx="4" fill="url(#appleDarkGlass)"/>',
            # Subtle specular sweep & minimalist floating horizon curve inside the glass
            '<polygon points="702,178 968,178 824,450 702,450" fill="url(#appleScreenSheen)"/>',
            '<path d="M740 364 C832 292, 956 268, 1116 322" fill="none" stroke="#0066CC" stroke-width="2.5" stroke-opacity="0.88"/>',
            '<path d="M740 388 C848 330, 976 318, 1116 354" fill="none" stroke="#FFFFFF" stroke-width="1" stroke-opacity="0.24"/>',
            _circle(928, 190, 2, "#5C5C61"),
            _text(
                928,
                596,
                s_caption,
                p["muted"],
                "STUDIO PRODUCT STAGE · ZERO BORDER" if english else "摄影级实物舞台区 · 浅景深自然融入",
                weight=500,
                anchor="middle",
                font_family=f_caption,
            ),
        ]
    )
    spec1_lbl = "Quiet Whitespace" if english else "画廊留白占比"
    spec2_lbl = "Visual Focus" if english else "单页核心焦点"
    body = "\n".join(
        [
            _group(
                "product-stage",
                (624, 72, 584, 560),
                sculpture,
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "kicker",
                (100, 112, 460, 36),
                _text(
                    100,
                    138,
                    s_caption,
                    p["accent"],
                    _one_line(sample.kicker, 440, s_caption),
                    weight=600,
                    font_family=f_caption,
                ),
            ),
            _group(
                "headline",
                (100, 168, 508, 144),
                _text_lines(
                    100,
                    220,
                    s_heading,
                    p["text"],
                    media_title,
                    line_step=_role_line_step(style, "heading", s_heading, 1.2),
                    weight=_role_weight(style, "heading", 600),
                    font_family=f_heading,
                    letter_spacing=_role_tracking_px(style, "heading", s_heading),
                ),
            ),
            _group(
                "body",
                (100, 336, 508, 136),
                _text_lines(
                    100,
                    372,
                    s_body,
                    p["muted"],
                    media_body,
                    line_step=_role_line_step(style, "body", s_body, 1.55),
                    weight=_role_weight(style, "body", 400),
                    font_family=f_body,
                ),
            ),
            _group(
                "specs",
                (100, 504, 460, 112),
                "\n".join(
                    [
                        _rect(100, 504, 420, 1, p["border"]),
                        _text(100, 558, 34, p["text"], "55%", weight=700, font_family=f_numeric),
                        _text(100, 592, s_caption, p["muted"], spec1_lbl, weight=500, font_family=f_caption),
                        _text(312, 558, 34, p["accent"], "01", weight=700, font_family=f_numeric),
                        _text(312, 592, s_caption, p["muted"], spec2_lbl, weight=500, font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body, defs=defs)


def _flagship_editorial_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_display = _role_font_stack(style, "display")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_display = min(_role_size(style, "display", 76), 72)
    s_body = max(_role_size(style, "body", 22), 22)
    s_caption = max(_role_size(style, "caption", 16), 16)

    title_lines = _wrap_text(sample.title, 700, s_display, max_lines=2)
    subtitle_lines = _wrap_text(sample.subtitle, 680, s_body + 2, max_lines=2)
    side_note = _wrap_text(
        sample.points[0] or sample.subtitle,
        320,
        s_body,
        max_lines=3,
    )
    masthead_left = "THE EDITORIAL REVIEW" if english else "杂志编辑风 · 深度专刊"
    masthead_right = "ISSUE 04 — 2026"
    body = "\n".join(
        [
            _group(
                "masthead",
                (84, 40, 1112, 56),
                "\n".join(
                    [
                        _text(84, 70, s_caption, p["accent"], masthead_left, weight=600, font_family=f_caption, letter_spacing=1.2),
                        _text(1196, 70, s_caption, p["muted"], masthead_right, weight=500, anchor="end", font_family=f_caption, letter_spacing=1.0),
                        _rect(84, 88, 1112, 2, p["text"]),
                    ]
                ),
            ),
            _group(
                "kicker",
                (84, 128, 700, 40),
                _text(
                    84,
                    156,
                    s_caption,
                    p["accent"],
                    _one_line(sample.kicker, 640, s_caption),
                    weight=600,
                    font_family=f_caption,
                    letter_spacing=0.8,
                ),
            ),
            _group(
                "headline",
                (84, 184, 716, 200),
                _text_lines(
                    84,
                    256,
                    s_display,
                    p["text"],
                    title_lines,
                    line_step=_role_line_step(style, "display", s_display, 1.15),
                    weight=_role_weight(style, "display", 600),
                    font_family=f_display,
                    letter_spacing=_role_tracking_px(style, "display", s_display),
                )
                + "\n"
                + _rect(84, 376, 72, 3, p["accent"]),
            ),
            _group(
                "standfirst",
                (84, 412, 716, 136),
                _text_lines(
                    84,
                    456,
                    s_body + 2,
                    p["muted"],
                    subtitle_lines,
                    line_step=38,
                    weight=400,
                    font_family=f_body,
                ),
            ),
            _group(
                "column-rule",
                (826, 120, 4, 480),
                _rect(828, 120, 1, 480, p["border"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "sidebar",
                (856, 128, 340, 464),
                "\n".join(
                    [
                        _text(856, 240, 112, p["accent"], "01", weight=600, font_family=f_numeric),
                        _rect(856, 280, 340, 1, p["border"]),
                        _text(856, 320, s_caption, p["muted"], "LEAD ESSAY" if english else "本期核心观点", weight=600, font_family=f_caption, letter_spacing=1.2),
                        _text_lines(856, 368, s_body, p["text"], side_note, line_step=36, weight=400, font_family=f_body),
                    ]
                ),
            ),
            _group(
                "folio",
                (84, 620, 1112, 44),
                "\n".join(
                    [
                        _rect(84, 620, 1112, 1, p["border"]),
                        _text(84, 652, s_caption, p["muted"], "8+4 ASYMMETRIC EDITORIAL GRID · NO CARDS" if english else "8+4 不对称书刊网格 · 衬线大字与细线", weight=500, font_family=f_caption),
                        _text(1196, 652, s_caption, p["muted"], "01 / 03", weight=500, anchor="end", font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _flagship_editorial_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 44), 44)
    s_body = max(_role_size(style, "body", 22), 22)
    s_numeric = min(_role_size(style, "numeric", 108), 108)
    s_caption = max(_role_size(style, "caption", 16), 16)

    headline = _one_line(sample.points[0] or sample.content_heading, 1080, s_heading)
    narrative = _wrap_text(
        sample.points[1]
        or (
            "Structured async memos replace two-thirds of status syncs without losing context."
            if english
            else "高质量书面备忘录能直接替代三分之二以上的例行同步会议。"
        ),
        340,
        s_body,
        max_lines=3,
    )
    bars = (
        ("Q1", 28, 108, p["border"]),
        ("Q2", 42, 162, p["border"]),
        ("Q3", 53, 204, p["border"]),
        ("Q4", 68, 264, p["accent"]),
    )
    chart_parts: list[str] = [
        _text(
            492,
            216,
            22,
            p["text"],
            "Deep-work share by quarter (%)" if english else "各季度深度专注时间占比（%）",
            weight=600,
            font_family=f_heading,
        ),
        _rect(492, 520, 704, 2, p["text"]),
    ]
    for idx, (lbl, pct, bar_h, fill) in enumerate(bars):
        bx = 532 + idx * 168
        by = 520 - bar_h
        chart_parts.extend(
            [
                _rect(bx, by, 88, bar_h, fill),
                _text(
                    bx + 44,
                    by - 14,
                    24 if idx == 3 else 20,
                    p["accent"] if idx == 3 else p["muted"],
                    f"{pct}%",
                    weight=600,
                    anchor="middle",
                    font_family=f_numeric,
                ),
                _text(
                    bx + 44,
                    552,
                    s_caption,
                    p["text"] if idx == 3 else p["muted"],
                    lbl,
                    weight=600 if idx == 3 else 500,
                    anchor="middle",
                    font_family=f_caption,
                ),
            ]
        )

    body = "\n".join(
        [
            _group(
                "header",
                (84, 52, 1112, 116),
                "\n".join(
                    [
                        _text(84, 76, s_caption, p["accent"], "DATA ESSAY · FIG. 01" if english else "杂志数据专页 · FIG. 01", weight=600, font_family=f_caption, letter_spacing=1.2),
                        _text(84, 136, s_heading, p["text"], headline, weight=600, font_family=f_heading),
                        _rect(84, 160, 1112, 2, p["text"]),
                    ]
                ),
            ),
            _group(
                "stat-column",
                (84, 196, 352, 384),
                "\n".join(
                    [
                        _text(84, 304, s_numeric, p["accent"], "68%", weight=600, font_family=f_numeric),
                        _rect(84, 336, 64, 2, p["accent"]),
                        _text_lines(84, 384, s_body, p["text"], narrative, line_step=36, weight=400, font_family=f_body),
                    ]
                ),
            ),
            _group(
                "divider",
                (456, 196, 4, 384),
                _rect(458, 196, 1, 384, p["border"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "chart",
                (492, 188, 704, 392),
                "\n".join(chart_parts),
            ),
            _group(
                "folio",
                (84, 620, 1112, 44),
                "\n".join(
                    [
                        _rect(84, 620, 1112, 1, p["border"]),
                        _text(84, 652, s_caption, p["muted"], "Source: 2026 Editorial Field Study, n = 1,240" if english else "资料来源：2026 异步工作田野研究（样本量 n = 1,240）", weight=500, font_family=f_caption),
                        _text(1196, 652, s_caption, p["muted"], "02 / 03", weight=500, anchor="end", font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _flagship_editorial_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 44), 42)
    s_body = max(_role_size(style, "body", 22), 22)
    s_caption = max(_role_size(style, "caption", 16), 16)

    s_heading, spread_title = _fit_wrapped_lines(
        sample.points[2] or sample.title,
        452,
        s_heading,
        min_size=32,
        max_lines=2,
    )
    spread_body = _wrap_text(sample.subtitle, 452, s_body, max_lines=3)
    quote_lines = _wrap_text(
        sample.points[0]
        or ("Good writing slows the rush and sharpens the decision." if english else "慢下来的纸面节奏，让真正重要的判断浮出水面。"),
        388,
        22,
        max_lines=2,
    )
    defs = """    <linearGradient id="edVessel" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#C05543"/>
      <stop offset="44%" stop-color="#A63D2F"/>
      <stop offset="100%" stop-color="#76261B"/>
    </linearGradient>
    <linearGradient id="edWallLight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F7EFE2"/>
      <stop offset="100%" stop-color="#DFD2BC"/>
    </linearGradient>"""
    # Right-bleed warm sunlit editorial still-life composition (no borders, rx=0!)
    photo_art = "\n".join(
        [
            _rect(576, 0, 704, 620, "url(#edWallLight)"),
            # Late-afternoon architectural window light cast across warm plaster wall
            '<polygon points="576,0 956,0 792,468 576,468" fill="#FAF4E8" fill-opacity="0.58"/>',
            '<polygon points="1032,0 1280,0 1280,468 896,468" fill="#CEBEA4" fill-opacity="0.46"/>',
            '<polygon points="576,340 1280,192 1280,468 576,468" fill="#C7B59A" fill-opacity="0.34"/>',
            # Subtle framed sunlit linen recess on background wall
            '<rect x="652" y="72" width="168" height="236" fill="#EFE6D6" stroke="#D5C6AE" stroke-width="1"/>',
            # Tactile warm oak tabletop + directional cast shadow
            _rect(576, 468, 704, 152, "#BCAA8E"),
            _rect(576, 468, 704, 3, "#A89375"),
            '<polygon points="992,474 1280,474 1280,536 920,510" fill="#8C775C" fill-opacity="0.28"/>',
            '<ellipse cx="964" cy="484" rx="116" ry="14" fill="#7D6950" fill-opacity="0.34"/>',
            # Sculptural terracotta ceramic vessel with curved shoulder & lip
            '<path d="M892 480 C888 386, 912 330, 964 330 C1016 330, 1040 386, 1036 480 Z" fill="url(#edVessel)"/>',
            '<path d="M926 334 C934 316, 938 296, 936 276 L992 276 C990 296, 994 316, 1002 334 Z" fill="#8A3024"/>',
            '<rect x="930" y="272" width="68" height="7" fill="#B5493A"/>',
            # Organic dried eucalyptus stems & muted olive-charcoal foliage
            '<path d="M964 272 C966 208, 1006 154, 1068 108" fill="none" stroke="#4D453B" stroke-width="2.2"/>',
            '<path d="M964 272 C950 218, 918 172, 874 134" fill="none" stroke="#4D453B" stroke-width="1.8"/>',
            '<path d="M964 272 C978 228, 984 186, 976 140" fill="none" stroke="#5F584F" stroke-width="1.5"/>',
            '<ellipse cx="1028" cy="144" rx="22" ry="9" transform="rotate(-32 1028 144)" fill="#5E5A4F" fill-opacity="0.82"/>',
            '<ellipse cx="1002" cy="188" rx="19" ry="8" transform="rotate(-18 1002 188)" fill="#6D675B" fill-opacity="0.72"/>',
            '<ellipse cx="904" cy="166" rx="20" ry="8" transform="rotate(26 904 166)" fill="#5E5A4F" fill-opacity="0.76"/>',
            '<ellipse cx="932" cy="204" rx="17" ry="7" transform="rotate(36 932 204)" fill="#6D675B" fill-opacity="0.68"/>',
            '<ellipse cx="978" cy="158" rx="15" ry="7" transform="rotate(-76 978 158)" fill="#5E5A4F" fill-opacity="0.72"/>',
            # Stacked linen monograph book resting on tabletop (editorial detail)
            '<rect x="632" y="512" width="212" height="34" fill="#F5F0E6"/>',
            '<rect x="632" y="546" width="212" height="10" fill="#DED3C0"/>',
            '<rect x="632" y="512" width="12" height="44" fill="#A63D2F"/>',
            '<rect x="656" y="492" width="164" height="20" fill="#EDE5D6"/>',
        ]
    )
    body = "\n".join(
        [
            _group(
                "bleed-photo",
                (576, 0, 704, 620),
                photo_art,
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "kicker",
                (84, 64, 448, 36),
                _text(
                    84,
                    90,
                    s_caption,
                    p["accent"],
                    "FEATURE SPREAD · 03" if english else "跨页特写 · 5+7 图文出血",
                    weight=600,
                    font_family=f_caption,
                    letter_spacing=1.2,
                ),
            ),
            _group(
                "headline",
                (84, 120, 456, 152),
                _text_lines(
                    84,
                    168,
                    s_heading,
                    p["text"],
                    spread_title,
                    line_step=_role_line_step(style, "heading", s_heading, 1.22),
                    weight=600,
                    font_family=f_heading,
                )
                + "\n"
                + _rect(84, 260, 56, 3, p["accent"]),
            ),
            _group(
                "body",
                (84, 296, 456, 152),
                _text_lines(
                    84,
                    332,
                    s_body,
                    p["text"],
                    spread_body,
                    line_step=_role_line_step(style, "body", s_body, 1.65),
                    weight=400,
                    font_family=f_body,
                ),
            ),
            _group(
                "pull-quote",
                (84, 476, 456, 144),
                "\n".join(
                    [
                        _rect(84, 476, 456, 144, p["surface"]),
                        _rect(84, 476, 4, 144, p["accent"]),
                        _text_lines(
                            112,
                            524,
                            22,
                            p["text"],
                            quote_lines,
                            line_step=34,
                            weight=600,
                            font_family=f_heading,
                        ),
                        _text(
                            112,
                            598,
                            s_caption,
                            p["muted"],
                            "— EDITORIAL PULL QUOTE" if english else "— 编辑部摘录 · 直角浅亚麻衬底",
                            weight=500,
                            font_family=f_caption,
                        ),
                    ]
                ),
            ),
            _group(
                "photo-caption",
                (576, 636, 620, 40),
                _text(
                    576,
                    664,
                    s_caption,
                    p["muted"],
                    "FIG. 02 — Warm window-lit editorial still life, bleeding to edge."
                    if english
                    else "FIG. 02 — 自然窗光胶片静物摄影，向右与顶边出血构图",
                    weight=500,
                    font_family=f_caption,
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body, defs=defs)


def _flagship_swiss_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_display = _role_font_stack(style, "display")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_display = min(_role_size(style, "display", 72), 70)
    s_body = max(_role_size(style, "body", 22), 22)
    s_caption = max(_role_size(style, "caption", 16), 16)

    title_lines = _wrap_text(sample.title, 740, s_display, max_lines=2)
    subtitle_lines = _wrap_text(sample.subtitle, 720, s_body + 2, max_lines=2)
    body = "\n".join(
        [
            _group(
                "signal",
                (64, 52, 740, 56),
                _rect(64, 52, 56, 6, p["accent"])
                + "\n"
                + _text(
                    64,
                    92,
                    s_caption,
                    p["muted"],
                    _one_line(sample.kicker, 680, s_caption),
                    weight=600,
                    font_family=f_caption,
                    letter_spacing=0.6,
                ),
            ),
            _group(
                "headline",
                (64, 148, 748, 224),
                _text_lines(
                    64,
                    224,
                    s_display,
                    p["text"],
                    title_lines,
                    line_step=_role_line_step(style, "display", s_display, 1.12),
                    weight=700,
                    font_family=f_display,
                    letter_spacing=_role_tracking_px(style, "display", s_display),
                ),
            ),
            _group(
                "subtitle",
                (64, 404, 740, 128),
                _text_lines(
                    64,
                    444,
                    s_body + 2,
                    p["muted"],
                    subtitle_lines,
                    line_step=36,
                    weight=400,
                    font_family=f_body,
                ),
            ),
            _group(
                "grid-rule",
                (846, 52, 4, 536),
                _rect(848, 52, 1, 536, p["border"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "meta-column",
                (872, 52, 344, 528),
                "\n".join(
                    [
                        _text(872, 82, s_caption, p["accent"], "SWISS DATA / BRIEF 2026", weight=700, font_family=f_caption, letter_spacing=0.8),
                        _text(872, 232, 112, p["accent"], "01", weight=700, font_family=f_numeric),
                        _rect(872, 320, 344, 2, p["text"]),
                        _text(872, 356, s_caption, p["muted"], "GRID SYSTEM" if english else "网格基准", weight=500, font_family=f_caption),
                        _text(872, 392, 22, p["text"], "12 COLS · 74px · 0px RX", weight=700, font_family=f_body),
                        _rect(872, 420, 344, 1, p["border"]),
                        _text(872, 456, s_caption, p["muted"], "METHOD" if english else "信息准则", weight=500, font_family=f_caption),
                        _text(872, 492, 22, p["text"], "DIRECT LABELS ONLY" if english else "直接标注 · 零多余图例", weight=700, font_family=f_body),
                        _rect(872, 520, 344, 1, p["border"]),
                    ]
                ),
            ),
            _group(
                "footer-rule",
                (64, 608, 1152, 56),
                "\n".join(
                    [
                        _rect(64, 608, 1152, 2, p["text"]),
                        _text(64, 644, s_caption, p["muted"], "SWISS DATA JOURNALISM · FLUSH LEFT · ZERO SHADOWS" if english else "瑞士数据新闻体系 · 严格左对齐 · 零阴影零圆角", weight=500, font_family=f_caption),
                        _text(1216, 644, s_caption, p["muted"], "01 / 03", weight=600, anchor="end", font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "cover", body)


def _flagship_swiss_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 44), 40)
    s_body = max(_role_size(style, "body", 22), 22)
    s_numeric = min(_role_size(style, "numeric", 96), 96)
    s_caption = max(_role_size(style, "caption", 16), 16)

    headline = _one_line(sample.points[0] or sample.content_heading, 1120, s_heading)
    takeaway = _wrap_text(
        sample.points[1]
        or (
            "Switching overhead accounts for 64% of lost team focus across all sampled groups."
            if english
            else "跨工具切换损耗占全部时间流失的 64%，远高于单一会议本身。"
        ),
        360,
        s_body,
        max_lines=3,
    )
    rows = (
        ("跨工具检索" if not english else "Tool Switching", 64, 416, p["accent"], p["text"], p["accent"]),
        ("例行同步会" if not english else "Status Syncs", 41, 266, p["text"], p["text"], p["text"]),
        ("版本返工" if not english else "Version Rework", 28, 182, "#A1A1AA", p["muted"], p["muted"]),
        ("审批等待" if not english else "Approval Lag", 16, 104, "#D4D4D8", p["muted"], p["muted"]),
    )
    chart_parts: list[str] = [
        _text(
            472,
            196,
            s_caption,
            p["muted"],
            "MEASURED REDUCTION BY CATEGORY (%) — DIRECT LABELS" if english else "各项损耗实测降幅（%）— 末端直接标注，无独立图例框",
            weight=600,
            font_family=f_caption,
        ),
        _rect(672, 224, 2, 336, p["text"]),
    ]
    for idx, (label, pct, bar_w, bar_fill, lbl_fill, val_fill) in enumerate(rows):
        ry = 244 + idx * 80
        chart_parts.extend(
            [
                _text(472, ry + 24, 22, lbl_fill, label, weight=700 if idx == 0 else 400, font_family=f_body),
                _rect(674, ry + 2, bar_w, 28, bar_fill),
                _text(
                    674 + bar_w + 14,
                    ry + 24,
                    22,
                    val_fill,
                    f"{pct}%",
                    weight=700 if idx <= 1 else 500,
                    font_family=f_numeric,
                ),
            ]
        )

    body = "\n".join(
        [
            _group(
                "header",
                (64, 48, 1152, 96),
                "\n".join(
                    [
                        _rect(64, 48, 40, 4, p["accent"]),
                        _text(64, 108, s_heading, p["text"], headline, weight=700, font_family=f_heading),
                        _rect(64, 136, 1152, 2, p["text"]),
                    ]
                ),
            ),
            _group(
                "kpi-column",
                (64, 168, 360, 400),
                "\n".join(
                    [
                        _text(64, 268, s_numeric, p["accent"], "-64%", weight=700, font_family=f_numeric),
                        _text_lines(64, 332, s_body, p["text"], takeaway, line_step=34, weight=400, font_family=f_body),
                        _rect(64, 496, 356, 1, p["border"]),
                        _text(64, 532, s_caption, p["muted"], "BASELINE: 2025 Q4 = 100" if english else "基准口径：2025 Q4 = 100（等宽数字对齐）", weight=500, font_family=f_caption),
                    ]
                ),
            ),
            _group(
                "col-rule",
                (442, 168, 4, 400),
                _rect(444, 168, 1, 400, p["border"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "chart",
                (472, 168, 744, 400),
                "\n".join(chart_parts),
            ),
            _group(
                "source",
                (64, 600, 1152, 56),
                "\n".join(
                    [
                        _rect(64, 600, 1152, 1, p["border"]),
                        _text(64, 636, s_caption, p["muted"], "Source: Internal Telemetry Audit, 2026 Q2 (n = 420 teams)" if english else "数据来源：2026 Q2 团队效率实测审计（n = 420）", weight=500, font_family=f_caption),
                        _text(1216, 636, s_caption, p["muted"], "02 / 03", weight=600, anchor="end", font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _flagship_swiss_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 44), 40)
    s_body = max(_role_size(style, "body", 22), 22)
    s_caption = max(_role_size(style, "caption", 16), 16)

    headline = _one_line(sample.points[2] or sample.title, 1120, s_heading)
    analysis = _wrap_text(sample.subtitle, 540, s_body, max_lines=3)
    # Stark Swiss monochrome architectural geometry + one sharp signal-red structural beam (rx=0, no shadows!)
    arch_photo = "\n".join(
        [
            _rect(652, 168, 564, 392, "#18181B"),
            '<polygon points="652,168 1036,168 880,560 652,560" fill="#27272A"/>',
            '<polygon points="940,168 1216,168 1216,440 820,440" fill="#F4F4F5"/>',
            '<polygon points="820,440 1216,440 1216,560 760,560" fill="#D4D4D8"/>',
            _rect(720, 224, 420, 2, "#0F0F10"),
            _rect(720, 296, 420, 2, "#0F0F10"),
            _rect(720, 368, 420, 2, "#0F0F10"),
            _rect(940, 168, 2, 392, "#0F0F10"),
            _rect(1080, 168, 2, 392, "#0F0F10"),
            _rect(652, 434, 564, 12, p["accent"]),
        ]
    )
    table_rows = (
        ("单页字数上限" if not english else "Words / Slide", "≤ 90", p["text"]),
        ("强调色数量" if not english else "Accent Colors", "01", p["accent"]),
        ("圆角与阴影" if not english else "Radius / Shadow", "0px / None", p["text"]),
    )
    table_parts: list[str] = [
        _rect(64, 344, 552, 2, p["text"]),
        _rect(64, 346, 552, 42, p["surface"]),
        _text(76, 374, s_caption, p["muted"], "METRIC" if english else "版面参数", weight=700, font_family=f_caption),
        _text(604, 374, s_caption, p["muted"], "SPEC" if english else "硬性阈值", weight=700, anchor="end", font_family=f_caption),
        _rect(64, 388, 552, 1, p["text"]),
    ]
    for idx, (k, v, v_color) in enumerate(table_rows):
        ty = 428 + idx * 52
        table_parts.extend(
            [
                _text(76, ty, 22, p["text"], k, weight=400, font_family=f_body),
                _text(604, ty, 22, v_color, v, weight=700, anchor="end", font_family=f_numeric),
            ]
        )
        if idx < len(table_rows) - 1:
            table_parts.append(_rect(64, ty + 16, 552, 1, p["border"]))
    table_parts.append(_rect(64, 558, 552, 2, p["text"]))

    body = "\n".join(
        [
            _group(
                "header",
                (64, 48, 1152, 96),
                "\n".join(
                    [
                        _rect(64, 48, 40, 4, p["accent"]),
                        _text(64, 108, s_heading, p["text"], headline, weight=700, font_family=f_heading),
                        _rect(64, 136, 1152, 2, p["text"]),
                    ]
                ),
            ),
            _group(
                "analysis",
                (64, 168, 552, 148),
                _text_lines(
                    64,
                    204,
                    s_body,
                    p["text"],
                    analysis,
                    line_step=_role_line_step(style, "body", s_body, 1.55),
                    weight=400,
                    font_family=f_body,
                ),
            ),
            _group(
                "three-line-table",
                (64, 340, 552, 228),
                "\n".join(table_parts),
            ),
            _group(
                "arch-media",
                (652, 168, 564, 392),
                arch_photo,
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "caption",
                (64, 592, 1152, 64),
                "\n".join(
                    [
                        _rect(64, 592, 1152, 1, p["border"]),
                        _text(64, 628, s_caption, p["muted"], "Swiss 3-line table + monochrome architectural frame" if english else "瑞士三线表 + 高对比黑白建筑摄影构图（严格直角）", weight=500, font_family=f_caption),
                        _text(1216, 628, s_caption, p["muted"], "FIG. 03 · 03 / 03", weight=600, anchor="end", font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body)


def _flagship_cn_launch_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_display = _role_font_stack(style, "display")
    f_body = _role_font_stack(style, "body")
    f_caption = _role_font_stack(style, "caption")
    s_display = min(_role_size(style, "display", 96), 88)
    s_body = max(_role_size(style, "body", 24), 24)
    s_caption = max(_role_size(style, "caption", 16), 16)

    title_lines = _wrap_text(sample.title, 980, s_display, max_lines=2)
    title_step = _role_line_step(style, "display", s_display, 1.12)
    title_y = 308 if len(title_lines) == 1 else 264
    defs = f"""    <radialGradient id="stageCoverHalo" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0.18"/>
      <stop offset="48%" stop-color="#1D4ED8" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{p["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="horizonBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p["accent"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{p["accent"]}" stop-opacity="0"/>
    </linearGradient>"""
    body = "\n".join(
        [
            _group(
                "stage-light",
                (0, 0, 1280, 720),
                _rect(0, 0, 1280, 720, "url(#stageCoverHalo)")
                + "\n"
                + _rect(240, 444, 800, 2, "url(#horizonBeam)"),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "kicker",
                (280, 96, 720, 40),
                _text(
                    640,
                    124,
                    s_caption,
                    p["accent"],
                    _one_line(sample.kicker, 640, s_caption),
                    weight=600,
                    anchor="middle",
                    font_family=f_caption,
                    letter_spacing=1.6,
                ),
            ),
            _group(
                "headline",
                (100, 180, 1080, 232),
                _text_lines(
                    640,
                    title_y,
                    s_display,
                    p["text"],
                    title_lines,
                    line_step=title_step,
                    weight=_role_weight(style, "display", 900),
                    anchor="middle",
                    font_family=f_display,
                    letter_spacing=_role_tracking_px(style, "display", s_display),
                ),
            ),
            _group(
                "subtitle",
                (200, 476, 880, 88),
                _text(
                    640,
                    516,
                    s_body + 2,
                    p["muted"],
                    _one_line(sample.subtitle, 820, s_body + 2),
                    weight=400,
                    anchor="middle",
                    font_family=f_body,
                ),
            ),
            _group(
                "stage-meta",
                (280, 616, 720, 44),
                _text(
                    640,
                    644,
                    s_caption,
                    p["muted"],
                    "FLAGSHIP LAUNCH STAGE · 2026" if english else "旗舰新品发布会 · 深色中心舞台",
                    weight=500,
                    anchor="middle",
                    font_family=f_caption,
                    letter_spacing=1.2,
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "cover", body, defs=defs)


def _flagship_cn_launch_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 48), 40)
    s_body = max(_role_size(style, "body", 24), 22)
    s_numeric = min(_role_size(style, "numeric", 136), 136)
    s_caption = max(_role_size(style, "caption", 16), 16)

    punchline = _one_line(sample.points[0] or sample.content_heading, 960, s_heading)
    defs = f"""    <radialGradient id="kpiStageGlow" cx="50%" cy="38%" r="44%">
      <stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0.20"/>
      <stop offset="55%" stop-color="#1D4ED8" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{p["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="kpiBeam" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p["border"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p["accent"]}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{p["border"]}" stop-opacity="0"/>
    </linearGradient>"""
    body = "\n".join(
        [
            _group(
                "kpi-glow",
                (0, 0, 1280, 720),
                _rect(0, 0, 1280, 720, "url(#kpiStageGlow)")
                + "\n"
                + _rect(220, 444, 840, 1, "url(#kpiBeam)")
                + "\n"
                + _rect(640, 480, 1, 92, p["border"]),
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "kicker",
                (340, 76, 600, 36),
                _text(
                    640,
                    102,
                    s_caption,
                    p["accent"],
                    "BREAKTHROUGH PERFORMANCE" if english else "旗舰核心突破 · 震撼数字冲击",
                    weight=600,
                    anchor="middle",
                    font_family=f_caption,
                    letter_spacing=1.6,
                ),
            ),
            _group(
                "hero-metric",
                (160, 140, 960, 208),
                _text(
                    640,
                    294,
                    s_numeric,
                    p["accent"],
                    "2.8×",
                    weight=_role_weight(style, "numeric", 800),
                    anchor="middle",
                    font_family=f_numeric,
                    letter_spacing=_role_tracking_px(style, "numeric", s_numeric),
                ),
            ),
            _group(
                "punchline",
                (140, 356, 1000, 72),
                _text(
                    640,
                    404,
                    s_heading,
                    p["text"],
                    punchline,
                    weight=_role_weight(style, "heading", 700),
                    anchor="middle",
                    font_family=f_heading,
                ),
            ),
            _group(
                "sub-stat-left",
                (180, 476, 400, 108),
                _text(380, 524, 38, p["text"], "14 ms", weight=800, anchor="middle", font_family=f_numeric)
                + "\n"
                + _text(380, 566, s_body, p["muted"], "End-to-End Latency" if english else "端到端响应延迟", weight=400, anchor="middle", font_family=f_body),
            ),
            _group(
                "sub-stat-right",
                (700, 476, 400, 108),
                _text(900, 524, 38, p["text"], "-42%", weight=800, anchor="middle", font_family=f_numeric)
                + "\n"
                + _text(900, 566, s_body, p["muted"], "Peak Power Draw" if english else "同等负载峰值功耗", weight=400, anchor="middle", font_family=f_body),
            ),
            _group(
                "lab-note",
                (200, 620, 880, 40),
                _text(
                    640,
                    648,
                    s_caption,
                    p["muted"],
                    "Lab test vs. previous generation flagship · 25°C ambient"
                    if english
                    else "测试口径：实验室同等持续高负载对比上一代旗舰平台（无卡片大屏规范）",
                    weight=500,
                    anchor="middle",
                    font_family=f_caption,
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body, defs=defs)


def _flagship_cn_launch_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    f_heading = _role_font_stack(style, "heading")
    f_body = _role_font_stack(style, "body")
    f_numeric = _role_font_stack(style, "numeric")
    f_caption = _role_font_stack(style, "caption")
    s_heading = min(_role_size(style, "heading", 48), 46)
    s_body = max(_role_size(style, "body", 24), 24)
    s_caption = max(_role_size(style, "caption", 16), 16)

    s_heading, media_title = _fit_wrapped_lines(
        sample.points[2] or sample.title,
        520,
        s_heading,
        min_size=36,
        max_lines=2,
    )
    media_body = _wrap_text(sample.subtitle, 500, s_body, max_lines=3)
    defs = f"""    <radialGradient id="cutoutSpot" cx="50%" cy="48%" r="50%">
      <stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0.26"/>
      <stop offset="52%" stop-color="#1D4ED8" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="{p["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="prismTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#334155"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <linearGradient id="prismLeft" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="100%" stop-color="#07090F"/>
    </linearGradient>
    <linearGradient id="prismRight" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p["accent"]}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>"""
    # Floating 3D titanium-glass core (M8 cutout stage simulation — zero outer rectangle box!)
    cutout_stage = "\n".join(
        [
            _circle(940, 344, 248, "url(#cutoutSpot)"),
            '<ellipse cx="940" cy="540" rx="164" ry="18" fill="#22D3EE" fill-opacity="0.14"/>',
            '<polygon points="940,148 1104,242 940,336 776,242" fill="url(#prismTop)" stroke="#22D3EE" stroke-width="1.5" stroke-opacity="0.75"/>',
            '<polygon points="776,242 940,336 940,504 776,410" fill="url(#prismLeft)" stroke="#334155" stroke-width="1.5"/>',
            '<polygon points="1104,242 940,336 940,504 1104,410" fill="url(#prismRight)" stroke="#22D3EE" stroke-width="1.5" stroke-opacity="0.8"/>',
            '<polygon points="940,214 1024,262 940,310 856,262" fill="#22D3EE" fill-opacity="0.22" stroke="#F8FAFC" stroke-width="1.2" stroke-opacity="0.7"/>',
            _circle(940, 262, 16, "#22D3EE"),
            _text(
                940,
                596,
                s_caption,
                p["muted"],
                "3D TRANSPARENT CUTOUT STAGE (M8)" if english else "3D 透明抠图主视觉区（复用 M8 管线 · 无矩形底框）",
                weight=500,
                anchor="middle",
                font_family=f_caption,
            ),
        ]
    )
    body = "\n".join(
        [
            _group(
                "cutout-hero",
                (664, 72, 548, 560),
                cutout_stage,
                extra_attrs='data-pptx-role="decoration"',
            ),
            _group(
                "kicker",
                (80, 96, 500, 36),
                _rect(80, 110, 44, 3, p["accent"])
                + "\n"
                + _text(138, 120, s_caption, p["accent"], _one_line(sample.kicker, 420, s_caption), weight=600, font_family=f_caption, letter_spacing=1.2),
            ),
            _group(
                "headline",
                (80, 152, 540, 152),
                _text_lines(
                    80,
                    206,
                    s_heading,
                    p["text"],
                    media_title,
                    line_step=_role_line_step(style, "heading", s_heading, 1.22),
                    weight=_role_weight(style, "heading", 700),
                    font_family=f_heading,
                    letter_spacing=_role_tracking_px(style, "heading", s_heading),
                ),
            ),
            _group(
                "body",
                (80, 324, 520, 136),
                _text_lines(
                    80,
                    360,
                    s_body,
                    p["muted"],
                    media_body,
                    line_step=_role_line_step(style, "body", s_body, 1.55),
                    weight=400,
                    font_family=f_body,
                ),
            ),
            _group(
                "specs",
                (80, 488, 520, 124),
                "\n".join(
                    [
                        _rect(80, 488, 500, 1, p["border"]),
                        _text(80, 546, 36, p["text"], "120 TOPS", weight=800, font_family=f_numeric),
                        _text(80, 584, s_caption, p["muted"], "On-Device Compute" if english else "端侧峰值算力", weight=500, font_family=f_caption),
                        _text(340, 546, 36, p["accent"], "4 nm", weight=800, font_family=f_numeric),
                        _text(340, 584, s_caption, p["muted"], "Flagship Process" if english else "旗舰架构制程", weight=500, font_family=f_caption),
                    ]
                ),
            ),
        ]
    )
    return _svg_document(style, sample, "content", body, defs=defs)


INK_TITLE_HEIGHT = 592
INK_COLUMN = 8  # characters in one vertical column


def _ink_letters(title: str) -> str:
    """What a vertical title shows: no spaces, no punctuation marks between phrases."""
    return re.sub(r"[\s，。、：:,.！!？?]+", "", title)


def _ink_columns(style: dict[str, Any], title: str, size: int, right: int, top: int, *, longest: int = INK_COLUMN) -> tuple[str, int]:
    """A vertical title in at most two columns, read from the right; returns it with its left edge."""
    text = _ink_letters(title)
    cut = len(text)
    if len(text) > longest:  # break after a particle near the middle rather than inside a word
        middle = len(text) / 2
        breaks = [i + 1 for i, c in enumerate(text) if c in "的是了在把与和让" and abs(i + 1 - middle) <= 2]
        cut = min(longest, min(breaks, key=lambda i: abs(i - middle)) if breaks else math.ceil(middle))
    columns = [c for c in (text[:cut], text[cut : cut + longest]) if c]
    size = min(size, int(INK_TITLE_HEIGHT / (1.18 * max(map(len, columns), default=1))))  # a full column still ends on the page
    pitch, step = round(size * 1.18), round(size * 1.5)
    parts = []
    for index, column in enumerate(columns):
        x = right - size // 2 - index * step
        parts.append(
            _text_lines(x, top + round(size * 0.88), size, _palette(style)["text"], list(column), line_step=pitch, weight=400,
                        anchor="middle", font_family=_role_font_stack(style, "heading"))
        )
    return "\n".join(parts), right - size - (len(columns) - 1) * step


def _ink_title(style: dict[str, Any], sample: SampleContent, title: str, size: int) -> tuple[str, int]:
    """The page title: vertical on the right for Chinese that fits two columns, else two horizontal lines at the top."""
    if _is_english(sample.language) or len(_ink_letters(title)) > 2 * INK_COLUMN or sum(map(_is_cjk, title)) < 0.8 * len(re.sub(r"\W", "", title)):
        small = min(size, 56)
        lines = _wrap_text(title, 1000, small, max_lines=2)
        body = _text_lines(84, 72 + small, small, _palette(style)["text"], lines, line_step=round(small * 1.2), weight=400,
                           font_family=_role_font_stack(style, "heading"))
        return _group("headline", (84, 60, 1112, 80 + round(small * 1.2)), body), 1196
    body, left = _ink_columns(style, title, size, 1184, 72)
    return _group("headline", (left - 8, 64, 1200 - left, INK_TITLE_HEIGHT), body), left - 8


def _ink_material(style: dict[str, Any], **data: Any) -> str:
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    return "  " + texture_kit.render(data, style)


def _flagship_ink_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title, left = _ink_title(style, sample, sample.title, 72)
    body = _role_font_stack(style, "body")
    subtitle = _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    seal = next((c for c in sample.title if _is_cjk(c)), "")
    parts = [
        title,
        _ink_material(style, material="brush", id="ink-diagram", box=[84, 312, 640, 120], seed=3, color="ink"),
        _group("subtitle", (84, 588, 560, 84), _text_lines(84, 616, 28, p["muted"], subtitle, line_step=40, weight=400, font_family=body)),
    ]
    if seal and not english:
        parts.append(_ink_material(style, material="seal", id="seal-diagram", box=[min(left - 80, 900), 588, 56, 56], text=seal))
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_ink_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title, _ = _ink_title(style, sample, sample.points[0] or sample.content_heading, 52)
    body = _role_font_stack(style, "body")
    parts = [
        title,
        _group("metric", (76, 168, 620, 244), _text(76, 340, 200, p["text"], "71%", weight=400, font_family=_role_font_stack(style, "numeric"), letter_spacing=-6)),
        _ink_material(style, material="brush", id="share-diagram", box=[84, 424, 840, 84], share=0.71, seed=4, color="ink"),
        _group("legend", (84, 524, 840, 56), "\n".join([
            _text(84, 560, 28, p["text"], "Waiting, 71 days" if english else "等待 71 天", weight=400, font_family=body),
            _text(690, 560, 28, p["muted"], "Work, 29 days" if english else "动手 29 天", weight=400, font_family=body),
        ])),
        _group("footer", (84, 632, 840, 32), _text(84, 656, 18, p["muted"], "Sample figures for style comparison only" if english else "示例数据，仅用于比较风格", weight=400, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ink_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _ink_title(style, sample, sample.content_heading, 52)
    points = [_one_line(text, 760, 28) for text in sample.points if text]
    rows = []
    for index, text in enumerate(points):
        y = 460 + index * 60
        rows.append(_text(84, y, 28, p["text"] if index == 0 else p["muted"], text, weight=400, font_family=_role_font_stack(style, "body")))
    parts = [
        title,
        _ink_material(style, material="wash", id="wash-diagram", box=[84, 196, 820, 190], seed=2, peaks=[[0.34, 1.0, 0.13], [0.62, 0.45, 0.16]]),
        _group("points", (84, 420, 840, 180), "\n".join(rows)),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _top_title(style: dict[str, Any], title: str, size: int, *, lines: int = 1, width: int = 1060, weight: int = 400) -> tuple[str, int]:
    """The page title at the top left; returns it with its lower edge."""
    wrapped = _wrap_text(title, width, size, max_lines=lines)
    step = round(size * 1.12)
    bottom = 72 + step * len(wrapped) + round(size * 0.2)
    body = _text_lines(84, 72 + round(size * 0.88), size, _palette(style)["text"], wrapped, line_step=step, weight=weight,
                       font_family=_role_font_stack(style, "heading"))
    return _group("headline", (84, 56, width + 52, bottom - 56), body), bottom


def _flagship_riso_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    size = 104 if len(sample.title) <= 12 else 80
    title, bottom = _top_title(style, sample.title, size, lines=2)
    subtitle = _wrap_text(sample.subtitle, 330, 26, max_lines=3)
    top = max(bottom + 8, 300)
    parts = [
        title,
        _ink_material(style, material="overprint", id="overprint-diagram", box=[470, top, 726, 676 - top], share=0.3),
        _group("subtitle", (84, 540, 350, 136), _text_lines(84, 578, 26, p["text"], subtitle, line_step=38, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_riso_data(style: dict[str, Any], sample: SampleContent) -> str:
    import chart_kit  # noqa: PLC0415

    p = _palette(style)
    english = _is_english(sample.language)
    title, _ = _top_title(style, sample.points[0] or sample.content_heading, 60)
    names = ("Fiction", "Comics", "Manuals") if english else ("小说", "漫画", "工具书")
    items = [{"name": n, "a": a, "b": b} for n, a, b in zip(names, (180, 90, 110), (170, 150, 40))]
    dark = chart_kit.overprint(p["text"], p["accent"], p["bg"])
    body = _role_font_stack(style, "body")
    parts = [
        title,
        _ink_material(style, material="overprint", id="match-diagram", box=[84, 236, 760, 330], items=items,
                      left="left" if english else "剩", right="short" if english else "缺"),
        _group("metric", (880, 300, 316, 270), "\n".join([
            _text(1196, 456, 160, dark, "300", weight=400, anchor="end", font_family=_role_font_stack(style, "numeric")),
            _text(1196, 510, 24, p["text"], "books found a new reader" if english else "本书换到了新主人", weight=500, anchor="end", font_family=body),
        ])),
        _group("footer", (84, 628, 1000, 36), _text(84, 654, 20, p["text"], "Dark: brought and wanted. Sample figures for style comparison only" if english else "深色是带来又有人要的；示例数据，仅用于比较风格", weight=400, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_riso_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.content_heading, 60)
    points = [_one_line(text, 540, 26) for text in sample.points if text]
    rows = [_text(84, 330 + index * 84, 26, p["text"], text, weight=500 if index == 0 else 400, font_family=_role_font_stack(style, "body"))
            for index, text in enumerate(points)]
    parts = [
        title,
        _group("points", (84, 280, 580, 290), "\n".join(rows)),
        _ink_material(style, material="halftone", id="sun-diagram", box=[760, 220, 400, 400], shape="circle", fade="down", cell=16, color="ink"),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_woodcut_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.title, 80 if len(sample.title) <= 12 else 64, lines=4, width=540, weight=900)
    subtitle = _wrap_text(sample.subtitle, 480, 26, max_lines=3)
    parts = [
        title,
        _group("subtitle", (84, 540, 520, 136), _text_lines(84, 578, 26, p["text"], subtitle, line_step=38, weight=500, font_family=_role_font_stack(style, "body"))),
        _ink_material(style, material="carve", pattern="light", id="light-diagram", box=[700, 0, 580, 720], **{"from": [0.5, 0.36]}, lit=0.92),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_woodcut_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title, _ = _top_title(style, sample.points[0] or sample.content_heading, 60, weight=900)
    body = _role_font_stack(style, "body")
    parts = [
        title,
        _group("metric", (84, 184, 330, 220), _text(84, 340, 180, p["text"], "41", weight=900, font_family=_role_font_stack(style, "numeric"))),
        _group("label", (424, 290, 700, 60), _text(424, 336, 26, p["text"], "years, one cut for each" if english else "年，一年一道刻痕", weight=500, font_family=body)),
        _ink_material(style, material="carve", pattern="tally", id="tally-diagram", box=[84, 408, 1112, 188], count=41),
        _group("footer", (84, 632, 1000, 36), _text(84, 658, 20, p["muted"], "Long cuts mark ten years. Sample figures for style comparison only" if english else "长的一道是整十年；示例数据，仅用于比较风格", weight=400, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_woodcut_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.content_heading, 60, weight=900)
    points = [_one_line(text, 540, 26) for text in sample.points if text]
    rows = [_text(84, 330 + index * 84, 26, p["text"], text, weight=700 if index == 0 else 400, font_family=_role_font_stack(style, "body"))
            for index, text in enumerate(points)]
    parts = [
        title,
        _group("points", (84, 280, 580, 290), "\n".join(rows)),
        _ink_material(style, material="carve", pattern="rings", id="rings-diagram", box=[740, 190, 456, 456]),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _manual_crate(focus: str) -> list[dict[str, Any]]:
    """A plain crate taken apart: it stands for whatever the reader is about to open."""
    parts = [
        ("base", [0, 0, 0], [60, 46, 4]), ("back", [0, 0, 4], [60, 3, 24]), ("side", [0, 3, 4], [3, 43, 24]),
        ("one", [8, 8, 4], [20, 32, 12]), ("two", [32, 8, 4], [22, 14, 16]), ("three", [32, 26, 4], [22, 14, 9]), ("lid", [0, 0, 28], [60, 46, 3]),
    ]
    lift = {"lid": 62, focus: 26}
    return [{"name": name, "at": at, "size": size, "move": [0, 0, lift.get(name, 0)]} for name, at, size in parts]


def _flagship_manual_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.title, 76 if len(sample.title) <= 12 else 60, lines=4, width=500, weight=700)
    subtitle = _wrap_text(sample.subtitle, 460, 26, max_lines=3)
    parts = [
        title,
        _group("subtitle", (84, 540, 500, 136), _text_lines(84, 578, 26, p["text"], subtitle, line_step=38, weight=500, font_family=_role_font_stack(style, "body"))),
        _ink_material(style, material="isometric", id="crate-diagram", box=[660, 64, 536, 592], parts=_manual_crate("one"), focus="one"),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_manual_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title, _ = _top_title(style, sample.points[0] or sample.content_heading, 56, weight=700)
    names = ("Seat", "Slats", "Rails", "Legs") if english else ("座面", "靠背条", "横档", "后腿")
    items = [{"name": names[0], "value": 6, "repeat": 5}, *({"name": name, "value": value} for name, value in zip(names[1:], (30, 32, 40)))]
    note = "Years each chair part lasts. Sample figures for style comparison only" if english else "一把椅子里每个零件能用的年数；示例数据，仅用于比较风格"
    parts = [
        title,
        _ink_material(style, material="dimension", id="years-diagram", box=[84, 196, 1112, 410], unit="yr" if english else "年", mark=30, focus=names[0], items=items),
        _group("footer", (84, 632, 1112, 36), _text(84, 658, 20, p["muted"], note, weight=400, font_family=_role_font_stack(style, "body")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_manual_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.content_heading, 56, weight=700)
    points = [_one_line(text, 500, 26) for text in sample.points if text]
    rows = [_text(84, 330 + index * 84, 26, p["text"], text, weight=700 if index == 0 else 400, font_family=_role_font_stack(style, "body"))
            for index, text in enumerate(points)]
    parts = [
        title,
        _group("points", (84, 280, 540, 290), "\n".join(rows)),
        _ink_material(style, material="isometric", id="crate-diagram", box=[680, 180, 516, 470], parts=_manual_crate("two"), focus="two"),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _cut_paper(style: dict[str, Any], points: list[tuple[float, float]], holes: list[list[tuple[float, float]]], color: str) -> str:
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    d = "".join(texture_kit.polygon(ring) for ring in (points, *holes))
    return f'  <path d="{d}" fill="{_palette(style)[color]}" fill-rule="evenodd"/>'


def _flagship_papercut_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title, _ = _top_title(style, sample.title, 88 if len(sample.title) <= 10 else 64, lines=4, width=480, weight=900)
    subtitle = _wrap_text(sample.subtitle, 460, 26, max_lines=3)
    sheet = _cut_paper(style, [(0, 0), (1280, 0), (1280, 720), (0, 720)], [], "surface")
    parts = [
        _group("sheet", (0, 0, 1280, 720), sheet, extra_attrs='data-pptx-role="decoration"'),
        title,
        _group("subtitle", (84, 540, 480, 136), _text_lines(84, 578, 26, p["text"], subtitle, line_step=38, weight=500, font_family=_role_font_stack(style, "body"))),
        _ink_material(style, material="scissor", id="piece-diagram", box=[620, 60, 600, 600], share=0.24, angle=-32, color="border"),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_papercut_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title, _ = _top_title(style, sample.points[0] or sample.content_heading, 56, weight=900)
    names = ("In the shade", "In the sun") if english else ("有树荫", "晒着走")
    unit = "m" if english else "米"
    note = "An 800 m walk to school, cut to length. Sample figures for style comparison only" if english else "一条 800 米的上学路，按长度剪成两段；示例数据，仅用于比较风格"
    family = xml_escape(_role_font_stack(style, "numeric"), {'"': "&quot;"})
    number = (f'    <text x="80" y="408" font-size="224" font-weight="900" fill="{p["text"]}" font-family="{family}">530'
              f'<tspan font-size="56" dx="14">{unit}</tspan></text>')
    parts = [
        title,
        _group("metric", (76, 210, 1120, 270), number),
        _ink_material(style, material="scissor", id="road-diagram", box=[84, 490, 1112, 116], focus=names[1],
                      items=[{"name": names[0], "value": 270, "label": f"270 {unit}"}, {"name": names[1], "value": 530, "label": f"530 {unit}"}]),
        _group("footer", (84, 632, 1112, 36), _text(84, 658, 20, p["muted"], note, weight=500, font_family=_role_font_stack(style, "body")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_papercut_media(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    import texture_kit  # noqa: PLC0415

    p = _palette(style)
    title, _ = _top_title(style, sample.content_heading, 56, width=530, weight=900, lines=2)
    points = [_one_line(text, 500, 26) for text in sample.points if text]
    rows = [_text(84, 370 + index * 84, 26, p["text"], text, weight=700 if index == 0 else 500, font_family=_role_font_stack(style, "body"))
            for index, text in enumerate(points)]
    rnd = random.Random(4)
    leaves = [texture_kit.leaf(980 + side * 16, 650 - 150 * n, 250 - 30 * n, math.radians(angle), rnd) for n in range(3) for side, angle in ((-1, -150), (1, -30))]
    leaves.append(texture_kit.leaf(980, 210, 160, math.radians(-90), rnd))
    stem = [(974, 720), (977, 222), (983, 222), (988, 720)]
    parts = [
        title,
        _group("points", (84, 320, 560, 290), "\n".join(rows)),
        _group("leaves-diagram", (680, 0, 600, 720), _cut_paper(style, [(706, 0), (1280, 0), (1280, 720), (684, 720), (694, 400)], [*leaves, stem], "border")),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _deco_boxes(rects: list[tuple[float, float, float, float]], color: str) -> str:
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    d = "".join(texture_kit.polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]) for x, y, w, h in rects)
    return f'  <path d="{d}" fill="{color}"/>'


def _deco_centred(style: dict[str, Any], lines: list[str], size: int, y: float, color: str, *, role: str = "heading", weight: int = 900, step: float = 1.2, x: float = 640) -> str:
    return "\n".join(
        _text(x, y + index * size * step, size, color, line, weight=weight, anchor="middle", font_family=_role_font_stack(style, role))
        for index, line in enumerate(lines)
    )


def _flagship_deco_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import texture_kit  # noqa: PLC0415

    p, deep = _palette(style), "#082621"
    size = next((n for n in (96, 76, 60, 48) if len(_wrap_text(sample.title, 800, n, max_lines=9)) == 1), 48)
    lines = _wrap_text(sample.title, 800, size, max_lines=2)
    page = [(0.0, 0.0), (1280.0, 0.0), (1280.0, 720.0), (0.0, 720.0)]
    light = "".join(
        texture_kit.polygon(texture_kit.overlap(page, [(640, 330), *((640 + 1500 * math.cos(math.radians(a)), 330 - 1500 * math.sin(math.radians(a))) for a in (n * 20 + 14, n * 20 + 4))]))
        for n in range(9)
    )
    steps = [(560, 268), (430, 216), (300, 150), (180, 84), (76, 24)]
    walls = [(640 - w / 2, y, w, (steps[n - 1][1] if n else 330) - y) for n, (w, y) in enumerate(steps)]
    bulbs = "".join(texture_kit.polygon(texture_kit.circle(640 + (n - 5.5) * 76, 358, 8, 24)) for n in range(12))
    subtitle = _wrap_text(sample.subtitle, 900, 26, max_lines=2)
    parts = [
        _group("light", (0, 0, 1280, 330), f'  <path d="{light}" fill="#17503F"/>', extra_attrs='data-pptx-role="decoration"'),
        _group("sign", (180, 330, 920, 220), "\n".join([
            _deco_boxes([(180, 330, 920, 212)], p["text"]), _deco_boxes([(180, 330, 920, 56)], p["surface"]),
            _deco_boxes([(180, 542, 920, 8)], p["accent"]), f'  <path d="{bulbs}" fill="{p["accent"]}"/>',
        ]), extra_attrs='data-pptx-role="decoration"'),
        _group("tower-diagram", (360, 24, 560, 306), _deco_boxes(walls, deep) + "\n" + _deco_boxes([(x, y, w, 6) for x, y, w, _ in walls], p["accent"])),
        _group("headline", (220, 390, 840, 150), _deco_centred(style, lines, size, 464 + size * 0.36 - (len(lines) - 1) * size * 0.58, deep, step=1.16)),
        _group("subtitle", (150, 576, 980, 92), _deco_centred(style, subtitle, 26, 612, p["text"], role="body", weight=700, step=1.5)),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_deco_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title = _one_line(sample.points[0] or sample.content_heading, 1000, 50)
    unit = "tickets sold" if english else "张票已售出"
    note = "1,200 seats, one cell each; lit cells are sold. Sample figures for style comparison only" if english else "全场 1,200 座，每格一座，亮的是已售；示例数据，仅用于比较风格"
    number = (f'    <text x="640" y="578" font-size="120" font-weight="900" fill="{p["text"]}" text-anchor="middle">1,032</text>\n'
              f'    <text x="640" y="630" font-size="28" font-weight="700" fill="{p["text"]}" text-anchor="middle">{unit}</text>\n')
    seats = _ink_material(style, material="seats", id="seats-diagram", box=[128, 152, 1024, 490], count=1200, lit=1032)
    parts = [
        _group("headline", (120, 48, 1040, 80), _deco_centred(style, [title], 50, 104, p["text"])),
        seats.replace("</g>", number + "  </g>"),
        _group("footer", (120, 660, 1040, 36), _deco_centred(style, [note], 20, 686, p["text"], role="body", weight=700), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_deco_media(style: dict[str, Any], sample: SampleContent) -> str:
    import texture_kit  # noqa: PLC0415

    p, deep = _palette(style), "#082621"
    title = _one_line(sample.content_heading, 1000, 50)
    points = [_one_line(text, 1000, 26) for text in sample.points if text][:3]
    left, top, width, base = 390, 156, 500, 484
    rays = []
    for n in range(11):
        ring = [(640.0, float(base))]
        for t in (math.pi * (n + 0.22) / 11, math.pi * (n + 0.78) / 11):
            reach = min(width / 2 / max(abs(math.cos(t)), 1e-6), (base - top) / math.sin(t))
            ring.append((640 + reach * math.cos(t), base - reach * math.sin(t)))
        rays.append(texture_kit.polygon(ring))
    sun = texture_kit.polygon([(640 + 104 * math.cos(math.pi * n / 40), base - 104 * math.sin(math.pi * n / 40)) for n in range(41)])
    drapes = [[(left if side < 0 else left + width, top), (640 + side * 96, top), (640 + side * 150, 250), (640 + side * 198, 350), (640 + side * 190, base), (left if side < 0 else left + width, base)] for side in (-1, 1)]
    drape = "".join(texture_kit.polygon(ring) for ring in drapes)
    parts = [
        _group("headline", (120, 48, 1040, 80), _deco_centred(style, [title], 50, 104, p["text"])),
        _group("stage-diagram", (left - 16, top - 12, width + 32, base - top + 26), "\n".join([
            _deco_boxes([(left - 16, top - 12, width + 32, base - top + 24)], p["accent"]), _deco_boxes([(left, top, width, base - top)], deep),
            f'  <path d="{"".join(rays)}" fill="{p["accent"]}"/>', f'  <path d="{sun}" fill="{p["text"]}"/>', f'  <path d="{drape}" fill="{p["surface"]}"/>',
        ])),
        _group("points", (120, 520, 1040, 160), _deco_centred(style, points, 26, 556, p["text"], role="body", weight=700, step=1.75)),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _bauhaus_ball(style: dict[str, Any], x: float, y: float, radius: float) -> str:
    return f'  <circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:g}" fill="{_palette(style)["accent"]}"/>'


def _flagship_bauhaus_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    slope, radius, edge, top = 380 / 960, 132, 960, 120
    ball_x = edge - radius
    ball = _bauhaus_ball(style, ball_x, top + slope * ball_x - radius * math.hypot(1, slope), radius)
    sheet = [f'  <path d="M0 {top}L{edge} 500L1280 500L1280 720L0 720Z" fill="{p["surface"]}"/>', _deco_boxes([(edge, 180, 320, 320)], p["border"]), ball]
    display, body = _role_font_stack(style, "display"), _role_font_stack(style, "body")
    parts = [_group("slope", (0, 0, 1280, 720), "\n".join(sheet), extra_attrs='data-pptx-role="decoration"')]
    if len(_wrap_text(sample.title, 740, 112, max_lines=9)) == 1:  # short enough to roll down the slope with the ball
        words = _text(56, 300, 112, p["text"], sample.title, weight=900, font_family=display)
        angle = math.degrees(math.atan(slope))
        parts.append(_group("headline", (40, 196, 800, 444), f'  <g transform="rotate({angle:.2f} 56 300)">\n{words}\n  </g>'))
        subtitle = _one_line(sample.subtitle, 1040, 26)
        parts.append(_group("subtitle", (120, 646, 1100, 50), _text(1216, 680, 26, p["text"], subtitle, weight=700, anchor="end", font_family=body)))
    else:
        lines = _wrap_text(sample.title, 1130, 56, max_lines=2)
        parts.append(_group("headline", (56, 520, 1168, 160), _text_lines(64, 580, 56, p["text"], lines, line_step=70, weight=900, font_family=display)))
        subtitle = _wrap_text(sample.subtitle, 560, 26, max_lines=2)
        parts.append(_group("subtitle", (640, 56, 580, 100), _text_lines(648, 92, 26, p["text"], subtitle, line_step=40, weight=700, font_family=body)))
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_bauhaus_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    title = _one_line(sample.points[0] or sample.content_heading, 1140, 48)
    stuck, done = ("waiting for review", "actually made") if english else ("停在“等评审”", "真的做了出来")
    note = "One ball is one idea. Sample figures for style comparison only" if english else "每颗球是一个想法；示例数据，仅用于比较风格"
    body = _role_font_stack(style, "body")
    label = _text(64, 262, 120, p["text"], "91", weight=900) + "\n" + _text(64, 310, 26, p["text"], stuck, weight=700, font_family=body) + "\n"
    heap = _ink_material(style, material="heap", id="ideas-diagram", box=[64, 148, 724, 492], count=91, passed=9, wall="border")
    parts = [
        _group("headline", (56, 44, 1164, 76), _text(64, 98, 48, p["text"], title, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("floor", (0, 640, 1280, 80), _deco_boxes([(0, 640, 1280, 80)], p["text"]), extra_attrs='data-pptx-role="decoration"'),
        heap.replace("</g>", label + "  </g>"),
        _group("done", (820, 330, 400, 310), _text(836, 584, 200, p["text"], "9", weight=900) + "\n" + _text(990, 584, 26, p["text"], done, weight=700, font_family=body)),
        _group("footer", (56, 660, 1164, 40), _text(64, 690, 20, p["bg"], note, weight=500, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bauhaus_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    title = _one_line(sample.content_heading, 1140, 48)
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    floor, side, radius = 420, 200, 62
    ramp = lambda x: f'  <path d="M{x} {floor}L{x + side} {floor - side}L{x + 2 * side} {floor}Z" fill="{p["surface"]}"/>'  # noqa: E731
    shapes = [
        _bauhaus_ball(style, 126, floor - radius, radius), _deco_boxes([(188, floor - side, side, side)], p["border"]),
        ramp(760), _bauhaus_ball(style, 760 + side + 112, floor - side + 112 - radius * math.sqrt(2), radius),
    ]
    parts = [
        _group("headline", (56, 44, 1164, 76), _text(64, 98, 48, p["text"], title, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("floor", (0, floor, 1280, 720 - floor), _deco_boxes([(0, floor, 1280, 720 - floor)], p["text"]), extra_attrs='data-pptx-role="decoration"'),
        _group("turn-diagram", (56, 170, 1164, 250), "\n".join(shapes)),
        _group("points", (56, 456, 1164, 190), _text_lines(64, 500, 26, p["bg"], points, line_step=56, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _qinglv_hill(style: dict[str, Any], x: float, base: float, height: float, width: float, kind: str, seed: float = 0.0) -> str:
    """One mountain of the scroll: ``main`` has the gold ridge, ``far`` is azurite, ``green`` malachite, ``bare`` ochre."""
    import chart_kit  # noqa: PLC0415
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    theme, accent, mix = chart_kit.build_theme(style), _palette(style)["accent"], chart_kit._mix
    green, moss, ochre = theme.context_line, theme.context, theme.rule
    coats = {
        "green": (green, moss, mix(moss, ochre, 0.5), ochre),
        "bare": (mix(ochre, theme.text, 0.28), mix(ochre, theme.text, 0.12), ochre, mix(ochre, theme.bg, 0.4)),
    }.get(kind, (accent, green, moss, ochre))
    ribs = {"green": mix(green, theme.text, 0.2), "bare": mix(ochre, theme.text, 0.45)}.get(kind, mix(accent, green, 0.35))
    gold = mix(ochre, "#8A5200", 0.4) if kind == "main" else ""
    parts = texture_kit.mountain(x, base, height, width, coats, ribs, gold, seed, 0.1 if kind == "main" else 0.0)
    return "\n".join(f'  <path d="{d}" fill="{color}"/>' for d, color in parts)


def _qinglv_water(top: float, color: str) -> str:
    import texture_kit  # noqa: PLC0415

    edge = [(x * 20.0, top - 34 * math.sin(x * 20 / 240 + 0.6)) for x in range(65)]
    return f'  <path d="{texture_kit.polygon([*edge, (1280, 720), (0, 720)])}" fill="{color}"/>'


def _flagship_qinglv_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    size = 96 if len(_wrap_text(sample.title, 640, 96, max_lines=9)) == 1 else 60 if len(_wrap_text(sample.title, 640, 60, max_lines=9)) <= 2 else 46
    title = _wrap_text(sample.title, 640, size, max_lines=3)
    step = round(size * 1.25)
    bottom = 72 + step * len(title)
    subtitle = _wrap_text(sample.subtitle, 560, 26, max_lines=2)
    hills = [
        _qinglv_hill(style, 640, 660, 270, 640, "green", 2), _qinglv_hill(style, 1010, 660, 530, 700, "main", 1),
        _qinglv_hill(style, 280, 660, 260, 600, "far", 4), _qinglv_hill(style, 1240, 690, 300, 440, "far", 3), _qinglv_water(610, p["accent"]),
    ]
    parts = [
        _group("scroll", (0, 0, 1280, 720), "\n".join(hills), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (60, 60, 680, bottom - 60), _text_lines(64, 64 + size, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (60, bottom + 4, 600, 96), _text_lines(68, bottom + 40, 26, p["text"], subtitle, line_step=38, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _qinglv_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 44, 1160, 80), _text(64, 102, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_qinglv_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    unit = "clear days in 2023" if english else "天水清，2023 年"
    note = "Each mountain is as high as that year had clear days. Sample figures for style comparison only" if english else "山的高度就是当年水清的天数；示例数据，仅用于比较风格"
    body = _role_font_stack(style, "body")
    values = (41, 58, 66, 97, 120, 158, 190, 214, 251, 286)
    items = [{"value": v, "name": str(2014 + i) if i in (0, 9) else "", **({"label": "41"} if not i else {})} for i, v in enumerate(values)]
    label = _text(770, 262, 120, p["text"], "286", weight=900, anchor="end", font_family=_role_font_stack(style, "numeric")) + "\n" + _text(770, 306, 26, p["text"], unit, weight=700, anchor="end", font_family=body) + "\n"
    peaks = _ink_material(style, material="peaks", id="days-diagram", box=[40, 150, 1200, 506], focus="2023", items=items)
    parts = [
        _qinglv_headline(style, sample.points[0] or sample.content_heading),
        peaks.replace("</g>", label + "  </g>"),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=700, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_qinglv_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    hills = [_qinglv_hill(style, 230, 424, 140, 370, "bare", 1), _qinglv_hill(style, 620, 424, 206, 420, "green", 3), _qinglv_hill(style, 1000, 424, 282, 500, "main", 5)]
    parts = [
        _qinglv_headline(style, sample.content_heading),
        _group("hills-diagram", (30, 140, 1220, 284), "\n".join(hills)),
        _ink_material(style, material="river", id="river-diagram", box=[0, 424, 1280, 76], sway=6, items=[{"value": 22, "color": "mud"}, {"value": 38, "color": "line"}, {"value": 58}]),
        _group("points", (60, 520, 1160, 160), _text_lines(64, 560, 26, p["text"], points, line_step=48, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _metro_lines(lines: Sequence[tuple[Sequence[tuple[float, float]], str, float]], stations: Sequence[tuple[float, float, float]] = (), stops: Sequence[tuple[float, float]] = (), ink: str = "") -> str:
    """Transit lines with rounded bends, small white stops on them, and ringed stations on top."""
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    parts = [f'  <path d="{texture_kit.rail(list(points))}" fill="none" stroke="{color}" stroke-width="{width:g}"/>' for points, color, width in lines]
    if stops:
        parts.append(f'  <path d="{texture_kit.dots([(x, y, 6) for x, y in stops])}" fill="#FFFFFF"/>')
    parts += [f'  <circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="#FFFFFF" stroke="{ink}" stroke-width="{max(6, round(r * 0.3))}"/>' for x, y, r in stations]
    return "\n".join(parts)


def _flagship_metro_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import chart_kit  # noqa: PLC0415

    p = _palette(style)
    blue, green, yellow, purple = chart_kit.build_theme(style).context_ramp[:4]
    size = next((s for s in (100, 60) if len(_wrap_text(sample.title, 500, s, max_lines=9)) <= (2 if s == 100 else 3)), 46)
    title = _wrap_text(sample.title, 500, size, max_lines=4)
    step = round(size * 1.24)
    bottom = 72 + step * len(title)
    subtitle = _wrap_text(sample.subtitle, 440, 26, max_lines=2)
    lines = [
        ([(600, 740), (600, 370), (700, 270), (700, -20)], blue, 26), ([(1300, 130), (1000, 130), (810, 320), (810, 740)], green, 26),
        ([(960, -20), (960, 440), (1080, 560), (1300, 560)], yellow, 26), ([(1070, -20), (1070, 410), (1160, 500), (1300, 500)], purple, 26),
        ([(96, 604), (400, 604), (520, 484), (740, 484), (880, 344), (1196, 344)], p["accent"], 26),
    ]
    stations = [(96, 604, 24), (300, 604, 17), (600, 484, 30), (810, 414, 30), (960, 344, 30), (1070, 344, 30), (1196, 344, 24)]
    stops = [(200, 604), (460, 544), (700, 130), (810, 620), (1190, 560), (1230, 500), (1190, 130)]
    parts = [
        _group("map", (0, 0, 1280, 720), _metro_lines(lines, stations, stops, p["text"]), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (60, 50, 580 if size > 90 else 520, bottom - 42), _text_lines(64, 60 + size, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (60, bottom + 16, 460, 92), _text_lines(68, bottom + 48, 26, p["text"], subtitle, line_step=38, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _metro_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 44, 1160, 80), _text(64, 102, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_metro_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Trade", "Fire", "Health", "Street", "Tax") if english else ("工商", "消防", "卫生", "街道", "税务")
    before, after = ("Before: five counters, 23 days", "Now: one counter, 4 days") if english else ("原来：五个窗口，23 天", "现在：一个窗口，4 天")
    unit, saved = ("d", "days saved") if english else ("天", "天不用再跑")
    note = "One day between two stops; the dashed part is saved. Sample figures for style comparison only" if english else "相邻两点隔一天，虚线是省下的；示例数据，仅用于比较风格"
    body = _role_font_stack(style, "body")
    items = [{"name": n, "value": v, "line": i} for i, (n, v) in enumerate(zip(names, (3, 5, 4, 6, 5)), 1)]
    width = 760 if english else 640
    parts = [
        _metro_headline(style, sample.points[0] or sample.content_heading),
        _group("before", (60, 146, 700, 44), _text(64, 180, 26, p["text"], before, weight=700, font_family=body)),
        _ink_material(style, material="track", id="before-diagram", box=[64, 204, 1152, 210], unit=unit, ticks=True, scale=23, items=items),
        _ink_material(style, material="track", id="after-diagram", box=[64, 460, 1152, 64], scale=23, rest=19, ticks=True, items=[{"value": 4}]),
        _group("after", (60, 546, 480, 56), _text(64, 582, 26, p["text"], after, weight=700, font_family=body)),
        _group("metric", (560, 526, 660, 148), _text(1212, 636, 30, p["text"], saved, weight=900, anchor="end", font_family=body) + "\n" + _text(1212 - _text_width(saved, 30) - 14, 636, 110, p["text"], "19", weight=900, anchor="end", font_family=_role_font_stack(style, "numeric"))),
        _group("footer", (60, 676, width + 400, 30), _text(64, 698, 20, p["text"], note, weight=500, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_metro_media(style: dict[str, Any], sample: SampleContent) -> str:
    import chart_kit  # noqa: PLC0415

    p = _palette(style)
    blue, green, yellow, purple = chart_kit.build_theme(style).context_ramp[:4]
    body, y = _role_font_stack(style, "body"), 300.0
    lines = [([(-20, y + d * 56), (96, y + d * 56), (96 + abs(d) * 56, y), (300, y)], color, 26) for d, color in ((-2, blue), (-1, green), (1, yellow), (2, purple))]
    lines.append(([(-20, y), (1130, y)], p["accent"], 26))
    columns = [(228, 312), (564, 312), (900, 320)]
    points = [text for text in sample.points if text][:3]
    parts = [
        _metro_headline(style, sample.content_heading),
        _group("merge-diagram", (0, 160, 1280, 280), _metro_lines(lines, [(258, y, 28), (594, y, 21), (930, y, 21), (1130, y, 21)], (), p["text"])),
        *(
            _group(f"point{i}", (x - 4, 470, w, 170), _text_lines(x, 510, 26, p["text"], _wrap_text(text, w - 16, 26, max_lines=3), line_step=42, weight=700, font_family=body))
            for i, ((x, w), text) in enumerate(zip(columns, points), 1)
        ),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _pixel_sky(style: dict[str, Any], stars: tuple[tuple[int, int], ...], base: float = 0.0) -> str:
    """Stars, and with ``base`` a few stepped hills far away; both sit on the same 8px grid as the figures."""
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    p, parts = _palette(style), []
    if base:
        hills = {(i, -j) for cx, high, top in ((40, 13, 8), (58, 9, 6), (70, 17, 4)) for j in range(1, high + 1) for i in range(cx - top // 2 - high + j, cx + top // 2 + high - j) if 0 <= i < 80}
        parts.append(f'  <path d="{texture_kit.pixels(hills, 16, 0, base)}" fill="{p["surface"]}"/>')
    parts.append(f'  <path d="{texture_kit.pixels(stars, 8)}" fill="#8E92D6"/>')
    return "\n".join(parts)


def _pixel_sprite(style: dict[str, Any], name: str, x: float, feet: float, size: float = 8.0, color: str = "") -> str:
    import chart_kit  # noqa: PLC0415
    import texture_kit  # noqa: PLC0415

    parts = texture_kit.sprite(name, x, feet - len(texture_kit.SPRITES[name]) * size, size, chart_kit.build_theme(style), color=color)
    return "\n".join(f'  <path d="{d}" fill="{fill}"/>' for d, fill in parts)


def _flagship_pixel_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    size = next((z for z in (104, 80, 60) if len(_wrap_text(sample.title, 900, z, max_lines=9)) <= 2), 48)
    title = _wrap_text(sample.title, 900, size, max_lines=3)
    step = round(size * 1.22)
    bottom = 64 + step * len(title)
    subtitle = _wrap_text(sample.subtitle, 860, 28, max_lines=2)
    level = _ink_material(style, material="level", id="level-diagram", box=[0, 240, 1280, 480], tile=64, depth=2, cell=16, items=[{"land": 7, "hero": "walk"}, {"pit": 8}, {"land": 5, "flag": True}])
    hearts = [_pixel_sprite(style, "heart", 1016 + 72 * i, 104, color="" if not i else p["surface"]) for i in range(3)]
    scene = [_pixel_sky(style, ((118, 36), (140, 24), (152, 46), (100, 50), (24, 62), (126, 58)), 720), "\n".join(level.split("\n")[1:-1]), *hearts]
    parts = [
        _group("scene", (0, 0, 1280, 720), "\n".join(scene), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (60, 48, 920, bottom - 40), _text_lines(64, 64 + round(size * 0.92), size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (60, bottom + 12, 900, 92), _text_lines(68, bottom + 46, 28, p["text"], subtitle, line_step=40, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _pixel_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 44, 1160, 80), _text(64, 102, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_pixel_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Level 1", "Level 2", "Level 3", "Level 4") if english else ("第一关", "第二关", "第三关", "第四关")
    unit = "left after level 3, down from 91" if english else "人过了第三关，上一关还有 91 人"
    note = "One brick is one player still in the game. Sample figures for style comparison only" if english else "一块砖是一个玩家，看每关之后还剩多少人；示例数据，仅用于比较风格"
    body = _role_font_stack(style, "body")
    items = [{"name": name, "value": value, **({} if value == 29 else {"label": str(value)})} for name, value in zip(names, (100, 91, 29, 24))]
    label = "\n".join([
        _pixel_sprite(style, "fall", 644, 428),
        _text(780, 372, 240, p["accent"], "29", weight=900, font_family=_role_font_stack(style, "numeric")),
        _text(788, 424, 26, p["text"], unit, weight=500, font_family=body),
    ]) + "\n"
    bricks = _ink_material(style, material="bricks", id="levels-diagram", box=[64, 152, 1152, 508], columns=10, gap=0.3, focus=names[2], items=items)
    parts = [
        _group("sky", (0, 0, 1280, 720), _pixel_sky(style, ((78, 24), (92, 16), (152, 18), (88, 62), (150, 56))), extra_attrs='data-pptx-role="decoration"'),
        _pixel_headline(style, sample.points[0] or sample.content_heading),
        bricks.replace("</g>", label + "  </g>"),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=500, font_family=body), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pixel_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    level = _ink_material(style, material="level", id="level-diagram", box=[0, 144, 1280, 336], tile=32, depth=4, items=[
        {"land": 6, "hero": "walk"}, {"pit": 6, "hero": "jump"}, {"land": 5}, {"pit": 10, "pad": 3, "hero": "stand"}, {"land": 13, "flag": True}])
    parts = [
        _group("sky", (0, 0, 1280, 720), _pixel_sky(style, ((96, 14), (118, 24), (146, 18), (76, 24)), 480), extra_attrs='data-pptx-role="decoration"'),
        _pixel_headline(style, sample.content_heading),
        level,
        _group("points", (60, 508, 1160, 172), _text_lines(64, 550, 26, p["text"], points, line_step=50, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_glass_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    size = next((z for z in (120, 104, 84, 68, 60, 56) if len(lines := _wrap_text(sample.title, 560, z, max_lines=9)) <= (2 if z > 84 else 3 if z > 68 else 4) and len(lines[-1]) > 1), 48)
    title = _wrap_text(sample.title, 560, size, max_lines=6)
    step = round(size * 1.24)
    top = max(72, 236 - step * len(title) // 2)
    subtitle = _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    window = _ink_material(style, material="window", id="window-diagram", box=[0, 0, 1280, 720], seed=4, items=[
        {"panes": 9, "lit": [{"color": 4, "count": 9}]}, {"panes": 10, "lit": [{"color": 1, "count": 3}, {"color": 2, "count": 3}, {"color": 3, "count": 2}]}])
    glass = f'  <path d="M0 0H705L668 452L0 512Z" fill="{p["text"]}"/>\n  <path d="M0 530L667 470L647 720H0Z" fill="{p["surface"]}"/>\n'
    lead = f'  <path d="M0 0H723L664 720H0Z" fill="{p["bg"]}"/>\n'
    parts = [
        window.replace("<g ", '<g data-pptx-role="decoration" ', 1).replace("</g>", lead + glass + "</g>"),
        _group("headline", (60, top - 12, 596, step * len(title) + 40), _text_lines(64, top + round(size * 0.92), size, p["bg"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (60, 566, 560, 100), _text_lines(64, 602, 28, p["text"], subtitle, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _glass_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 40, 1160, 78), _text(64, 98, 50, _palette(style)["text"], _one_line(text, 1120, 50), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_glass_data(style: dict[str, Any], sample: SampleContent) -> str:
    english = _is_english(sample.language)
    names = ("City grant", "Glassworks", "Still missing", "Neighbours") if english else ("街道补贴", "老玻璃厂送", "还没着落", "住户自己凑")
    note = "The glass you see is each share, grey is still missing. Sample figures for style comparison only" if english else "每种颜色的玻璃面积就是它的比例，灰的还没着落；示例数据，仅用于比较风格"
    items = [{"name": name, "value": value, "pieces": pieces, "todo": value == 12} for name, value, pieces in zip(names, (27, 15, 12, 46), (3, 2, 1, 3))]
    parts = [
        _glass_headline(style, sample.points[0] or sample.content_heading),
        _ink_material(style, material="panes", id="shares-diagram", box=[64, 136, 1152, 512], focus=names[3], seed=4, items=items),
        _group("footer", (60, 664, 1160, 36), _text(64, 692, 20, _palette(style)["text"], note, weight=500, font_family=_role_font_stack(style, "body")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_glass_media(style: dict[str, Any], sample: SampleContent) -> str:
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    window = _ink_material(style, material="window", id="window-diagram", box=[0, 140, 1280, 350], seed=3, light=True, items=[
        {"panes": 6, "loose": True}, {"panes": 8, "lit": [{"color": 2, "count": 3}, {"color": 3, "count": 2}]},
        {"panes": 10, "lit": [{"color": 1, "count": 5}, {"color": 2, "count": 3}, {"color": 3, "count": 2}]}])
    parts = [
        _glass_headline(style, sample.content_heading),
        window,
        _group("points", (60, 508, 1160, 172), _text_lines(64, 550, 26, _palette(style)["text"], points, line_step=50, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _comic_shapes(shapes: Sequence[tuple[str, str, str, float]]) -> str:
    """Panels, objects and speed lines from ``texture_kit``, one line of markup each."""
    from types import SimpleNamespace  # noqa: PLC0415

    import texture_kit  # noqa: PLC0415 - only this style draws with it

    sheet = SimpleNamespace(parts=[])
    texture_kit.put(sheet, shapes)
    return "\n".join("  " + part for part in sheet.parts)


def _comic_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 44, 1160, 80), _text(64, 102, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_comic_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    import texture_kit as kit  # noqa: PLC0415

    p = _palette(style)
    ink, paper, hot = p["text"], p["bg"], p["accent"]
    size, most = next(((z, n) for z, n in ((112, 2), (88, 3), (68, 4)) if len(_wrap_text(sample.title, 510, z, max_lines=9)) <= n), (52, 5))
    title = _wrap_text(sample.title, 510, size, max_lines=most)
    step = round(size * 1.24)
    subtitle = _wrap_text(sample.subtitle, 420, 26, max_lines=3)
    big = [(700.3, 92), (1256, 92), (1256, 696), (506, 696)]
    lines = kit.speed_lines(900, 560, 200, 190, big, 84, random.Random(3), 0.018)
    scene = [(kit.polygon([(24, 24), (700, 24), (560, 460), (24, 460)]), paper, ink, kit.FRAME), (kit.polygon(big), hot, ink, kit.FRAME), (lines, ink, "", 0.0),
             (kit.polygon([(24, 482), (553, 482), (484, 696), (24, 696)]), ink, ink, kit.FRAME), *kit.prop("point", 880, 506, 490, ink, paper), *kit.prop("button", 900, 656, 118, ink, paper)]
    parts = [
        _group("scene", (0, 0, 1280, 720), _comic_shapes(scene), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (50, 40, 540, 410), _text_lines(60, 64 + round(size * 0.92), size, ink, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (50, 510, 440, 150), _text_lines(60, 560, 26, paper, subtitle, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_comic_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Order", "Brew", "Find the cup", "Pick up") if english else ("点单", "做咖啡", "找是哪一杯", "拿走")
    note = "The area of a panel is its seconds; one cup is one second. Sample figures for style comparison only" if english else "格子的面积就是秒数，一只杯子是一秒；示例数据，仅用于比较风格"
    parts = [
        _comic_headline(style, sample.points[0] or sample.content_heading),
        _ink_material(style, material="panels", id="panels-diagram", box=[64, 150, 1152, 500], unit="s" if english else "秒", focus=names[2], items=[
            {"name": names[0], "value": 6, "scene": "person"}, {"name": names[1], "value": 12, "scene": "clock", "dark": True},
            {"name": names[2], "value": 18, "scene": "cup", "count": 18}, {"name": names[3], "value": 4, "scene": "grip", "cut": True}]),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "body")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_comic_media(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    import texture_kit as kit  # noqa: PLC0415

    p = _palette(style)
    ink, paper, hot = p["text"], p["bg"], p["accent"]
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    first, second, third = ([(64, 144), (380, 144), (340, 480), (64, 480)], [(396, 144), (860, 144), (860, 480), (356, 480)], [(1000, 144), (1216, 144), (1216, 480), (1000, 480)])
    lines = kit.speed_lines(640, 400, 130, 90, second, 64, random.Random(5), 0.016)
    scene = [(kit.polygon(first) + kit.polygon(third), ink, ink, kit.FRAME), *kit.prop("clock", 205, 402, 180, ink, paper, hot, share=0.3), (kit.polygon(second), hot, ink, kit.FRAME), (lines, ink, "", 0.0),
             *kit.prop("point", 618, 378, 230, ink, paper), *kit.prop("button", 640, 462, 62, ink, paper), *kit.prop("envelope", 1108, 366, 100, ink, paper)]
    parts = [
        _comic_headline(style, sample.content_heading),
        _group("panels-diagram", (60, 140, 1160, 344), _comic_shapes(scene)),
        _group("points", (60, 508, 1160, 172), _text_lines(64, 550, 26, ink, points, line_step=50, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _stitch_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 44, 1160, 84), _text(64, 102, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_stitch_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    from types import SimpleNamespace  # noqa: PLC0415

    import texture_kit as kit  # noqa: PLC0415

    p, rnd = _palette(style), random.Random(5)
    ink, linen, hot = p["text"], p["bg"], p["accent"]
    size, most = next(((z, n) for z, n in ((104, 2), (84, 3), (66, 4)) if len(_wrap_text(sample.title, 590, z, max_lines=9)) <= n), (50, 5))
    title = _wrap_text(sample.title, 590, size, max_lines=most)
    step = round(size * 1.26)
    subtitle = _wrap_text(sample.subtitle, 560, 26, max_lines=2)
    under = 60 + round(size * 1.05) + step * (len(title) - 1) + 78
    sheet = SimpleNamespace(parts=[])
    cloth = [(724, 0), (1280, 0), (1280, 720), (716, 720), (722, 360)]
    kit.sew(sheet, kit.knit(cloth, 30, lambda x, y: 780 < x < 1246 and 134 < y < 590), kit._blend(ink, linen, 0.13), 5)
    knitted = sheet.parts[:]
    sheet.parts.clear()
    kit.sew(sheet, kit.whip(820, 172, 388, 380, 12), linen, 4)
    kit.sew(sheet, kit.crosses([(834 + (i + 0.5) * 36, 183 + (r + 0.5) * 36) for r in range(10) for i in range(10)], 36, rnd), hot, 9)
    walk = kit.running(kit.spline((818, 520), (700, 600), (540, 640), (390, 606), (250, 640)), 30, 16)
    kit.sew(sheet, walk, linen, 13)
    kit.sew(sheet, walk, hot, 7)
    kit.sew(sheet, kit._trace(kit.spline((250, 640), (222, 648), (196, 640), steps=8)), hot, 5)
    draw = [
        f'<path d="{kit.polygon(cloth)}" fill="{ink}"/>', *knitted,
        f'<path d="{kit.polygon([(822, 170), (1208, 174), (1206, 553), (819, 550)])}" fill="{linen}"/>', *sheet.parts,
        f'<path d="{kit.needle(192, 640, 172, 110)}" fill="{ink}"/>',
    ]
    parts = [
        _group("scene", (0, 0, 1280, 720), "\n".join("  " + d for d in draw), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 40, 650, under - 80), _text_lines(64, 60 + round(size * 1.05), size, ink, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, under - 34, 620, 92), _text_lines(66, under, 26, ink, subtitle, line_step=40, weight=400, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_stitch_data(style: dict[str, Any], sample: SampleContent) -> str:
    english = _is_english(sample.language)
    names = ("Spring", "Summer", "Autumn", "Winter") if english else ("春天", "夏天", "秋天", "冬天")
    note = "One cross is one repair. Sample figures for style comparison only" if english else "一个叉是修一次；示例数据，仅用于比较风格"
    parts = [
        _stitch_headline(style, sample.points[0] or sample.content_heading),
        _ink_material(style, material="patches", id="patches-diagram", box=[64, 146, 1152, 510], unit="" if english else "次", focus=names[3], name_size=26, items=[
            {"name": name, "value": value} for name, value in zip(names, (12, 18, 27, 63))]),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, _palette(style)["text"], note, weight=400, font_family=_role_font_stack(style, "body")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_stitch_media(style: dict[str, Any], sample: SampleContent) -> str:
    points = [_one_line(text, 1140, 26) for text in sample.points if text][:3]
    parts = [
        _stitch_headline(style, sample.content_heading),
        _ink_material(style, material="darn", id="darn-diagram", box=[0, 144, 1280, 340], share=0.34, strung=0.62),
        _group("points", (60, 508, 1160, 172), _text_lines(64, 550, 26, _palette(style)["text"], points, line_step=50, weight=400, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _botanic_plant(style: dict[str, Any]) -> Any:
    """Colours of a plate plus a way to turn ``texture_kit`` shapes into markup."""
    from types import SimpleNamespace  # noqa: PLC0415

    import chart_kit  # noqa: PLC0415
    import texture_kit as kit  # noqa: PLC0415 - only this style draws with it

    p, greens = _palette(style), kit.Greens.of(chart_kit.build_theme(style))

    def mark(shapes: Sequence[tuple[str, str, str, float]]) -> str:
        sheet = SimpleNamespace(parts=[])
        kit.put(sheet, shapes)
        return "\n".join("  " + part for part in sheet.parts)

    def sprig(points: list[tuple[float, float]], thick: float, thin: float, leaves: list[tuple[float, int, float, float]], fruit: Sequence[tuple[float, float, float]] = (), pale: Sequence[int] = ()) -> str:
        """One branch. Leaves are (place, side, length, angle to the branch); the ones listed in ``pale`` sit behind it."""
        stem, back, front, ripe = kit.Stem(points), kit.Foliage(), kit.Foliage(), kit.Fruit()
        for i, (t, side, long, lean) in enumerate(leaves):
            x, y, turn = stem.at(t)
            (back if i in pale else front).add(x, y, turn + side * lean, long, side * -0.3, 1.0, 0.12, side * 0.18)
        for t, long, lean in fruit:
            x, y, _turn = stem.at(t)
            ripe.add(x, y, long, lean)
        wood = stem.shape(thick, thin, [t for t, *_rest in leaves])
        g = greens
        return mark([*back.shapes(g.back, g.back_dark, g.back_vein, g.stem, p["text"], 1.4), (wood, g.stem, p["text"], 3.2), (wood, g.stem, "", 0.0),
                     *front.shapes(g.light, g.dark, g.vein, g.stem, p["text"], 1.7), *ripe.shapes(p["accent"], g.stem, p["text"], p["bg"], 2.0)])

    def roots(x: float, y: float, reach: float, depth: float, thick: float) -> str:
        import random  # noqa: PLC0415

        bodies, hairs = kit.roots(x, y, reach, depth, thick, random.Random(8))
        return mark([(hairs, "", greens.root, 1.6), (bodies, greens.root, p["text"], 2.6), (bodies, greens.root, "", 0.0)])

    return SimpleNamespace(sprig=sprig, roots=roots)


def _botanic_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 42, 1160, 80), _text(64, 100, 46, _palette(style)["text"], _one_line(text, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_botanic_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    for size, most in ((106, 2), (84, 3), (66, 4), (54, 6)):
        title = _wrap_text(sample.title, 580, size, max_lines=9)
        if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 580, size, max_lines=most)
    step = round(size * 1.26)
    subtitle = _wrap_text(sample.subtitle, 520, 28, max_lines=3)
    plant = _botanic_plant(style).sprig(
        [(1000, 760), (978, 600), (1000, 440), (962, 286), (970, 150)], 30, 9,
        [(0.24, 1, 260, 1.05), (0.31, -1, 290, 1.1), (0.47, 1, 240, 1.0), (0.6, -1, 270, 1.02), (0.76, 1, 216, 0.95), (0.86, -1, 190, 0.9), (1.0, 1, 128, 0.12), (0.4, -1, 220, 0.8), (0.68, 1, 210, 0.75)],
        [(0.58, 236, 0.5)], pale=(7, 8))
    parts = [
        _group("back-plant", (660, 0, 610, 720), plant, extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 60, 610, 440), _text_lines(60, 84 + round(size * 0.92), size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, 520, 560, 150), _text_lines(64, 566, 28, p["text"], subtitle, line_step=44, weight=400, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_botanic_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Year 1", "Year 2", "Year 3", "Year 4") if english else ("第一年", "第二年", "第三年", "第四年")
    note = "One leaf is one customer; withered leaves did not come back. Sample figures for style comparison only" if english else "一片叶是一位客人，枯叶是没再来的；示例数据，仅用于比较风格"
    parts = [
        _botanic_headline(style, sample.points[0] or sample.content_heading),
        _ink_material(style, material="leaves", id="branch-diagram", box=[44, 140, 1192, 512], fruit=True, seed=3, items=[
            {"name": name, "label": f"{green} in, {dry} out" if english else f"留 {green} 走 {dry}", "green": green, "withered": dry} for name, green, dry in zip(names, (4, 7, 11, 16), (3, 2, 2, 1))]),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_botanic_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    points = [_one_line(text, 1140, 28) for text in sample.points if text][:3]
    plant = _botanic_plant(style)
    ground = f'  <path d="M64 266L212 266M232 266L380 266" fill="none" stroke="{p["text"]}" stroke-width="2.2"/>'
    scene = [
        plant.roots(222, 266, 150, 226, 18), plant.sprig([(222, 270), (219, 240), (223, 214)], 13, 9, [(1.0, 1, 82, 0.85), (1.0, -1, 80, 0.85)]), ground,
        plant.sprig([(640, 490), (632, 400), (646, 310), (638, 226)], 20, 8, [(0.22, 1, 168, 1.05), (0.36, -1, 176, 1.08), (0.62, 1, 144, 0.95), (0.74, -1, 138, 0.92), (1.0, 1, 90, 0.1)]),
        plant.sprig([(952, 490), (960, 390), (996, 296), (1066, 226), (1130, 206)], 20, 7, [(0.2, -1, 128, 1.05), (0.44, -1, 140, 1.0), (0.68, -1, 100, 1.0), (1.0, 1, 100, 0.1)], [(0.5, 164, 0.2), (0.74, 152, 0.12), (0.95, 132, 0.06)]),
    ]
    parts = [
        _botanic_headline(style, sample.content_heading),
        _group("growth-diagram", (60, 126, 1180, 376), "\n".join(scene)),
        _group("points", (60, 516, 1160, 172), _text_lines(64, 560, 28, p["text"], points, line_step=50, weight=400, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _hanzi_marks(shape: Any, color: str) -> str:
    import glyph_shapes as g  # noqa: PLC0415 - only this style draws with it

    return "\n".join(f'  <path d="{d}" fill="{color}"/>' for d in g.paths(g.crop(shape, (0, 0, 1280, 720))))


def _hanzi_seen(stroke: Any) -> float:
    """How much of the box of a stroke is on the page."""
    import glyph_shapes as g  # noqa: PLC0415

    x, y, w, h = g.extent([stroke])
    return max(0.0, min(x + w, 1280) - max(x, 0)) * max(0.0, min(y + h, 720) - max(y, 0)) / (w * h)


def _hanzi_giant(text: str, blocks: Iterable[tuple[Any, float, float]]) -> Iterable[tuple[str, Any, Any, tuple[float, float]]]:
    """The character of a text, from large to small, and a seat in its empty room for every block that fits."""
    import glyph_shapes as g  # noqa: PLC0415

    char = g.choose(text) or "。"
    wide = g.ratio(char)
    window = (56.0, 48.0, 1168.0, 624.0)
    places = [(1290.0, 635.0, 145.0), (1100.0, 860.0, 380.0), (960.0, 960.0, 400.0)]
    shapes = [g.place(g.strokes(char, 14), cx - high * wide / 2, cy - high / 2, high) for high, cx, cy in places if high * wide <= 1500]
    side = min(860.0, 760 / wide)
    shapes.append(g.place(g.strokes(char, 14), 690.0, 400 - side / 2, side))  # everything left of 690 is free
    shapes = [shape for shape in shapes if all(_hanzi_seen(stroke) >= 0.45 for stroke in shape)]
    shapes.append(g.place(g.strokes(char, 14), 690.0, 14.0, min(692.0, 760 / wide)))  # top and bottom stay whole, or it is another character
    rooms = [(shape, g.Room(g.crop(shape, (0, 0, 1280, 720)), window)) for shape in shapes]
    for block, across, down in blocks:
        for shape, room in rooms:
            if seat := room.seat(across, down):
                yield char, shape, block, seat


def _flagship_hanzi_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import glyph_shapes as g  # noqa: PLC0415

    p = _palette(style)

    def blocks() -> Iterable[tuple[Any, float, float]]:
        """Title sizes from large to small; each one as few lines as its width allows."""
        for size, most in ((120, 2), (104, 2), (84, 3), (68, 4), (56, 5), (48, 8)):
            for width in (560, 460, 380, 300):
                lines = _wrap_text(sample.title, width, size, max_lines=9)
                if len(lines) <= most and (len(lines) == 1 or len(lines[-1]) > 1):
                    across = max(_text_width(line, size) for line in lines) + 8
                    yield (size, lines), across, size * 0.1 + size * 1.22 * len(lines)

    window, best = (56.0, 48.0, 1168.0, 624.0), None
    for char, shape, (size, lines), (x, y) in _hanzi_giant(sample.title, blocks()):
        across, down = max(_text_width(line, size) for line in lines) + 8, size * 0.1 + size * 1.22 * len(lines)
        taken = (((x - 24, y - 24), (x + across + 24, y - 24), (x + across + 24, y + down + 24), (x - 24, y + down + 24)),)
        room = g.Room([*g.crop(shape, (0, 0, 1280, 720)), taken], window)
        for width, most in ((400, 2), (640, 1), (300, 3)):
            subtitle = _wrap_text(sample.subtitle, width, 28, max_lines=9)
            wide, tall = max(_text_width(line, 28) for line in subtitle) + 8, 42 * len(subtitle) + 8
            under = (x, y + down + 24)  # below the title and in line with it, if the strokes leave that free
            clear = under[1] + tall <= 680 and not g.Room(g.crop(shape, (0, 0, 1280, 720)), (x, under[1], wide + 24, tall)).sum[-1][-1]
            if len(subtitle) <= most and (seat := under if clear else room.seat(wide, tall, near=(56, 672))):
                best = (char, shape, size, lines, (x, y), (across, down), subtitle, seat, (wide, tall))
                break
        if best:
            break
    if best is None:
        raise StyleSampleError("封面放不下标题和副题：请缩短标题")
    char, shape, size, lines, (x, y), (across, down), subtitle, seat, (wide, tall) = best
    words = _text_lines(x, y + size, size, p["text"], lines, line_step=round(size * 1.22), weight=900, font_family=_role_font_stack(style, "display"))
    letter = char if char in sample.title else char.lower()
    words = re.sub(rf"(>[^<]*?){re.escape(letter)}", rf'\g<1><tspan fill="{p["accent"]}">{letter}</tspan>', words, count=1)  # which one has been enlarged
    parts = [
        _group("back-glyph", (0, 0, 1280, 720), _hanzi_marks(shape, p["text"]), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (x - 4, y - 4, across + 8, down + 12), words),
        _group("subtitle", (seat[0] - 4, seat[1], wide + 8, tall), _text_lines(seat[0], seat[1] + 32, 28, p["text"], subtitle, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_hanzi_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    note = "One character is one person; sample figures" if _is_english(sample.language) else "一个“人”字是一个人；示例数据，仅用于比较风格"
    parts = [
        _ink_material(style, material="glyph_count", id="people-diagram", box=[40, 20, 1200, 560], char="人", value=64, shape="64", lit=1, legend=False),
        _group("headline", (52, 590, 1176, 74), _text(56, 646, 50, p["text"], _one_line(sample.points[0] or sample.content_heading, 1140, 50), weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (52, 668, 1176, 34), _text(56, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_hanzi_media(style: dict[str, Any], sample: SampleContent) -> str:
    """The quiet page: colours turned round, one character on the right, words at the bottom left."""
    import glyph_shapes as g  # noqa: PLC0415

    p = _palette(style)
    shape = g.strokes(g.choose(sample.content_heading) or g.choose(sample.title) or "。", 14)
    _left, _top, wide, high = g.extent(shape)
    tall = min(860.0, 760 * high / wide)
    points = [_one_line(text, 600, 26) for text in sample.points if text][:3]
    heading = _wrap_text(sample.content_heading, 600, 50, max_lines=2)
    top = 664 - 46 * len(points) - 24 - 64 * len(heading)
    ground = f'  <rect x="0" y="0" width="1280" height="720" fill="{p["text"]}"/>\n'
    parts = [
        _group("back-glyph", (0, 0, 1280, 720), ground + _hanzi_marks(g.place(shape, 720, 400 - tall / 2, tall), p["bg"]), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, top - 4, 624, 64 * len(heading) + 16), _text_lines(56, top + 50, 50, p["bg"], heading, line_step=64, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("points", (52, 664 - 46 * len(points) + 4, 624, 46 * len(points) + 4), _text_lines(56, 664 - 46 * len(points) + 34, 26, p["bg"], points, line_step=46, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _colossus_solid(style: dict[str, Any], tones: Sequence[Any], dx: float = 0.0, dy: float = 0.0) -> str:
    """One big body in its three flat tones, cut at the page edge."""
    import chart_kit  # noqa: PLC0415
    import slice_shapes as solid  # noqa: PLC0415
    import texture_kit  # noqa: PLC0415 - only this style draws with it

    theme = chart_kit.build_theme(style)
    seen = [solid.on_page(solid.shift(tone, dx, dy)) for tone in tones]
    return "\n".join(f'  <path d="{texture_kit.polygon(shape)}" fill="{color}"/>' for shape, color in zip(seen, (theme.context_line, theme.context, theme.context_ramp[0])) if shape)


def _colossus_ink(style: dict[str, Any]) -> str:
    import chart_kit  # noqa: PLC0415

    return chart_kit.build_theme(style).context_ramp[3]


def _colossus_headline(style: dict[str, Any], text: str) -> str:
    return _group("headline", (60, 600, 1160, 64), _text(64, 650, 46, _palette(style)["text"], _one_line(text, 1150, 46), weight=900, font_family=_role_font_stack(style, "heading")))


def _flagship_colossus_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import slice_shapes as solid  # noqa: PLC0415

    for size, most in ((168, 1), (128, 2), (100, 3), (80, 4), (64, 6)):
        title = _wrap_text(sample.title, 850, size, max_lines=9)
        if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 850, size, max_lines=most)
    ink, step = _colossus_ink(style), round(size * 1.18)
    subtitle = _wrap_text(sample.subtitle, 800, 28, max_lines=2)
    top = 330 - (step * (len(title) - 1) + size) / 2
    below = top + size * 1.12 + step * (len(title) - 1)
    body = solid.rotate(solid.pebble(760, 390, 720, 440, 2.5), -9, (760, 390))
    shine = solid.on_page(solid.egg(420, 92, 96, 17, -20, 0))
    parts = [
        _group("back-body", (0, 0, 1280, 720), _colossus_solid(style, solid.tones(body, 1.5)) + f'\n  <path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in shine)}Z" fill="#FFFFFF"/>', extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (296, top - size * 0.12, 900, below - top + size * 0.12), _text_lines(300, top + size * 0.88, size, ink, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (296, below + 8, 860, 34 + 44 * len(subtitle)), _text_lines(304, below + 46, 28, ink, subtitle, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_colossus_data(style: dict[str, Any], sample: SampleContent) -> str:
    english = _is_english(sample.language)
    note = "The inside takes 27% of the area. Sample figures for style comparison only" if english else "里面那块占整个面积的 27%；示例数据，仅用于比较风格"
    parts = [
        _ink_material(style, material="core", id="inside-diagram", box=[40, 20, 1200, 560], body="pebble", share=0.27, size=150,
                      inner={"label": "27%", "name": "this one" if english else "这一块"}, rest={"label": "73%", "name": "the rest" if english else "其余"}),
        _colossus_headline(style, sample.points[0] or sample.content_heading),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, _palette(style)["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_colossus_media(style: dict[str, Any], sample: SampleContent) -> str:
    import slice_shapes as solid  # noqa: PLC0415

    ink = _colossus_ink(style)
    body = solid.pebble(626, 306, 640, 266, 2.7)
    at = [424.0, 828.0]
    layers = [solid.pieces(tone, at) for tone in solid.tones(body, 0.8)]
    parts = []
    for i, (left, room, text) in enumerate(zip((72, 474, 880), (330, 330, 300), (*[t for t in sample.points if t][:3], "", "", ""))):
        dx, dy = i * 14.0, (-24.0, 24.0, -24.0)[i]
        lines = _wrap_text(text, room, 30, max_lines=4)
        words = _text_lines(left, 306 + dy - 21 * (len(lines) - 1), 30, ink, lines, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))
        box = [(0, 0, 424, 590), (438, 0, 404, 596), (856, 0, 424, 590)][i]
        parts.append(_group(f"slice-{i + 1}", box, _colossus_solid(style, [layer[i] for layer in layers], dx, dy) + "\n" + words))
    parts.append(_colossus_headline(style, sample.content_heading))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _ribbon_run(style: dict[str, Any], points: Sequence[tuple[float, float]], width: float, sides: str) -> str:
    """A folded ribbon cut off at the edges of the page; ``sides`` is f(ront), b(ack), o(range) or d(ark orange) for each stretch."""
    from types import SimpleNamespace  # noqa: PLC0415

    import chart_kit  # noqa: PLC0415
    import ribbon_shapes  # noqa: PLC0415 - only this style draws with it
    import texture_kit  # noqa: PLC0415

    pairs = texture_kit._ribbon_colors(SimpleNamespace(theme=chart_kit.build_theme(style), accent=_palette(style)["accent"]))
    colors = dict(zip("fbod", (*pairs["plain"], *pairs["focus"])))
    shapes = [(ribbon_shapes.clip(shape), colors[side]) for shape, side in zip(ribbon_shapes.fold(points, width), sides)]
    return "\n".join(f'  <path d="{texture_kit.polygon(shape)}" fill="{color}"/>' for shape, color in shapes if len(shape) > 2)


def _flagship_ribbon_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    for size, most in ((120, 2), (100, 3), (78, 4), (62, 5)):
        title = _wrap_text(sample.title, 660, size, max_lines=9)
        if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 660, size, max_lines=most)
    step = round(size * 1.24)
    subtitle = _wrap_text(sample.subtitle, 690, 28, max_lines=2)
    top = 64 + (400 - step * len(title)) / 2
    parts = [
        _group("back-ribbon", (0, 0, 1240, 690), _ribbon_run(style, [(1160, -100), (1160, 230), (890, 230), (890, 600), (-100, 600)], 170, "bfbo"), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 56, 700, 420), _text_lines(60, top + size * 0.9, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, 540, 720, 120), _text_lines(60, 610 - 20 * (len(subtitle) - 1), 28, p["text"], subtitle, line_step=40, weight=900, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_ribbon_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Asleep", "Travel", "Work", "Phone", "Mine") if english else ("睡觉", "路上", "上班", "看手机", "自己")
    unit = "h" if english else "小时"
    note = "The ribbon is as long as the hours. Sample figures for style comparison only" if english else "带子多长就是多少小时；示例数据，仅用于比较风格"
    parts = [
        _ink_material(style, material="ribbon_length", id="day-diagram", box=[24, 36, 1232, 510], unit=unit, focus=names[4], size=32, items=[{"name": n, "value": v} for n, v in zip(names, (7, 2, 9, 4, 2))]),
        _group("headline", (60, 574, 1160, 78), _text(64, 630, 46, p["text"], _one_line(sample.points[0] or sample.content_heading, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (60, 668, 1160, 34), _text(64, 694, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ribbon_media(style: dict[str, Any], sample: SampleContent) -> str:
    p, body = _palette(style), _role_font_stack(style, "body")
    rows, turns = (230, 400, 570), (300, 520, 740)
    ribbon = _ribbon_run(style, [(-100, 230), (300, 230), (300, 400), (520, 400), (520, 570), (740, 570)], 120, "fbfbo")
    numbers = "\n".join(_text(x, y + 20, 56, color, str(i), weight=900, anchor="middle", font_family=_role_font_stack(style, "numeric")) for i, (x, y, color) in enumerate(((150, 230, "#FFFFFF"), (410, 400, "#FFFFFF"), (660, 570, p["text"])), 1))
    points = [text for text in sample.points if text][:3]
    words = "\n".join(_text_lines(x + 92, y + 2, 28, p["text"], _wrap_text(text, 1120 - x, 28, max_lines=2), line_step=40, weight=700, font_family=body) for x, y, text in zip(turns, rows, points))
    parts = [
        _group("headline", (60, 48, 1160, 80), _text(64, 106, 46, p["text"], _one_line(sample.content_heading, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("steps-diagram", (0, 160, 1230, 480), "\n".join((ribbon, numbers, words))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _linefield_page(style: dict[str, Any], sample: SampleContent, role: str, drawn: Any, words: str) -> str:
    """A field of lines across the whole page with the words in the paper it leaves open."""
    field = f'  <path d="{drawn.path()}" fill="{_palette(style)["text"]}"/>'
    return _svg_document(style, sample, role, _group("back-field", (0, 0, 1280, 720), field, extra_attrs='data-pptx-role="decoration"') + "\n" + words)


def _flagship_linefield_cover(style: dict[str, Any], sample: SampleContent) -> str:
    from field_shapes import Field, skyline, smooth  # noqa: PLC0415 - only this style draws with it

    ink = _palette(style)["text"]
    size, most = next(((z, n) for z, n in ((112, 2), (88, 3), (68, 4)) if len(_wrap_text(sample.title, 620, z, max_lines=9)) <= n), (54, 5))
    title = _wrap_text(sample.title, 620, size, max_lines=most)
    step = round(size * 1.24)
    under = 56 + round(size * 0.92) + step * (len(title) - 1) + 66
    count, foot, calm = 20, 712.0, 8.0  # calm: the distance of the lines where nothing happens
    peak = skyline("wave", -470, 1400, 1.0)
    crest = smooth(lambda x: max(0.0, peak(x) - 0.15) / 0.85 * (650 - count * calm), 0, 1280, 14)
    whole = smooth(crest, 0, 1280, 60)

    def bend(x: float, y: float) -> float:
        t = (foot - y) / calm / count
        return -t * (whole(x) * (1 - t) + crest(x) * t)

    drawn = Field([foot - calm * k for k in range(count + 1)], bend, lambda x, y: 3.6)
    words = [
        _group("headline", (560, 40, 660, under - 80), _text_lines(564, 56 + round(size * 0.92), size, ink, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (560, under - 34, 660, 84), _text_lines(566, under, 28, ink, _wrap_text(sample.subtitle, 640, 28, max_lines=2), line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _linefield_page(style, sample, "cover", drawn, "\n".join(words))


def _flagship_linefield_data(style: dict[str, Any], sample: SampleContent) -> str:
    ink, english = _palette(style)["text"], _is_english(sample.language)
    names = ("Spring", "Summer", "Autumn", "Winter") if english else ("春天", "夏天", "秋天", "冬天")
    note = "Hump height is the value; sample figures" if english else "拱起的高度就是数值；示例数据，仅用于比较风格"
    head = _wrap_text(sample.points[0] or sample.content_heading, 470, 48, max_lines=3)
    tall = 60 * len(head) + 44
    top = 330 - tall / 2
    values = (12, 18, 27, 63)
    drawn = _ink_material(style, material="ridges", id="ridges-diagram", box=[0, 0, 1280, 720], focus=names[3], lines=9, reach=300, wide=46, clear=[720, top, 480, tall], items=[
        {"name": name, "label": str(value), "value": value, "at": at} for name, value, at in zip(names, values, (0.3, 0.36, 0.31, 0.34))])
    words = _text_lines(724, top + 46, 48, ink, head, line_step=60, weight=900, font_family=_role_font_stack(style, "heading")) + "\n" + _text(726, top + tall - 6, 20, ink, note, weight=400, font_family=_role_font_stack(style, "caption"))
    return _svg_document(style, sample, "content", drawn.replace("</g>", words + "\n  </g>"))


def _flagship_linefield_media(style: dict[str, Any], sample: SampleContent) -> str:
    from field_shapes import Field, Gap, plateaus, rows, wave  # noqa: PLC0415

    ink = _palette(style)["text"]
    head = _wrap_text(sample.content_heading, 600, 48, max_lines=2)
    points = [_one_line(text, 600, 28) for text in sample.points if text][:3]
    tall = 60 * len(head) + 50 * len(points) + 10
    top = 360 - tall / 2
    swing = plateaus([(0, 260, 62), (640, 1280, 5)])
    drawn = Field(rows(46, -50, 770), lambda x, y: swing(x) * wave(x, (y + 50) / 18.2), lambda x, y: 2.2 + swing(x) * 0.045, [Gap(590, top, 626, tall, 34, (190, math.inf), (460, 460))])
    words = _group("headline", (586, top, 634, 60 * len(head)), _text_lines(590, top + 46, 48, ink, head, line_step=60, weight=900, font_family=_role_font_stack(style, "heading"))) + "\n" + _group(
        "points", (586, top + 60 * len(head) + 4, 634, 50 * len(points) + 6), _text_lines(592, top + 60 * len(head) + 44, 28, ink, points, line_step=50, weight=700, font_family=_role_font_stack(style, "body")))
    return _linefield_page(style, sample, "content", drawn, words)


def _ground_fill(style: dict[str, Any], shapes: Sequence[Any], side: str = "text") -> str:
    import texture_kit  # noqa: PLC0415

    return f'  <path d="{"".join(texture_kit.polygon(shape) for shape in shapes)}" fill="{_palette(style)[side]}"/>'


def _ground_pair(title: str) -> tuple[str, str] | None:
    """A title that falls into two short halves by itself: one for each palm. Words are never broken for it."""
    halves = [part.strip() for part in re.split(r"[，,：:｜|·]\s*|\s+|(?=还是)", title.strip()) if part.strip()]
    if len(halves) != 2 or any(len(_wrap_text(half, 330, 72, max_lines=2)) > 1 for half in halves):
        return None
    return halves[0], halves[1]


def _flagship_figureground_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import figure_shapes  # noqa: PLC0415

    p, display, body = _palette(style), _role_font_stack(style, "display"), _role_font_stack(style, "body")
    pair = _ground_pair(sample.title)
    shift = 0.0 if pair else 270.0
    picture = "\n".join((_ground_fill(style, [figure_shapes.hands(shift)]), _ground_fill(style, figure_shapes.nails(shift), "bg"), _ground_fill(style, [n for n in figure_shapes.nails(shift, "light") if max(x for x, _ in n) <= 1280])))
    parts = [_group("back-hands", (0, 0, 1280, 720), picture, extra_attrs='data-pptx-role="decoration"')]
    if pair:
        size = next((s for s in (124, 104, 90) if all(len(_wrap_text(half, 330, s, max_lines=2)) == 1 for half in pair)), 72)
        note = _wrap_text(sample.subtitle, 330, 28, max_lines=3)
        parts += [
            _group("headline-left", (60, 270, 350, 130), _text(64, 380, size, p["bg"], pair[0], weight=900, font_family=display)),
            _group("headline-right", (870, 270, 350, 130), _text(1216, 380, size, p["text"], pair[1], weight=900, anchor="end", font_family=display)),
            _group("subtitle", (60, 416, 350, 30 + 42 * len(note)), _text_lines(66, 448, 28, p["bg"], note, line_step=42, weight=700, font_family=body)),
        ]
        return _svg_document(style, sample, "cover", "\n".join(parts))
    for size, most in ((116, 2), (96, 3), (78, 4), (64, 5)):
        title = _wrap_text(sample.title, 590, size, max_lines=9)
        if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 590, size, max_lines=most)
    step, note = round(size * 1.24), _wrap_text(sample.subtitle, 590, 28, max_lines=2)
    top = 176 + max(0, (400 - step * len(title)) / 2)
    below = top + step * len(title) + 14
    parts += [
        _group("headline", (60, top, 610, step * len(title) + 6), _text_lines(64, top + size * 0.92, size, p["bg"], title, line_step=step, weight=900, font_family=display)),
        _group("subtitle", (60, below, 610, 16 + 42 * len(note)), _text_lines(66, below + 32, 28, p["bg"], note, line_step=42, weight=700, font_family=body)),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_figureground_data(style: dict[str, Any], sample: SampleContent) -> str:
    import figure_shapes  # noqa: PLC0415

    p, english = _palette(style), _is_english(sample.language)
    cut = figure_shapes.divide("cup", (0, 0, 1280, 720), 0.62)
    left = cut.light_room[0]
    names = ("after dark", "by day") if english else ("晚上", "白天")
    note = "The light side is 38% of the page. Sample figures only" if english else "浅色占整页 38%；示例数据，仅用于比较风格"
    number, body = _role_font_stack(style, "numeric"), _role_font_stack(style, "body")
    title = _wrap_text(sample.points[0] or sample.content_heading, 470, 44, max_lines=3)
    parts = [
        _group("back-cup", (0, 0, 1280, 720), _ground_fill(style, [cut.dark]) + "\n" + _ground_fill(style, cut.light, "bg"), extra_attrs='data-pptx-role="decoration"'),
        _group("metric", (56, 56, 440, 240), "\n".join((_text(60, 206, 180, p["bg"], "62%", weight=900, font_family=number), _text(66, 258, 30, p["bg"], names[0], weight=700, font_family=body)))),
        _group("day", (left + 130, 290, 340, 180), "\n".join((_text(left + 140, 400, 120, p["text"], "38%", weight=900, font_family=number), _text(left + 146, 450, 30, p["text"], names[1], weight=700, font_family=body)))),
        _group("headline", (60, 632 - 58 * len(title), 490, 10 + 58 * len(title)), _text_lines(64, 676 - 58 * len(title), 44, p["bg"], title, line_step=58, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (60, 668, 520, 34), _text(64, 692, 20, p["bg"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_figureground_media(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    third, tops = 1280 / 3, (530, 380, 230)
    stairs = [(0, 720), *((x, y) for i, y in enumerate(tops) for x in (i * third, (i + 1) * third)), (1280, 720)]
    parts = [
        _group("back-stairs", (0, 0, 1280, 720), _ground_fill(style, [stairs]), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (60, 60, 1160, 90), _text(64, 124, 56, p["text"], _one_line(sample.content_heading, 1140, 56), weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, text in enumerate([text for text in sample.points if text][:3]):
        left = i * third + (64 if not i else 40)
        lines = _wrap_text(text, 326, 28, max_lines=4 if i else 3)
        parts.append(_group(f"step-{i + 1}", (left - 4, tops[i] + 26, 340, 14 + 40 * len(lines)), _text_lines(left, tops[i] + 58, 28, p["bg"], lines, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _sunlit(style: dict[str, Any], thing: str, shadow: str, foot: tuple[float, float], tall: float, size: float) -> str:
    """A small thing and the shadow of something else, on the one sun of the page."""
    import shadow_shapes  # noqa: PLC0415 - only this style draws with it
    import texture_kit  # noqa: PLC0415

    p = _palette(style)
    line = texture_kit._blend(p["bg"], p["text"], 0.35)
    tones = {"light": p["surface"], "side": texture_kit._blend(p["surface"], line, 0.3), "line": line}
    shape = shadow_shapes.outline(shadow)
    reach = shadow_shapes.box_of(shape)[3] * tall
    drawn = [(p["text"], shadow_shapes.cast(shape, foot, tall), f' data-sun="{shadow_shapes.ray(foot, reach)}"')]
    drawn += [(tones[tone], part, "") for tone, part in shadow_shapes.stand(thing, (foot[0], foot[1] + 4), size)]
    return "\n".join(f'<path d="{shadow_shapes.path(part)}" fill="{color}" fill-rule="evenodd"{mark}/>' for color, part, mark in drawn)


def _flagship_longshadow_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    for size, most in ((128, 1), (106, 2), (78, 3), (58, 4), (48, 5)):
        title = _wrap_text(sample.title, 900, size, max_lines=9)
        if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 900, size, max_lines=most)
    step = round(size * 1.16)
    subtitle = _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    top = 60 + (252 - step * len(title)) / 2  # the widest part of the crown
    parts = [
        _group("back-shadow", (0, 0, 1250, 700), _sunlit(style, "seedling", "tree", (330, 690), 6.7, 1.3), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (236, 40, 930, 300), _text_lines(700, top + size * 0.9, size, p["surface"], title, line_step=step, weight=400, anchor="middle", font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (600, 540, 640, 130), _text_lines(1216, 640 - 42 * (len(subtitle) - 1), 28, p["text"], subtitle, line_step=42, weight=700, anchor="end", font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_longshadow_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Year 1", "Year 3", "Year 8") if english else ("第 1 年", "第 3 年", "第 8 年")
    note = "One floor of shadow is one unit. Sample figures for style comparison only" if english else "影子一层是 1 份；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 440, 52, max_lines=3)
    parts = [
        _ink_material(style, material="shadows", id="growth-diagram", box=[64, 60, 770, 590], thing="coins", form="tower", focus=names[2], size=44, wide=150, items=[{"name": name, "value": v, "label": str(v)} for name, v in zip(names, (1, 3, 8))]),
        _group("headline", (838, 330, 440, 250), _text_lines(846, 560 - 68 * (len(title) - 1), 52, p["text"], title, line_step=68, weight=400, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_longshadow_media(style: dict[str, Any], sample: SampleContent) -> str:
    p, body = _palette(style), _role_font_stack(style, "body")
    english = _is_english(sample.language)
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    note = "Stretches are equal here; in use they follow the values" if english else "这里三段一样长；正式使用时按数值画"
    last = len(points) - 1
    stretches = [{"name": str(i + 1), "value": 1, "label": str(i + 1)} for i in range(len(points))]
    pencil = _ink_material(style, material="gnomon", id="steps-diagram", box=[64, 170, 1152, 330], thing="pencil", focus=str(last + 1), size=64, thick=150, items=stretches)
    starts = [146 + (1216 - 146) * i / len(points) for i in range(len(points))]
    wide = (1216 - 146) / len(points) - 28
    words = "\n".join(_text_lines(x + 6, 500, 28, p["text"], _wrap_text(text, wide, 28, max_lines=3), line_step=40, weight=700, font_family=body) for x, text in zip(starts, points))
    parts = [
        _group("headline", (400, 60, 830, 100), _text(1216, 128, 60, p["text"], _one_line(sample.content_heading, 800, 60), weight=400, anchor="end", font_family=_role_font_stack(style, "heading"))),
        pencil,
        _group("words", (140, 502, 1090, 130), words.replace('y="500"', 'y="536"')),
        _group("footer", (60, 668, 1160, 34), _text(64, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _shrinking_rows(title: str, width: float, height: float) -> list[tuple[str, float]]:
    """The title in one to four rows that all fill the width: the fewer words, the larger the row, largest first."""
    from itertools import combinations  # noqa: PLC0415

    import texture_kit  # noqa: PLC0415 - measures the heavy weight

    tokens = _WORD_TOKEN_RE.findall(re.sub(r"\s+", " ", title).strip())
    spots = [i for i in range(1, len(tokens)) if not tokens[i].isspace() and tokens[i] not in _NO_LINE_START_PUNCT]
    best: tuple[float, list[tuple[str, float]]] | None = None
    for count in range(4):
        for cut in combinations(spots[:40], count):
            rows = ["".join(tokens[a:b]).strip() for a, b in zip((0, *cut), (*cut, len(tokens)))]
            sizes = [min(320.0, width / texture_kit._heavy_width(row)) for row in rows]
            tall = sum(sizes) * 0.98 + 14 * count
            if tall > height or any(b > a / 1.12 for a, b in zip(sizes, sizes[1:])):
                continue
            smooth = sum(tokens[i - 1] in "，：、。的了是和与" or tokens[i - 1].isspace() for i in cut)
            score = tall + 40 * smooth - 60 * (count - smooth) - (400 if sizes[-1] < 52 else 0)
            if best is None or score > best[0]:
                best = score, list(zip(rows, sizes))
    return best[1] if best else [(title, min(320.0, width / texture_kit._heavy_width(title)))]


def _flagship_typescale_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p, y = _palette(style), 0.0
    rows, words = _shrinking_rows(sample.title, 1160, 520), []
    for i, (text, size) in enumerate(rows):
        y += size * 0.85 if not i else size * 0.88 + 14
        color = p["accent"] if i == len(rows) - 1 else p["text"]
        words.append(_text(56, y, int(size), color, text, weight=900, font_family=_role_font_stack(style, "display")))
        y += size * 0.1
    subtitle = _wrap_text(sample.subtitle, 1100, 30, max_lines=2)
    parts = [
        _group("headline", (0, 0, 1280, 580), "\n".join(words)),
        _group("subtitle", (56, 590, 1168, 100), _text_lines(60, 656 - 42 * (len(subtitle) - 1), 30, p["text"], subtitle, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_typescale_data(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    english = _is_english(sample.language)
    names = ("Lead", "Product", "Design", "Test", "Intern") if english else ("组长", "产品", "设计", "测试", "实习生")
    note = "Font size is minutes spoken. Sample figures for style comparison only" if english else "字号就是发言的分钟数；示例数据，仅用于比较风格"
    items: list[dict[str, Any]] = [{"name": n, "value": v, "label": str(v)} for n, v in zip(names, (28, 12, 8, 6, 4))]
    items[0]["label"] = "28 min" if english else "28 分钟"
    parts = [
        _ink_material(style, material="size_words", id="share-diagram", box=[46, 110, 1184, 464] if english else [46, 24, 1184, 550], way="lead", focus=names[4], size=32, gap=20, items=items),
        _group("headline", (56, 580, 1168, 78), _text(60, 636, 46, p["text"], _one_line(sample.points[0] or sample.content_heading, 1140, 46), weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (56, 668, 1168, 34), _text(60, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_typescale_media(style: dict[str, Any], sample: SampleContent) -> str:
    """Three figures step down the page; what matters first is largest."""
    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3]
    words = []
    for i, (text, x, y, size) in enumerate(zip(points, (52, 330, 540), (306, 480, 590), (360, 240, 150)), 1):
        words.append(_text(x, y, size, p["text"], str(i), weight=900, font_family=_role_font_stack(style, "numeric")))
        left = x + size * 0.72
        lines = _wrap_text(text, 1190 - left, 30, max_lines=2)
        words.append(_text_lines(left, y - size * 0.36 - 20 * (len(lines) - 1) + 10, 30, p["text"], lines, line_step=42, weight=700, font_family=body))
    heading = _one_line(sample.content_heading, 1140, 46)
    parts = [
        _group("steps-diagram", (0, 0, 1280, 612), "\n".join(words)),
        _group("headline", (56, 616, 1168, 78), _text(60, 672, 46, p["accent"], heading, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _modular_blocks(style: dict[str, Any], rows: Sequence[str], marks: Sequence[str], x: float, y: float, cell: float) -> str:
    """Blocks on the page's grid as one path for each colour; ``b`` is the paper-white, ``f`` the accent."""
    import chart_kit  # noqa: PLC0415
    import grid_shapes  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    colors = {"a": chart_kit.build_theme(style).context, "b": p["text"], "f": p["accent"]}
    return "\n".join(f'  <path d="{d}" fill="{colors[mark]}"/>' for mark, d in grid_shapes.paths(grid_shapes.read(rows, marks), x, y, cell).items())


def _flagship_modular_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import chart_kit  # noqa: PLC0415
    import grid_shapes  # noqa: PLC0415

    p, cell = _palette(style), 144
    display = _role_font_stack(style, "display")
    # a figure that fits any subject: one gap in a finished wall, and the block that is about to fill it
    figure = _modular_blocks(style, ["······◜■◝", "······■■■", "······■■·", "······■◞·", "······■··"], ["······aaa", "······aba", "······aa·", "······bb·", "······b··"], -8, 0, cell)
    figure += "\n" + _modular_blocks(style, ["◤"], ["f"], -8 + 8 * cell, 2 * cell, cell)
    dark, light = grid_shapes.eye(-8 + 7.5 * cell, 1.5 * cell, cell)
    figure += f'\n  <path d="{dark}" fill="{p["bg"]}"/>\n  <path d="{light}" fill="{p["text"]}"/>'
    if 2 <= len(sample.title) <= 5 and all(_is_cjk(c) for c in sample.title):  # a short title: one character, one block
        size, count = 116, len(sample.title)
        ground = "\n".join("  " + grid_shapes.tile(6 - count + i, 2, -8, 0, cell, chart_kit.build_theme(style).context) for i in range(count))
        left = -8 + (6 - count) * cell
        words = ground + "\n" + _text(left + 14, 2 * cell + 114, size, p["bg"], sample.title, weight=900, letter_spacing=cell - size, font_family=display)
        head, under, start = (left, 2 * cell, count * cell, cell), 3 * cell + 62, left + 4
    else:
        for size, most in ((112, 2), (88, 3), (72, 4), (58, 5)):
            title = _wrap_text(sample.title, 740, size, max_lines=9)
            if len(title) <= most and (len(title) == 1 or len(title[-1]) > 1):
                break
        else:
            title = _wrap_text(sample.title, 740, size, max_lines=most)
        step = round(size * 1.24)
        top = (720 - step * len(title) - 90) / 2
        words = _text_lines(64, top + size * 0.92, size, p["text"], title, line_step=step, weight=900, font_family=display)
        head, under, start = (60, top - 8, 760, step * len(title) + 12), top + step * len(title) + 56, 64
    subtitle = _wrap_text(sample.subtitle, 840 - start, 28, max_lines=2)
    parts = [
        _group("back-figure", (848, 0, 432, 720), figure, extra_attrs='data-pptx-role="decoration"'),
        _group("headline", head, words),
        _group("subtitle", (start - 4, under - 30, 844 - start, 40 * len(subtitle) + 4), _text_lines(start, under, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_modular_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Spring", "Summer", "Autumn") if english else ("春天", "夏天", "秋天")
    note = "One cell is one; sample figures" if english else "一格就是 1；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 390, 48, max_lines=5)
    parts = [
        _ink_material(style, material="tiles", id="tiles-diagram", box=[480, 40, 736, 640], focus=names[2], legend=False, items=[{"name": n, "value": v} for n, v in zip(names, (4, 7, 12))]),
        _group("headline", (60, 70, 400, 62 * len(title) + 10), _text_lines(64, 118, 48, p["text"], title, line_step=62, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (60, 668, 400, 34), _text(64, 692, 20, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_modular_media(style: dict[str, Any], sample: SampleContent) -> str:
    p, cell = _palette(style), 144
    points = [text for text in sample.points if text][:3]
    stairs = _modular_blocks(style, ["■··", "■■·", "■■◤"][: len(points)], ["a··", "aa·", "aaf"][: len(points)], -8 + cell * 0, 288, cell)
    body = _role_font_stack(style, "body")
    words = "\n".join(
        _text_lines(cell * (i + 1) + 24, 288 + cell * i + (82 if len(lines) == 1 else 62), 28, p["text"], lines, line_step=40, weight=700, font_family=body)
        for i, lines in enumerate(_wrap_text(text, 1180 - cell * (i + 1), 28, max_lines=2) for i, text in enumerate(points)))
    title = _wrap_text(sample.content_heading, 1140, 72, max_lines=2)
    if len(title) > 1:
        title = _wrap_text(sample.content_heading, 1140, 56, max_lines=2)
    size = 72 if len(title) == 1 else 56
    parts = [
        _group("headline", (60, 80, 1160, 170), _text_lines(64, 176 if len(title) == 1 else 134, size, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("steps-diagram", (0, 288, 1230, 144 * len(points)), "\n".join((stairs, words))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _strata_ground(style: dict[str, Any], tops: Sequence[tuple[float, float, str]]) -> str:
    import layer_shapes  # noqa: PLC0415 - only this style draws with it

    return "\n".join(f'  <path d="{layer_shapes.path(layer_shapes.band(top, thick))}" fill="{color}"/>' for top, thick, color in tops)


def _flagship_strata_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import layer_shapes as ls  # noqa: PLC0415

    p = _palette(style)
    for size, rows, per in ((158, 1, 1), (136, 2, 1), (92, 4, 2), (72, 6, 2), (58, 7, 2)):  # a row stands on its own layer, small rows share one
        title = _wrap_text(sample.title, 800, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 800, size, max_lines=rows)
    top, step = 190, (190 if per == 1 else round(size * 1.24))
    subtitle = _wrap_text(sample.subtitle, 780, 34, max_lines=2)
    ground = _strata_ground(style, [(top, 180, p["border"]), (top + 180, 190, _strata_dark(style, 0)), (top + 370, 400, _strata_dark(style, 2))])
    x0, x1, middle = 960, 1080, 1020
    well = f'  <path d="{ls.path(ls.band(top - 1.5, 900, x0, x1))}" fill="{p["text"]}"/>'
    ladder = f'  <path d="{ls.rungs(middle - 24, ls.level(top, middle), 28, 13, wide=48, over=44, rail=6, bar=5)}" fill="{p["surface"]}"/>'
    lamp = ls.level(top, middle) + 28 * 13 + 46  # what the page wants found: one light at the bottom
    light = f'  <circle cx="{middle}" cy="{lamp:.1f}" r="26" fill="{p["accent"]}"/>'
    first = top + 132 if len(title) == 1 else top + (134 if per == 1 else size * 1.02 + 10)
    parts = [
        _group("back-ground", (0, 0, 1280, 720), "\n".join((ground, well, ladder, light)), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 880, step * (len(title) - 1) + size * 1.4), _text_lines(56, first, size, p["surface"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, 50, 860, 52 * len(subtitle) + 6), _text_lines(56, 88, 34, p["text"], subtitle, line_step=48, weight=900, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _strata_dark(style: dict[str, Any], step: int) -> str:
    import chart_kit  # noqa: PLC0415

    return chart_kit.build_theme(style).context_ramp[step]


def _flagship_strata_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Now", "Before", "First") if english else ("现在", "从前", "最早")
    note = "One rung is one; sample figures" if english else "梯子一级是 1；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 400, 52, max_lines=5)
    parts = [
        _ink_material(style, material="shaft", id="wells-diagram", box=[500, 60, 716, 630], focus=names[2], size=40, items=[{"name": n, "value": v} for n, v in zip(names, (4, 9, 18))]),
        _group("headline", (52, 70, 430, 68 * len(title) + 20), _text_lines(56, 122, 52, p["text"], title, line_step=68, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (52, 664, 520, 40), _text(56, 690, 22, p["text"], note, weight=700, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_strata_media(style: dict[str, Any], sample: SampleContent) -> str:
    import layer_shapes as ls  # noqa: PLC0415

    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    colors = [p["border"], _strata_dark(style, 0), _strata_dark(style, 2)]
    ends = (700, 900, 1100)
    steps, words = [], []
    for i, text in enumerate(points):  # a pit with one step for one point
        top = 220 + 160 * i
        thick = 160 if i + 1 < len(points) else 700
        steps.append(f'  <path d="{ls.path(ls.band(top, thick, 0, ends[i]))}" fill="{colors[i]}"/>')
        steps.append(f'  <path d="{ls.rungs(ends[i] + 8, ls.level(top, ends[i]), 20, 8 if i + 1 < len(points) else 2, over=16)}" fill="{p["text"]}"/>')
        lines = _wrap_text(text, ends[i] - 130, 34, max_lines=2)
        words.append(_text_lines(56, top + (100 if len(lines) == 1 else 76), 34, p["surface"], lines, line_step=46, weight=900, font_family=body))
    title = _wrap_text(sample.content_heading, 1100, 64, max_lines=2)
    size = 64 if len(title) == 1 else 50
    parts = [
        _group("headline", (52, 40, 1176, 160), _text_lines(56, 130 if len(title) == 1 else 96, size, p["text"], title, line_step=64, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("steps-diagram", (0, 204, 1180, 516), "\n".join((*steps, *words))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_balance_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import hang_shapes as hs  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((118, 2), (96, 3), (78, 3), (64, 4), (54, 6)):
        title = _wrap_text(sample.title, 720, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 720, size, max_lines=rows)
    step = size * 1.24
    tall = max(300.0, step * len(title) + 110)
    left, wide, beam, top, x, r = 56.0, 830.0, 46.0, 128.0, 1130.0, 84.0
    middle = left + wide / 2
    at = hs.pivot([(middle, wide * tall), (x, math.pi * r * r)])  # the board and the ball weigh what they cover
    hang = 400.0
    lines = "".join((hs.rope(at, -4, beam, 7), hs.curve([(left + 90, beam), (x + 26, beam)], 13), hs.rope(left + 116, beam, top + 6, 7), hs.rope(left + wide - 116, beam, top + 6, 7), hs.rope(x, beam, hang - r + 4, 5)))
    first = top + tall / 2 - step * (len(title) - 1) / 2 + size * 0.36
    subtitle = _wrap_text(sample.subtitle, 1100, 32, max_lines=1)
    parts = [
        _group("back-beam", (52, 0, 1176, 520), "\n".join((
            f'  <path d="{lines}" fill="{p["text"]}"/>', f'  <circle cx="{at:.2f}" cy="{beam:g}" r="13" fill="{p["text"]}"/>',
            f'  <path d="{hs.ring([(left, top), (left + wide, top), (left + wide, top + tall), (left, top + tall)])}" fill="{p["text"]}"/>',
            f'  <circle cx="{x:g}" cy="{hang:g}" r="{r:g}" fill="{p["accent"]}"/>')), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (left + 40, first - size, wide - 80, step * (len(title) - 1) + size * 1.4), _text_lines(middle, first, size, p["surface"], title, line_step=step, weight=900, anchor="middle", font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, 632, 1176, 54), _text_lines(56, 670, 32, p["text"], subtitle, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_balance_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Rent", "Food", "Travel", "Books") if english else ("房租", "吃饭", "出行", "买书")
    note = "Sample figures; a circle's area is its share" if english else "示例数据，仅用于比较风格；圆的面积就是占比"
    size = next((z for z in (52, 46, 40) if len(_wrap_text(sample.points[0] or sample.content_heading, 1140, z, max_lines=2)) == 1), 40)
    title = _wrap_text(sample.points[0] or sample.content_heading, 1140, size, max_lines=2)
    parts = [
        _ink_material(style, material="mobile", id="mobile-diagram", box=[56, 0, 1168, 460], unit="%", items=[{"name": n, "value": v} for n, v in zip(names, (46, 30, 16, 8))]),
        _group("headline", (52, 616 - 66 * len(title), 1176, 66 * len(title) + 12), _text_lines(56, 600 - 66 * (len(title) - 1) + 6, size, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (52, 660, 1176, 34), _text(56, 684, 22, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_balance_media(style: dict[str, Any], sample: SampleContent) -> str:
    import hang_shapes as hs  # noqa: PLC0415 - only this style draws with it

    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1140, 72, max_lines=2)
    size = 72 if len(title) == 1 else 52
    wide, beam, tall = 368.0, 44.0, 270.0
    centres = {1: (640.0,), 2: (300.0, 980.0), 3: (240.0, 640.0, 1040.0)}[len(points)]
    lines, boards, words = [hs.rope(640, -4, beam, 7), hs.curve([(centres[0] - 60, beam), (centres[-1] + 60, beam)] if len(points) > 1 else [(580, beam), (700, beam)], 13)], [], []
    for i, (x, text) in enumerate(zip(centres, points)):
        top = 112.0 if i % 2 else 172.0  # equal boards: the beam stays level whatever the length of the rope
        lines.append(hs.rope(x, beam, top + 6, 7))
        boards.append(hs.ring([(x - wide / 2, top), (x + wide / 2, top), (x + wide / 2, top + tall), (x - wide / 2, top + tall)]))
        letter = next((z for z in (36, 34, 32, 30) if len(_wrap_text(text, wide - 60, z, max_lines=5)[-1]) > 2), 30)
        rows = _wrap_text(text, wide - 60, letter, max_lines=5)
        words.append(_text_lines(x, top + tall / 2 - 23 * (len(rows) - 1) + 12, letter, p["surface"], rows, line_step=46, weight=900, anchor="middle", font_family=body))
    parts = [
        _group("boards-diagram", (52, 0, 1176, 446), "\n".join((f'  <path d="{"".join(lines)}" fill="{p["text"]}"/>', f'  <circle cx="640" cy="{beam:g}" r="13" fill="{p["text"]}"/>', f'  <path d="{"".join(boards)}" fill="{p["text"]}"/>', *words))),
        _group("headline", (52, 520, 1176, 156), _text_lines(56, 640 if len(title) == 1 else 590, size, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_slip_figure(style: dict[str, Any], shapes: list, cuts: list[float], push: list[float], hot: int | None) -> str:
    import slip_shapes as ss  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    out = []
    for role, points in shapes:
        for strip, _, part in ss.cut([(role, points)], cuts, push):
            color = p["surface"] if role == "light" else p["bg"] if role == "gap" else p["accent"] if strip == hot else p["text"]
            d = ss.outline([(strip, role, part)], role)
            if out and out[-1][0] == color:
                out[-1] = (color, out[-1][1] + d)
            else:
                out.append((color, d))
    return "\n".join(f'  <path d="{d}" fill="{color}"/>' for color, d in out)


def _flagship_slip_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import slip_shapes as ss  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((132, 2), (104, 3), (84, 3), (68, 4), (56, 6)):
        title = _wrap_text(sample.title, 610, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 610, size, max_lines=rows)
    step = size * 1.24
    first = 330 - step * (len(title) - 1) / 2 + size * 0.36
    subtitle = _wrap_text(sample.subtitle, 560, 32, max_lines=2)
    figure = _flagship_slip_figure(style, ss.move(ss.person(), 700, 0), [0, 118, 232, 364, 500, 720], [0, 0, 132, 0, 0], 2)
    parts = [
        _group("back-person", (696, 0, 584, 720), figure, extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 640, step * (len(title) - 1) + size * 1.4), _text_lines(56, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, 676 - 44 * len(subtitle), 600, 44 * len(subtitle) + 10), _text_lines(56, 664 - 44 * (len(subtitle) - 1), 32, p["text"], subtitle, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_slip_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Plan", "Order", "Build", "Ship") if english else ("第一步", "第二步", "第三步", "第四步")
    note = "Sample figures" if english else "示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 300, 44, max_lines=6)
    parts = [
        _ink_material(style, material="offset", id="slip-diagram", box=[56, 40, 860, 650], object="paper", unit="d" if english else "天", key="{} d" if english else "", items=[{"name": n, "value": v} for n, v in zip(names, (1, 0, 5, 2))]),
        _group("headline", (936, 70, 300, 60 * len(title) + 10), _text_lines(940, 116, 44, p["text"], title, line_step=60, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (936, 664, 300, 34), _text(940, 688, 22, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_slip_media(style: dict[str, Any], sample: SampleContent) -> str:
    import slip_shapes as ss  # noqa: PLC0415 - only this style draws with it

    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1140, 72, max_lines=2)
    size = 72 if len(title) == 1 else 52
    top, tall, last = 210, 510, len(points) - 1
    push = [0.0] * len(points)
    push[last] = 72.0 if last else 0.0  # where the thing is not yet in line
    cuts = [top + tall * i / len(points) for i in range(len(points) + 1)]
    figure = _flagship_slip_figure(style, [("body", ss.rounded(56, top, 1090, 700, 14)), ("light", ss.rounded(132, top, 52, 700))], cuts, push, last if last else None)
    words = []
    for i, text in enumerate(points):
        lines = _wrap_text(text, 860, 34, max_lines=2)
        color = p["text"] if last and i == last else p["surface"]
        words.append(_text_lines(224 + push[i], (cuts[i] + cuts[i + 1]) / 2 + (12 if len(lines) == 1 else -10), 34, color, lines, line_step=44, weight=900, font_family=body))
    parts = [
        _group("headline", (52, 36, 1176, 156), _text_lines(56, 132 if len(title) == 1 else 92, size, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("parcel-diagram", (52, 206, 1176, 514), "\n".join((figure, *words))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_taper_cover(style: dict[str, Any], sample: SampleContent) -> str:
    from stream_shapes import back, flow, split  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((168, 2), (136, 2), (104, 3), (80, 4), (64, 5)):  # as big as the river is wide
        title = _wrap_text(sample.title, 850, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 850, size, max_lines=rows)
    top, wide, off = 150, 480, 170
    river, gate = flow((0, top, 0), wide, [("go", 940)], 0.8)
    on, out = split(gate, (wide - off, off))
    rest = flow(back(on, 0.8), wide - off, [("edge", "x", 1280)])[0]
    lost = flow(out, off, [("right", 36, 90), ("edge", "y", 720)])[0]
    step = size * 1.22
    first = top + wide / 2 - step * (len(title) - 1) / 2 + size * 0.36
    subtitle = _wrap_text(sample.subtitle, 1140, 34, max_lines=2)
    parts = [
        _group("back-river", (0, 0, 1280, 720), f'  <path d="{river}{rest}" fill="{p["text"]}"/>\n  <path d="{lost}" fill="{p["accent"]}"/>', extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 890, step * (len(title) - 1) + size * 1.4), _text_lines(56, first, size, p["bg"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, 40, 1172, 46 * len(subtitle) + 4), _text_lines(56, 76, 34, p["text"], subtitle, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_taper_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Start", "First", "Second", "Third", "Left") if english else ("开始", "第一关", "第二关", "第三关", "剩下")
    note = "Width is the value; sample figures" if english else "河宽就是数值；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 345, 48, max_lines=6)
    parts = [
        _ink_material(style, material="stream", id="river-diagram", box=[40, 0, 850, 720], size=36, total=100, name=names[0], lost=[{"name": n, "value": v} for n, v in zip(names[1:4], (34, 30, 21))], rest={"name": names[4], "value": 15}),
        _group("headline", (896, 60, 370, 62 * len(title) + 20), _text_lines(900, 110, 48, p["text"], title, line_step=62, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (896, 640, 370, 70), _text_lines(900, 666, 22, p["text"], _wrap_text(note, 330, 22, max_lines=2), line_step=30, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_taper_media(style: dict[str, Any], sample: SampleContent) -> str:
    from stream_shapes import join  # noqa: PLC0415

    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1140, 72, max_lines=2)
    size = 72 if len(title) == 1 else 52
    if len(points) < 2:
        streams = f'  <path d="M0 260L1280 260L1280 480L0 480Z" fill="{p["text"]}"/>'
        rooms = [(0.0, 260.0, 1180.0, 220.0)]
    else:
        parts_ = join([1] * len(points), (0, 200, 1224, 520))[1]
        streams = f'  <path d="{"".join(part.d for part in parts_)}" fill="{p["text"]}"/>'
        rooms = [part.room for part in parts_]
    words = []
    for text, (_, top, reach, wide) in zip(points, rooms):
        lines = _wrap_text(text, reach - 72, 32, max_lines=2)
        words.append(_text_lines(56, top + wide / 2 + (12 if len(lines) == 1 else -10), 32, p["bg"], lines, line_step=42, weight=900, font_family=body))
    parts = [
        _group("headline", (52, 30, 1176, 150), _text_lines(56, 130 if len(title) == 1 else 88, size, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("streams-diagram", (0, 196, 1280, 524), "\n".join((streams, *words))),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _paperlight_defs() -> str:
    import paper_shapes as ps  # noqa: PLC0415 - only this style draws with it

    lamp = "".join(f'<stop offset="{at}" stop-color="{color}" stop-opacity="{alpha}"/>' for at, color, alpha in ((0, ps.GLOW, 1), (0.4, ps.LIGHT, 0.8), (1, "#FF8A4A", 0)))
    return f'{ps.shadow_defs()}<radialGradient id="lamp" cx="0.5" cy="0.5" r="0.5">{lamp}</radialGradient>'


def _paperlight_house(x: float, y: float, k: float) -> str:
    import paper_shapes as ps  # noqa: PLC0415 - only this style draws with it

    paint = {"chimney": "#FFF3DC", "wall": "#FFF3DC", "roof": ps.LAYERS[4], "light": "#FFB648", "bars": "#FFF3DC"}
    small = ' filter="url(#paper-small)"'
    return "".join(f'<path d="{d}" fill="{paint[name]}"{small if name in ("wall", "roof") else ""}/>' for name, d in ps.house(x, y, k).items())


def _flagship_paperlight_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import paper_shapes as ps  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((112, 2), (88, 3), (72, 4), (56, 6)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.25, _wrap_text(sample.subtitle, 500, 30, max_lines=2)
    holes, (cx, cy) = ps.cavern(970, 360, 330, 300, 6), (980, 400)
    art = [f'<path d="{ps.ring([(640, 40), (1280, 40), (1280, 690), (640, 690)])}" fill="{ps.LAYERS[7]}"/>', f'<circle cx="{cx}" cy="{cy}" r="170" fill="url(#lamp)"/>', _paperlight_house(cx, cy + 62, 0.86)]
    for k in range(5, -1, -1):
        low = max(holes[k], key=lambda q: q[1])
        trees = "".join(ps.pine(low[0] + dx, low[1] + 22, h) for dx, h in ((-60 - 26 * (5 - k), 52 + 9 * (5 - k)), (62 + 22 * (5 - k), 44 + 11 * (5 - k))))
        art.append(f'<path d="{trees}" fill="{ps.LAYERS[k]}" filter="url(#paper-small)"/>')
        art.append(f'<path d="{ps.sheet(ps.page(1340), ps.smooth(holes[k]))}" fill="{ps.LAYERS[k]}" fill-rule="evenodd" filter="url(#paper)"/>')
    parts = [
        _group("back-paper", (0, 0, 1280, 720), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 76, 560, step * (len(title) - 1) + size * 1.4), _text_lines(60, 76 + size, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, 676 - 42 * len(subtitle), 540, 42 * len(subtitle) + 10), _text_lines(60, 664 - 42 * (len(subtitle) - 1), 30, p["text"], subtitle, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts), defs=_paperlight_defs())


def _flagship_paperlight_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    names = ("Passed by", "Came in", "Sat down", "Stayed") if english else ("路过", "进来", "坐下", "留下")
    note = "Each opening is as large as its number. Sample figures" if english else "门洞面积就是人数；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 430, 52, max_lines=6)
    parts = [
        _ink_material(style, material="doors", id="doors-diagram", box=[570, 56, 650, 604], shadow="paper", items=[{"name": n, "value": v} for n, v in zip(names, (240, 150, 96, 42))]),
        _group("back-ground", (0, 660, 1280, 60), f'<path d="{"M0 660L1280 660L1280 720L0 720Z"}" fill="{p["surface"]}" filter="url(#paper-small)"/>', extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 70, 470, 70 * len(title) + 14), _text_lines(60, 122, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _group("footer", (56, 676, 700, 36), _text(60, 700, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts), defs=_paperlight_defs())


def _flagship_paperlight_media(style: dict[str, Any], sample: SampleContent) -> str:
    import paper_shapes as ps  # noqa: PLC0415 - only this style draws with it

    p, body = _palette(style), _role_font_stack(style, "body")
    points = [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 760, 64, max_lines=2)
    size = 64 if len(title) == 1 else 50
    if size == 50:
        title = _wrap_text(sample.content_heading, 800, size, max_lines=2)
    slopes = [([(0, 330), (260, 340), (560, 318), (820, 262), (1040, 236), (1280, 226)], ps.LAYERS[2], p["text"]),
              ([(0, 452), (300, 436), (620, 452), (960, 424), (1280, 440)], ps.LAYERS[5], "#FFF3DC"),
              ([(0, 578), (320, 590), (700, 570), (1280, 584)], ps.LAYERS[7], "#FFF3DC")]
    art = ['<circle cx="1050" cy="190" r="220" fill="url(#lamp)"/>', _paperlight_house(1060, 242, 1.05)]
    for (line, color, _), trees in zip(slopes, (((1170, 238, 110), (1218, 236, 78)), ((1130, 436, 84), (1180, 438, 112), (1232, 440, 70)), ((1090, 580, 74), (1144, 582, 104)))):
        art.append(f'<path d="{"".join(ps.pine(x, y + h * 0.12, h) for x, y, h in trees)}" fill="{color}" filter="url(#paper-small)"/>')
        art.append(f'<path d="{ps.slope(line)}" fill="{color}" filter="url(#paper)"/>')
    parts = [
        _group("back-hills", (0, 0, 1280, 720), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 56, 800, 150), _text_lines(60, 126 if len(title) == 1 else 108, size, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, text in enumerate(points):
        lines = _wrap_text(text, 940, 30, max_lines=2)
        y = (392, 516, 646)[i]
        parts.append(_group(f"point-{i + 1}", (56, y - 32, 990, 40 * len(lines) + 6), _text_lines(60, y, 30, slopes[i][2], lines, line_step=40, weight=700, font_family=body)))
    return _svg_document(style, sample, "content", "\n".join(parts), defs=_paperlight_defs())


_GUILLOCHE_DEFS = '<linearGradient id="rainbow" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7FB3A2"/><stop offset="0.45" stop-color="#D9B26A"/><stop offset="0.75" stop-color="#D98B78"/><stop offset="1" stop-color="#7FB3A2"/></linearGradient>'


def _guilloche_line(d: str, color: str, width: float = 0.9, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>'


def _flagship_guilloche_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import engrave_shapes as es  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((104, 2), (88, 3), (72, 4), (56, 6)):
        title = _wrap_text(sample.title, 510, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 510, size, max_lines=rows)
    step, subtitle, cx, cy = size * 1.28, _wrap_text(sample.subtitle, 500, 30, max_lines=2), 950, 360
    top = 330 - step * (len(title) - 1) / 2
    below = top + step * (len(title) - 1) + 74
    art = [
        f'<circle cx="{cx}" cy="{cy}" r="316" fill="{p["bg"]}"/>', _guilloche_line(es.rosette(cx, cy, 250, 58, 12, 18), p["text"]),
        _guilloche_line(es.rosette(cx, cy, 176, 42, 10, 16, 0.12), p["muted"]), _guilloche_line(es.rosette(cx, cy, 112, 32, 8, 14), p["accent"], 1),
    ]
    parts = [
        _group("back-underprint", (0, 0, 1280, 720), _guilloche_line(es.underprint(30, 8, 430), "url(#rainbow)", 1, ' stroke-opacity="0.5"'), extra_attrs='data-pptx-role="decoration"'),
        _group("back-rosette", (634, 44, 632, 632), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, top - size, 566, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 30, 540, 42 * len(subtitle) + 4), _text_lines(60, below, 30, p["text"], subtitle, line_step=42, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts), defs=_GUILLOCHE_DEFS)


def _flagship_guilloche_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One thread is ten people. Red: those who came in the first year. Sample figures" if english else "一根线是十个人，红线是第一年就来的；示例数据，仅用于比较风格"
    items = [{"name": f"Year {i}" if english else f"第 {i} 年", "value": v} for i, v in enumerate((30, 80, 120, 190, 260, 340, 410), 1)]
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 56, max_lines=2)
    parts = [
        _group("headline", (56, 56, 1168, 74 * len(title) + 16), _text_lines(60, 112, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="weave", id="weave-diagram", box=[72, 220, 1136, 420], per=10, focus=3, show=[0, 2, 4, 6], unit="" if english else "人", items=items),
        _group("footer", (56, 664, 1168, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts), defs=_GUILLOCHE_DEFS)


def _flagship_guilloche_media(style: dict[str, Any], sample: SampleContent) -> str:
    import engrave_shapes as es  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 60, max_lines=2)
    top, art = 270 if len(title) == 1 else 310, []
    ys = [top + (600 - top) * i / max(1, len(points) - 1) for i in range(len(points))]
    art.append(_guilloche_line(es.upright(190, top, 720, 4, 1, 150), p["text"], 1.2))
    for i, y in enumerate(ys):  # one more pass, one denser flower
        r, last = (44, 54, 66)[i], i == len(ys) - 1
        art += [f'<circle cx="190" cy="{y:.1f}" r="{r + 5}" fill="{p["bg"]}"/>', _guilloche_line(es.rosette(190, y, r * 0.68, r * 0.32, 8, (2, 7, 16)[i]), p["accent"] if last else p["text"], 1)]
    parts = [
        _group("back-thread", (100, top - 72, 180, 792 - top), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 56, 1168, 78 * len(title) + 16), _text_lines(60, 116, 60, p["text"], title, line_step=78, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, (text, y) in enumerate(zip(points, ys)):
        lines = _wrap_text(text, 880, 34, max_lines=2)
        first = y + 12 - 23 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (306, first - 36, 910, 46 * len(lines) + 6), _text_lines(310, first, 34, p["accent"] if i == len(ys) - 1 else p["text"], lines, line_step=46, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts), defs=_GUILLOCHE_DEFS)


def _sky_line(d: str, color: str, width: float = 1, extra: str = "") -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>'


def _flagship_starchart_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import sky_shapes as sk  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (64, 4), (52, 6)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle, cx, cy = size * 1.28, _wrap_text(sample.subtitle, 430, 28, max_lines=2), 960, 366
    top = 330 - step * (len(title) - 1) / 2
    below = top + step * (len(title) - 1) + 70
    dim, bright = sk.dust(300, 11, clear=lambda x, y: x < 560 and top - size < y < below + 60)
    # one star for each thing the deck has to say, joined in order; the first one is the accent
    points, sizes = [(958, 176), (764, 300), (836, 536), (1096, 566), (1150, 318)], [32, 18, 15, 20, 16]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]
    art = [
        _sky_line(sk.wheel(cx, cy, [100, 200, 300, 390]), p["border"], 0.9, ' stroke-opacity="0.32"'), _sky_line(sk.dial(cx, cy, 404, size=18), p["border"]),
        _sky_line(sk.circle(cx, cy, 390) + sk.circle(cx, cy, 399), p["border"], 1.3),
    ]
    stars = [
        _sky_line(sk.joined(points, links, [r * (1.44 if not i else 1) + 6 for i, r in enumerate(sizes)]), p["text"], 2),
        f'<path d="{"".join(sk.burst(*at, r) for at, r in zip(points[1:], sizes[1:]))}" fill="{p["text"]}"/>', f'<path d="{sk.burst(*points[0], sizes[0])}" fill="{p["accent"]}"/>',
        _sky_line(sk.circle(*points[0], 41) + sk.circle(*points[0], 46), p["accent"], 1.2),
    ]
    parts = [
        _group("back-sky", (0, 0, 1280, 720), f'<path d="{dim}" fill="#6E7FA8"/>\n<path d="{bright}" fill="{p["text"]}" fill-opacity="0.8"/>', extra_attrs='data-pptx-role="decoration"'),
        _group("back-chart", (538, 0, 742, 720), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("back-stars", (740, 120, 440, 480), "\n".join(stars), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, top - size, 476, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=700, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 30, 470, 40 * len(subtitle) + 4), _text_lines(60, below, 28, p["text"], subtitle, line_step=40, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_starchart_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One star is one person. Sample figures" if english else "一颗星是一个人；示例数据，仅用于比较风格"
    months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec") if english else tuple(f"{i} 月" for i in range(1, 13))
    items = [{"name": name, "value": v} for name, v in zip(months, (1, 1, 2, 3, 4, 6, 7, 9, 12, 14, 17, 20))]
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 226
    parts = [
        _group("headline", (56, 56, 1168, 74 * len(title) + 16), _text_lines(60, 112, 56, p["text"], title, line_step=74, weight=700, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="galaxy", id="galaxy-diagram", box=[72, top, 1136, 650 - top], first="First" if english else "第一位", show=[0, 3, 7, 11], items=items),
        _group("footer", (56, 664, 1168, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_starchart_media(style: dict[str, Any], sample: SampleContent) -> str:
    import sky_shapes as sk  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 60, max_lines=2)
    top = 280 if len(title) == 1 else 320
    ys = [top + (596 - top) * i / max(1, len(points) - 1) for i in range(len(points))]
    xs, r, last = [(150, 236, 170)[i] for i in range(len(points))], 44, len(points) - 1
    art = [_sky_line("".join(f"M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}" for x, y, u, v in zip(xs, ys, xs[1:], ys[1:])), p["border"], 1.4, ' stroke-dasharray="2 8" stroke-linecap="round"')] if last else []
    for i, (x, y) in enumerate(zip(xs, ys)):  # from a crescent to the full moon
        color = p["accent"] if i == last else p["text"]
        art += [f'<circle cx="{x}" cy="{y:.1f}" r="{r + 14}" fill="{p["bg"]}"/>', f'<circle cx="{x}" cy="{y:.1f}" r="{r}" fill="{p["surface"]}"/>',
                f'<path d="{sk.moon(x, y, r, 1 if i == last else (0.18, 0.55)[i])}" fill="{color}"/>', _sky_line(sk.circle(x, y, r + 8), color if i == last else p["border"], 1.2)]
    parts = [
        _group("back-moons", (90, top - 60, 210, 716 - top), "\n".join(art), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 56, 1168, 78 * len(title) + 16), _text_lines(60, 116, 60, p["text"], title, line_step=78, weight=700, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, (text, y) in enumerate(zip(points, ys)):
        lines = _wrap_text(text, 850, 34, max_lines=2)
        first = y + 12 - 23 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (336, first - 36, 880, 46 * len(lines) + 6), _text_lines(340, first, 34, p["accent"] if i == last else p["text"], lines, line_step=46, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_porcelain_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import glaze_shapes as gz  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (64, 4), (52, 6)):
        title = _wrap_text(sample.title, 430, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 430, size, max_lines=rows)
    step, subtitle, ink, cx, cy, r = size * 1.32, _wrap_text(sample.subtitle, 430, 28, max_lines=2), gz.Ink(), 968, 372, 440
    top = 320 - step * (len(title) - 1) / 2
    below = top + step * (len(title) - 1) + 72
    ink.disc(cx, cy, r, gz.GLAZE)
    for q, width in ((r - 4, 2.6), (r - 15, 0.9), (r - 140, 2.2), (r - 148, 0.9), (r - 190, 1.8)):
        ink.hoop(cx, cy, q, width, p["text"])
    gz.scroll(ink, gz.polar(cx, cy, r - 78), 2 * math.pi * (r - 78), 114, 10, closed=True)
    gz.lotus(ink, gz.polar(cx, cy, r - 168), 2 * math.pi * (r - 168), 34, 38)
    gz.flower(ink, gz.flat, cx, cy, 128, gz.RED)
    for i in range(8):  # leaves between the petals and the ring
        a = i * math.pi / 4 + 0.6
        gz.leaf(ink, gz.flat, cx + 150 * math.cos(a), cy + 150 * math.sin(a), a - 0.4, 62, 1.0)
    parts = [
        _group("back-plate", (cx - r - 4, 0, 1280 - cx + r + 4, 720), "\n".join(ink.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, top - size, 462, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 30, 456, 40 * len(subtitle) + 4), _text_lines(60, below, 28, p["text"], subtitle, line_step=40, weight=500, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_porcelain_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The height of a band is its number. Sample figures" if english else "花纹的高度就是数；示例数据，仅用于比较风格"
    names, unit = (("First year", "Second", "Third", "This year"), "") if english else (("第一年", "第二年", "第三年", "今年"), " 件")
    items = [{"name": name, "value": v} for name, v in zip(names, (31, 38, 29, 12))]
    for size, rows in ((60, 3), (50, 4), (44, 6)):
        title = _wrap_text(sample.points[0] or sample.content_heading, 480, size, max_lines=9)
        if len(title) <= rows:
            break
    top = 320 - size * 1.35 * (len(title) - 1) / 2
    parts = [
        _group("headline", (56, top - size, 516, size * 1.35 * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=size * 1.35, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="vase", id="vase-diagram", box=[600, 44, 624, 620], unit=unit, focus=names[-1], items=items),
        _group("footer", (56, 664, 1168, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_porcelain_media(style: dict[str, Any], sample: SampleContent) -> str:
    import glaze_shapes as gz  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 60, max_lines=2)
    top, side, last, ink = 200 if len(title) == 1 else 258, 132, len(points) - 1, gz.Ink()
    step = (696 - top) / 3
    ys = [top + step * i for i in range(len(points))]
    for i, y in enumerate(ys):  # three tiles: a flower, waves, lotus petals
        tones, x = gz.RED if i == last else gz.BLUE, 64
        ink.fill(gz.flat, [(x, y), (x + side, y), (x + side, y + side), (x, y + side)], gz.GLAZE)
        if i % 3 == 0:
            for a in range(4):
                turn = math.pi / 4 + a * math.pi / 2
                for e in (-1, 1):
                    gz.leaf(ink, gz.flat, x + side / 2 + 80 * math.cos(turn), y + side / 2 + 80 * math.sin(turn), turn + math.pi + e * 0.6, 28, e * 0.7, tones)
            gz.flower(ink, gz.flat, x + side / 2, y + side / 2, 42, tones)
        elif i % 3 == 1:
            sea = lambda s, t, y=y: (min(x + side, max(x, x + s)), y + side / 2 + t)  # noqa: E731
            gz.waves(ink, sea, side, side - 8, 22, tones)
        else:
            gz.lotus(ink, gz.shift(x + 8, y + side / 2), side - 16, side - 18, 3, tones)
        for inset, width in ((2, 2), (7, 0.8)):
            ink.line(gz.flat, [(x + a, y + b) for a, b in ((inset, inset), (side - inset, inset), (side - inset, side - inset), (inset, side - inset), (inset, inset))], width, tones[0])
    parts = [
        _group("back-tiles", (60, top - 4, 144, ys[-1] - top + side + 8), "\n".join(ink.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 50, 1168, 78 * len(title) + 16), _text_lines(60, 110, 60, p["text"], title, line_step=78, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, (text, y) in enumerate(zip(points, ys)):
        lines = _wrap_text(text, 940, 34, max_lines=2)
        first = y + side / 2 + 12 - 23 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (236, first - 36, 988, 46 * len(lines) + 6), _text_lines(240, first, 34, p["accent"] if i == last else p["text"], lines, line_step=46, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _cutaway_paths(scene: Any, box: tuple[float, float, float, float]) -> str:
    body = "\n".join(scene.paths())
    return _group("back-building", box, body, extra_attrs='data-pptx-role="decoration"')


def _flagship_cutaway_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import house_shapes as hs  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((88, 2), (72, 3), (60, 4), (50, 6)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle, scene = size * 1.25, _wrap_text(sample.subtitle, 440, 28, max_lines=2), hs.Scene()
    top = 300 - step * (len(title) - 1) / 2
    below = top + step * (len(title) - 1) + 72
    scene.rect(0, 652, 1280, 68, "#16203B")
    hs.shell(scene, (596, 160, 600, 480), 12)
    names, cool, warm = ("paint", "sofa", "cook", "read", "dinner", "store", "repair", "cat"), 0, 0
    for i, (x, y, w, h) in enumerate(hs.rows_of((5, 6, 6, 5, 5, 4, 7, 3), (596, 160, 600, 480), 10, (2, 2, 2, 2))):
        lit = i in (1, 2, 4, 6)
        scene.rect(x, y, w, h, hs.WARM[warm % 4] if lit else hs.GROUNDS[cool % 7])
        warm, cool = warm + lit, cool + (not lit)
        wide, tall, _ = hs.SCENES[names[i]]
        k = min((w - 24) / wide, (h - 12) / tall)
        hs.furnish(scene, names[i], x + (w - wide * k) / 2, y + h, k)
    parts = [
        _cutaway_paths(scene, (0, 80, 1280, 640)),
        _group("headline", (56, top - size, 480, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 30, 480, 40 * len(subtitle) + 4), _text_lines(60, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_cutaway_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A room is as large as its share. Sample figures" if english else "房间面积就是占比；示例数据，仅用于比较风格"
    names = ("Meetings", "Writing", "Messages", "Research") if english else ("开会", "写方案", "回消息", "查资料")
    items = [{"name": n, "value": v, "scene": k} for n, v, k in zip(names, (42, 26, 18, 14), ("meet", "desk", "tv", "read"))]
    for size, rows in ((56, 3), (48, 4), (42, 6)):
        title = _wrap_text(sample.points[0] or sample.content_heading, 480, size, max_lines=9)
        if len(title) <= rows:
            break
    top = 330 - size * 1.35 * (len(title) - 1) / 2
    parts = [
        _group("headline", (56, top - size, 506, size * 1.35 * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=size * 1.35, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="rooms", id="rooms-diagram", box=[588, 40, 632, 600], unit="%", focus=names[0], items=items),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=500, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cutaway_media(style: dict[str, Any], sample: SampleContent) -> str:
    import house_shapes as hs  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title, scene, last = _wrap_text(sample.content_heading, 1130, 52, max_lines=2), hs.Scene(), len(points) - 1
    y = 220 if len(title) == 1 else 270
    high, wide = 460 - y, (1152 - 12 * last) / len(points)
    hs.shell(scene, (64, y, 1152, high), 12, chimney=0.9 if len(title) == 1 else -1)
    for i, name in enumerate(("read", "meet", "sofa")[: last + 1]):  # one storey, one room for each point
        x = 64 + i * (wide + 12)
        scene.rect(x, y, wide, high, hs.LIT if i == last else hs.GROUNDS[i])
        across, tall, _ = hs.SCENES[name]
        k = min((wide - 40) / across, (high - 30) / tall)
        hs.furnish(scene, name, x + (wide - across * k) / 2, y + high, k)
    parts = [
        _cutaway_paths(scene, (36, y - 76, 1208, high + 90)),
        _group("headline", (56, 34, 1168, 66 * len(title) + 14), _text_lines(60, 88, 52, p["text"], title, line_step=66, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, text in enumerate(points):
        x, tries = 64 + i * (wide + 12), [_wrap_text(text, wide - cut, 28, max_lines=4) for cut in (24, 48, 72)]
        lines = next((t for t in tries if not any(line.endswith("…") for line in t)), tries[-1])
        parts.append(_group(f"point-{i + 1}", (x, 500, wide - 8, 40 * len(lines) + 6), _text_lines(x + 2, 532, 28, p["accent"] if i == last else p["text"], lines, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _nacre_ground(*clear: tuple[float, float, float, float]) -> str:
    import nacre_shapes as na  # noqa: PLC0415 - only this style draws with it

    ink = na.Inlay()
    na.dust(ink, (0, 0, 1280, 720), 110, 3, clear=clear)
    return _group("back-dust", (0, 0, 1280, 720), "\n".join(ink.paths()), extra_attrs='data-pptx-role="decoration"')


def _flagship_nacre_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import nacre_shapes as na  # noqa: PLC0415 - only this style draws with it

    p, ink = _palette(style), na.Inlay(6)
    for size, rows in ((88, 2), (72, 3), (60, 4), (50, 6)):
        title = _wrap_text(sample.title, 430, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 430, size, max_lines=rows)
    step, subtitle = size * 1.3, _wrap_text(sample.subtitle, 430, 28, max_lines=2)
    top = 300 - step * (len(title) - 1) / 2
    below = top + step * (len(title) - 1) + 76
    na.abalone(ink, 952, 402, 1.48, -0.28)
    parts = [
        _nacre_ground((40, top - size, 480, below - top + size + 80)),
        _group("back-shell", (490, 0, 790, 720), "\n".join(ink.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, top - size, 446, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 30, 440, 40 * len(subtitle) + 4), _text_lines(60, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_nacre_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One petal is one day. Sample figures" if english else "一瓣是一天；示例数据，仅用于比较风格"
    names, unit = (("Waiting", "At work"), "d") if english else (("等", "动手"), "天")
    for size, rows in ((56, 3), (48, 4), (42, 6)):
        title = _wrap_text(sample.points[0] or sample.content_heading, 390, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title):
            break
    top = 330 - size * 1.35 * (len(title) - 1) / 2
    parts = [
        _nacre_ground((40, 40, 1200, 660)),
        _group("headline", (56, top - size, 450, size * 1.35 * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=size * 1.35, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lid", id="lid-diagram", box=[510, 60, 730, 560], unit=unit, focus=names[1], size=26, items=[{"name": names[0], "value": 31}, {"name": names[1], "value": 9}]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_nacre_media(style: dict[str, Any], sample: SampleContent) -> str:
    import nacre_shapes as na  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title, last, ink = _wrap_text(sample.content_heading, 1130, 56, max_lines=2), len(points) - 1, na.Inlay(9)
    top = 190 if len(title) == 1 else 256
    step = (690 - top) / 3
    for i in range(len(points)):  # the same box: bare, lacquered, shining
        na.casket(ink, 66, top + step * i + 116, 116, 98, 3 if i == last else i)
    parts = [
        _nacre_ground((40, 30, 1200, 660)),
        _group("back-boxes", (60, top - 14, 156, step * last + 136), "\n".join(ink.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, text in enumerate(points):
        lines = _wrap_text(text, 940, 32, max_lines=2)
        first = top + step * i + 74 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (246, first - 36, 978, 44 * len(lines) + 6), _text_lines(250, first, 32, p["accent"] if i == last else p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _surge_layer(*draw: Any) -> str:
    """Each layer of the sea is merged on its own, so near waves stay in front."""
    import surge_shapes as su  # noqa: PLC0415 - only this style draws with it

    out = []
    for paint in draw:
        scene = su.Scene()
        paint(su, scene)
        su.trim(scene, 0, 1280)
        out += scene.paths()
    return "\n".join(out)


def _surge_sky() -> str:
    return _group("back-sky", (0, 0, 1280, 64), _surge_layer(lambda su, s: su.sky(s, ((0, "#C9DAD5"), (60, su.PAPER)))), extra_attrs='data-pptx-role="decoration"')


def _flagship_surge_cover(style: dict[str, Any], sample: SampleContent) -> str:
    p = _palette(style)
    for size, rows in ((80, 2), (68, 3), (56, 4), (46, 5)):
        title = _wrap_text(sample.title, 400, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 400, size, max_lines=rows)
    step, subtitle, top = size * 1.28, _wrap_text(sample.subtitle, 400, 28, max_lines=2), 70 + size
    below = top + step * (len(title) - 1) + size * 0.4 + 36
    sea = _surge_layer(
        lambda su, s: (su.swell(s, [(-20, 476), (130, 456), (300, 482), (470, 458), (640, 474), (800, 446), (960, 470), (1300, 450)], 740, (su.LIGHT, su.ICE, su.LIGHT, su.MID), 1.2, 6)),
        lambda su, s: su.curl(s, 1040, 640, 560, flip=-1, floor=760),
        lambda su, s: su.swell(s, [(-20, 566), (120, 540), (260, 556), (430, 580), (600, 596), (760, 604), (960, 566), (1300, 560)], 760, (su.MID, su.BLUE, su.LIGHT, su.BLUE, su.ICE), 2.2, 7),
        lambda su, s: su.boat(s, 330, 588, 104, tilt=-0.12),
        lambda su, s: (su.swell(s, [(-20, 632), (110, 612), (250, 636), (420, 676), (600, 692), (800, 670), (1000, 624), (1150, 602), (1300, 616)], 760, (su.DEEP, su.BLUE, su.MID, su.DEEP, su.LIGHT), 0.4, 6), su.froth(s, [(-20, 632), (110, 612), (250, 636), (420, 676), (600, 692), (800, 670), (1000, 624), (1150, 602), (1300, 616)], ((0, 0.22), (0.70, 0.97)), 30, 9)),
    )
    parts = [
        _surge_sky(),
        _group("back-sea", (0, 30, 1280, 690), sea, extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, top - size, 420, step * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 420, 40 * len(subtitle) + 4), _text_lines(60, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_surge_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Every wave is measured from the water. Sample figures" if english else "浪高都从水面量起；示例数据，仅用于比较风格"
    names, unit = (("First", "Second", "Third"), "m") if english else (("第一道", "第二道", "第三道"), "米")
    for size, rows in ((52, 2), (44, 3), (38, 4)):
        title = _wrap_text(sample.points[0] or sample.content_heading, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title):
            break
    parts = [
        _surge_sky(),
        _group("headline", (56, 44, 540, size * 1.35 * (len(title) - 1) + size * 1.4), _text_lines(60, 48 + size, size, p["text"], title, line_step=size * 1.35, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="waves", id="waves-diagram", box=[0, 130, 1280, 520], unit=unit, focus=names[2], items=[{"name": n, "value": v} for n, v in zip(names, (3, 5, 9))]).replace('id="waves-diagram"', 'id="back-waves" data-pptx-role="decoration"', 1),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_surge_media(style: dict[str, Any], sample: SampleContent) -> str:
    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title, last = _wrap_text(sample.content_heading, 1130, 56, max_lines=2), len(points) - 1
    top = 160 if len(title) == 1 else 234
    step = (580 - top) / 3
    boats = _surge_layer(*[lambda su, s, i=i: su.boat(s, 150, top + step * i + 122, min(62, step * 0.47), load=(0, 6, 15)[i] if len(points) == 3 else 6) for i in range(len(points))])
    sea = _surge_layer(lambda su, s: (su.swell(s, [(-20, 640), (240, 624), (520, 648), (800, 622), (1060, 646), (1300, 626)], 760, (su.BLUE, su.MID, su.DEEP, su.LIGHT), 1.4, 5), su.froth(s, [(-20, 640), (240, 624), (520, 648), (800, 622), (1060, 646), (1300, 626)], ((0.10, 0.28), (0.72, 0.92)), 18, 3)))
    parts = [
        _surge_sky(),
        _group("back-sea", (0, 610, 1280, 110), sea, extra_attrs='data-pptx-role="decoration"'),
        _group("back-boats", (70, top - 20, 166, step * last + 150), boats, extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, text in enumerate(points):
        lines = _wrap_text(text, 940, 32, max_lines=2)
        first = top + step * i + 96 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["accent"] if i == last else p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



@functools.lru_cache(maxsize=8)
def _marbled(box: tuple[float, float, float, float], pattern: str, scale: float, seed: int) -> str:
    """One paper, made once: tracing the colours takes a second or two."""
    import marble_shapes as mb  # noqa: PLC0415 - only this style draws with it

    return "\n".join(mb.stack(mb.sheet(box, pattern, scale=scale, seed=seed, rounds=4)))


def _flagship_marble_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import marble_shapes as mb  # noqa: PLC0415 - only this style draws with it

    p, leather = _palette(style), mb.Scene()
    for size, rows in ((92, 1), (76, 2), (62, 3), (50, 4), (42, 5)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    inside = size * 1.1 + step * (len(title) - 1) + 34 + 40 * len(subtitle)
    tall = inside + 104
    top = 360 - tall / 2
    first = top + 52 + size * 0.92
    below = first + step * (len(title) - 1) + size * 0.4 + 44
    mb.spine(leather, 0, 0, 158, 720)
    leather.rect(146, 0, 3, 720, mb.GOLD)
    leather.rect(158, 0, 3, 720, mb.LEATHER_DARK)
    mb.corners(leather, 0, 0, 1280, 720, 176)
    mb.label(leather, 300, top, 700, tall)
    parts = [
        _group("back-paper", (150, 0, 1130, 720), _marbled((150, 0, 1130, 720), "feather", 1.1, 15), extra_attrs='data-pptx-role="decoration"'),
        _group("back-leather", (0, 0, 1280, 720), "\n".join(leather.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (340, first - size, 620, step * (len(title) - 1) + size * 1.4), _text_lines(650, first, size, p["text"], title, line_step=step, weight=900, anchor="middle", font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (340, below - 32, 620, 40 * len(subtitle) + 4), _text_lines(650, below, 28, p["accent"], subtitle, line_step=40, weight=700, anchor="middle", font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_marble_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Every colour covers its share. Sample figures" if english else "颜色的面积就是占比；示例数据，仅用于比较风格"
    names = ("Repair", "Binding", "Notebooks", "Framing") if english else ("修旧书", "订家谱", "做本子", "裱字画")
    for size, rows in ((52, 3), (46, 4), (40, 6)):
        title = _wrap_text(sample.points[0] or sample.content_heading, 370, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title):
            break
    top = 340 - size * 1.35 * (len(title) - 1) / 2
    parts = [
        _group("headline", (56, top - size, 400, size * 1.35 * (len(title) - 1) + size * 1.4), _text_lines(60, top, size, p["text"], title, line_step=size * 1.35, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="bloom", id="bloom-diagram", box=[470, 60, 760, 560], unit="%", items=[{"name": n, "value": v} for n, v in zip(names, (46, 27, 18, 9))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_marble_media(style: dict[str, Any], sample: SampleContent) -> str:
    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title, last = _wrap_text(sample.content_heading, 1130, 56, max_lines=2), len(points) - 1
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    papers = "\n".join(_marbled((60, round(top + step * i), 190, 118), pattern, 0.4, 40 + i) for i, pattern in zip(range(len(points)), ("stones", "rake", "feather")))  # ever more order
    parts.append(_group("back-papers", (56, top - 4, 198, step * last + 126), papers, extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 900, 32, max_lines=2)
        first = top + step * i + 70 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (286, first - 36, 938, 44 * len(lines) + 6), _text_lines(290, first, 32, p["accent"] if i == last else p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_tenon_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import tenon_shapes as tn  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (62, 4), (52, 5), (44, 6)):
        title = _wrap_text(sample.title, 460, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 460, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 460, 28, max_lines=2)
    first = 360 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    wood = tn.Timber(910, 664, 26.5)
    tn.bracket(wood)
    floor = [f'<rect x="560" y="0" width="720" height="720" fill="{p["surface"]}"/>', f'<rect x="0" y="0" width="24" height="720" fill="{p["accent"]}"/>']
    parts = [
        _group("back-floor", (0, 0, 1280, 720), "\n".join(floor), extra_attrs='data-pptx-role="decoration"'),
        _group("back-bracket", (640, 20, 540, 700), "\n".join(wood.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (72, first - size, 480, step * (len(title) - 1) + size * 1.4), _text_lines(76, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (72, below - 32, 480, 40 * len(subtitle) + 4), _text_lines(78, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_tenon_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A piece is as long as its days. Sample figures" if english else "木头多长，日子就多长；示例数据，仅用于比较风格"
    names, unit = (("Plan", "Design", "Build", "Test"), "d") if english else (("需求", "设计", "开发", "测试"), "天")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="beam", id="beam-diagram", box=[60, 216, 1160, 430], unit=unit, items=[{"name": n, "value": v} for n, v in zip(names, (4, 6, 14, 6))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_tenon_media(style: dict[str, Any], sample: SampleContent) -> str:
    import tenon_shapes as tn  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title, last = _wrap_text(sample.content_heading, 1130, 56, max_lines=2), len(points) - 1
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    wood = tn.Timber(0, 0, 13)
    for i in range(len(points)):  # the same joint, further in each time
        wood.origin = (110, top + step * i + 78)
        tn.joint(wood, i / max(1, last) if last else 1.0, tall=6.0, seed=4 + i)
    parts.append(_group("back-joints", (56, top - 12, 210, step * last + 140), "\n".join(wood.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 900, 32, max_lines=2)
        first = top + step * i + 70 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (286, first - 36, 938, 44 * len(lines) + 6), _text_lines(290, first, 32, p["accent"] if i == last else p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_puppet_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import puppet_shapes as pp  # noqa: PLC0415 - only this style draws with it

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (62, 4), (52, 5), (44, 6)):
        title = _wrap_text(sample.title, 420, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 420, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 380, 28, max_lines=2)
    first = 376 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    light, actor, frame = pp.Stage(), pp.Stage(), pp.Stage()
    light.rect(0, 0, 1280, 720, pp.EDGE)
    pp.glow(light, 820, 350, (0, 20, 1280, 680))
    pp.rods(light, [((720, 400), (640, 720)), ((800, 420), (770, 720)), ((1050, 220), (1200, 720))], (0, 20, 1280, 680))
    pp.place(actor, "rooster", 890, 664, 540)
    pp.fringe(frame)
    parts = [
        _group("back-screen", (0, 0, 1280, 720), "\n".join(light.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("back-rooster", (540, 110, 700, 560), "\n".join(actor.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("back-frame", (0, 0, 1280, 720), "\n".join(frame.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 480, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 480, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_puppet_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "As tall as its number. Sample figures" if english else "身量多高，数就多大；示例数据，仅用于比较风格"
    names, unit = (("Year 1", "Year 2", "Year 3"), "") if english else (("第一年", "第二年", "第三年"), "人")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 74
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="troupe", id="troupe-diagram", box=[60, top, 1160, 648 - top], unit=unit, focus=names[-1], items=[{"name": n, "value": v} for n, v in zip(names, (1200, 3400, 8600))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_puppet_media(style: dict[str, Any], sample: SampleContent) -> str:
    import puppet_shapes as pp  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    lights = pp.Stage()
    lights.rect(110, top - 8, 90, 6, pp.WOOD)
    lights.rect(153, top - 8, 4, step * (len(points) - 1) + 20, pp.LINE)  # the lanterns hang on one cord
    for i in range(len(points)):
        pp.lantern(lights, 155, top + step * i + 62, 42)
    parts.append(_group("back-lanterns", (100, top - 12, 110, step * (len(points) - 1) + 156), "\n".join(lights.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * i + 73 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_cyanotype_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import cyanotype_shapes as cy  # noqa: PLC0415 - only this style draws with it

    for size, rows in ((92, 2), (76, 3), (62, 4), (52, 5), (44, 6)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 360 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    blue, things, box = cy.Print(), cy.Print(), (36, 26, 1206, 673.5)
    cy.coat(blue, (20, 20, 1240, 680))
    cy.lay(blue, "fern", 1150, 790, 640, cy.GHOST, turn=0.12, flip=True, box=(36, 26, 1176, 673.5))
    cy.lay(things, "umbel", 1050, 770, 650, cy.SOFT, box=box)
    cy.lay(things, "fern", 846, 760, 640, turn=-0.10, box=box)
    cy.lay(things, "ginkgo", 1112, 674, 210, turn=-0.12, box=box)
    parts = [
        _group("back-coat", (0, 0, 1280, 720), "\n".join(blue.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("back-plants", (600, 40, 640, 660), "\n".join(things.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (96, first - size, 500, step * (len(title) - 1) + size * 1.4), _text_lines(100, first, size, cy.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (96, below - 32, 500, 40 * len(subtitle) + 4), _text_lines(102, below, 28, cy.SOFT, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_cyanotype_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "As high as its number. Sample figures" if english else "影子多高，数就多大；示例数据，仅用于比较风格"
    names, unit = (("March", "April", "May", "June"), "cm") if english else (("三月", "四月", "五月", "六月"), "厘米")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 74
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="fronds", id="fronds-diagram", box=[60, top, 1160, 648 - top], unit=unit, focus=names[-1], items=[{"name": n, "value": v} for n, v in zip(names, (12, 26, 41, 58))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cyanotype_media(style: dict[str, Any], sample: SampleContent) -> str:
    import cyanotype_shapes as cy  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    prints = cy.Print()
    for i in range(len(points)):  # one small sheet for each point
        cy.coat(prints, (60, top + step * i, 210, step - 22), seed=30 + i, rag=8)
    with prints.apart():
        for i, kind in zip(range(len(points)), ("ginkgo", "sprig", "feather")):
            cy.lay(prints, kind, 165, top + step * i + step - 34, step - 46, fine=False)
    parts.append(_group("back-prints", (56, top - 4, 220, step * len(points) - 10), "\n".join(prints.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 900, 32, max_lines=2)
        first = top + step * i + (step - 22) / 2 + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (306, first - 36, 918, 44 * len(lines) + 6), _text_lines(310, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_caisson_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import caisson_shapes as cs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((84, 2), (72, 3), (60, 4), (50, 5), (42, 6)):
        title = _wrap_text(sample.title, 420, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 420, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 360 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper, quarter = Print(), math.pi / 4
    paper.rect(536, 0, 744, 720, cs.INK)
    paper.rect(548, 0, 732, 720, cs.BLUE)
    well = cs.Well(paper, 914, 360)
    well.scroll(330, 54, 11, cs.CREAM)
    well.square(300, cs.EARTH, 0, 6)
    well.beads(283, 21, 8, cs.CREAM)
    well.beads(283, 21, 3.8, cs.RED)
    well.square(268, cs.RED, 0, 6)
    well.corners(222, 98, cs.CREAM, cs.BLUE)
    half = 262 / math.sqrt(2)
    well.square(half, cs.GREEN, quarter, 5)
    well.scroll(half - 26, 36, 9, cs.CREAM, quarter)
    well.square(half - 48, cs.EARTH, quarter, 4)
    well.beads(half - 61, 15, 5.5, cs.RED, quarter)
    well.square(half - 72, cs.BLUE, quarter, 4)
    cs.flower(paper, [(914, 360)], half - 80)
    parts = [
        _group("back-ceiling", (536, 0, 744, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 464, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 464, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_caisson_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A square covers as much as its number. Sample figures" if english else "一个方的面积就是一个数；示例数据，仅用于比较风格"
    names, unit = (("Raised", "Staffed", "Finished", "Kept"), "") if english else (("提出来", "有人做", "做得完", "留下来"), "件")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 74
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="nest", id="nest-diagram", box=[60, top, 1160, 640 - top], unit=unit, items=[{"name": n, "value": v} for n, v in zip(names, (48, 24, 12, 6))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_caisson_media(style: dict[str, Any], sample: SampleContent) -> str:
    import caisson_shapes as cs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    cell = step - 20
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper = Print()
    for i, field in zip(range(len(points)), (cs.BLUE, cs.RED, cs.DEEP)):  # one panel of the ceiling for each point
        well = cs.Well(paper, 60 + cell / 2, top + step * i + cell / 2)
        well.square(cell / 2, cs.EARTH, 0, 4)
        well.square(cell / 2 - 14, field, 0, 3)
    cs.flower(paper, [(60 + cell / 2, top + step * i + cell / 2) for i in range(len(points))], cell / 2 - 24)
    parts.append(_group("back-panels", (56, top - 4, cell + 8, step * len(points) - 12), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * i + cell / 2 + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))



def _flagship_garden_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import garden_shapes as gs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (60, 4), (50, 5), (42, 6)):
        title = _wrap_text(sample.title, 470, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 470, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 470, 28, max_lines=2)
    first = 372 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper, foot = Print(), 640
    paper.rect(0, 0, 1280, 72, gs.SKY)
    gs.gate(paper, 902, foot, 248, "pavilion", wall=p["bg"])
    gs.coping(paper, 0, 1280, 56)
    ground = Print()
    gs.floor(ground, foot, 902)
    paper.layers = ground.layers + paper.layers  # the gate stands on the paving
    gs.put(paper, "visitor", 1010, foot + 34, 1.0, (0, 0, 1280, 720))
    gs.tidy(paper)
    parts = [
        _group("back-garden", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 540, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 540, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["muted"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_garden_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A gate opens as wide as its number is large, by area. Sample figures" if english else "门洞的面积就是一个数；示例数据，仅用于比较风格"
    names = ("North", "West", "South", "East") if english else ("北门", "西门", "南门", "东门")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 64
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="gates", id="gates-diagram", box=[60, top, 1160, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (180, 380, 640, 1200))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_garden_media(style: dict[str, Any], sample: SampleContent) -> str:
    import garden_shapes as gs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    r = step / 2 - 18
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper = Print()
    for i, (kind, view) in zip(range(len(points)), (("moon", "yard"), ("octagon", "grove"), ("begonia", "bridge"))):  # one window for each point
        x, y = 60 + r + 8, top + step * (i + 0.5)
        gs.scene(paper, view, x, y, r)
        gs.pierced(paper, [(x - r - 4, y - r - 4), (x + r + 4, y - r - 4), (x + r + 4, y + r + 4), (x - r - 4, y + r + 4)], [gs.opening(kind, x, y, r)], p["bg"])
        gs.frame(paper, kind, x, y, r, 8)
    gs.tidy(paper)
    parts.append(_group("back-windows", (56, top, 2 * r + 24, step * len(points)), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_movement_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import movement_shapes as ms  # noqa: PLC0415 - only this style draws with it
    from garden_shapes import tidy  # noqa: PLC0415

    for size, rows in ((92, 2), (76, 3), (60, 4), (50, 5), (42, 6)):
        title = _wrap_text(sample.title, 400, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 400, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 380, 28, max_lines=3)
    first = 372 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    tray = ms.Tray()
    ms.movement(tray, 1062, 366, 548)
    tidy(tray)
    parts = [
        _group("back-movement", (498, 0, 782, 720), "\n".join(tray.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 430, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, ms.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 410, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ms.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    night = {**style, "palette": {**style["palette"], "bg": ms.NIGHT, "text": ms.WHITE}}
    return _svg_document(night, sample, "cover", "\n".join(parts))


def _flagship_movement_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One tooth is one minute. Sample figures" if english else "一个齿就是一分钟；示例数据，仅用于比较风格"
    names = ("Test", "Frame", "Grind", "Fit", "Check") if english else ("验光", "选架", "磨片", "装架", "校准")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 64
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="gearing", id="gearing-diagram", box=[60, top, 1160, 652 - top], focus=3, items=[{"name": n, "value": v} for n, v in zip(names, (24, 18, 60, 30, 16))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_movement_media(style: dict[str, Any], sample: SampleContent) -> str:
    import movement_shapes as ms  # noqa: PLC0415 - only this style draws with it
    from garden_shapes import tidy  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    tray = ms.Tray()  # a slim plate down the page, one jewel or screw for each point
    spots = [top + step * (i + 0.5) for i in range(len(points))]
    waist = [(136, y + step * k, wide) for y in spots for k, wide in ((0, 92), (0.5, 62))][:-1]  # wide at every bearing, slim between
    ms.plate(tray, ms.finger(waist if len(spots) > 1 else [(136, spots[0] - 30, 92), (136, spots[0] + 30, 92)]))
    for i, y in enumerate(spots):
        x = 136
        if i:
            ms.screw(tray, x, y, 25, 0.5 + i)
        else:
            ms.jewel(tray, x, y, 21)
    tray.settle()
    tidy(tray)
    parts.append(_group("back-plate", (76, top - 10, 140, step * len(points) + 30), "\n".join(tray.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_neon_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import neon_shapes as ns  # noqa: PLC0415 - only this style draws with it

    p, display = _palette(style), _role_font_stack(style, "display")
    for size, rows in ((116, 2), (92, 3), (72, 4), (58, 5), (48, 6), (40, 6)):
        title = _wrap_text(sample.title, 470, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 470, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 460, 28, max_lines=2)
    first = 330 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper, sign, foot = ns.Lit(), ns.Sign(), 612
    ns.noodle_sign(sign, 902, 356, 0.94, share=0.75)
    ns.wall(paper, sign, (0, 0, 1280, foot))
    ns.street(paper, sign, foot)
    ns.rail(paper, 588, 1216, 148)
    ns.rail(paper, 588, 1216, 482)
    sign.hang(paper)
    parts = [
        _group("back-sign", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 510, step * (len(title) - 1) + size * 1.36), _text_lines(60, first, size, p["text"], title, line_step=step, weight=400, font_family=display)),
        _group("subtitle", (56, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["muted"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_neon_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The lit part is what was reached, the grey part what is missing. Sample figures" if english else "亮的那段是做到的，灰的那段还差着；示例数据，仅用于比较风格"
    names = ("Spring", "Summer", "Autumn", "Winter") if english else ("春季", "夏季", "秋季", "冬季")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 60, max_lines=2)
    top = 76 * len(title) + 74
    parts = [
        _group("headline", (56, 44, 1168, 76 * len(title) + 14), _text_lines(60, 104, 60, p["text"], title, line_step=76, weight=400, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tubes", id="tubes-diagram", box=[60, top, 1160, 636 - top], focus=2, items=[{"name": n, "value": v, "goal": 500} for n, v in zip(names, (240, 460, 340, 180))]),
        _group("footer", (56, 664, 1168, 36), _text(60, 690, 22, p["muted"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_neon_media(style: dict[str, Any], sample: SampleContent) -> str:
    import neon_shapes as ns  # noqa: PLC0415 - only this style draws with it

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 60, max_lines=2)
    top = 176 if len(title) == 1 else 250
    step = (684 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 76 * len(title) + 14), _text_lines(60, 104, 60, p["text"], title, line_step=76, weight=400, font_family=_role_font_stack(style, "heading")))]
    paper, sign = ns.Lit(), ns.Sign(glow=0.8)
    for i, (name, color) in zip(range(len(points)), (("star", ns.YELLOW), ("moon", ns.RED), ("fish", ns.MINT))):  # one sign for each point
        r, middle = min(56, step / 2 - 22), top + step * (i + 0.5)
        sign.lit([(124 + r * u, middle + r * v) for u, v in ns.icons()[name]], color, 7)
    sign.hang(paper)
    parts.append(_group("back-signs", (52, top, 156, step * len(points)), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bamboo_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import basket_shapes as bs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((96, 2), (76, 3), (60, 4), (50, 5), (42, 6)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 470, 28, max_lines=2)
    first = 312 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper = Print()
    bs.unfinished(paper, 900, 590)
    parts = [
        _group("back-basket", (0, 40, 1280, 660), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 540, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, bs.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 540, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bs.SPROUT, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document({**style, "palette": {**style["palette"], "bg": bs.NIGHT}}, sample, "cover", "\n".join(parts))


def _flagship_bamboo_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One end round the edge is one, every tenth is dark. Sample figures" if english else "匾边一个篾头是一个，每满十个染深一个；示例数据，仅用于比较风格"
    names = ("Bridge St", "East Lane", "New Block", "Outside") if english else ("桥头街", "河东巷", "新小区", "镇外")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 12), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="trays", id="trays-diagram", box=[60, top, 1160, 650 - top], focus=1, items=[{"name": n, "value": v} for n, v in zip(names, (96, 52, 34, 18))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["muted"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bamboo_media(style: dict[str, Any], sample: SampleContent) -> str:
    import basket_shapes as bs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, layers, x = Print(), bs.Layers(5), 60 + step / 2
    r = step / 2 - 10
    for i in range(len(points)):  # one thing for each point: a tray, a basket, a sieve
        y = top + step * (i + 0.5)
        if i == 0:
            bs.tray(layers, x, y, 24, (r - 8) / 24, seed=2)
        elif i == 1:
            bs.finished(layers, bs.Basket(x, y + r * 0.62, r * 0.66, r * 0.86, r * 0.115, 9, 24, fresh=(6, 7, 8), fine=False, tilt=28))
        else:
            for a, b in bs.sieve(layers, x, y, 1, r * 0.60):
                bs.egg(layers, a, b, r * 0.15, 0.5, 2)
    layers.onto(paper)
    parts.append(_group("back-ware", (56, top, step + 8, step * len(points)), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 930, 32, max_lines=2)
        first = top + step * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 36, 968, 44 * len(lines) + 6), _text_lines(260, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flock_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import flock_shapes as fs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((92, 2), (76, 3), (60, 4), (50, 5), (42, 6)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 330 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 50
    paper, sky = Print(), fs.Sky()
    fs.bank(paper, 250, 44, 5, fs.PEACH)
    fs.bank(paper, 484, 36, 8, p["bg"])
    paper.fill([(1000 + 104 * math.cos(math.pi * i / 50), 566 + 104 * math.sin(math.pi * i / 50)) for i in range(100)], fs.GLOW)
    fs.bank(paper, 600, 14, 4, fs.FAR, 610)
    paper.rect(0, 608, 1280, 112, "#EDAE88")
    fs.glints(paper, (760, 614, 480, 44), 30)
    fs.bank(paper, 660, 14, 3, p["text"])
    fs.reeds(paper, [1130 + i * 61.8 % 150 for i in range(16)], 684, 104, seed=6, lean=-0.16, color=p["text"])
    fs.counter(paper, 640, 656, 0.86, p["text"])
    flock = fs.stream(420, [(660, 96), (780, 110), (930, 160), (1080, 190), (1170, 270), (1130, 370), (1040, 440), (985, 520), (975, 588)], [24, 60, 104, 100, 84, 78, 52, 24, 7], [30, 21, 15, 12.5, 11, 9.5, 8, 6.6, 5.4], sky, seed=11, veil=6)
    fs.lay(paper, flock, p["text"])
    fs.lay(paper, [fs.bird("starling", 690, 330, 40, -0.2, 2)], p["accent"])
    parts = [
        _group("back-sky", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 540, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 540, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document({**style, "palette": {**style["palette"], "bg": fs.CORAL}}, sample, "cover", "\n".join(parts))


def _flagship_flock_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One bird is one, and each has the same room. Sample figures" if english else "画一只就是一只，每只占的天一样大；示例数据，仅用于比较风格"
    names = ("Pier", "Pond", "Willows", "Kiln") if english else ("老码头", "鱼塘", "柳林", "老砖窑")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 68 * len(title) + 56
    parts = [
        _group("headline", (56, 44, 1168, 68 * len(title) + 10), _text_lines(60, 98, 52, p["text"], title, line_step=68, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="flocks", id="flocks-diagram", box=[60, top, 1160, 652 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (42, 70, 120, 330))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flock_media(style: dict[str, Any], sample: SampleContent) -> str:
    import flock_shapes as fs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 224
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper = Print()
    fs.bank(paper, top + step * 1.5, 40, 5, fs.PEACH)
    wires = [top + step * (i + 1) - 40 for i in range(len(points))]
    fs.pole(paper, 116, 720, top + 6, wires, 40, p["text"])
    highs = fs.wires(paper, [((116, y), (1340, y)) for y in wires], 6, p["text"])
    for i, high in enumerate(highs):  # one bird on its own wire for each point
        fs.lay(paper, [fs.bird("perched", 236, high(236), 92, 0, i % 3, i == 1)], p["accent"] if i == 0 else p["text"])
    parts.append(_group("back-wires", (0, top - 10, 1280, 730 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, (text, y) in enumerate(zip(points, wires)):
        lines = _wrap_text(text, 870, 32, max_lines=2)
        first = y - 22 - 42 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (316, first - 36, 908, 42 * len(lines) + 6), _text_lines(320, first, 32, p["text"], lines, line_step=42, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_still_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import still_shapes as st  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((96, 2), (76, 3), (58, 4), (48, 5), (42, 6)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.28, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 236 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 48
    paper = Print()
    st.tabletop(paper, [st.Vessel("bowl", 330, 70, 84, 54, "cream"), *st.gathering(20)], spread=(762, 998))
    tidy(paper)
    parts = [
        _group("back-table", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 540, step * (len(title) - 1) + size * 1.4), _text_lines(64, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 540, 40 * len(subtitle) + 4), _text_lines(66, below, 28, p["muted"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_still_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A vessel is as high as its number. Sample figures" if english else "器物多高，数就多大；示例数据，仅用于比较风格"
    names = ("Spring", "Summer", "Autumn", "Winter") if english else ("春", "夏", "秋", "冬")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 72
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 16), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="vessels", id="vessels-diagram", box=[60, top, 1160, 648 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (240, 60, 180, 320))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_still_media(style: dict[str, Any], sample: SampleContent) -> str:
    import still_shapes as st  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 230
    step = (690 - top) / 3
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper = Print()
    for i, (kind, glaze, radius, high) in zip(range(len(points)), (("jug", "red", 0.24, 0.74), ("round", "sage", 0.34, 0.62), ("bowl", "clay", 0.42, 0.34))):  # one vessel on its own board for each point
        ground = top + step * (i + 1) - 30
        paper.rect(60, ground - 20, 200, 34, st.WOOD_LIGHT)
        paper.rect(60, ground + 14, 200, 8, st.WOOD)
        st.stand(paper, st.View(13, 150, ground), [st.Vessel(kind, 0, 0, step * radius, step * high, glaze, 0.3)], floor=(60, ground - 20, 200, 34), shadow="#B39D80", contact="", among=False)
    tidy(paper)
    parts.append(_group("back-boards", (56, top - 6, 208, step * len(points) + 6), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 890, 32, max_lines=2)
        first = top + step * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (306, first - 36, 918, 44 * len(lines) + 6), _text_lines(310, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pool_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import pool_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((116, 2), (84, 3), (64, 4), (52, 5), (42, 6), (34, 8)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 400, 28, max_lines=2)
    first = 372 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper = Print()
    ps.oblique(paper, (500, 0, 780, 720), (640, 250), tip=17)
    ps.tidy(paper)
    parts = [
        _group("back-pool", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 452, step * (len(title) - 1) + size * 1.4), _text_lines(56, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 32, 410, 40 * len(subtitle) + 4), _text_lines(58, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_pool_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A fingertip is exactly at its number, one float is one metre. Sample figures" if english else "指尖停在几米，数就是几；示例数据，仅用于比较风格"
    names = ("Ana", "Mina", "Ben", "Omar") if english else ("小何", "阿敏", "陈伯", "老秦")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 56
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 8), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lanes", id="lanes-diagram", box=[60, top, 1160, 656 - top], focus=2, total=50, unit="m" if english else "米", items=[{"name": n, "value": v} for n, v in zip(names, (23, 50, 12, 36))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pool_media(style: dict[str, Any], sample: SampleContent) -> str:
    import pool_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 176 if len(title) == 1 else 246
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, lane, water = Print(), (690 - top) / 3, ps.Water(23, 100)
    pool = (0.0, float(top), 400.0, lane * len(points))
    paper.rect(*pool, ps.WATER)
    ps.shine(paper, water, pool)
    for i in range(1, len(points)):  # one lane for each point; the first swimmer is ahead
        rope = Print()
        ps.rope(rope, paper, water, (0, top + lane * i), 20, 20, 0, 6, box=pool)
        paper.layers += rope.layers
    for i in range(len(points)):
        x, y = 372 - 52 * i, top + lane * (i + 0.5)
        ps.wake(paper, x, y, x, 0, 1.1, lane / 2 - 14, seed=i + 2, box=pool)
        ps.swimmer(paper, water, x, y, 0, 1.1, cap=ps.CAPS[i], stroke=("free", "breast", "free")[i], side=1 - i, trunks=i == 1, skin=i, drop=(18, 24), seed=i + 2, box=pool)
    paper.rect(400, top, 14, pool[3], ps.WHITE)
    paper.rect(400, top, 4, pool[3], ps.BLUE)
    ps.tidy(paper)
    parts.append(_group("back-lanes", (0, top, 420, pool[3]), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 740, 32, max_lines=2)
        first = top + lane * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (456, first - 36, 768, 44 * len(lines) + 6), _text_lines(460, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_alpine_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import alpine_shapes as al  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (80, 3), (62, 4), (50, 5), (40, 6), (34, 7)):
        title = _wrap_text(sample.title, 470, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 470, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 430, 28, max_lines=2)
    first = 60 + size * 0.95
    below = first + step * (len(title) - 1) + size * 0.4 + 50
    paper = Print()
    al.sky(paper, ("#1B536D", "#236078", "#2C6D83", al.TEAL, al.MIST), (150, 270, 420, 458))
    al.far_range(paper, 492, 70)
    al.massif(paper, (760, 260), 520, 960, 620, al.FAR, seed=4)
    al.massif(paper, (1190, 236), 960, 1480, 620, al.FAR, seed=9)
    al.massif(paper, (960, 64), 610, 1350, 640, al.NEAR, seed=21, spurs=10)
    al.woods(paper, 600, 24, 1.0, 78, 52, al.WOODS[0])
    al.woods(paper, 640, 20, 3.1, 56, 78, al.WOODS[1])
    al.woods(paper, 702, 12, 0.4, 34, 112, al.WOODS[2])
    al.ropeway(paper, (-20, 668), (962, 72), 0.66, size=1.1, sag=0.03, done=al.INK)
    al.flag(paper, 960, 64)
    al.tidy(paper)
    parts = [
        _group("back-alpine", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, first - size, 500, step * (len(title) - 1) + size * 1.4), _text_lines(64, first, size, al.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (56, below - 32, 460, 40 * len(subtitle) + 4), _text_lines(66, below, 28, al.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_alpine_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A mountain is as high as its number. Sample figures" if english else "山尖多高，数就多大；示例数据，仅用于比较风格"
    names = ("Year 1", "Year 2", "Year 3", "This year") if english else ("第一年", "第二年", "第三年", "今年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 8), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="summits", id="summits-diagram", box=[60, top, 1160, 650 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (120, 290, 410, 538))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_alpine_media(style: dict[str, Any], sample: SampleContent) -> str:
    import alpine_shapes as al  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 190 if len(title) == 1 else 260
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 16), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, step = Print(), (660 - top) / 3  # one camp for each point, the first is the highest
    al.massif(paper, (380, top - 10), -40, 760, 700, al.NEAR, seed=12)
    levels = [660 - step * (len(points) - i - 0.55) for i in range(len(points))]
    spots = [(380 - 300 * (y - top + 10) / (690 - top) + 26, y) for y in levels]
    al.trail(paper, [(30, 690), *spots[::-1]], al.RED, 6)
    for x, y in spots:
        al.tent(paper, x, y + 6, 0.95)
    paper.rect(0, 690, 1280, 30, al.WOODS[1][0])
    al.woods(paper, 694, 3, 2, 46, 32, al.WOODS[1], box=(0, 0, 1280, 720))
    al.tidy(paper)
    parts.append(_group("back-mountain", (0, top - 20, 1280, 740 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, (text, (_, y)) in enumerate(zip(points, spots)):
        lines = _wrap_text(text, 440, 30, max_lines=3)
        first = min(y + 8 - 20 * (len(lines) - 1), 668 - 40 * (len(lines) - 1))
        parts.append(_group(f"point-{i + 1}", (776, first - 32, 460, 40 * len(lines) + 4), _text_lines(780, first, 30, p["text"], lines, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cake_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import cake_shapes as ck  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((108, 2), (84, 3), (64, 4), (52, 5), (42, 6), (34, 8)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 330 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper, cake = Print(), ck.Cake(892, 262, 272, 214)
    paper.rect(0, 0, 1280, 580, ck.WALL)
    paper.rect(0, 580, 1280, 140, ck.TABLE)
    ck.stand(paper, cake, 646)
    ck.cut(paper, cake, 0.18, facing=1.40)
    ck.tidy(paper)
    parts = [
        _group("back-cake", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 470, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 32, 440, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_cake_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A piece is as large as its number. Sample figures" if english else "切多大，就是占多少；示例数据，仅用于比较风格"
    names = ("Goods", "People", "Rent", "Shared") if english else ("原料", "人工", "房租", "分成")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 52
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="wedges", id="wedges-diagram", box=[60, top, 1160, 656 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (35, 30, 20, 15))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cake_media(style: dict[str, Any], sample: SampleContent) -> str:
    import cake_shapes as ck  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 232
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (704 - top) / 3  # one piece of cake for each point
    for i in range(len(points)):
        ck.serving(paper, 210, top + row * (i + 0.5) + row * 0.24, row * 0.80, 0.16, high=row * 0.42, flavour=(ck.BLACK_FOREST, ck.VANILLA, ck.MATCHA)[i], tilt=0.34)
    ck.tidy(paper)
    parts.append(_group("back-plates", (30, top - 10, 380, 726 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 740, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (436, first - 36, 768, 44 * len(lines) + 6), _text_lines(440, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_matchstick_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import match_shapes as ma  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((108, 2), (84, 3), (64, 4), (52, 5), (42, 6), (34, 8)):
        title = _wrap_text(sample.title, 450, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 450, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 340 - (step * (len(title) - 1) + 44 + 40 * len(subtitle)) / 2 + size * 0.40
    below = first + step * (len(title) - 1) + size * 0.4 + 52
    paper = Print()
    ma.glow(paper, 734, 262, 240, p["bg"])
    ma.open_box(paper, 876, 236)
    ma.match(paper, 730, 330, 470, 15, ma.PI / 2 + 0.10, burnt=0.10, lit=True, fire=160, lean=0.03, seed=3)
    ma.sparks(paper, 736, 200, 140, 7, seed=5)
    ma.tidy(paper)
    parts = [
        _group("back-matchbox", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 490, step * (len(title) - 1) + size * 1.4), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 32, 440, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["accent"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_matchstick_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The burnt part is what has been used. Sample figures" if english else "烧掉的那段就是用掉的；示例数据，仅用于比较风格"
    names = ("Shopfront", "Online", "Market", "Members") if english else ("店招改版", "线上课", "夜市摊位", "会员日")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="burnt", id="burnt-diagram", box=[60, top, 1160, 646 - top], focus=2, unit="%", items=[{"name": n, "value": v} for n, v in zip(names, (35, 80, 55, 15))]),
        _group("footer", (56, 664, 900, 36), _text(60, 690, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_matchstick_media(style: dict[str, Any], sample: SampleContent) -> str:
    import match_shapes as ma  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 232
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (704 - top) / 3  # one match for each point, the first already burning
    for i in range(len(points)):
        level = top + row * (i + 0.5) + 16
        if i == 0:
            ma.glow(paper, 112, level - 34, 92, p["bg"])
        ma.match(paper, 92, level, 262, 17, 0.0, burnt=0.12 if i == 0 else 0.0, lit=i == 0, fire=84, lean=0.10, char=ma.ASH, seed=i + 3)
    ma.tidy(paper)
    parts.append(_group("back-matches", (10, top - 20, 360, 740 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 770, 32, max_lines=2)
        first = top + row * (i + 0.5) + 27 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (406, first - 36, 798, 44 * len(lines) + 6), _text_lines(410, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_terrace_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    import terrace_shapes as tr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, q = _palette(style), random.Random(12)
    for size, rows in ((100, 1), (76, 2), (60, 2), (46, 3), (38, 3), (32, 4)):
        title = _wrap_text(sample.title, 1000, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 1000, size, max_lines=rows)
    step, subtitle = size * 1.24, _wrap_text(sample.subtitle, 1000, 28, max_lines=1)
    first = 40 + size * 0.95
    below = first + step * (len(title) - 1) + size * 0.34 + 40
    land = tr.slope(332, 16, seed=232, far=11, near=58)
    look = {spot: tr.RICE if q.random() < 0.22 and spot[0] > 1 else q.choice(tr.GLOW) if q.random() < 0.95 - abs(land.middle(*spot)[0] - 900) / 620 else q.choice((tr.WATER, tr.WATER_DEEP, tr.WATER_PALE)) for spot in tr.order(land)}
    paper = Print()
    tr.crop(paper, [[(-10, 720), (-10, 214), (320, 200), (700, 212), (1290, 196), (1290, 720)]], tr.SKY_PALE)
    paper.fill(tr._oval(1080, 244, 46, sides=48), tr.SUN)
    tr.hills(paper, 284, step=25)
    tr.paint(paper, land, lambda k, j: look[k, j])
    tr.tidy(paper)
    parts = [
        _group("back-terrace", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 1060, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 28, 1060, 42), _text_lines(62, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_terrace_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A step is as high as its number. Sample figures" if english else "一级多高，数就多大；示例数据，仅用于比较风格"
    names = ("Year 10", "Year 20", "Year 30", "Year 40") if english else ("第 10 年", "第 20 年", "第 30 年", "第 40 年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 50
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="stairfields", id="stairs-diagram", box=[60, top, 1160, 654 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (210, 270, 340, 420))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_terrace_media(style: dict[str, Any], sample: SampleContent) -> str:
    import random  # noqa: PLC0415

    import terrace_shapes as tr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 232
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row, q = Print(), (700 - top) / 3, random.Random(9)  # one field for each point: water, rice, harvest
    for i in range(len(points)):
        y = top + row * i + row * 0.24
        deep = row * 0.40
        paper.fill([(92, y), (344, y), (366, y + deep), (60, y + deep)], tr.GRASS)
        paper.fill([(99, y + 6), (336, y + 6), (350, y + deep - 5), (77, y + deep - 5)], (tr.WATER_PALE, tr.WATER, tr.GOLD)[i])
        tr._bank(paper, 60, y + deep, 306, row * 0.24, q)
        for line in range(2 if i else 0):
            for c in range(9):
                tr.seedling(paper, 104 + c * 27 - line * 9, y + deep * (0.46 + 0.36 * line), 20 + 14 * i, color=tr.RICE_DARK if i == 1 else tr.GOLD_DARK, seed=i * 40 + line * 9 + c)
        if i == 0:
            tr.farmer(paper, 212, y + deep * 0.62, row / 150, water=tr.mix(tr.WATER, tr.INK, 0.18))
    tr.tidy(paper)
    parts.append(_group("back-fields", (50, top - 14, 330, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 770, 32, max_lines=2)
        first = top + row * (i + 0.5) + 19 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (416, first - 36, 788, 44 * len(lines) + 6), _text_lines(420, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_fan_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import fan_shapes as fn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 60 + size * 0.95
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    fan = fn.spread(1010, 700, 540, 0.86, 26)  # the right end leaves the page
    paper = Print()
    fn.shade(paper, fan)
    fn.ribs(paper, fan)
    fn.leaf(paper, fan)
    fn.sun(paper, fan, 0.60, 0.68, 0.22)
    fn.ranges(paper, fan)
    fn.waves(paper, fan)
    fn.on_leaf(paper, fan, fn.crane(), 0.36, 0.66, 0.18)
    fn.on_leaf(paper, fan, fn.crane(), 0.20, 0.52, 0.13)
    fn.guards(paper, fan)
    page = Print()
    for color, shapes in paper.layers:
        fn.crop(page, shapes, color)
    fn.tidy(page)
    parts = [
        _group("back-fan", (0, 0, 1280, 720), "\n".join(page.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 600, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, p["text"], subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_fan_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A fan is open as far as its number. Sample figures" if english else "扇子打开多大，数就多大；示例数据，仅用于比较风格"
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="openfans", id="fans-diagram", box=[50, top, 1180, 640 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(("2022", "2023", "2024", "2025"), (1200, 1900, 2600, 3400))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_fan_media(style: dict[str, Any], sample: SampleContent) -> str:
    import fan_shapes as fn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (700 - top) / 3  # one fan for each point: a sun, waves, a crane
    r = min(142, row * 0.80)
    for i in range(len(points)):
        fan = fn.spread(210, top + row * i + row * 0.5 + r * 0.44, r, 0.94, 14)
        fn.shade(paper, fan, by=(7, 9))
        fn.ribs(paper, fan)
        fn.leaf(paper, fan, (fn.TEAL, fn.RIB, "#3B5B45")[i])
        if i == 0:
            fn.sun(paper, fan, 0.5, 0.55, 0.26)
        elif i == 1:
            fn.waves(paper, fan, 3, 9, size=0.17, dark=fn.RIB)
        else:
            fn.on_leaf(paper, fan, fn.crane(), 0.52, 0.48, 0.34)
        fn.guards(paper, fan)
    fn.tidy(paper)
    parts.append(_group("back-fans", (40, top - 14, 350, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 770, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (426, first - 36, 788, 44 * len(lines) + 6), _text_lines(430, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_deepsea_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import deepsea_shapes as ds  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p = _palette(style)
    for size, rows in ((104, 2), (80, 2), (64, 3), (52, 4), (42, 6)):
        title = _wrap_text(sample.title, 640, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 640, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = (372 if len(title) < 5 else 330) + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    levels = (60, 116, 176, 250, 336, 450, 580)
    paper = Print()
    ds.water(paper, levels)
    ds.beams(paper, levels, ds.WATER, ((620, 700, 420, 640), (900, 960, 800, 940), (1090, 1190, 1130, 1310)), 724)
    ds.whale(paper, 800, 218, 0.92)
    ds.submarine(paper, 1040, 560)
    ds.bubbles(paper, 1174, 530, 150, 7, "#5F9FB0")
    ds.jelly(paper, 1200, 420, 0.8)
    ds.seabed(paper, 700)
    ds.tidy(paper)
    parts = [
        _group("back-sea", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 720, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, p["text"], title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 640, 38 * len(subtitle) + 4), _text_lines(62, below, 28, p["text"], subtitle, line_step=38, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _deepsea_water(levels: tuple[float, ...]) -> str:
    import deepsea_shapes as ds  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    paper = Print()
    ds.water(paper, levels, ds.WATER[3:], high=7)
    return _group("back-water", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"')


def _flagship_deepsea_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A bell hangs as deep as its number. Sample figures" if english else "挂多深，数就多大；示例数据，仅用于比较风格"
    names = ("Round 1", "Round 2", "Round 3", "Round 4") if english else ("第一轮", "第二轮", "第三轮", "第四轮")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _deepsea_water((180, 330, 480, 610)),
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="divebells", id="bells-diagram", box=[60, top, 1160, 650 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (4, 11, 19, 27))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_deepsea_media(style: dict[str, Any], sample: SampleContent) -> str:
    import deepsea_shapes as ds  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_deepsea_water((190, 350, 510, 630)), _group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3  # deeper with every point: a jellyfish, the submarine, the anglerfish
    for i in range(len(points)):
        middle, k = top + row * (i + 0.5), row / 180
        if i == 0:
            ds.jelly(paper, 214, middle - 22 * k, 1.35 * k, long=74)
        elif i == 1:
            ds.submarine(paper, 200, middle + 14 * k, 1.15 * k, left=False)
        else:
            ds.angler(paper, 206, middle + 16 * k, 1.0 * k, left=False, body="#2B5672")
    ds.tidy(paper)
    parts.append(_group("back-company", (40, top - 14, 350, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 770, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (426, first - 36, 788, 44 * len(lines) + 6), _text_lines(430, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bookshelf_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import bookshelf_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 130 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, bk.WALL)
    paper.rect(690, 0, 590, 720, bk.RECESS)
    for shelf, seed in ((214, 61), (456, 62), (698, 63)):
        end = bk.row(paper, 710, 960 if shelf == 214 else 1130 if shelf == 698 else 1290, shelf, 214, seed=seed)
        if shelf == 214:
            bk.plant(paper, end + 104, shelf)
            bk.row(paper, end + 206, 1290, shelf, 214, seed=64)
        if shelf == 698:
            bk.book(paper, end + 34, shelf, 34, 186, bk.CLOTH[3], turn=-0.15, kind=1, seed=3)
            bk.row(paper, end + 74, 1290, shelf, 214, seed=65)
        bk.board(paper, 690, shelf, 590)
    bk.post(paper, 668, 0, 720)
    page = Print()
    for color, shapes in paper.layers:
        bk.crop(page, shapes, color)
    bk.tidy(page)
    parts = [
        _group("back-shelf", (0, 0, 1280, 720), "\n".join(page.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 600, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bk.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bk.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_bookshelf_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A book is as high as its number. Sample figures" if english else "一本书多高，数就多大；示例数据，仅用于比较风格"
    names = ("Spring", "Summer", "Autumn", "Winter") if english else ("春天", "夏天", "秋天", "冬天")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 50
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="bookspines", id="spines-diagram", box=[90, top, 1100, 650 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (14, 19, 26, 33))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bookshelf_media(style: dict[str, Any], sample: SampleContent) -> str:
    import bookshelf_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one shelf for each point: a few spines, an open book, a pile with a mug
    for i in range(len(points)):
        shelf, high = top + row * (i + 1) - 24, row - 40
        if i == 0:
            bk.row(paper, 66, 346, shelf, high, seed=71, wide=(18, 22, 26, 30, 36))
        elif i == 1:
            bk.open_book(paper, 204, shelf, min(0.74, high / 90))
        else:
            for n, (wide, cloth) in enumerate(((220, 4), (196, 0), (206, 1))):
                bk.flat(paper, 96 + (220 - wide) / 2, shelf - n * high * 0.22, wide, high * 0.22, bk.CLOTH[cloth], seed=n)
            bk.mug(paper, 206, shelf - high * 0.66, high / 150)
        bk.board(paper, 50, shelf, 312, thick=14, shadow=None)
    bk.tidy(paper)
    parts.append(_group("back-shelves", (40, top - 14, 350, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 770, 32, max_lines=2)
        first = top + row * (i + 0.5) + 7 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (426, first - 36, 788, 44 * len(lines) + 6), _text_lines(430, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_umbrella_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import umbrella_shapes as um  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 110 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    keep = (40.0, 60.0, 590.0, below + 40 * len(subtitle) - 60)
    street = Print()
    um.stones(street)
    um.ripples(street, 70, (0, 0, 1280, 720), "#8294A0", seed=9, keep=keep)
    um.puddle(street, 700, 610, 142, 88)
    for x, y, r, cloth, turn in ((750, 96, 84, (um.ASH,), 0.3), (930, 84, 90, (um.CORAL, um.CREAM), 0.1), (1150, 104, 106, (um.NAVY,), 0.2), (800, 300, 94, (um.OCHRE,), 0.18), (1020, 316, 118, (um.TEAL, um.TEAL, um.CREAM, um.CREAM), 0.05), (1234, 350, 88, (um.WINE,), 0.35), (930, 560, 90, (um.ASH,), 0.0), (1146, 570, 112, (um.NAVY, um.CREAM), 0.12)):
        um.brolly(street, x, y, r, cloth, turn=turn)
    um.ring(street, 692, 610, 76, 56, um.PALE, 2.4)
    um.brolly(street, 692, 610, 50, (um.YELLOW,), turn=0.3, shadow="#6E8791")
    um.rain(street, 50, (0, 0, 1280, 720), "#93A4AE", keep=keep)
    page = Print()
    for color, shapes in street.layers:
        um.crop(page, shapes, color)
    um.tidy(page)
    parts = [
        _group("back-street", (0, 0, 1280, 720), "\n".join(page.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 600, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, um.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, um.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_umbrella_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The water stands as high as the number. Sample figures" if english else "水面多高，数就多大；示例数据，仅用于比较风格"
    names = ("April", "May", "June", "July") if english else ("四月", "五月", "六月", "七月")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 60
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="raingauges", id="gauges-diagram", box=[90, top, 1100, 650 - top], focus=3, items=[{"name": n, "value": v} for n, v in zip(names, (90, 150, 270, 210))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_umbrella_media(style: dict[str, Any], sample: SampleContent) -> str:
    import umbrella_shapes as um  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one strip of wet street down the left, one umbrella for each point
    street = Print()
    um.stones(street, (0, top - 20, 330, 740 - top), wide=94, high=48)
    um.ripples(street, 22, (0, top - 20, 330, 740 - top), "#8294A0", seed=5)
    for i in range(len(points)):
        um.brolly(street, 150 + (46 if i % 2 else 0), top + row * (i + 0.5) - 4, row * 0.40, ((um.YELLOW,), (um.TEAL, um.CREAM), (um.NAVY,))[i], turn=0.1 + i * 0.2)
    for color, shapes in street.layers:
        um.crop(paper, shapes, color, (0, top - 20, 330, 740 - top))
    um.tidy(paper)
    parts.append(_group("back-street", (0, top - 20, 330, 740 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 800, 32, max_lines=2)
        first = top + row * (i + 0.5) + 7 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (396, first - 36, 818, 44 * len(lines) + 6), _text_lines(400, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_chess_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import chess_shapes as cs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 6)):
        title = _wrap_text(sample.title, 620, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 620, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=1)
    first = 56 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.30 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, cs.DUSK)
    paper.fill(cs._oval(1000, 250, 226, 0, 72), cs.SUN)
    at = cs.field(paper, 372, middle=690)
    stand = (("queen", 2.7, 2.55, cs.PLUM), ("king", 1.05, 1.55, cs.PLUM), ("pawn", -0.72, 1.2, cs.IVORY))
    for kind, u, z, _ in stand:
        x, y, k = at(u, z)
        cs.cast(paper, kind, x, y, k * 1.02)
    for kind, u, z, color in stand:
        x, y, k = at(u, z)
        cs.piece(paper, kind, x, y, k * 1.02, color)
    cs.tidy(paper)
    parts = [
        _group("back-field", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 660, step * (len(title) - 1) + size * 1.32), _text_lines(60, first, size, cs.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 600, 44), _text_lines(62, below, 28, cs.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_chess_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A pawn has walked as far as its number. Sample figures" if english else "棋子走多远，数就多大；示例数据，仅用于比较风格"
    names = ("Firm A", "Firm B", "Firm C", "Firm D") if english else ("甲家", "乙家", "丙家", "丁家")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 50
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="boardlanes", id="lanes-diagram", box=[60, top, 1140, 650 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (8, 12, 19, 27))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_chess_media(style: dict[str, Any], sample: SampleContent) -> str:
    import chess_shapes as cs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one piece for each point, each on a short piece of board
    for i, kind in enumerate(("rook", "knight", "queen")[: len(points)]):
        foot, k = top + row * (i + 1) - 26, (row - 46) / cs.HEIGHT[("rook", "knight", "queen")[i]]
        for n in range(8):
            paper.rect(60 + n * 32, foot, 32, 14, (cs.LIGHT, cs.GREEN)[n % 2])
        cs.piece(paper, kind, 188, foot + 1, k, cs.CLAY if i == 0 else cs.PLUM, foot=False)
    cs.tidy(paper)
    parts.append(_group("back-pieces", (50, top - 14, 280, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 800, 32, max_lines=2)
        first = top + row * (i + 0.5) + 7 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (396, first - 36, 818, 44 * len(lines) + 6), _text_lines(400, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_stamp_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import stamp_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 110 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, ps.KRAFT)
    ps.airmail(paper)
    ps.stamp(paper, 1150, 216, 260, "bird", turn=0.10)
    ps.stamp(paper, 738, 548, 230, "flower", turn=-0.09)
    ps.stamp(paper, 1150, 524, 270, "lighthouse", turn=-0.07)
    ps.stamp(paper, 938, 330, 440, "flight", turn=-0.045)
    ps.postmark(paper, 1010, 552, 74, tail=1.8)
    ps.tidy(paper)
    parts = [
        _group("back-desk", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 600, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ps.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ps.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_stamp_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A strip is as long as its number. Sample figures" if english else "一条邮票多长，数就多大；示例数据，仅用于比较风格"
    names = ("Year 1", "Year 2", "Year 3", "Year 4") if english else ("第一年", "第二年", "第三年", "第四年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 50
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 6), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="stampstrips", id="strips-diagram", box=[90, top, 1100, 650 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (4, 9, 16, 24))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_stamp_media(style: dict[str, Any], sample: SampleContent) -> str:
    import stamp_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one stamp for each point
    for i in range(len(points)):
        ps.stamp(paper, 170 + (52 if i % 2 else 0), top + row * (i + 0.5), row - 16, ("lighthouse", "sail", "bird")[i], turn=(-0.05, 0.05, -0.03)[i])
    ps.tidy(paper)
    parts.append(_group("back-stamps", (60, top - 14, 270, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 800, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (396, first - 36, 818, 44 * len(lines) + 6), _text_lines(400, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kite_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import kite_shapes as kt  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 530, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 530, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 110 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, kt.SKY)
    for r, tone in ((330, kt.GLOW), (232, kt.HALO)):
        kt.crop(paper, [kt._oval(1010, 250, r, sides=72)], tone)
    kt.cloud(paper, 1190, 556, 1.15)
    kt.hills(paper)
    kt.cord(paper, [(254, 564), (460, 572), (720, 500), (928, 312)])
    kt.swallow(paper, 932, 326, 0.74, turn=0.16)
    kt.flyer(paper, 238, 642)
    kt.tidy(paper)
    parts = [
        _group("back-sky", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, kt.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, kt.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_kite_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A kite flies as high as its number. Sample figures" if english else "风筝飞多高，数就多大；示例数据，仅用于比较风格"
    names = ("City 1", "City 2", "City 3", "City 4") if english else ("第一座城", "第二座城", "第三座城", "第四座城")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="kiteheights", id="kites-diagram", box=[90, top + 4, 1100, 646 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (120, 210, 340, 520))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kite_media(style: dict[str, Any], sample: SampleContent) -> str:
    import kite_shapes as kt  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one kite for each point
    for i in range(len(points)):
        y = top + row * (i + 0.5)
        if i == 0:
            kt.swallow(paper, 200, y - 12, 0.30, turn=0.08)
        elif i == 1:
            kt.carp(paper, 196, y, 0.52, turn=-0.06)
        else:
            kt.butterfly(paper, 200, y, 0.46, turn=0.06)
    kt.tidy(paper)
    parts.append(_group("back-kites", (60, top - 14, 280, 722 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 800, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (396, first - 36, 818, 44 * len(lines) + 6), _text_lines(400, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_vinyl_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import vinyl_shapes as vs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (84, 2), (68, 3), (54, 4), (44, 6), (36, 8)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 104 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, vs.CREAM)
    vs.bands(paper, 900, 392, 388, 48)
    vs.record(paper, 900, 384, 304, tracks=4)
    vs.tonearm(paper, (1196, 92), (1068, 530))
    vs.tidy(paper)
    parts = [
        _group("back-record", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 510, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, vs.BROWN, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, vs.BROWN, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_vinyl_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A pile is as high as its number. Sample figures" if english else "一摞唱片多高，数就多大；示例数据，仅用于比较风格"
    names = ("Year 1", "Year 4", "Year 7", "Year 10") if english else ("第一年", "第四年", "第七年", "第十年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="vinylstacks", id="stacks-diagram", box=[110, top + 4, 1060, 646 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (600, 1500, 2600, 4200))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_vinyl_media(style: dict[str, Any], sample: SampleContent) -> str:
    import vinyl_shapes as vs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one sleeve for each point
    for i in range(len(points)):
        vs.sleeve(paper, 140, top + row * (i + 0.5), row - 28, ("sun", "wave", "flower")[i], out=0.34)
    vs.tidy(paper)
    parts.append(_group("back-sleeves", (56, top - 6, 300, 712 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 820, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (376, first - 36, 838, 44 * len(lines) + 6), _text_lines(380, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flapboard_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import flap_shapes as fl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    square = all(ord(c) > 0x2E80 for c in sample.title)  # one flap for one character needs full-width characters
    if square and 2 <= len(sample.title) <= 5:
        title, size = [sample.title], {5: 144}.get(len(sample.title), 164)
    else:
        for size, rows in ((104, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
            title = _wrap_text(sample.title, 700, size, max_lines=9)
            if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
                break
        else:
            title = _wrap_text(sample.title, 700, size, max_lines=rows)
        square = False
    paper, cut = Print(), Print()
    paper.rect(0, 0, 1280, 720, fl.HALL)
    fl.frame(paper)
    fl.clock(paper, 1040, 226, 134, 9, 5)
    step = size * 1.34 if square else size * 1.36
    if square:
        boxes, first = fl.flaps(paper, 62, 96, size, len(title[0]))
    else:
        boxes = [fl.flap(paper, 62, 76 + step * i, max(text_width(line, size, bold=True) for line in title) + 44, step - 8) for i, line in enumerate(title)]
        first = 76 + (step - 8) / 2 + size * 0.36
    if size >= 44:
        fl.seams(cut, boxes)
    left, bottom = 62 if square else 84, boxes[-1][1] + boxes[-1][3]
    subtitle = _wrap_text(sample.subtitle, 760, 28, max_lines=1)
    shown = min(3, int((680 - bottom - 70) // 72))
    for i in range(shown):  # quiet rows, nothing written: what is on them is for the deck to say
        y = 676 - 72 * (shown - i)
        for x, w in ((62, 150), (226, 460), (700, 260), (974, 160)):
            fl.flap(paper, x, y, w, 58)
        fl.lamp(paper, 1180, y + 29, 13, (fl.YELLOW, fl.GREEN, fl.DIM)[i])
    fl.tidy(paper)
    parts = [
        _group("back-board", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (left - 8, first - size, 780, step * (len(title) - 1) + size * 1.34), _text_lines(left, first, size, fl.YELLOW, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, bottom + 18, 800, 44), _text_lines(64, bottom + 50, 28, fl.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    if cut.paths():
        parts.insert(2, _group("back-seams", (0, 0, 1280, 720), "\n".join(cut.paths()), extra_attrs='data-pptx-role="decoration"'))
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_flapboard_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A strip is lit as far as its number. Sample figures" if english else "亮多长，数就多大；示例数据，仅用于比较风格"
    names = ("March", "June", "August", "October") if english else ("三月", "六月", "八月", "十月")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="flapstrips", id="strips-diagram", box=[60, top + 14, 1150, 626 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (120, 260, 410, 780))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flapboard_media(style: dict[str, Any], sample: SampleContent) -> str:
    import flap_shapes as fl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 160 if len(title) == 1 else 232
    paper = Print()  # one row for each point
    rows = fl.table(paper, len(points), (120, 960), (60, top, 1092, 672 - top))
    for i, line in enumerate(rows):
        fl.lamp(paper, line[0][0] + 60, line[0][1] + line[0][3] / 2, 20, (fl.YELLOW, fl.GREEN, fl.CREAM)[i])
    fl.tidy(paper)
    parts = [
        _group("back-rows", (54, top - 6, 1110, 684 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading"))),
    ]
    for i, (text, line) in enumerate(zip(points, rows)):
        x, y, _, h = line[1]
        words = _wrap_text(text, 890, 32, max_lines=2)
        first = y + h / 2 + 11 - 22 * (len(words) - 1)
        parts.append(_group(f"point-{i + 1}", (x + 28, first - 36, 900, 44 * len(words) + 6), _text_lines(x + 32, first, 32, fl.CREAM, words, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_tangram_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import tangram_shapes as tg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (84, 2), (68, 3), (54, 4), (44, 6), (36, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 100 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, tg.BLUE)
    paper.rect(0, 618, 1280, 102, tg.NIGHT)
    paper.fill([(850, 622), (1216, 622), (1280, 650), (1280, 686), (1000, 686)], "#122F63")
    tg.figure(paper, "cat", 936, 622, 92)
    tg.tidy(paper)
    parts = [
        _group("back-cat", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 560, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, tg.IVORY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, tg.YELLOW, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_tangram_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A part is as large as its share. Sample figures" if english else "一块多大，就占多少；示例数据，仅用于比较风格"
    names = ("Product", "Engineering", "Operations", "Design", "Support") if english else ("产品", "工程", "运营", "设计", "客服")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tangramshare", id="share-diagram", box=[62, top + 14, 1080, 630 - top], focus=1, items=[{"name": n, "value": v} for n, v in zip(names, (40, 25, 15, 12, 8))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_tangram_media(style: dict[str, Any], sample: SampleContent) -> str:
    import tangram_shapes as tg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (696 - top) / 3  # one figure for each point, all of the same seven pieces
    for i in range(len(points)):
        name = ("house", "fish", "cat")[i]
        tg.figure(paper, name, 170, top + row * (i + 1) - 18, (row - 34) / 6, tones={"square": tg.SKY})
    tg.tidy(paper)
    parts.append(_group("back-figures", (56, top - 6, 240, 712 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 880, 32, max_lines=2)
        first = top + row * (i + 0.5) + 11 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (326, first - 36, 890, 44 * len(lines) + 6), _text_lines(330, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_harbor_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import harbor_shapes as hb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 460, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 460, size, max_lines=rows)
    step, subtitle = size * 1.2, _wrap_text(sample.subtitle, 460, 28, max_lines=2)
    first = 76 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 44
    paper = Print()
    paper.rect(0, 0, 1280, 720, hb.SKY)
    paper.fill(hb._oval(1010, 250, 190, sides=72), hb.SUN)
    hb.crane(paper, 1130, 650)
    hb.ship(paper, 430, 622, 0.94)
    hb.sea(paper, 622)
    hb.tidy(paper)
    parts = [
        _group("back-port", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 490, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, hb.NAVY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 490, 40 * len(subtitle) + 4), _text_lines(62, below, 28, hb.NAVY, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_harbor_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A pile is as high as its number. Sample figures" if english else "一摞多高，数就多大；示例数据，仅用于比较风格"
    names = ("Year 1", "Year 2", "Year 4", "Year 6") if english else ("第一年", "第二年", "第四年", "第六年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="harborstacks", id="stacks-diagram", box=[110, top + 4, 1060, 646 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (420, 980, 1900, 3600))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_harbor_media(style: dict[str, Any], sample: SampleContent) -> str:
    import harbor_shapes as hb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3  # one lorry for each point
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        hb.truck(paper, 60, foot, min(1.0, (row - 30) / 116), load=(hb.RED, hb.OCHRE, hb.TEAL)[i])
        paper.rect(56, foot, 1164, 3, p["border"])
    hb.tidy(paper)
    parts.append(_group("back-trucks", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (372, first - 36, 846, 44 * len(lines) + 6), _text_lines(376, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lantern_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import lantern_shapes as ln  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (88, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 470, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 470, size, max_lines=rows)
    step, subtitle = size * 1.17, _wrap_text(sample.subtitle, 470, 28, max_lines=2)
    first = 70 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper, lamps = Print(), ((640, 206, 0.78), (806, 276, 1.10), (1006, 196, 0.86), (1168, 300, 1.0))
    paper.rect(0, 0, 1280, 720, ln.NIGHT)
    ln.moon(paper, 890, 300, 320)
    ln.street(paper, 560)
    ln.water(paper, 556, [(x, k) for x, _, k in lamps])
    for x, y, k in lamps:
        paper.rect(x - 1.6, 0, 3.2, y - 66 * k, ln.ROPE)
        ln.lamp(paper, x, y, k)
    ln.tidy(paper)
    parts = [
        _group("back-street", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 500, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ln.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 500, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ln.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_lantern_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A string is as long as its number. Sample figures" if english else "一串多长，数就多大；示例数据，仅用于比较风格"
    names = ("Before", "Year 1", "Year 2", "Year 3") if english else ("开街前", "第一年", "第二年", "第三年")
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lampstrings", id="strings-diagram", box=[110, top + 14, 1060, 636 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (9, 14, 23, 41))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lantern_media(style: dict[str, Any], sample: SampleContent) -> str:
    import lantern_shapes as ln  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3  # one lantern of its own kind for each point
    k = min(0.80, (row - 22) / 194)
    for i, draw in enumerate((ln.lamp, ln.palace, ln.melon)[: len(points)]):
        draw(paper, 146, top + row * (i + 0.5) - 25 * k, k)
        if i:
            paper.rect(260, top + row * i, 960, 2, p["border"])
    ln.tidy(paper)
    parts.append(_group("back-lamps", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 940, 34, max_lines=2)
        first = top + row * (i + 0.5) + 8 - 23 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (256, first - 38, 962, 46 * len(lines) + 6), _text_lines(260, first, 34, p["text"], lines, line_step=46, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flask_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import flask_shapes as fk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (84, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 510, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 510, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 510, 28, max_lines=2)
    first = 70 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, fk.MINT)
    fk.tiles(paper)
    fk.bench(paper)
    fk.stand(paper, 1072, 604, 484, -208, 322)
    fk.pipe(paper, [(864, 220), (864, 132), (1146, 132), (1146, 360)], inside=fk.CORAL)
    fk.vessel(paper, "ball", 864, 512, 1.02, full=0.36, color=fk.CORAL)
    fk.vessel(paper, "cone", 1146, 592, 0.92, full=0.42, color=fk.AMBER)
    fk.burner(paper, 864, 604)
    fk.vessel(paper, "beaker", 670, 604, 0.78, full=0.44, color=fk.VIOLET)
    fk.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 540, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, fk.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 540, 40 * len(subtitle) + 4), _text_lines(62, below, 28, fk.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_flask_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The liquid is as high as its number. Sample figures" if english else "液面多高，数就多大；示例数据，仅用于比较风格"
    names = ('Trial 1', 'Trial 3', 'Trial 6', 'Trial 9') if english else ('第一次', '第三次', '第六次', '第九次')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="flasklevels", id="levels-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (1, 2.5, 4, 8))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_flask_media(style: dict[str, Any], sample: SampleContent) -> str:
    import flask_shapes as fk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        kind, k = ("cone", "beaker", "ball")[i], min(0.72, (row - 30) / 270)
        fk.vessel(paper, kind, 160, foot, k * (1.25 if kind == "beaker" else 0.9 if kind == "ball" else 1), full=0.42, color=(fk.CORAL, fk.AMBER, fk.TEAL)[i])
        paper.rect(56, foot, 1164, 3, p["border"])
    fk.tidy(paper)
    parts.append(_group("back-glass", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 922, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (286, first - 36, 928, 44 * len(lines) + 6), _text_lines(290, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_steamer_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import steamer_shapes as sr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((108, 2), (88, 2), (68, 3), (54, 4), (44, 5), (36, 7)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 70 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, sr.JADE)
    sr.tiles(paper)
    for x, y, h, k in ((664, 372, 230, 1.2), (734, 384, 170, 0.9), (886, 176, 140, 1.0), (970, 172, 110, 0.9), (1126, 416, 220, 1.1)):
        sr.steam(paper, x, y, h, k)
    sr.table(paper)
    for x, w, n, kind in ((926, 196, 6, 1), (690, 206, 3, 0), (1152, 186, 2, 2)):
        paper.fill(sr._oval(x + 14, 642, w * 0.60, 13, 50), sr.SHADE)
        sr.serving(paper, x, 640 - n * 66, w, kind)
        for j in range(n):
            sr.basket(paper, x, 640 - j * 66, w, 66)
    sr.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sr.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sr.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_steamer_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A pile is as high as its number. Sample figures" if english else "一摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Week 1', 'Week 4', 'Week 8', 'Week 12') if english else ('第一周', '第四周', '第八周', '第十二周')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="steampiles", id="piles-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (120, 260, 480, 860))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_steamer_media(style: dict[str, Any], sample: SampleContent) -> str:
    import steamer_shapes as sr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        wide = min(200.0, (row - 26) / 0.60)
        sr.serving(paper, 170, foot - wide * 0.33, wide, i)
        sr.basket(paper, 170, foot, wide, wide * 0.33)
        paper.rect(56, foot, 1164, 3, p["border"])
    sr.tidy(paper)
    parts.append(_group("back-steamers", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 892, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (316, first - 36, 898, 44 * len(lines) + 6), _text_lines(320, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cabinet_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import cabinet_shapes as ca  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (84, 2), (66, 3), (52, 4), (42, 6), (34, 8)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 440, 28, max_lines=2)
    first = 64 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, ca.PAPER)
    paper.rect(560, 0, 720, 616, ca.FRAME)
    paper.rect(560, 0, 16, 616, ca.mix(ca.FRAME, "#FFFFFF", 0.10))
    spots = ca.cabinet(paper, (594, 36, 700, 536), 5, 4, skip=[(1, 2)], quiet=[(2, 2)])
    ca.pulled(paper, *spots[1, 2])
    ca.counter(paper)
    ca.packet(paper, 396, 650, 0.72)
    ca.packet(paper, 500, 650, 0.60)
    ca.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 470, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ca.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 470, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ca.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_cabinet_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A jar is as full as its number. Sample figures" if english else "一罐多满，数就多大；示例数据，仅用于比较风格"
    names = ('Too slow', 'Unclear', 'Wrong item', 'Late refund') if english else ('等太久', '说不清', '发错货', '退款慢')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="herbjars", id="jars-diagram", box=[110, top + 6, 1060, 644 - top], focus=1, items=[{"name": n, "value": v} for n, v in zip(names, (46, 28, 17, 9))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_cabinet_media(style: dict[str, Any], sample: SampleContent) -> str:
    import cabinet_shapes as ca  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ca.packet(paper, 150, foot, min(1.05, (row - 32) / 122), label=(ca.RED, ca.BRASS, "#5E6E4A")[i])
        paper.rect(56, foot, 1164, 3, p["border"])
    ca.tidy(paper)
    parts.append(_group("back-packets", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 932, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (276, first - 36, 938, 44 * len(lines) + 6), _text_lines(280, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_piano_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import piano_shapes as pn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((88, 2), (72, 2), (56, 3), (46, 4), (38, 6), (30, 8)):
        title = _wrap_text(sample.title, 420, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 420, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 60 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, "#E9B7A6")
    paper.fill([(620, 0), (1280, 0), (1280, 720), (480, 720)], pn.ROSE)
    pn.grand(paper, 600, 118, 0.9)
    pn.stool(paper, 516, 268, 0.9)
    pn.sheet(paper, 1130, 600, 0.9, turn=-0.16)
    pn.sheet(paper, 1206, 512, 0.9, turn=0.22)
    pn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 450, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pn.EBONY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 450, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pn.EBONY, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_piano_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A string is as long as its number. Sample figures" if english else "弦多长，数就多大；示例数据，仅用于比较风格"
    names = ('Month 1', 'Month 2', 'Month 3', 'Day 100') if english else ('第一月', '第二月', '第三月', '第一百天')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="pianostrings", id="strings-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (12, 31, 58, 86))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_piano_media(style: dict[str, Any], sample: SampleContent) -> str:
    import piano_shapes as pn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        high = min(150.0, row - 26)
        paper.rect(70, foot - high, 160, high, pn.EBONY)
        pn.keyboard(paper, (76, foot - high + 6, 148, high - 12), 4, pressed=(i + 1,))
        paper.rect(56, foot, 1164, 3, p["border"])
    pn.tidy(paper)
    parts.append(_group("back-keys", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 932, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (276, first - 36, 938, 44 * len(lines) + 6), _text_lines(280, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_honeycomb_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import honeycomb_shapes as hc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((96, 2), (76, 2), (58, 3), (48, 4), (38, 6), (30, 8)):
        title = _wrap_text(sample.title, 430, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 430, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 430, 28, max_lines=2)
    first = 60 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    art = hc.Trimmed(paper)
    hc.clover(art, 1180, 640, 730, 0.62, bend=6, leaves=False)
    hc.open_box(art, 560, 588, 700, 70)
    held = hc.Turned(art, 910, 150, 1, -0.045)
    hc.frame(held, -286, 38, 44, 58, 35)
    hc.glove(held, 0, 1, 0.9)
    hc.bee(art, *held.at(250, -36), 0.9, turn=0.045, flip=True, fly=False)
    hc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 460, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, hc.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 460, 40 * len(subtitle) + 4), _text_lines(62, below, 28, hc.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_honeycomb_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The honey stands as high as its number. Sample figures" if english else "罐里的蜜有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Spring', 'Summer', 'Autumn', 'Year end') if english else ('春天', '夏天', '秋天', '年底')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="honeyjars", id="jars-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (12, 35, 61, 93))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_honeycomb_media(style: dict[str, Any], sample: SampleContent) -> str:
    import honeycomb_shapes as hc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        high = min(120.0, row - 30)
        hc.fill(paper, 3, i + 1, (66, foot - high - 4, 210, high))
        paper.rect(56, foot, 1164, 3, p["border"])
    hc.tidy(paper)
    parts.append(_group("back-cells", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 902, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (306, first - 36, 908, 44 * len(lines) + 6), _text_lines(310, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ferris_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import ferris_shapes as fr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((88, 2), (72, 2), (56, 3), (46, 4), (38, 6), (30, 8)):
        title = _wrap_text(sample.title, 420, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 420, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 420, 28, max_lines=2)
    first = 60 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    frame = fr.Window(paper)
    fr.sky(frame, first=560, last=620, seed=2)
    fr.trees(frame, 650)
    frame.rect(0, 648, 1280, 72, fr.PATH)
    fr.wheel(frame, 1000, 311, 304, turn=5 / 12, ground=706, size=1.0)
    frame.rect(0, 706, 1280, 14, fr.GROUND)
    fr.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 450, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, fr.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 450, 40 * len(subtitle) + 4), _text_lines(62, below, 28, fr.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_ferris_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A full turn is 100; each wheel has turned as far as its number. Sample figures" if english else "转满一圈是 100，转过多少就是多少；示例数据，仅用于比较风格"
    names = ('Winter', 'Spring', 'Autumn', 'Summer') if english else ('冬', '春', '秋', '夏')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="wheelturns", id="turns-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (22, 46, 63, 91))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ferris_media(style: dict[str, Any], sample: SampleContent) -> str:
    import ferris_shapes as fr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        k = min(1.7, (row - 40) / 81)
        fr.truss(fr.Window(paper, (56, foot - 81 * k - 8, 270, 60)), 191, foot - 81 * k + 800, 800, start=0.44, end=0.56, deep=14, k=0.6)
        fr.cabin(paper, 191, foot - 81 * k, k, color=(fr.PLUM, fr.LILAC, fr.ROSE)[i], riders=i + 1, bright=True)
        paper.rect(56, foot, 1164, 3, p["border"])
    fr.tidy(paper)
    parts.append(_group("back-cabins", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_gacha_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import gacha_shapes as ga  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (88, 2), (72, 3), (56, 4), (46, 5), (38, 7), (30, 8)):
        title = _wrap_text(sample.title, 530, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 530, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 530, 28, max_lines=2)
    first = 74 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, ga.MINT)
    paper.rect(0, 590, 1280, 130, ga.COUNTER)
    paper.rect(0, 590, 1280, 7, ga.COUNTER_EDGE)
    ga.machine(paper, 910, 664, 1.03, ((ga.YELLOW, 9), (ga.PINK, 6), (ga.BLUE, 4)), edge=590)
    ga.coin(paper, 1180, 652)
    ga.dome(paper, 516, 702, 47)
    ga.opened(paper, 640, 700, 47)
    ga.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 560, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ga.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 560, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ga.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_gacha_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One capsule is one. Sample figures" if english else "一颗就是一个；示例数据，仅用于比较风格"
    names = ('Box 1', 'Box 2', 'Box 3', 'Box 4') if english else ('第一箱', '第二箱', '第三箱', '第四箱')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="capsuletubes", id="tubes-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 8, 6, 11))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_gacha_media(style: dict[str, Any], sample: SampleContent) -> str:
    import gacha_shapes as ga  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(56.0, row * 0.30)
        ga.opened(paper, 150, foot, size, (ga.YELLOW, ga.PINK, ga.ACCENT)[i], ("duck", "pig", "rabbit")[i], floor=None)
        paper.rect(56, foot, 1164, 3, p["border"])
    ga.tidy(paper)
    parts.append(_group("back-capsules", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 932, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (276, first - 36, 938, 44 * len(lines) + 6), _text_lines(280, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_domino_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import domino_shapes as dm  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((92, 2), (72, 3), (56, 4), (46, 5), (36, 7), (28, 9)):
        title = _wrap_text(sample.title, 490, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 490, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 490, 28, max_lines=2)
    first = 60 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    paper.rect(0, 0, 1280, 720, dm.MUSTARD)
    tiles, camera = dm.held()
    dm.draw(paper, tiles, dm.fit(tiles, camera, (590, 120, 640, 540)))
    dm.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 520, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, dm.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 520, 40 * len(subtitle) + 4), _text_lines(62, below, 28, dm.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_domino_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "One tile is one step, fallen ones are lost; all show six pips. Sample figures" if english else "一张牌是一个，倒下的才算；统一画六点；示例数据，仅用于比较风格"
    names = ('1 hour', '2 hours', '4 hours', '8 hours') if english else ('一小时', '两小时', '四小时', '八小时')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="dominolanes", id="lanes-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, total=12, items=[{"name": n, "value": v} for n, v in zip(names, (2, 4, 7, 11))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_domino_media(style: dict[str, Any], sample: SampleContent) -> str:
    import domino_shapes as dm  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        high = min(150.0, row - 22)
        tile = [dm.Tile(0.0, 0.0, pips=i + 1)]
        dm.draw(paper, tile, dm.fit(tile, dm.from_afar(left=48, above=18), (66, foot - high, 170, high)), floor=dm.SAND)
        paper.rect(56, foot, 1164, 3, p["border"])
    dm.tidy(paper)
    parts.append(_group("back-tiles", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 942, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (266, first - 36, 948, 44 * len(lines) + 6), _text_lines(270, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_billiards_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import billiards_shapes as bl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((92, 2), (76, 2), (60, 3), (46, 4), (36, 6), (28, 9)):
        title = _wrap_text(sample.title, 384, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 384, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 384, 28, max_lines=2)
    first = 130 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    bl.opening(paper)
    bl.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 414, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bl.IVORY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 414, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bl.IVORY, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_billiards_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A ball rolls as far as its number. Sample figures" if english else "球滚多远，数就多大；示例数据，仅用于比较风格"
    names = ('Week 1', 'Week 3', 'Week 5', 'Week 7') if english else ('第一周', '第三周', '第五周', '第七周')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="ballroll", id="rolls-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (8, 15, 24, 36))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_billiards_media(style: dict[str, Any], sample: SampleContent) -> str:
    import billiards_shapes as bl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        high = min(150.0, row - 26)
        unit, box = high * 0.72, (70, foot - high, 200, high)
        here = bl.table(paper, 170 - 4 * unit, foot - high + 0.541 * unit, unit, box=box, detail=False)
        spot = (170.0, foot - high + unit * 1.08)
        bl.route(paper, [(spot, here.pockets[1])], unit / 4, clear=[(*spot, here.r + 3)], dot=0, parts=1, wide=3)
        bl.ball(paper, *spot, here.r, i + 1, lamp=(230, foot - high))
        paper.rect(56, foot, 1164, 3, p["border"])
    bl.tidy(paper)
    parts.append(_group("back-pockets", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 902, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (306, first - 36, 908, 44 * len(lines) + 6), _text_lines(310, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lighthouse_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import lighthouse_shapes as lh  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((88, 2), (72, 3), (56, 4), (46, 5), (38, 6), (30, 8)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 76 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    lh.seascape(paper, ((150, 640, 0.92), (440, 676, 0.80), (640, 604, 0.62), (700, 520, 0.40)), up=14, down=34)
    lh.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 510, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, lh.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, lh.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_lighthouse_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "A beam is as long as its number. Sample figures" if english else "光束多长，数就多大；示例数据，仅用于比较风格"
    names = ('Quarter 1', 'Quarter 2', 'Quarter 3', 'Quarter 4') if english else ('一季度', '二季度', '三季度', '四季度')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="beamreach", id="beams-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (8, 19, 34, 52))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lighthouse_media(style: dict[str, Any], sample: SampleContent) -> str:
    import lighthouse_shapes as lh  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        lh.storm(paper, 116, foot, min(1.15, (row - 34) / 116))
        paper.rect(56, foot, 1164, 3, p["border"])
    lh.tidy(paper)
    parts.append(_group("back-lamps", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 1002, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (206, first - 36, 1008, 44 * len(lines) + 6), _text_lines(210, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_zipper_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import zipper_shapes as zs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((104, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    zip_ = zs.along(zs.bend((1010, 800), (990, 520), (980, 300), (1000, -90)), 30, 24, 12, 1.0, spread=190, close=False)
    page = zs.Trimmed(paper)
    zs.denim(page, quiet=[(40, 30, 620, 660)], around=[zip_])
    zs.sewn(page, zip_, tacks=False)
    zs.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, zs.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, zs.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_zipper_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The slider stands as high as its number. Sample figures" if english else "拉头有多高，数就多大；示例数据，仅用于比较风格"
    names = ('January', 'February', 'March', 'April') if english else ('一月', '二月', '三月', '四月')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="zipbars", id="zips-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (3, 9, 15, 21))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_zipper_media(style: dict[str, Any], sample: SampleContent) -> str:
    import zipper_shapes as zs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        high = min(150.0, row - 24)
        zs.fill(paper, 3, i + 1, (62, foot - high - 6, 250, high))
        paper.rect(56, foot, 1164, 3, p["border"])
    zs.tidy(paper)
    parts.append(_group("back-zips", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pencil_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import pencil_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 600, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 600, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page, tilt = ps.Trimmed(paper), math.radians(58)
    tip = (700, 640)
    ps.stroke(page, ps.bend((60, 668), (260, 610), (480, 700), (702, 644)), 11)
    ps.shadow(page, tip, tilt, 900, 76)
    ps.pencil(page, tip, tilt, 900, ps.RED, 76)
    ps.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 630, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ps.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 630, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ps.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_pencil_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The pencil is as long as its number. Sample figures" if english else "铅笔有多长，数就多大；示例数据，仅用于比较风格"
    names = ('Travel', 'Ads', 'Events', 'Training') if english else ('差旅', '投放', '活动', '培训')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="pencilbars", id="pencils-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (20, 32, 50, 80))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pencil_media(style: dict[str, Any], sample: SampleContent) -> str:
    import pencil_shapes as ps  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        long = min(250.0, 900 / row * 40)
        ps.pencil(paper, (72, foot - row * 0.42), 0, long * (1 - 0.14 * i), (ps.RED, ps.BLUE, ps.GREEN)[i], min(30, row * 0.2))
        paper.rect(56, foot, 1164, 3, p["border"])
    ps.tidy(paper)
    parts.append(_group("back-pencils", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_sushi_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import sushi_shapes as ss  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 600, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 600, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ss.Trimmed(paper)
    at = ss.Spot(930, 440, 250)
    ss.shade(page, at, ss.DEEP, 0.12)
    ss.plate(page, at, "red")
    ss.food(page, "salmon", at, "red")
    ss.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 630, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ss.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 630, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ss.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_sushi_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each stack is as high as its number. Sample figures" if english else "碟子叠多高，数就多大；示例数据，仅用于比较风格"
    names = ('Q3', 'Q4', 'Q1', 'Q2') if english else ('三季度', '四季度', '一季度', '二季度')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="platestack", id="plates-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (9, 8, 6, 5))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_sushi_media(style: dict[str, Any], sample: SampleContent) -> str:
    import sushi_shapes as ss  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        at = ss.Spot(196, foot - row * 0.44, min(100.0, row * 0.36))
        ss.dish(paper, at, ("red", "yellow", "blue")[i], ("salmon", "tamago", "ebi")[i], ground=ss.DEEP)
        paper.rect(56, foot, 1164, 3, p["border"])
    ss.tidy(paper)
    parts.append(_group("back-plates", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_hourglass_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import hourglass_shapes as hs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 600, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 600, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = hs.Trimmed(paper)
    page.rect(0, 556, 1280, 164, hs.TABLE)
    hs.shadow(page, 940, 650, 590, 556, parts=10, left=4)
    hs.hourglass(page, 940, 650, 590, parts=10, left=4, detail=1)
    hs.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 630, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, hs.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 630, 40 * len(subtitle) + 4), _text_lines(62, below, 28, hs.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_hourglass_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The sand is as high as its number. Sample figures" if english else "沙子有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Join', 'Test', 'Train', 'Ship') if english else ('联调', '测试', '培训', '上线')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="sandtubes", id="tubes-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (20, 15, 10, 5))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_hourglass_media(style: dict[str, Any], sample: SampleContent) -> str:
    import hourglass_shapes as hs  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        hs.hourglass(paper, 190, foot - row * 0.15, min(230.0, row * 0.76), parts=3, left=2 - i, detail=0)
        paper.rect(56, foot, 1164, 3, p["border"])
    hs.tidy(paper)
    parts.append(_group("back-glasses", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_archery_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import archery_shapes as ar  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 600, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 600, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ar.Trimmed(paper)
    ar.Range([(0.5, 320), (1.5, 84), (2.5, 304), (4.3, 118), (6.2, 250)], miss=23, mean=3).lay(page)
    ar.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 630, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ar.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 630, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ar.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_archery_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The arrow is as far up as its number. Sample figures" if english else "箭离靶心多远，数就多大；示例数据，仅用于比较风格"
    names = ('East', 'North', 'South', 'West') if english else ('华东', '华北', '华南', '西南')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="targetstrips", id="strips-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (3, 5, 9, 12))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_archery_media(style: dict[str, Any], sample: SampleContent) -> str:
    import archery_shapes as ar  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ar.target(paper, 190, foot - row * 0.5, min(105.0, row * 0.36), [(3 - i, 118)], plain=True)
        paper.rect(56, foot, 1164, 3, p["border"])
    ar.tidy(paper)
    parts.append(_group("back-targets", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_balloon_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import balloon_shapes as bn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 600, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 600, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 600, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bn.Trimmed(paper)
    bn.country(page)
    bn.others(page, (3, 4))
    bn.hero(page)
    bn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 630, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bn.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 630, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bn.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_balloon_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each basket is as high as its number. Sample figures" if english else "吊篮有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="balloonclimb", id="balloons-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 2, 1))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_balloon_media(style: dict[str, Any], sample: SampleContent) -> str:
    import balloon_shapes as bn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(0.38, (row - 24) / 600)
        bn.balloon(paper, 190, foot - (row - 568 * size) / 2, size, high=0, slots=3, dropped=i)
        paper.rect(56, foot, 1164, 3, p["border"])
    bn.tidy(paper)
    parts.append(_group("back-balloons", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 862, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (346, first - 36, 868, 44 * len(lines) + 6), _text_lines(350, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blocktower_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import blocks_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bk.Trimmed(paper)
    bk.table(page, 500)
    bk.tower(page, 956, 692, 1, out={(9, 1), (7, 1), (4, 0), (6, 2)})
    bk.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bk.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bk.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_blocktower_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each tower is as high as its number. Sample figures" if english else "塔有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="blocktowers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blocktower_media(style: dict[str, Any], sample: SampleContent) -> str:
    import blocks_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(0.62, (row - 40) / 190)
        bk.block(paper, 190, foot - 12, size, wood=bk.GOLD[0] if i == 0 else bk.WOOD[0], shadow=None)
        paper.rect(56, foot, 1164, 3, p["border"])
    bk.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_dolls_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import dolls_shapes as dl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = dl.Trimmed(paper)
    page.rect(0, 560, 1280, 160, dl.FLOOR)
    dl.lid(page, 1140, 610, 400, dl.RED, dl.SHADE)
    dl.opened(page, 880, 670, 530, dl.RED, dl.BLUE, dl.SHADE)
    dl.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, dl.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, dl.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_dolls_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each doll is as tall as its number. Sample figures" if english else "套娃有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="dollrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_dolls_media(style: dict[str, Any], sample: SampleContent) -> str:
    import dolls_shapes as dl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        dl.doll(paper, 160, foot - 8, min(150, row - 14), dl.RED if i == 0 else dl.BLUE)
        paper.rect(56, foot, 1164, 3, p["border"])
    dl.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_knit_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import knit_shapes as kn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = kn.Trimmed(paper)
    kn.needle(page, 640, 1290, 66, 24)
    kn.cloth(page, 690, 84, ['C' * 11] * 2 + ['N' * 11] * 2 + ['C' * 11] * 9, 52, 46, drops={5: 5})
    kn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, kn.NAVY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, kn.NAVY, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_knit_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each scarf hangs down as far as its number. Sample figures" if english else "围巾垂得多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="scarfrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_knit_media(style: dict[str, Any], sample: SampleContent) -> str:
    import knit_shapes as kn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        kn.ball(paper, 160, foot - row / 2 + 6, min(48, row * 0.36), kn.WOOL['R' if i == 0 else 'G'], None)
        paper.rect(56, foot, 1164, 3, p["border"])
    kn.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_parking_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import parking_shapes as pk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pk.Trimmed(paper)
    pk.row(page, 640, 60, 5, 118, 216, [pk.RED, pk.CLOUD, '#2F7BD9', pk.SUN, '#20A38B'], long=172)
    pk.row(page, 640, 440, 5, 118, 216, ['#8C5BD0', '#F0793A', None, '#58B8E8', pk.CLOUD], turn=pk.DOWN, long=172, first=1)
    pk.bay(page, 884, 448, 102, 198)
    pk.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pk.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pk.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_parking_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each line of cars is as long as its number. Sample figures" if english else "车排得多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="carqueue", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_parking_media(style: dict[str, Any], sample: SampleContent) -> str:
    import parking_shapes as pk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        pk.car(paper, 160, foot - row / 2 + 4, pk.SUN if i == 0 else pk.CLOUD, min(160, row * 1.5), pk.RIGHT, shadow=None)
        paper.rect(56, foot, 1164, 3, p["border"])
    pk.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ice_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import ice_shapes as ic  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ic.Trimmed(paper)
    page.rect(0, 580, 1280, 140, ic.TABLE)
    ic.puddle(page, 940, 660, 460)
    ic.lolly(page, 960, 520, 280, 440, melted=ic.RED, handle=140)
    ic.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ic.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ic.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_ice_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The ice of each lolly is as high as its number. Sample figures" if english else "冰有多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lollyrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ice_media(style: dict[str, Any], sample: SampleContent) -> str:
    import ice_shapes as ic  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ic.lolly(paper, 160, foot - 36, min(84, row * 0.7), min(150, row - 50), flavours=(ic.RED,) if i == 0 else (ic.BLUE,), handle=30)
        paper.rect(56, foot, 1164, 3, p["border"])
    ic.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_toothpaste_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import toothpaste_shapes as tp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = tp.Trimmed(paper)
    tp.shelf(page, 580)
    tp.standing(page, 950, 664, 220, 330, cells=5, rolled=4, full=420)
    tp.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, tp.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, tp.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_toothpaste_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The printed part of each tube is as long as its number. Sample figures" if english else "管身有多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tuberow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_toothpaste_media(style: dict[str, Any], sample: SampleContent) -> str:
    import toothpaste_shapes as tp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        tp.standing(paper, 160, foot - 6, min(62, row * 0.42), min(86, row - 100), paint=tp.REDS if i == 0 else tp.BLUES, closed=tp.RED if i == 0 else tp.BLUE)
        paper.rect(56, foot, 1164, 3, p["border"])
    tp.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_abacus_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import abacus_shapes as ab  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ab.Trimmed(paper)
    ab.counting_frame(page, 12870, 950, 400, 640, turn=-0.12)
    ab.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ab.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ab.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_abacus_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The beads are piled as high as the number. Sample figures" if english else "珠子串多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="beadrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_abacus_media(style: dict[str, Any], sample: SampleContent) -> str:
    import abacus_shapes as ab  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ab.bead(paper, 172, foot - 14 - min(96, row - 40) / 2, min(150, row * 1.1), min(96, row - 40), ab.RED if i == 0 else ab.BUTTER)
        paper.rect(56, foot, 1164, 3, p["border"])
    ab.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bowling_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import bowling_shapes as bw  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 640, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 640, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 640, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bw.Trimmed(paper)
    bw.lane(page, 520)
    bw.pin(page, 860, 600, 300, shade=bw.SHADE)
    bw.pin(page, 1120, 620, 320, shade=bw.SHADE)
    bw.ball(page, 660, 640, 62, shade=bw.SHADE)
    bw.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 670, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bw.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 670, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bw.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_bowling_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each pin is as high as its number. Sample figures" if english else "瓶子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="pinrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bowling_media(style: dict[str, Any], sample: SampleContent) -> str:
    import bowling_shapes as bw  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        bw.pin(paper, 172, foot - 12, min(150, row - 24), color=bw.PINK if i == 0 else bw.IVORY)
        paper.rect(56, foot, 1164, 3, p["border"])
    bw.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_laundry_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import laundry_shapes as ls  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 700, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 700, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 700, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ls.Trimmed(paper)
    line = ls.rope(page, [(-20, 500), (560, 470), (1300, 250)])
    ls.hang(page, "towel", 330, line)
    ls.hang(page, "tee", 700, line, drops=3)
    ls.hang(page, "dress", 1010, line)
    ls.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 730, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ls.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 730, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ls.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_laundry_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each towel hangs down as far as its number. Sample figures" if english else "毛巾垂得多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="towelrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_laundry_media(style: dict[str, Any], sample: SampleContent) -> str:
    import laundry_shapes as ls  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ls.garment(paper, "tee", 172, foot - row / 2 - min(1, row / 240) * 104, min(1, row / 240), color=ls.SUN if i == 0 else ls.SNOW)
        paper.rect(56, foot, 1164, 3, p["border"])
    ls.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_suitcase_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import suitcase_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sc.Trimmed(paper)
    sc.opened(page, 936, 400, 0.9, 0.1)
    sc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sc.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sc.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_suitcase_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each suitcase is as high as its number. Sample figures" if english else "箱子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="caserow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_suitcase_media(style: dict[str, Any], sample: SampleContent) -> str:
    import suitcase_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        sc.closed(paper, 172, foot - 10, min(150, row - 22), color=sc.RED if i == 0 else sc.SHELL)
        paper.rect(56, foot, 1164, 3, p["border"])
    sc.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_eggs_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import eggs_shapes as eg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 700, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 700, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 700, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = eg.Trimmed(paper)
    eg.carton(page, 700, 690, [eg.WHITE, eg.TAN, None, eg.BROWN], [eg.TAN, eg.WHITE, eg.TAN, eg.WHITE], pitch=128, chick_at=2)
    eg.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 730, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, eg.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 730, 40 * len(subtitle) + 4), _text_lines(62, below, 28, eg.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_eggs_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each egg is as high as its number. Sample figures" if english else "鸡蛋多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="eggrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_eggs_media(style: dict[str, Any], sample: SampleContent) -> str:
    import eggs_shapes as eg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        eg.egg(paper, 172, foot - 12, min(140, row - 26), color=eg.SCARLET if i == 0 else eg.TAN)
        paper.rect(56, foot, 1164, 3, p["border"])
    eg.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_elevator_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import elevator_shapes as ev  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ev.Trimmed(paper)
    ev.hall(page)
    ev.doorway(page, 940, 650, 376, open=0.98)
    ev.cat(page, 936, 636)
    ev.call(page, 651, 495)
    ev.plant(page, 1226, 648)
    ev.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ev.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ev.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_elevator_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each cabin is as high up as its number. Sample figures" if english else "电梯升多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="shaftrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_elevator_media(style: dict[str, Any], sample: SampleContent) -> str:
    import elevator_shapes as ev  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ev.doorway(paper, 172, foot - 10, min(120, (row - 26) * 0.88), open=1.0 if i == 0 else 0.0, frame=ev.RED if i == 0 else ev.BRASS)
        paper.rect(56, foot, 1164, 3, p["border"])
    ev.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_jigsaw_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import jigsaw_shapes as jg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = jg.Trimmed(paper)
    jg.board(page, 950, 380, 540, missing=[(1, 2)])
    jg.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, jg.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, jg.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_jigsaw_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each pile is as high as its number. Sample figures" if english else "拼图块摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="piecerow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_jigsaw_media(style: dict[str, Any], sample: SampleContent) -> str:
    import jigsaw_shapes as jg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        k = min(110, row - 40)
        jg.plain(paper, jg.piece(172 - k / 2, foot - 14 - k, k, k, (0, 1, 0, 0)), jg.RED if i == 0 else jg.PALE, k * 0.05)
        paper.rect(56, foot, 1164, 3, p["border"])
    jg.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_train_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import train_shapes as tn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = tn.Trimmed(paper)
    tn.hills(page, 640, (1010, 262))
    tn.track(page, 640)
    tn.link(page, 640, 1000, 640)
    tn.wagon(page, 735, 640, tn.YELLOW, 'tulips')
    tn.wagon(page, 901, 640, tn.BLUE, 'logs')
    tn.engine(page, 988, 640, smoke=True)
    tn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, tn.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, tn.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_train_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The crates are as high as the number. Sample figures" if english else "货箱摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="cargorow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_train_media(style: dict[str, Any], sample: SampleContent) -> str:
    import train_shapes as tn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        k = min(0.72, (row - 30) / 215)
        tn.wagon(paper, 180, foot - 8, tn.RED if i == 0 else tn.BLUE, 'oranges' if i == 0 else 'logs', k)
        paper.rect(56, foot, 1164, 3, p["border"])
    tn.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bucket_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import bucket_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bk.Trimmed(paper)
    bk.barrel(page, 940, 640, 420, (.86, .95, .90, .55, .92, .97, .88), tall=460, short=4, shade='#064750')
    bk.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bk.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bk.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_bucket_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each board is as high as its number. Sample figures" if english else "木板多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="boardrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_bucket_media(style: dict[str, Any], sample: SampleContent) -> str:
    import bucket_shapes as bk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        bk.pail(paper, 172, foot - 10, min(104, (row - 34) / 1.2), i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    bk.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_keys_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import keys_shapes as ky  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ky.Trimmed(paper)
    ky.padlock(page, 960, 360, 0.92, 0.14)
    ky.inserted(page, 960, 360, 0.92, 0.14)
    ky.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ky.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ky.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_keys_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each key is as long as its number. Sample figures" if english else "钥匙多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="keyrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_keys_media(style: dict[str, Any], sample: SampleContent) -> str:
    import keys_shapes as ky  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ky.key(paper, 158 if i == 0 else 158, foot - 10 - (row - 30) * 0.5, min(0.62, (row - 40) / 125), -math.pi / 2, kind=i, color=ky.GOLD if i == 0 else ky.STEEL, long=150, shade=None)
        paper.rect(56, foot, 1164, 3, p["border"])
    ky.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_plug_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import plug_shapes as pl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pl.Trimmed(paper)
    page.rect(0, 610, 1280, 110, '#1B1240')
    plug_in = pl.desklamp(page, 1150, 650, 0.92)
    pl.cord(page, [(-10, 690), (260, 660), (470, 700), (700, 672), (930, 700), plug_in], 11)
    pl.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pl.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pl.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_plug_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each lamp is as high as its number. Sample figures" if english else "灯多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="postrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_plug_media(style: dict[str, Any], sample: SampleContent) -> str:
    import plug_shapes as pl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        pl.bulb(paper, 172, foot - row + 24, min(0.95, (row - 34) / 122), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    pl.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_giraffe_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import giraffe_shapes as gf  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = gf.Trimmed(paper)
    page.rect(0, 664, 1280, 56, gf.GROUND)
    gf.ruler(page, 760, 664, 600, 130)
    gf.grown(page, 1066, 664, 533, 0.92)
    gf.bar(page, 746, 1010, 131)
    gf.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, gf.PLUM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, gf.PLUM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_giraffe_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each giraffe is as high as its number. Sample figures" if english else "头顶多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="neckrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_giraffe_media(style: dict[str, Any], sample: SampleContent) -> str:
    import giraffe_shapes as gf  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        gf.bird(paper, 160, foot - 14, min(0.95, (row - 40) / 98), color=gf.BLUE if i == 0 else gf.CREAM, wing='#1C459E' if i == 0 else gf.BLUE)
        paper.rect(56, foot, 1164, 3, p["border"])
    gf.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_snowball_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import snowball_shapes as sb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sb.Trimmed(paper)
    page.rect(0, 610, 1280, 110, '#FFFFFF')
    sb.ball(page, 1010, 640, 200, bits=True)
    sb.penguin(page, 740, 640, 1.1, push=True, turn=0.2)
    sb.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sb.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sb.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_snowball_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The face of each ball is as large as its number. Sample figures" if english else "雪球的面有多大，数就有多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="ballrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_snowball_media(style: dict[str, Any], sample: SampleContent) -> str:
    import snowball_shapes as sb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        sb.ball(paper, 160, foot, min(44, (row - 40) / 2), color=sb.SNOW if i == 0 else sb.ICE)
        paper.rect(56, foot, 1164, 3, p["border"])
    sb.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_piggy_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import piggy_shapes as pb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pb.Trimmed(paper)
    page.rect(0, 640, 1280, 80, pb.TABLE)
    pb.pig(page, 930, 684, 0.92, share=0.6)
    pb.falling(page, 945, 250, 46)
    pb.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pb.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pb.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_piggy_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each pile is as high as its number. Sample figures" if english else "一摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="coinrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_piggy_media(style: dict[str, Any], sample: SampleContent) -> str:
    import piggy_shapes as pb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        pb.coin(paper, 160, foot - min(40, (row - 40) / 2), min(40, (row - 40) / 2), color=pb.GOLD if i == 0 else pb.SILVER)
        paper.rect(56, foot, 1164, 3, p["border"])
    pb.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lights_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import lights_shapes as ls  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ls.Trimmed(paper)
    ls.road(page, 610)
    ls.signal(page, 900, 620, 0.98, on='green', pole=120, points=True, shade=ls.DEEP)
    ls.car(page, 1120, 668, 1, color=ls.BLUE)
    ls.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ls.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ls.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_lights_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each set is as high as its number. Sample figures" if english else "灯箱多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lamprow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lights_media(style: dict[str, Any], sample: SampleContent) -> str:
    import lights_shapes as ls  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ls.lamp(paper, 160, foot - min(40, (row - 40) / 2), min(40, (row - 40) / 2), 'green' if i == 0 else 'red')
        paper.rect(56, foot, 1164, 3, p["border"])
    ls.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_octopus_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import octopus_shapes as oc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = oc.Trimmed(paper)
    oc.seabed(page, 660)
    oc.octopus(page, 880, 345, 0.96)
    oc.bubbles(page, ((680, 110, 13), (706, 72, 8)))
    oc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, oc.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, oc.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_octopus_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each arm reaches as high as its number. Sample figures" if english else "手伸多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="armrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_octopus_media(style: dict[str, Any], sample: SampleContent) -> str:
    import octopus_shapes as oc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        oc.pup(paper, 160, foot, min(0.8, (row - 40) / 104), color=oc.CORAL if i == 0 else oc.PALE)
        paper.rect(56, foot, 1164, 3, p["border"])
    oc.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_magnet_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import magnet_shapes as mg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = mg.Trimmed(paper)
    ends = mg.magnet(page, 960, 270, 0.92, turn=-0.2)
    mg.cling(page, ends, 12, 0.92)
    mg.flying(page, ((664, 640, 60), (720, 560, 48)), ends[0])
    mg.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, mg.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, mg.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_magnet_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each magnet is as high as its number. Sample figures" if english else "磁铁多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="barrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_magnet_media(style: dict[str, Any], sample: SampleContent) -> str:
    import magnet_shapes as mg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        mg.clip(paper, 160, foot - (row - 40) / 2, min(1.0, (row - 40) / 82), color=mg.BLUE if i == 0 else mg.GREEN, shade=None)
        paper.rect(56, foot, 1164, 3, p["border"])
    mg.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_snail_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import snail_shapes as sn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sn.Trimmed(paper)
    sn.branch(page, -20, 1300, 610, 32, upto=720, start=-10)
    sn.leaf(page, 90, 614, 150, -70)
    sn.snail(page, 1060, 613, 1.14)
    sn.goal(page, 1180, 610, 1.1)
    sn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sn.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sn.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_snail_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "Each snail has climbed as high as its number. Sample figures" if english else "爬多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="climbrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 3))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_snail_media(style: dict[str, Any], sample: SampleContent) -> str:
    import snail_shapes as sn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        sn.snail(paper, 160 + 176 * min(0.42, (row - 40) / 274), foot, min(0.42, (row - 40) / 274), color=sn.SHELL if i == 0 else sn.MAUVE)
        paper.rect(56, foot, 1164, 3, p["border"])
    sn.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_chameleon_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import chameleon_shapes as ch  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ch.Trimmed(paper)
    ch.bands(page, [(700, 893, ch.TEAL), (893, 1086, ch.ORANGE), (1086, 1280, ch.VIOLET)])
    ch.branch(page, 630, 1300, 582)
    ch.leaf(page, 1210, 588, 96, -58)
    ch.chameleon(page, 662, 584, 0.76, bands=[(0, 700, ch.CREAM), (700, 893, ch.TEAL), (893, 1086, ch.ORANGE), (1086, 1280, ch.VIOLET)])
    ch.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ch.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ch.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_chameleon_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the block, the larger the number. Sample figures" if english else "色块多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="groundrow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_chameleon_media(style: dict[str, Any], sample: SampleContent) -> str:
    import chameleon_shapes as ch  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ground, k = ch.TEAL if i == 0 else ch.STONE, min(0.33, (row - 62) / 368)
        paper.rect(60, foot - row + 40, 288, row - 40, ground)
        ch.chameleon(paper, 204 - 386 * k, foot - 10, k, ground=ground)
        paper.rect(56, foot, 1164, 3, p["border"])
    ch.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ants_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import ants_shapes as an  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = an.Trimmed(paper)
    an.ground(page, 606)
    an.biscuit(page, 960, 326, 182)
    an.tray(page, 966, 522, 560)
    for i in range(4):
        an.ant(page, 792 + i * 112, 612, 0.72, step=(i % 3) * 6 - 6)
    for x in (96, 262, 428):
        an.crumb(page, x + 21, 632 - 90, 62)
        an.ant(page, x, 632, 0.86)
    an.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, an.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, an.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_ants_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the pile, the larger the number. Sample figures" if english else "摞得多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="antpiles", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_ants_media(style: dict[str, Any], sample: SampleContent) -> str:
    import ants_shapes as an  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        k = min(0.8, (row - 36) / 176)
        an.crumb(paper, 190 + 26 * k, foot - 105 * k, 92 * k, color=an.DOUGH if i == 0 else an.PALE)
        an.ant(paper, 186, foot, k, color=an.ANT if i == 0 else an.FADED)
        paper.rect(56, foot, 1164, 3, p["border"])
    an.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_owl_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import owl_shapes as ow  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ow.Trimmed(paper)
    ow.moon(page, 936, 300, 206)
    for x, y, r in ((690, 90, 4), (1200, 110, 5), (1236, 300, 3), (660, 300, 3)):
        ow.star(page, x, y, r)
    ow.village(page)
    ow.branch(page, 660, 1300, 548)
    ow.leaf(page, 700, 552, 96, -128)
    ow.leaf(page, 1206, 552, 96, -60)
    ow.owl(page, 936, 550, 0.98)
    ow.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ow.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ow.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_owl_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the post, the larger the number. Sample figures" if english else "木桩多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="owlposts", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_owl_media(style: dict[str, Any], sample: SampleContent) -> str:
    import owl_shapes as ow  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ow.owl(paper, 200, foot, min(0.4, (row - 34) / 392), awake=i == 0, tail=False)
        paper.rect(56, foot, 1164, 3, p["border"])
    ow.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_coffee_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import coffee_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = co.Trimmed(paper)
    co.counter(page, 628)
    co.kettle(page, 912, 84, 1, pour=130)
    co.dripper(page, 890, 168, 1)
    co.pot(page, 890, 628, 1, drop=True)
    for x, y, r in ((1140, 612, 24), (1192, 618, -36), (1166, 592, 60)):
        co.bean(page, x, y, 46, r)
    co.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, co.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, co.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_coffee_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The wider the layer, the larger the number. Sample figures" if english else "一层多宽，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="coffeefunnel", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_coffee_media(style: dict[str, Any], sample: SampleContent) -> str:
    import coffee_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        co.cup(paper, 190, foot, min(0.72, (row - 40) / 215), full=i == 0, steam=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    co.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kangaroo_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import kangaroo_shapes as kg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = kg.Trimmed(paper)
    kg.ground(page, 618)
    for x in kg.arcs(page, 60, 602, [100, 200, 300, 400], high=0.3, hide=(690, 1120)):
        kg.mark(page, x, 626)
    kg.mark(page, 990, 628, 220, color="#A65F20")
    kg.grass(page, 1220, 622, 1)
    kg.kangaroo(page, 980, 520, 0.96)
    kg.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, kg.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, kg.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_kangaroo_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the jump, the larger the number. Sample figures" if english else "脚离地多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="leaprow", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kangaroo_media(style: dict[str, Any], sample: SampleContent) -> str:
    import kangaroo_shapes as kg  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        kg.kangaroo(paper, 214, foot, min(0.34, (row - 34) / 462), plain=None if i == 0 else kg.SAGE)
        paper.rect(56, foot, 1164, 3, p["border"])
    kg.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_parachute_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import parachute_shapes as pa  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pa.Trimmed(paper)
    pa.cloud(page, 1170, 120, 0.9)
    pa.cloud(page, 1180, 480, 0.7)
    pa.field(page, 634)
    pa.target(page, 936, 664, 180)
    pa.parachute(page, 936, 573, 0.98)
    pa.wind(page, 936, 506, 0.98)
    pa.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pa.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pa.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_parachute_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the pile, the larger the number. Sample figures" if english else "箱子摞得多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="cratepiles", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_parachute_media(style: dict[str, Any], sample: SampleContent) -> str:
    import parachute_shapes as pa  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        pa.parachute(paper, 200, foot, min(0.33, (row - 34) / 532), faint=i > 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    pa.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_torn_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import torn_shapes as tn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = tn.Trimmed(paper)
    tn.rip(page, [(600, 300), (760, 280), (900, 316), (1080, 286), (1400, 306), (1400, 560), (1100, 540), (900, 572), (740, 548), (610, 566), (650, 430)], tn.BLUE, 5, core=(6, 28))
    tn.put(page, tn.oval(1010, 430, 110, sides=60), tn.PINK)
    tn.put(page, tn.face(1010, 430, 104, -1), tn.INK)
    tn.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, tn.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, tn.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_torn_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the strip, the larger the number. Sample figures" if english else "撕到多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tornstrips", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_torn_media(style: dict[str, Any], sample: SampleContent) -> str:
    import torn_shapes as tn  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        tn.scrap(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), i + 1, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    tn.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_opart_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import opart_shapes as op  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = op.Trimmed(paper)
    op.checks(page, op.Swell(970, 380, ((0, 300), (110, 285), (165, 90), (200, 24), (222, 12), (255, 22), (320, 40), (1600, 42))), (660, 0, 620, 720), reach=(22, 14))
    op.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, op.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, op.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_opart_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The larger the ball, the larger the number. Sample figures" if english else "球的面积越大，数就越大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="opartbulges", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_opart_media(style: dict[str, Any], sample: SampleContent) -> str:
    import opart_shapes as op  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        op.put(paper, op.oval(200, foot - min(150, row - 24) / 2, min(150, row - 24) * (0.5 if i == 0 else 0.2), sides=60), op.HOT if i == 0 else op.FAINT)
        paper.rect(56, foot, 1164, 3, p["border"])
    op.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_thermal_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import thermal_shapes as th  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = th.Trimmed(paper)
    th.heat(page, th.melt([th.hand(850, 700, 1.3, flip=True, turn=2), th.hand(1190, 720, 0.9, hot=0.68, turn=8)]))
    th.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, th.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, th.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_thermal_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The larger and brighter the spot, the larger the number. Sample figures" if english else "热斑越大越亮，数就越大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="heatspots", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_thermal_media(style: dict[str, Any], sample: SampleContent) -> str:
    import thermal_shapes as th  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        th.warm_spots(paper, 1, int(i == 0), (200 - min(150, row - 24) / 2, foot - min(150, row - 24), min(150, row - 24), min(150, row - 24)))
        paper.rect(56, foot, 1164, 3, p["border"])
    th.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pointillist_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import pointillist_shapes as po  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = po.Trimmed(paper)
    po.dots(page, [d for d in po.seaside() if d[0] > 610])
    po.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, po.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, po.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_pointillist_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The more dots, the larger the number. Sample figures" if english else "树冠上的点越多，数就越大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="dottrees", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pointillist_media(style: dict[str, Any], sample: SampleContent) -> str:
    import pointillist_shapes as po  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        po.dots(paper, po.flower(200, foot - min(150, row - 24) / 2, min(150, row - 24), on=i == 0, seed=i + 1))
        paper.rect(56, foot, 1164, 3, p["border"])
    po.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_scanner_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import scanner_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sc.Trimmed(paper)
    sc.bag(page, 640, 150, 580, 420)
    sc.show(page, "laptop", 720, 250, 0.98, -6)
    sc.show(page, "phones", 660, 190, 1.05, -8)
    sc.show(page, "bottle", 1090, 530, 0.95, 6)
    sc.show(page, "keyring", 980, 250, 0.95, 16)
    sc.show(page, "sneaker", 690, 400, 0.95, -4)
    sc.corners(page, 920, 188, 176, 176)
    sc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sc.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sc.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_scanner_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the bottle, the larger the number. Sample figures" if english else "瓶子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="scanbottles", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_scanner_media(style: dict[str, Any], sample: SampleContent) -> str:
    import scanner_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        sc.fit(paper, ("keyring", "camera", "glasses")[i % 3], (200 - min(170, row - 24) / 2, foot - min(150, row - 24), min(170, row - 24), min(150, row - 24)), plain=None if i == 0 else sc.FAINT)
        paper.rect(56, foot, 1164, 3, p["border"])
    sc.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_receipt_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import receipt_shapes as rc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = rc.Trimmed(paper)
    body = rc.bill(page, 690, 1170, -20, 740)
    rc.put(page, rc.rect(1130, -20, 24, 780) & body, rc.ROLL)
    rc.put(page, rc.dashes(740, 1090, 96) | rc.dashes(740, 1090, 470) | rc.bars(740, 1090, 520, 110), rc.INK)
    rc.put(page, rc.join(rc.rect(740, 150 + i * 62, (150, 110, 190, 130, 90)[i], 16) | rc.rect(1010, 150 + i * 62, 80, 16) for i in range(4)), rc.INK)
    rc.put(page, rc.rect(740, 398, 120, 26) | rc.rect(970, 398, 120, 26), rc.RED)
    rc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, rc.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, rc.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_receipt_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The longer the receipt, the larger the number. Sample figures" if english else "小票多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="receiptslips", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_receipt_media(style: dict[str, Any], sample: SampleContent) -> str:
    import receipt_shapes as rc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        rc.ticket(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    rc.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lightroom_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import lightroom_shapes as li  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = li.Trimmed(paper)
    li.wall(page, (640, 0, 640, 560), 960, 300, 1, fall=0.36, reach=520)
    li.wall(page, (640, 560, 640, 160), 960, 550, 0.9, fall=0.36, reach=520, steps=10)
    li.beam(page, 1130, 640, 16, 720, 44, 3, "#C24A70")
    li.window(page, 800, 140, 320, 320)
    li.put(page, li.person(1130, 640, 104), li.INK)
    li.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, li.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, li.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_lightroom_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the doorway, the larger the number. Sample figures" if english else "门多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="lightdoors", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_lightroom_media(style: dict[str, Any], sample: SampleContent) -> str:
    import lightroom_shapes as li  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        li.pane(paper, 200, foot - min(150, row - 24) / 2, min(150, row - 24) / 0.8, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    li.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_constructivist_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import constructivist_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = co.Trimmed(paper)
    co.put(page, co.oval(1130, 130, 84, sides=72), co.CLAY)
    page.fill([(700, 470), (1400, 130), (1400, 350)], co.RED)
    page.fill([(690, 440), (640, 330), (1340, -10), (1400, 105)], co.INK)
    page.fill([(706, 496), (1400, 376), (1400, 560), (724, 660)], co.INK)
    co.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, co.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, co.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_constructivist_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the wedge, the larger the number. Sample figures" if english else "楔子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="cowedges", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_constructivist_media(style: dict[str, Any], sample: SampleContent) -> str:
    import constructivist_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        co.split(paper, 200 - min(150, row - 24) / 2, foot - min(150, row - 24), min(150, row - 24), min(150, row - 24), 0.8 if i == 0 else 0, back=0.2, color=co.INK if i == 0 else co.CLAY)
        paper.rect(56, foot, 1164, 3, p["border"])
    co.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_memphis_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import memphis_shapes as me  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = me.Trimmed(paper)
    me.pile(page, 960, 672, 330, 122, 5)
    page.rect(700, 672, 540, 14, me.INK)
    me.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, me.INK, title, line_step=step, weight=400, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, me.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_memphis_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the block, the larger the number. Sample figures" if english else "积木多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=400, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="memphistowers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_memphis_media(style: dict[str, Any], sample: SampleContent) -> str:
    import memphis_shapes as me  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=400, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        me.tile(paper, 200, foot - min(150, row - 24) / 2, min(150, row - 24) / 0.82, i, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    me.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_dotlink_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import dotlink_shapes as dk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = dk.Trimmed(paper)
    dk.trail(page, dk.placed(dk.ROCKET, 960, 370, 1.75), 12, width=19, marks=24, here=dk.RED)
    dk.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, dk.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, dk.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_dotlink_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the line, the larger the number. Sample figures" if english else "线爬多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="linkclimbs", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_dotlink_media(style: dict[str, Any], sample: SampleContent) -> str:
    import dotlink_shapes as dk  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        dk.star(paper, 200, foot - min(150, row - 24) / 2, min(150, row - 24) / 0.9, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    dk.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_maze_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import maze_shapes as mz  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = mz.Trimmed(paper)
    maze = mz.Maze(8, 9, 5, 0, 7)
    page.rect(710, 70, 512, 576, mz.WHITE)
    mz.put(page, mz.arrow(maze.line(710, 70, 64, 64), 22), mz.RED)
    mz.put(page, maze.walls(710, 70, 64, 64, 9), mz.WALL)
    mz.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, mz.WALL, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, mz.WALL, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_maze_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the maze, the larger the number. Sample figures" if english else "迷宫多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="mazetowers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_maze_media(style: dict[str, Any], sample: SampleContent) -> str:
    import maze_shapes as mz  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        mz.knot(paper, 200, foot - min(150, row - 24) / 2, min(150, row - 24) / 0.82, i, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    mz.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_origami_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import origami_shapes as og  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = og.Trimmed(paper)
    view = og.View(950, 330, 118)
    og.sheet(page, lambda q: view((q[0] * 1.62, q[1] * 1.62, -0.62)))
    og.solid(page, og.crane(), og.View(950, 330, 126))
    og.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, og.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, og.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_origami_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the strip, the larger the number. Sample figures" if english else "折纸立多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="foldstrips", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_origami_media(style: dict[str, Any], sample: SampleContent) -> str:
    import origami_shapes as og  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        og.plane(paper, 200, foot - min(150, row - 24) / 2, min(150, row - 24), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    og.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_impossible_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import impossible_shapes as im  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = im.Trimmed(paper)
    im.tribar(page, 930, 424, 540, (im.NAVY, im.RED, im.CREAM))
    im.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, im.NAVY, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, im.NAVY, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_impossible_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the pillar, the larger the number. Sample figures" if english else "柱子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="impossiblepillars", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_impossible_media(style: dict[str, Any], sample: SampleContent) -> str:
    import impossible_shapes as im  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        im.sign(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    im.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kaleido_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import kaleido_shapes as kd  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = kd.Trimmed(paper)
    kd.flower(page, 1020, 372, 336, 16)
    kd.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, kd.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, kd.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_kaleido_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The more room a flower takes, the larger the number. Sample figures" if english else "花占多大地方，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="kaleidoflowers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_kaleido_media(style: dict[str, Any], sample: SampleContent) -> str:
    import kaleido_shapes as kd  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        kd.bloom(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    kd.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_popups_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import popups_shapes as pp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pp.Trimmed(paper)
    for a, b in pp.trail(9, 1078, 24, 42, 14, 360):
        pp.window(page, a, b, 250, 150, high=22)
    pp.window(page, 690, 330, 480, 330, high=42)
    pp.alarm(page, 930, 530, 96)
    pp.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pp.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pp.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_popups_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the pile, the larger the number. Sample figures" if english else "窗口摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="popupstacks", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_popups_media(style: dict[str, Any], sample: SampleContent) -> str:
    import popups_shapes as pp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        pp.mini(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    pp.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_doubleexp_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import doubleexp_shapes as de  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = de.Trimmed(paper)
    h = de.head(664, 60, 700)
    de.put(page, de.join(de.pine(x, max(de.crown(h, x - 24), de.crown(h, x + 24)) + 22, high) for x, high in ((880, 120), (935, 150), (990, 128), (1045, 156), (1100, 124))) - h, de.PINE)
    de.dusk(page, h, 930, 270, 70)
    de.put(page, de.ridge(620, 1300, 400, 130, 3, 88) & h, de.ROSE)
    de.put(page, de.ridge(620, 1300, 470, 110, 8, 70) & h, de.STONE)
    de.put(page, de.ridge(620, 1300, 530, 90, 13, 56) & h, de.SLATE)
    de.put(page, de.pines(620, 1300, 590, 68, 124, 5, 30) & h, de.INK)
    de.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, de.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, de.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_doubleexp_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the land in a head, the larger the number. Sample figures" if english else "地平线多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="headhorizons", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_doubleexp_media(style: dict[str, Any], sample: SampleContent) -> str:
    import doubleexp_shapes as de  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        de.portrait(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    de.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_clippings_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import clippings_shapes as cl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = cl.Trimmed(paper)
    for n, (a, b, wide) in enumerate(((810, 190, 300), (1100, 230, 270), (830, 500, 280), (1110, 520, 310))):
        cl.snip(page, a, b, wide, n=(1, 2, 3, 0)[n])
    cl.tape(page, 812, 90, 84, 28, -6)
    cl.tape(page, 1112, 412, 84, 28, 5)
    cl.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, cl.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, cl.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_clippings_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The more paper, the larger the number. Sample figures" if english else "纸片占多大地方，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="clipsizes", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_clippings_media(style: dict[str, Any], sample: SampleContent) -> str:
    import clippings_shapes as cl  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        cl.snip(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0, n=1)
        paper.rect(56, foot, 1164, 3, p["border"])
    cl.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_exploded_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import exploded_shapes as ex  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ex.Trimmed(paper)
    ex.apart(page, ("bun", "salad", "tomato", "cheese", "patty", "base"), 950, 170, 168, (92, 78, 76, 78, 92))
    ex.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ex.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ex.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_exploded_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The thicker the layer, the larger the number. Sample figures" if english else "每层多厚，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="explodedlayers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_exploded_media(style: dict[str, Any], sample: SampleContent) -> str:
    import exploded_shapes as ex  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        ex.snack(paper, 200, foot - min(170, row - 20) / 2, min(170, row - 20), on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ex.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blackout_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import blackout_shapes as bo  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bo.Trimmed(paper)
    bo.crossed(page, [(40 + i * 54, 40) for i in range(12) if i not in (4, 8)], 690, 1216, seed=3)
    bo.swipe(page, 690, 256, 360, 40)
    bo.swipe(page, 690, 472, 440, 40)
    bo.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bo.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bo.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_blackout_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the column, the larger the number. Sample figures" if english else "字栏多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="blackoutbars", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blackout_media(style: dict[str, Any], sample: SampleContent) -> str:
    import blackout_shapes as bo  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(160, row - 20)
        bo.sheet_of(paper, 200, foot - size / 2, size * 0.76, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    bo.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_clueboard_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import clueboard_shapes as cb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = cb.Trimmed(paper)
    cb.wall(page, (600, 0, 680, 720))
    spots = [cb.photo(page, 790, 190, 190, -6, "clock"), cb.photo(page, 1100, 170, 190, 5, "truck"), cb.photo(page, 790, 540, 190, 4, "door")]
    cb.card(page, 1080, 480, 250, 150, -3, cb.YELLOW)
    for spot in spots:
        cb.string(page, spot, (1080, 424), 4.5)
    for spot in spots:
        cb.pin(page, *spot, 10, cb.BLUE)
    cb.pin(page, 1080, 424, 14)
    cb.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, cb.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, cb.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_clueboard_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The longer the strip, the larger the number. Sample figures" if english else "纸条多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="cluestrips", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_clueboard_media(style: dict[str, Any], sample: SampleContent) -> str:
    import clueboard_shapes as cb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        cb.photo(paper, 200, foot - min(150, row - 26) * 0.56, min(150, row - 26), 0, ("clock", "door", "truck", "key")[i % 4], pale=i > 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    cb.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_tarot_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import tarot_shapes as ta  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ta.Trimmed(paper)
    ta.dust(page, (600, 0, 680, 720), 30, 4)
    for turn, x, y in ((-20, 830, 430), (-8, 900, 400), (20, 1130, 430)):
        ta.back(page, x, y, 290, 470, turn)
    ta.face(page, 1000, 370, 330, 540, 4, plate=False)
    ta.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 510, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ta.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ta.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_tarot_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the card, the larger the number. Sample figures" if english else "牌抽出来多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tarotcards", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_tarot_media(style: dict[str, Any], sample: SampleContent) -> str:
    import tarot_shapes as ta  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(160, row - 20)
        ta.small(paper, 200, foot - size / 2, size / 1.44, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ta.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_scratch_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import scratch_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sc.Trimmed(paper)
    mane, face = sc.lion(960, 352, 0.94, keep=sc.rect(40, 0, 560, 720))
    sc.reveal(page, mane, 480, 1380)
    sc.put(page, face, sc.WHITE)
    sc.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 510, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sc.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sc.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_scratch_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the stack, the larger the number. Sample figures" if english else "刮痕堆多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="scratchpiles", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_scratch_media(style: dict[str, Any], sample: SampleContent) -> str:
    import scratch_shapes as sc  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(170, row - 20)
        sc.rub(paper, 200, foot - size / 2, size, on=i == 0, seed=2)
        paper.rect(56, foot, 1164, 3, p["border"])
    sc.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pipes_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import pipes_shapes as pi  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = pi.Trimmed(paper)
    pi.pipe(page, [(1130, -60), (1130, 250), (880, 250), (880, 790)], pi.GREEN, 60)
    pi.pipe(page, [(640, 790), (640, 470), (1060, 470), (1060, 790)], pi.BLUE, 64)
    pi.flange(page, 790, 470, 64, pi.RED)
    pi.leak(page, 790, 516, 0.8)
    pi.wheel(page, 1130, 120, 70)
    pi.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, pi.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, pi.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_pipes_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the pipe, the larger the number. Sample figures" if english else "水管多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="pipetowers", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_pipes_media(style: dict[str, Any], sample: SampleContent) -> str:
    import pipes_shapes as pi  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 24)
        pi.drop(paper, 200, foot - size * 0.36, size * 0.32, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    pi.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_amphora_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import amphora_shapes as am  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = am.Trimmed(paper)
    am.put(page, am.rect(0, 640, 1280, 8) | am.meander(0, 1280, 664, 40), am.BLACK)
    for x in (760, 960, 1160):
        am.runner(page, x, 640, 260)
    am.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, am.BLACK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, am.BLACK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_amphora_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the column, the larger the number. Sample figures" if english else "柱子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="greekcolumns", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_amphora_media(style: dict[str, Any], sample: SampleContent) -> str:
    import amphora_shapes as am  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(160, row - 20)
        am.runner(paper, 200, foot, size, color=am.BLACK if i == 0 else am.FADE, line=am.CLAY if i == 0 else None)
        paper.rect(56, foot, 1164, 3, p["border"])
    am.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_opera_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import opera_shapes as op  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = op.Trimmed(paper)
    op.visage(page, 930, 370, 640, op.RED, op.BLUE, patterns=(0, 1))
    for x, y, color in ((640, 170, op.RED), (614, 270, op.GOLD), (1220, 170, op.BLUE), (1246, 270, op.GREEN)):
        op.put(page, op.oval(x, y, 34), op.INK)
        op.put(page, op.oval(x, y, 30), color)
    op.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, op.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, op.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_opera_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The further the paint, the larger the number. Sample figures" if english else "油彩画到多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="facepaint", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_opera_media(style: dict[str, Any], sample: SampleContent) -> str:
    import opera_shapes as op  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        op.small(paper, 200, foot - size / 2, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    op.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_treering_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import treering_shapes as tr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 440, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = tr.Trimmed(paper)
    tr.slab(page, 960, 380, 400, (20, 13, 17, 24, 9, 7, 15, 28, 22, 11, 6, 6, 14, 26, 31, 18, 12, 24), focus=15, cracks=((-.62, .16), (2.3, .4), (1.1, .55)))
    tr.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 470, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, tr.CREAM, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 470, 40 * len(subtitle) + 4), _text_lines(62, below, 28, tr.CREAM, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_treering_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the trunk, the larger the number. Sample figures" if english else "木桩多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="treestumps", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_treering_media(style: dict[str, Any], sample: SampleContent) -> str:
    import treering_shapes as tr  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        tr.small(paper, 200, foot - size / 2, size / 2, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    tr.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_coaster_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import coaster_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = co.Trimmed(paper)
    line = [(-60, 660), (200, 664), (420, 620), (600, 420), (740, 230), (860, 180), (980, 250), (1080, 430), (1180, 560), (1340, 600)]
    path = co.track(co.Print(), line)
    for x in range(520, 1260, 92):
        co.pylon(page, x, min(q[1] for q in path if abs(q[0] - x) < 16) + 24, 720)
    co.track(page, line)
    co.carriages(page, path, co.length([q for q in path if q[0] <= 990]), 4)
    co.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, co.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, co.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_coaster_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the track, the larger the number. Sample figures" if english else "轨道多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="coasterheights", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_coaster_media(style: dict[str, Any], sample: SampleContent) -> str:
    import coaster_shapes as co  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        co.small(paper, 200, foot - size * .5, size * .74, 0, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    co.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_butterflies_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import butterflies_shapes as sp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 400, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 400, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 400, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = sp.Trimmed(paper)
    sp.case(page, 520, 46, 720, 628)
    sp.butterfly(page, 780, 310, 430, turn=-3)
    for x, y, kind in ((1110, 170, 'orange'), (1110, 360, 'green'), (680, 560, 'pink'), (900, 560, 'lemon'), (1110, 560, 'violet')):
        sp.butterfly(page, x, y, 180, kind)
    sp.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 430, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, sp.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 430, 40 * len(subtitle) + 4), _text_lines(62, below, 28, sp.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_butterflies_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the case, the larger the number. Sample figures" if english else "盒子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="butterflycases", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_butterflies_media(style: dict[str, Any], sample: SampleContent) -> str:
    import butterflies_shapes as sp  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        sp.small(paper, 200, foot - size * .4, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    sp.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_rocket_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import rocket_shapes as ro  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 500, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 500, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 500, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ro.Trimmed(paper)
    ro.put(page, ro.oval(1080, 840, 430, sides=80), ro.FAR)
    ro.dust(page, (600, 0, 680, 480), 18, 5)
    ro.planet(page, 740, 120, 46)
    ro.ship(page, 1000, 230, 1.05, 32, fire=160)
    ro.stage(page, 720, 500, .84, 58)
    ro.stage(page, 520, 600, .9, 104, ro.PLUM)
    ro.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 530, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ro.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 530, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ro.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_rocket_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the rocket, the larger the number. Sample figures" if english else "火箭飞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="rocketlaunch", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_rocket_media(style: dict[str, Any], sample: SampleContent) -> str:
    import rocket_shapes as ro  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(160, row - 20)
        ro.small(paper, 200, foot - size / 2, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ro.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_disco_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import disco_shapes as di  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 520, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 520, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 520, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = di.Trimmed(paper)
    for turn, color in ((16, di.PINK), (54, di.VIOLET), (100, di.CYAN), (140, di.PINK), (252, di.VIOLET), (292, di.CYAN), (329, di.YELLOW)):
        di.beam(page, 920, 372, turn, 5, 1500, color)
    di.ball(page, 920, 372, 250, rows=17, top=-10)
    di.put(page, di.spark(810, 250, 70), di.WHITE)
    di.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 550, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, di.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 550, 40 * len(subtitle) + 4), _text_lines(62, below, 28, di.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_disco_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the lights, the larger the number. Sample figures" if english else "灯柱爬多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="discocolumns", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_disco_media(style: dict[str, Any], sample: SampleContent) -> str:
    import disco_shapes as di  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        di.small(paper, 200, foot - size / 2, size / 2, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    di.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_zengarden_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import zengarden_shapes as ze  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ze.Trimmed(paper)
    ze.rake(page, [(950, 410, 200, 118, 8), (1150, 140, 88, 48, 4)], (0, 450, 1280, 270))
    ze.rock(page, 1148, 118, 58, 48)
    ze.rock(page, 930, 366, 138, 138)
    ze.rock(page, 1062, 436, 56, 48, flip=True, moss=False)
    ze.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ze.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ze.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_zengarden_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The taller the stone, the larger the number. Sample figures" if english else "石头多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="zenstones", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_zengarden_media(style: dict[str, Any], sample: SampleContent) -> str:
    import zengarden_shapes as ze  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(170, row - 16)
        ze.small(paper, 200, foot - size * .4, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ze.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_radarscope_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import radarscope_shapes as ra  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 480, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 480, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 480, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ra.Trimmed(paper)
    ra.scope(page, 930, 372, 350)
    for far, turn, size in ((270, 318, 10), (300, 250, 8), (190, 196, 10), (290, 150, 9), (225, 98, 11)):
        ra.echo(page, *ra.on_scope(930, 372, far, turn), size)
    spot = ra.on_scope(930, 372, 110, 36)
    ra.echo(page, *spot, 17, hot=True)
    ra.put(page, ra.lock(*spot, 45), ra.AMBER)
    ra.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 510, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ra.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 510, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ra.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_radarscope_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the echo, the larger the number. Sample figures" if english else "亮点升多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="radarheights", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_radarscope_media(style: dict[str, Any], sample: SampleContent) -> str:
    import radarscope_shapes as ra  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        ra.small(paper, 200, foot - size / 2, size / 2, on=True, hot=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ra.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blackboard_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import blackboard_shapes as bb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 440, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 440, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 440, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = bb.Trimmed(paper)
    bb.board(page)
    for i in range(14):
        u = .05 + i * .063
        bb.chalk(page, [(560 + t * 560, 470 - 1320 * t * (1 - t) - t * 190) for t in (u, u + .016, u + .032)], bb.YELLOW, 9, seed=i, smooth=True)
    bb.chalk(page, [(470, 640), (1210, 640)], bb.WHITE, 7, seed=31)
    bb.figure(page, 524, 636, .98, reach=((60, -206), (44, -188)))
    bb.chalk(page, bb.arc(588, 398, 24, 0, 360), bb.PINK, 8, seed=11)
    bb.chalk(page, [(1168, 640), (1168, 250)], bb.WHITE, 10, seed=14)
    bb.chalk(page, [(1150, 140), (1150, 300)], bb.WHITE, 10, seed=15)
    bb.chalk(page, [(1060, 290), (1148, 290)], bb.PINK, 11, seed=16)
    for u, v in ((1064, 1082), (1086, 1096), (1108, 1110), (1142, 1126)):
        bb.chalk(page, [(u, 298), (v, 364)], bb.WHITE, 5, seed=u)
    bb.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 470, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, bb.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 470, 40 * len(subtitle) + 4), _text_lines(62, below, 28, bb.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_blackboard_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the column, the larger the number. Sample figures" if english else "柱子多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="chalkbars", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_blackboard_media(style: dict[str, Any], sample: SampleContent) -> str:
    import blackboard_shapes as bb  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        bb.small(paper, 200, foot - size * .46, size / 2, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    bb.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_stickies_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import stickies_shapes as st  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 540, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 540, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 540, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = st.Trimmed(paper)
    st.heart(page, 650, 92, 55)
    st.memo(page, 540, 590, 116, st.MINT, turn=-9, seed=3)
    st.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 570, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, st.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 570, 40 * len(subtitle) + 4), _text_lines(62, below, 28, st.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_stickies_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the notes, the larger the number. Sample figures" if english else "便签贴多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="notepiles", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_stickies_media(style: dict[str, Any], sample: SampleContent) -> str:
    import stickies_shapes as st  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(140, row - 24)
        st.small(paper, 200, foot - size / 2, size, st.CORAL, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    st.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_fossil_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import fossil_shapes as fo  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = fo.Trimmed(paper)
    fo.put(page, fo.rect(0, 668, 1280, 52), fo.FLOOR)
    fo.put(page, fo.rect(1150, 520, 7, 150) | fo.rect(760, 400, 7, 270), fo.STEEL)
    fo.skeleton(page, 560, 190, .82)
    fo.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, fo.WHITE, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, fo.WHITE, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_fossil_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The longer the bone, the larger the number. Sample figures" if english else "骨头多长，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="bonelength", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_fossil_media(style: dict[str, Any], sample: SampleContent) -> str:
    import fossil_shapes as fo  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(150, row - 20)
        fo.small(paper, 200, foot - size / 2, size / 2, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    fo.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_mahjong_cover(style: dict[str, Any], sample: SampleContent) -> str:
    import mahjong_shapes as ma  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    for size, rows in ((100, 2), (84, 2), (62, 3), (50, 4), (40, 6), (32, 8)):
        title = _wrap_text(sample.title, 560, size, max_lines=9)
        if len(title) <= rows and "…" not in "".join(title) and (len(title) == 1 or len(title[-1]) > 1):
            break
    else:
        title = _wrap_text(sample.title, 560, size, max_lines=rows)
    step, subtitle = size * 1.18, _wrap_text(sample.subtitle, 560, 28, max_lines=2)
    first = 50 + size * 0.86
    below = first + step * (len(title) - 1) + size * 0.34 + 42
    paper = Print()
    page = ma.Trimmed(paper)
    ma.put(page, ma.rect(0, 604, 1280, 116), ma.TABLE)
    ma.hand(page, ["4条", "5条", "6条", "5筒", "6筒", None, "中", "中"], 404, 536, 1)
    ma.tile(page, 980, 226, 1.8, "7筒", turn=10, shadow=14, shade=ma.TABLE)
    ma.tidy(paper)
    parts = [
        _group("back-art", (0, 0, 1280, 720), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'),
        _group("headline", (52, first - size, 590, step * (len(title) - 1) + size * 1.34), _text_lines(60, first, size, ma.INK, title, line_step=step, weight=900, font_family=_role_font_stack(style, "display"))),
        _group("subtitle", (52, below - 30, 590, 40 * len(subtitle) + 4), _text_lines(62, below, 28, ma.INK, subtitle, line_step=40, weight=700, font_family=_role_font_stack(style, "body"))),
    ]
    return _svg_document(style, sample, "cover", "\n".join(parts))


def _flagship_mahjong_data(style: dict[str, Any], sample: SampleContent) -> str:
    p, english = _palette(style), _is_english(sample.language)
    note = "The higher the stack, the larger the number. Sample figures" if english else "牌摞多高，数就多大；示例数据，仅用于比较风格"
    names = ('Ops', 'Product', 'Market', 'Support') if english else ('运营', '产品', '市场', '客服')
    title = _wrap_text(sample.points[0] or sample.content_heading, 1130, 52, max_lines=2)
    top = 70 * len(title) + 46
    parts = [
        _group("headline", (56, 44, 1168, 70 * len(title) + 2), _text_lines(60, 98, 52, p["text"], title, line_step=70, weight=900, font_family=_role_font_stack(style, "heading"))),
        _ink_material(style, material="tilewalls", id="numbers-diagram", box=[110, top + 6, 1060, 644 - top], focus=4, items=[{"name": n, "value": v} for n, v in zip(names, (5, 4, 3, 2))]),
        _group("footer", (56, 666, 900, 36), _text(60, 692, 22, p["text"], note, weight=400, font_family=_role_font_stack(style, "caption")), extra_attrs='data-pptx-role="footer"'),
    ]
    return _svg_document(style, sample, "content", "\n".join(parts))


def _flagship_mahjong_media(style: dict[str, Any], sample: SampleContent) -> str:
    import mahjong_shapes as ma  # noqa: PLC0415 - only this style draws with it
    from cyanotype_shapes import Print  # noqa: PLC0415

    p, points = _palette(style), [text for text in sample.points if text][:3] or [sample.content_heading]
    title = _wrap_text(sample.content_heading, 1130, 56, max_lines=2)
    top = 150 if len(title) == 1 else 222
    parts = [_group("headline", (56, 44, 1168, 74 * len(title) + 12), _text_lines(60, 102, 56, p["text"], title, line_step=74, weight=900, font_family=_role_font_stack(style, "heading")))]
    paper, row = Print(), (690 - top) / 3
    for i in range(len(points)):
        foot = top + row * (i + 1) - 22
        size = min(160, row - 20)
        ma.small(paper, 200, foot - size / 2, size, on=i == 0)
        paper.rect(56, foot, 1164, 3, p["border"])
    ma.tidy(paper)
    parts.append(_group("back-things", (52, top - 6, 1172, 700 - top), "\n".join(paper.paths()), extra_attrs='data-pptx-role="decoration"'))
    for i, text in enumerate(points):
        lines = _wrap_text(text, 840, 32, max_lines=2)
        first = top + row * (i + 0.5) + 6 - 22 * (len(lines) - 1)
        parts.append(_group(f"point-{i + 1}", (368, first - 36, 846, 44 * len(lines) + 6), _text_lines(372, first, 32, p["text"], lines, line_step=44, weight=700, font_family=_role_font_stack(style, "body"))))
    return _svg_document(style, sample, "content", "\n".join(parts))


_FLAGSHIP_BUILDERS: dict[str, tuple[Any, Any, Any]] = {
    "keynote-apple": (_flagship_apple_cover, _flagship_apple_data, _flagship_apple_media),
    "editorial-magazine": (_flagship_editorial_cover, _flagship_editorial_data, _flagship_editorial_media),
    "swiss-data": (_flagship_swiss_cover, _flagship_swiss_data, _flagship_swiss_media),
    "cn-launch-stage": (_flagship_cn_launch_cover, _flagship_cn_launch_data, _flagship_cn_launch_media),
    "ink-space": (_flagship_ink_cover, _flagship_ink_data, _flagship_ink_media),
    "riso-duotone": (_flagship_riso_cover, _flagship_riso_data, _flagship_riso_media),
    "woodcut": (_flagship_woodcut_cover, _flagship_woodcut_data, _flagship_woodcut_media),
    "clear-manual": (_flagship_manual_cover, _flagship_manual_data, _flagship_manual_media),
    "papercut": (_flagship_papercut_cover, _flagship_papercut_data, _flagship_papercut_media),
    "art-deco": (_flagship_deco_cover, _flagship_deco_data, _flagship_deco_media),
    "bauhaus": (_flagship_bauhaus_cover, _flagship_bauhaus_data, _flagship_bauhaus_media),
    "qinglv": (_flagship_qinglv_cover, _flagship_qinglv_data, _flagship_qinglv_media),
    "metro": (_flagship_metro_cover, _flagship_metro_data, _flagship_metro_media),
    "pixel": (_flagship_pixel_cover, _flagship_pixel_data, _flagship_pixel_media),
    "glass": (_flagship_glass_cover, _flagship_glass_data, _flagship_glass_media),
    "comic": (_flagship_comic_cover, _flagship_comic_data, _flagship_comic_media),
    "stitch": (_flagship_stitch_cover, _flagship_stitch_data, _flagship_stitch_media),
    "botanic": (_flagship_botanic_cover, _flagship_botanic_data, _flagship_botanic_media),
    "hanzi": (_flagship_hanzi_cover, _flagship_hanzi_data, _flagship_hanzi_media),
    "colossus": (_flagship_colossus_cover, _flagship_colossus_data, _flagship_colossus_media),
    "ribbon": (_flagship_ribbon_cover, _flagship_ribbon_data, _flagship_ribbon_media),
    "linefield": (_flagship_linefield_cover, _flagship_linefield_data, _flagship_linefield_media),
    "figureground": (_flagship_figureground_cover, _flagship_figureground_data, _flagship_figureground_media),
    "longshadow": (_flagship_longshadow_cover, _flagship_longshadow_data, _flagship_longshadow_media),
    "typescale": (_flagship_typescale_cover, _flagship_typescale_data, _flagship_typescale_media),
    "modular": (_flagship_modular_cover, _flagship_modular_data, _flagship_modular_media),
    "strata": (_flagship_strata_cover, _flagship_strata_data, _flagship_strata_media),
    "balance": (_flagship_balance_cover, _flagship_balance_data, _flagship_balance_media),
    "slip": (_flagship_slip_cover, _flagship_slip_data, _flagship_slip_media),
    "taper": (_flagship_taper_cover, _flagship_taper_data, _flagship_taper_media),
    "paperlight": (_flagship_paperlight_cover, _flagship_paperlight_data, _flagship_paperlight_media),
    "guilloche": (_flagship_guilloche_cover, _flagship_guilloche_data, _flagship_guilloche_media),
    "starchart": (_flagship_starchart_cover, _flagship_starchart_data, _flagship_starchart_media),
    "porcelain": (_flagship_porcelain_cover, _flagship_porcelain_data, _flagship_porcelain_media),
    "cutaway": (_flagship_cutaway_cover, _flagship_cutaway_data, _flagship_cutaway_media),
    "nacre": (_flagship_nacre_cover, _flagship_nacre_data, _flagship_nacre_media),
    "surge": (_flagship_surge_cover, _flagship_surge_data, _flagship_surge_media),
    "marble": (_flagship_marble_cover, _flagship_marble_data, _flagship_marble_media),
    "tenon": (_flagship_tenon_cover, _flagship_tenon_data, _flagship_tenon_media),
    "puppet": (_flagship_puppet_cover, _flagship_puppet_data, _flagship_puppet_media),
    "cyanotype": (_flagship_cyanotype_cover, _flagship_cyanotype_data, _flagship_cyanotype_media),
    "caisson": (_flagship_caisson_cover, _flagship_caisson_data, _flagship_caisson_media),
    "garden": (_flagship_garden_cover, _flagship_garden_data, _flagship_garden_media),
    "movement": (_flagship_movement_cover, _flagship_movement_data, _flagship_movement_media),
    "neon": (_flagship_neon_cover, _flagship_neon_data, _flagship_neon_media),
    "bamboo": (_flagship_bamboo_cover, _flagship_bamboo_data, _flagship_bamboo_media),
    "flock": (_flagship_flock_cover, _flagship_flock_data, _flagship_flock_media),
    "still": (_flagship_still_cover, _flagship_still_data, _flagship_still_media),
    "pool": (_flagship_pool_cover, _flagship_pool_data, _flagship_pool_media),
    "alpine": (_flagship_alpine_cover, _flagship_alpine_data, _flagship_alpine_media),
    "cake": (_flagship_cake_cover, _flagship_cake_data, _flagship_cake_media),
    "matchstick": (_flagship_matchstick_cover, _flagship_matchstick_data, _flagship_matchstick_media),
    "terrace": (_flagship_terrace_cover, _flagship_terrace_data, _flagship_terrace_media),
    "fan": (_flagship_fan_cover, _flagship_fan_data, _flagship_fan_media),
    "deepsea": (_flagship_deepsea_cover, _flagship_deepsea_data, _flagship_deepsea_media),
    "bookshelf": (_flagship_bookshelf_cover, _flagship_bookshelf_data, _flagship_bookshelf_media),
    "umbrella": (_flagship_umbrella_cover, _flagship_umbrella_data, _flagship_umbrella_media),
    "chess": (_flagship_chess_cover, _flagship_chess_data, _flagship_chess_media),
    "stamp": (_flagship_stamp_cover, _flagship_stamp_data, _flagship_stamp_media),
    "kite": (_flagship_kite_cover, _flagship_kite_data, _flagship_kite_media),
    "vinyl": (_flagship_vinyl_cover, _flagship_vinyl_data, _flagship_vinyl_media),
    "flapboard": (_flagship_flapboard_cover, _flagship_flapboard_data, _flagship_flapboard_media),
    "tangram": (_flagship_tangram_cover, _flagship_tangram_data, _flagship_tangram_media),
    "harbor": (_flagship_harbor_cover, _flagship_harbor_data, _flagship_harbor_media),
    "lantern": (_flagship_lantern_cover, _flagship_lantern_data, _flagship_lantern_media),
    "flask": (_flagship_flask_cover, _flagship_flask_data, _flagship_flask_media),
    "steamer": (_flagship_steamer_cover, _flagship_steamer_data, _flagship_steamer_media),
    "cabinet": (_flagship_cabinet_cover, _flagship_cabinet_data, _flagship_cabinet_media),
    "piano": (_flagship_piano_cover, _flagship_piano_data, _flagship_piano_media),
    "honeycomb": (_flagship_honeycomb_cover, _flagship_honeycomb_data, _flagship_honeycomb_media),
    "ferris": (_flagship_ferris_cover, _flagship_ferris_data, _flagship_ferris_media),
    "gacha": (_flagship_gacha_cover, _flagship_gacha_data, _flagship_gacha_media),
    "domino": (_flagship_domino_cover, _flagship_domino_data, _flagship_domino_media),
    "billiards": (_flagship_billiards_cover, _flagship_billiards_data, _flagship_billiards_media),
    "lighthouse": (_flagship_lighthouse_cover, _flagship_lighthouse_data, _flagship_lighthouse_media),
    "zipper": (_flagship_zipper_cover, _flagship_zipper_data, _flagship_zipper_media),
    "pencil": (_flagship_pencil_cover, _flagship_pencil_data, _flagship_pencil_media),
    "sushi": (_flagship_sushi_cover, _flagship_sushi_data, _flagship_sushi_media),
    "hourglass": (_flagship_hourglass_cover, _flagship_hourglass_data, _flagship_hourglass_media),
    "archery": (_flagship_archery_cover, _flagship_archery_data, _flagship_archery_media),
    "balloon": (_flagship_balloon_cover, _flagship_balloon_data, _flagship_balloon_media),
    "blocktower": (_flagship_blocktower_cover, _flagship_blocktower_data, _flagship_blocktower_media),
    "dolls": (_flagship_dolls_cover, _flagship_dolls_data, _flagship_dolls_media),
    "knit": (_flagship_knit_cover, _flagship_knit_data, _flagship_knit_media),
    "parking": (_flagship_parking_cover, _flagship_parking_data, _flagship_parking_media),
    "ice": (_flagship_ice_cover, _flagship_ice_data, _flagship_ice_media),
    "toothpaste": (_flagship_toothpaste_cover, _flagship_toothpaste_data, _flagship_toothpaste_media),
    "abacus": (_flagship_abacus_cover, _flagship_abacus_data, _flagship_abacus_media),
    "bowling": (_flagship_bowling_cover, _flagship_bowling_data, _flagship_bowling_media),
    "laundry": (_flagship_laundry_cover, _flagship_laundry_data, _flagship_laundry_media),
    "suitcase": (_flagship_suitcase_cover, _flagship_suitcase_data, _flagship_suitcase_media),
    "eggs": (_flagship_eggs_cover, _flagship_eggs_data, _flagship_eggs_media),
    "elevator": (_flagship_elevator_cover, _flagship_elevator_data, _flagship_elevator_media),
    "jigsaw": (_flagship_jigsaw_cover, _flagship_jigsaw_data, _flagship_jigsaw_media),
    "train": (_flagship_train_cover, _flagship_train_data, _flagship_train_media),
    "bucket": (_flagship_bucket_cover, _flagship_bucket_data, _flagship_bucket_media),
    "keys": (_flagship_keys_cover, _flagship_keys_data, _flagship_keys_media),
    "plug": (_flagship_plug_cover, _flagship_plug_data, _flagship_plug_media),
    "giraffe": (_flagship_giraffe_cover, _flagship_giraffe_data, _flagship_giraffe_media),
    "snowball": (_flagship_snowball_cover, _flagship_snowball_data, _flagship_snowball_media),
    "piggy": (_flagship_piggy_cover, _flagship_piggy_data, _flagship_piggy_media),
    "lights": (_flagship_lights_cover, _flagship_lights_data, _flagship_lights_media),
    "octopus": (_flagship_octopus_cover, _flagship_octopus_data, _flagship_octopus_media),
    "magnet": (_flagship_magnet_cover, _flagship_magnet_data, _flagship_magnet_media),
    "snail": (_flagship_snail_cover, _flagship_snail_data, _flagship_snail_media),
    "chameleon": (_flagship_chameleon_cover, _flagship_chameleon_data, _flagship_chameleon_media),
    "ants": (_flagship_ants_cover, _flagship_ants_data, _flagship_ants_media),
    "owl": (_flagship_owl_cover, _flagship_owl_data, _flagship_owl_media),
    "coffee": (_flagship_coffee_cover, _flagship_coffee_data, _flagship_coffee_media),
    "kangaroo": (_flagship_kangaroo_cover, _flagship_kangaroo_data, _flagship_kangaroo_media),
    "parachute": (_flagship_parachute_cover, _flagship_parachute_data, _flagship_parachute_media),
    "torn": (_flagship_torn_cover, _flagship_torn_data, _flagship_torn_media),
    "opart": (_flagship_opart_cover, _flagship_opart_data, _flagship_opart_media),
    "thermal": (_flagship_thermal_cover, _flagship_thermal_data, _flagship_thermal_media),
    "pointillist": (_flagship_pointillist_cover, _flagship_pointillist_data, _flagship_pointillist_media),
    "scanner": (_flagship_scanner_cover, _flagship_scanner_data, _flagship_scanner_media),
    "receipt": (_flagship_receipt_cover, _flagship_receipt_data, _flagship_receipt_media),
    "lightroom": (_flagship_lightroom_cover, _flagship_lightroom_data, _flagship_lightroom_media),
    "constructivist": (_flagship_constructivist_cover, _flagship_constructivist_data, _flagship_constructivist_media),
    "memphis": (_flagship_memphis_cover, _flagship_memphis_data, _flagship_memphis_media),
    "dotlink": (_flagship_dotlink_cover, _flagship_dotlink_data, _flagship_dotlink_media),
    "maze": (_flagship_maze_cover, _flagship_maze_data, _flagship_maze_media),
    "origami": (_flagship_origami_cover, _flagship_origami_data, _flagship_origami_media),
    "impossible": (_flagship_impossible_cover, _flagship_impossible_data, _flagship_impossible_media),
    "kaleido": (_flagship_kaleido_cover, _flagship_kaleido_data, _flagship_kaleido_media),
    "popups": (_flagship_popups_cover, _flagship_popups_data, _flagship_popups_media),
    "doubleexp": (_flagship_doubleexp_cover, _flagship_doubleexp_data, _flagship_doubleexp_media),
    "clippings": (_flagship_clippings_cover, _flagship_clippings_data, _flagship_clippings_media),
    "exploded": (_flagship_exploded_cover, _flagship_exploded_data, _flagship_exploded_media),
    "blackout": (_flagship_blackout_cover, _flagship_blackout_data, _flagship_blackout_media),
    "clueboard": (_flagship_clueboard_cover, _flagship_clueboard_data, _flagship_clueboard_media),
    "tarot": (_flagship_tarot_cover, _flagship_tarot_data, _flagship_tarot_media),
    "scratch": (_flagship_scratch_cover, _flagship_scratch_data, _flagship_scratch_media),
    "pipes": (_flagship_pipes_cover, _flagship_pipes_data, _flagship_pipes_media),
    "amphora": (_flagship_amphora_cover, _flagship_amphora_data, _flagship_amphora_media),
    "opera": (_flagship_opera_cover, _flagship_opera_data, _flagship_opera_media),
    "treering": (_flagship_treering_cover, _flagship_treering_data, _flagship_treering_media),
    "coaster": (_flagship_coaster_cover, _flagship_coaster_data, _flagship_coaster_media),
    "butterflies": (_flagship_butterflies_cover, _flagship_butterflies_data, _flagship_butterflies_media),
    "rocket": (_flagship_rocket_cover, _flagship_rocket_data, _flagship_rocket_media),
    "disco": (_flagship_disco_cover, _flagship_disco_data, _flagship_disco_media),
    "zengarden": (_flagship_zengarden_cover, _flagship_zengarden_data, _flagship_zengarden_media),
    "radarscope": (_flagship_radarscope_cover, _flagship_radarscope_data, _flagship_radarscope_media),
    "blackboard": (_flagship_blackboard_cover, _flagship_blackboard_data, _flagship_blackboard_media),
    "stickies": (_flagship_stickies_cover, _flagship_stickies_data, _flagship_stickies_media),
    "fossil": (_flagship_fossil_cover, _flagship_fossil_data, _flagship_fossil_media),
    "mahjong": (_flagship_mahjong_cover, _flagship_mahjong_data, _flagship_mahjong_media),
}

_FLAGSHIP_BY_VISUAL_STYLE: dict[str, str] = {
    "photo-editorial": "keynote-apple",
    "editorial": "editorial-magazine",
    "data-journalism": "swiss-data",
    "swiss-minimal": "swiss-data",
    "dark-tech": "cn-launch-stage",
    "glassmorphism": "cn-launch-stage",
    "ink-notes": "ink-space",
    "zine": "riso-duotone",
    "vintage-poster": "woodcut",
    "blueprint": "clear-manual",
    "paper-cut": "papercut",
    "ink-wash": "qinglv",
    "pixel-art": "pixel",
}


def _flagship_triplet(style: dict[str, Any]) -> tuple[Any, Any, Any]:
    preset = str(style.get("preset") or "").strip().casefold()
    if preset in _FLAGSHIP_BUILDERS:
        return _FLAGSHIP_BUILDERS[preset]
    visual_style = str(style.get("engine", {}).get("visual_style") or "").strip().casefold()
    mapped = _FLAGSHIP_BY_VISUAL_STYLE.get(visual_style, "keynote-apple")
    return _FLAGSHIP_BUILDERS[mapped]


_COVER_BUILDERS = {
    "swiss-minimal": _swiss_cover,
    "editorial": _editorial_cover,
    "dark-tech": _dark_tech_cover,
    "soft-rounded": _soft_cover,
    "photo-editorial": _photo_cover,
    "data-journalism": _academic_cover,
    "glassmorphism": _keynote_cover,
    "ink-notes": _humanist_cover,
}

_CONTENT_BUILDERS = {
    "swiss-minimal": _swiss_content,
    "editorial": _editorial_content,
    "dark-tech": _dark_tech_content,
    "soft-rounded": _soft_content,
    "photo-editorial": _photo_content,
    "data-journalism": _academic_content,
    "glassmorphism": _keynote_content,
    "ink-notes": _humanist_content,
}


def render_cover_svg(style: dict[str, Any], sample: SampleContent) -> str:
    if is_flagship_style(style):
        return _flagship_triplet(style)[0](style, sample)
    visual_style = str(style.get("engine", {}).get("visual_style") or "")
    builder = _COVER_BUILDERS.get(visual_style, _swiss_cover)
    return builder(style, sample)


def render_data_svg(style: dict[str, Any], sample: SampleContent) -> str:
    return _flagship_triplet(style)[1](style, sample)


def render_media_svg(style: dict[str, Any], sample: SampleContent) -> str:
    return _flagship_triplet(style)[2](style, sample)


def render_content_svg(style: dict[str, Any], sample: SampleContent) -> str:
    if is_flagship_style(style):
        return render_data_svg(style, sample)
    visual_style = str(style.get("engine", {}).get("visual_style") or "")
    builder = _CONTENT_BUILDERS.get(visual_style, _swiss_content)
    return builder(style, sample)


def _in_brand(svg: str, style: dict[str, Any]) -> str:
    return chart_kit.legible(brand_apply.follow(svg, style), style)


def render_style_slides(
    style: dict[str, Any],
    sample: SampleContent,
) -> list[dict[str, str]]:
    """Render all G2 preview slides for one style (3 for flagship, 2 for legacy)."""

    if is_flagship_style(style):
        return [
            {
                "id": "cover",
                "label": "Cover",
                "file": FLAGSHIP_SAMPLE_FILES[0],
                "svg": _in_brand(render_cover_svg(style, sample), style),
            },
            {
                "id": "data",
                "label": "Data / KPI",
                "file": FLAGSHIP_SAMPLE_FILES[1],
                "svg": _in_brand(render_data_svg(style, sample), style),
            },
            {
                "id": "media",
                "label": "Image + Text",
                "file": FLAGSHIP_SAMPLE_FILES[2],
                "svg": _in_brand(render_media_svg(style, sample), style),
            },
        ]
    return [
        {
            "id": "cover",
            "label": "Cover",
            "file": SAMPLE_FILES[0],
            "svg": _in_brand(render_cover_svg(style, sample), style),
        },
        {
            "id": "content",
            "label": "Content",
            "file": SAMPLE_FILES[1],
            "svg": _in_brand(render_content_svg(style, sample), style),
        },
    ]


BOARD_CSS = """
:root {
  --board-bg: #0d1016;
  --board-panel: #151a23;
  --board-line: #2a3240;
  --board-text: #e8edf4;
  --board-muted: #94a3b8;
  --board-accent: #8b5cf6;
  --board-good: #34d399;
  --board-warn: #fbbf24;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background:
    radial-gradient(circle at 15% 0%, rgba(139, 92, 246, 0.16), transparent 32rem),
    radial-gradient(circle at 90% 10%, rgba(56, 189, 248, 0.10), transparent 28rem),
    var(--board-bg);
  color: var(--board-text);
  font-family: "Segoe UI", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, sans-serif;
}
a { color: inherit; }
.page { max-width: 1900px; margin: 0 auto; padding: 48px 36px 72px; }
.masthead { display: flex; align-items: flex-end; justify-content: space-between; gap: 32px; margin-bottom: 32px; }
.eyebrow { color: var(--board-accent); font-size: 13px; font-weight: 700; letter-spacing: 0.18em; text-transform: uppercase; }
h1 { margin: 10px 0 8px; font-size: clamp(30px, 3vw, 52px); line-height: 1.1; letter-spacing: -0.02em; }
.lede { margin: 0; color: var(--board-muted); font-size: 17px; line-height: 1.7; max-width: 780px; }
.badge { display: inline-flex; align-items: center; gap: 8px; border: 1px solid var(--board-line); background: var(--board-panel); color: var(--board-muted); padding: 9px 13px; border-radius: 999px; font-size: 13px; white-space: nowrap; }
.badge strong { color: var(--board-text); }
.board { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; align-items: start; }
.board.board-four { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.tier-pill { display: inline-block; margin-top: 7px; margin-right: 6px; padding: 3px 8px; border-radius: 999px; font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.tier-pill.flagship { background: rgba(139, 92, 246, 0.18); color: #c4b5fd; border: 1px solid rgba(139, 92, 246, 0.35); }
.tier-pill.legacy { background: rgba(148, 163, 184, 0.12); color: var(--board-muted); border: 1px solid var(--board-line); }
.dna-list { margin: 0; padding-left: 16px; color: var(--board-text); font-size: 12px; line-height: 1.65; }
.dna-list li { margin-bottom: 4px; }
.candidate { background: var(--board-panel); border: 1px solid var(--board-line); border-radius: 22px; padding: 20px; box-shadow: 0 18px 60px rgba(0,0,0,0.24); }
.candidate.selected { border-color: rgba(52, 211, 153, 0.65); box-shadow: 0 0 0 2px rgba(52, 211, 153, 0.12), 0 18px 60px rgba(0,0,0,0.24); }
.candidate-head { display: flex; gap: 14px; align-items: flex-start; margin-bottom: 18px; }
.candidate-index { width: 42px; height: 42px; flex: 0 0 42px; display: grid; place-items: center; border-radius: 13px; background: #202735; color: var(--board-accent); font-weight: 800; font-size: 16px; }
.candidate h2 { margin: 2px 0 5px; font-size: 22px; line-height: 1.2; }
.tier-pill.recommend { background: #111111; color: #FFFFFF; border-color: #111111; margin-left: 6px; }
.candidate-sub { margin: 0; color: var(--board-muted); font-size: 13px; line-height: 1.5; word-break: break-word; }
.selected-pill { display: inline-block; margin-top: 7px; padding: 4px 8px; border-radius: 999px; background: rgba(52, 211, 153, 0.12); color: var(--board-good); font-size: 11px; font-weight: 700; letter-spacing: 0.08em; }
.preview { display: grid; gap: 14px; }
.preview figure { margin: 0; border-radius: 14px; overflow: hidden; background: #090b10; border: 1px solid var(--board-line); }
.preview figcaption { display: flex; justify-content: space-between; gap: 12px; color: var(--board-muted); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; padding: 9px 11px; border-bottom: 1px solid var(--board-line); }
.preview svg { display: block; width: 100%; height: auto; }
.section { margin-top: 20px; padding-top: 18px; border-top: 1px solid var(--board-line); }
.section h3 { margin: 0 0 12px; color: var(--board-muted); font-size: 11px; font-weight: 700; letter-spacing: 0.16em; text-transform: uppercase; }
.swatches { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.swatch { min-width: 0; border: 1px solid var(--board-line); border-radius: 10px; overflow: hidden; }
.swatch-color { height: 40px; }
.swatch-label { padding: 7px 8px; font-size: 10px; color: var(--board-muted); display: flex; justify-content: space-between; gap: 5px; }
.swatch-label code { color: var(--board-text); font-size: 10px; }
.contrast { display: grid; gap: 7px; }
.contrast-row { display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 12px; color: var(--board-muted); }
.contrast-row code { color: var(--board-text); font-size: 11px; }
.ratio { font-variant-numeric: tabular-nums; font-weight: 700; }
.ratio.pass { color: var(--board-good); }
.ratio.decor { color: var(--board-warn); }
.scale { display: grid; gap: 6px; }
.scale-row { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; border-bottom: 1px dashed rgba(148,163,184,0.18); padding-bottom: 5px; }
.scale-row:last-child { border-bottom: 0; }
.scale-name { color: var(--board-muted); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; }
.scale-size { font-weight: 700; font-size: 13px; font-variant-numeric: tabular-nums; }
.font-pair { margin: 10px 0 0; color: var(--board-text); font-size: 13px; line-height: 1.6; }
.meta-list { display: grid; gap: 7px; font-size: 12px; line-height: 1.55; }
.meta-row { display: grid; grid-template-columns: 92px minmax(0, 1fr); gap: 9px; }
.meta-row dt { color: var(--board-muted); }
.meta-row dd { margin: 0; color: var(--board-text); word-break: break-word; }
.command { margin-top: 18px; border: 1px solid var(--board-line); border-radius: 12px; background: #0c1017; padding: 11px 12px; }
.command p { margin: 0 0 6px; color: var(--board-muted); font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase; }
.command code { display: block; color: #c4b5fd; font-family: Consolas, "Microsoft YaHei", monospace; font-size: 11px; line-height: 1.6; overflow-wrap: anywhere; }
.footnote { margin-top: 32px; color: var(--board-muted); font-size: 12px; line-height: 1.7; }
@media (max-width: 1320px) {
  .board { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 860px) {
  .page { padding: 28px 18px 48px; }
  .masthead { display: block; }
  .board { grid-template-columns: 1fr; }
}
"""


def _contrast_rows(style: dict[str, Any]) -> list[dict[str, Any]]:
    p = _palette(style)
    definitions = (
        ("正文 / 背景", "text", "bg", 4.5),
        ("次级 / 背景", "muted", "bg", 3.0),
        ("正文 / 卡片", "text", "surface", 4.5),
        ("强调 / 背景", "accent", "bg", None),
    )
    rows: list[dict[str, Any]] = []
    for label, foreground, background, threshold in definitions:
        ratio = wcag_contrast_ratio(p[foreground], p[background])
        if threshold is None:
            status = "decor"
        else:
            status = "pass" if ratio >= threshold else "fail"
        rows.append(
            {
                "label": label,
                "foreground": p[foreground],
                "background": p[background],
                "ratio": ratio,
                "threshold": threshold,
                "status": status,
            }
        )
    return rows


def _type_scale(style: dict[str, Any]) -> dict[str, int]:
    type_spec = style.get("type") if isinstance(style.get("type"), dict) else {}
    body = int(type_spec.get("body_px") or 24)
    scale = float(type_spec.get("scale") or 1.333)
    return {
        "hero": round(body * scale**3),
        "title": round(body * scale**2),
        "subtitle": round(body * scale),
        "body": body,
        "kicker": max(14, round(body / scale)),
        "caption": max(12, round(body * 0.65)),
    }


def _panel_html(
    entry: dict[str, Any],
    *,
    deck: Path,
    selected_slug: str | None,
) -> str:
    style = entry["style"]
    palette = _palette(style)
    slug = html.escape(str(entry["slug"]), quote=True)
    selected = entry["slug"] == selected_slug
    tier = str(style.get("tier") or "legacy").casefold()
    tier_label = "FLAGSHIP DNA" if tier == "flagship" else "LEGACY"
    tier_html = f'<span class="tier-pill {html.escape(tier)}">{tier_label}</span>'
    recommendation = entry.get("recommendation") or {}
    if recommendation:
        rank = int(recommendation.get("rank") or 0)
        rec_label = "★ 按内容推荐" if rank == 1 else f"内容匹配第 {rank} 名"
        reasons = "；".join(str(r) for r in (recommendation.get("reasons") or [])[:4])
        tier_html += (
            f'<span class="tier-pill recommend">{html.escape(rec_label)}</span>'
            f'<p class="candidate-sub">{html.escape(str(recommendation.get("summary") or ""))}'
            + (f"（{html.escape(reasons)}）" if reasons else "")
            + "</p>"
        )
    for note in entry.get("brand_notes") or []:
        tier_html += f'<p class="candidate-sub">{html.escape(str(note))}</p>'
    selected_html = (
        '<span class="selected-pill">已选定 / SELECTED</span>'
        if selected
        else ""
    )

    slides = entry.get("slides")
    empty_placeholder = '<div class="preview-empty">SVG 尚未生成</div>'
    if isinstance(slides, list) and slides:
        figures_html = "".join(
            (
                "<figure>"
                f"<figcaption><span>{html.escape(str(slide.get('label') or slide.get('id') or 'Slide'))}</span>"
                f"<span>{html.escape(str(slide.get('file') or ''))}</span></figcaption>"
                f"{slide.get('svg') or empty_placeholder}"
                "</figure>"
            )
            for slide in slides
        )
    else:
        cover_svg = entry.get("cover_svg") or '<div class="preview-empty">Cover SVG 尚未生成</div>'
        content_svg = entry.get("content_svg") or '<div class="preview-empty">Content SVG 尚未生成</div>'
        figures_html = (
            f"<figure><figcaption><span>Cover</span><span>01_cover.svg</span></figcaption>{cover_svg}</figure>"
            f"<figure><figcaption><span>Content</span><span>02_content.svg</span></figcaption>{content_svg}</figure>"
        )

    swatch_names = (
        ("bg", "背景", palette["bg"]),
        ("text", "正文", palette["text"]),
        ("muted", "次级", palette["muted"]),
        ("accent", "强调", palette["accent"]),
        ("surface", "表面", palette["surface"]),
        ("border", "细线", palette["border"]),
    )
    swatches = "".join(
        (
            '<div class="swatch">'
            f'<div class="swatch-color" style="background:{html.escape(color)}"></div>'
            '<div class="swatch-label">'
            f"<span>{html.escape(label)}</span>"
            f"<code>{html.escape(color)}</code>"
            "</div></div>"
        )
        for key, label, color in swatch_names
    )

    contrast_rows = _contrast_rows(style)
    contrast_html = "".join(
        (
            '<div class="contrast-row">'
            f"<span>{html.escape(row['label'])}</span>"
            f'<span class="ratio {row["status"]}">{row["ratio"]:.2f}:1</span>'
            "</div>"
        )
        for row in contrast_rows
    )

    type_spec = style.get("type") if isinstance(style.get("type"), dict) else {}
    roles = type_spec.get("roles") if isinstance(type_spec.get("roles"), dict) else None
    if roles:
        scale_html = "".join(
            (
                '<div class="scale-row">'
                f'<span class="scale-name">{name.title()}</span>'
                f'<span class="scale-size">{roles[name]["size_px"]}px · w{roles[name]["weight"]}</span>'
                "</div>"
            )
            for name in ("display", "heading", "body", "numeric", "caption")
            if isinstance(roles.get(name), dict)
        )
    else:
        scale = _type_scale(style)
        scale_html = "".join(
            (
                '<div class="scale-row">'
                f'<span class="scale-name">{name}</span>'
                f'<span class="scale-size">{size}px</span>'
                "</div>"
            )
            for name, size in (
                ("Hero", scale["hero"]),
                ("Title", scale["title"]),
                ("Subtitle", scale["subtitle"]),
                ("Body", scale["body"]),
                ("Kicker", scale["kicker"]),
                ("Caption", scale["caption"]),
            )
        )

    font_pair = f"{type_spec.get('latin', '—')} + {type_spec.get('cjk', '—')}"
    engine_spec = style.get("engine") if isinstance(style.get("engine"), dict) else {}
    grid_spec = style.get("grid") if isinstance(style.get("grid"), dict) else None
    grid_row = ""
    if grid_spec:
        grid_text = (
            f"{grid_spec.get('columns')} cols · "
            f"margin {grid_spec.get('margin_x')}×{grid_spec.get('margin_y')}px · "
            f"gutter {grid_spec.get('gutter')}px · baseline {grid_spec.get('baseline')}px"
        )
        grid_row = f'<div class="meta-row"><dt>grid</dt><dd>{html.escape(grid_text)}</dd></div>'
    dna_row = ""
    if style.get("dna_doc"):
        dna_row = f'<div class="meta-row"><dt>dna_doc</dt><dd>{html.escape(str(style["dna_doc"]))}</dd></div>'

    forbidden_section = ""
    forbidden = style.get("forbidden") if isinstance(style.get("forbidden"), list) else []
    if forbidden:
        items_html = "".join(f"<li>{html.escape(str(item))}</li>" for item in forbidden[:4])
        forbidden_section = (
            '<section class="section">'
            "<h3>Forbidden</h3>"
            f'<ul class="dna-list">{items_html}</ul>'
            "</section>"
        )

    command = (
        'python skill/youyang-ppt/scripts/style_samples.py '
        f'"{deck}" --select "{entry["slug"]}"'
    )
    return f"""
<article class="candidate{' selected' if selected else ''}" id="candidate-{slug}">
  <header class="candidate-head">
    <div class="candidate-index">{entry['index']:02d}</div>
    <div>
      <h2>{html.escape(str(entry.get('name') or entry['slug']))}</h2>
      <p class="candidate-sub">{html.escape(str(entry['preset']))} · {html.escape(str(engine_spec.get('visual_style', '—')))} / {html.escape(str(engine_spec.get('mode', '—')))}</p>
      {tier_html}{selected_html}
    </div>
  </header>
  <div class="preview">
    {figures_html}
  </div>
  <section class="section">
    <h3>Palette</h3>
    <div class="swatches">{swatches}</div>
  </section>
  <section class="section">
    <h3>WCAG Contrast</h3>
    <div class="contrast">{contrast_html}</div>
  </section>
  <section class="section">
    <h3>Typography Scale</h3>
    <div class="scale">{scale_html}</div>
    <p class="font-pair">{html.escape(str(font_pair))}</p>
  </section>
  <section class="section">
    <h3>Direction</h3>
    <dl class="meta-list">
      {dna_row}
      {grid_row}
      <div class="meta-row"><dt>visual_style</dt><dd>{html.escape(str(engine_spec.get('visual_style', '—')))}</dd></div>
      <div class="meta-row"><dt>mode</dt><dd>{html.escape(str(engine_spec.get('mode', '—')))}</dd></div>
      <div class="meta-row"><dt>motion_language</dt><dd>{html.escape(str(style.get('motion_language', '—')))}</dd></div>
      <div class="meta-row"><dt>shape</dt><dd>{html.escape(str(style.get('shape_language', '—')))}</dd></div>
      <div class="meta-row"><dt>image</dt><dd>{html.escape(str(style.get('image_direction', '—')))}</dd></div>
    </dl>
  </section>
  {forbidden_section}
  <div class="command">
    <p>Select this style</p>
    <code>{html.escape(command)}</code>
  </div>
</article>
"""


def render_comparison_board(
    deck_dir: Path | str,
    sample: SampleContent,
    candidates: Sequence[dict[str, Any]],
    *,
    selected_slug: str | None = None,
) -> str:
    """Render the self-contained G2 comparison HTML."""

    deck = Path(deck_dir).expanduser().resolve()
    panels = "\n".join(
        _panel_html(entry, deck=deck, selected_slug=selected_slug)
        for entry in candidates
    )
    selected_note = (
        f"当前已选定：{html.escape(selected_slug)}"
        if selected_slug
        else "尚未选定；用每张卡片底部的命令写入 style.json。"
    )
    title = html.escape(sample.title)
    subtitle = html.escape(sample.subtitle)
    kicker = html.escape(sample.kicker)
    board_class = "board board-four" if len(candidates) == 4 else "board"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G2 风格样稿 · {title}</title>
<style>{BOARD_CSS}</style>
</head>
<body>
<main class="page">
  <header class="masthead">
    <div>
      <div class="eyebrow">Deck Designer · Gate G2</div>
      <h1>{title}</h1>
      <p class="lede">{kicker} · {subtitle}</p>
    </div>
    <div class="badge"><strong>{len(candidates)}</strong> 个候选 · {selected_note}</div>
  </header>
  <section class="{board_class}">
  {panels}
  </section>
  <p class="footnote">
    旗舰风格（Flagship DNA）每套展示 封面 + 数据/KPI + 图文 3 张样稿，严格遵循各自网格、字号角色（正文 ≥ 22px、图注 ≥ 16px）与禁用手法清单；
    兼容预设（Legacy）展示 封面 + 内容 2 张样稿。对比度按 WCAG 2.1 计算。
  </p>
</main>
</body>
</html>
"""


def _public_slide_meta(slides: Sequence[dict[str, Any]] | None) -> list[dict[str, str]]:
    if not isinstance(slides, list):
        return []
    return [
        {
            "id": str(slide.get("id") or ""),
            "label": str(slide.get("label") or ""),
            "file": str(slide.get("file") or ""),
            "path": str(slide.get("path") or ""),
        }
        for slide in slides
        if isinstance(slide, dict)
    ]


def _public_candidate(entry: dict[str, Any]) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "index": entry.get("index"),
        "slug": entry.get("slug"),
        "preset": entry.get("preset"),
        "name": entry.get("name"),
        "tier": str((entry.get("style") or {}).get("tier") or entry.get("tier") or "legacy"),
        "source": entry.get("source"),
        "cover": entry.get("cover"),
        "content": entry.get("content"),
        "slides": _public_slide_meta(entry.get("slides")),
        "style": copy.deepcopy(entry.get("style")),
    }
    if entry.get("recommendation"):
        payload["recommendation"] = entry.get("recommendation")
    if entry.get("brand_notes"):
        payload["brand_notes"] = entry["brand_notes"]
    if entry.get("data"):
        payload["data"] = entry.get("data")
    if entry.get("media"):
        payload["media"] = entry.get("media")
    return payload


def generate_style_samples(
    deck_dir: Path | str,
    candidates: Sequence[Any] | str | Path | None = None,
    *,
    title: str | None = None,
    subtitle: str | None = None,
    points: Sequence[str] | str | None = None,
) -> dict[str, Any]:
    """Generate style sample SVGs (3 per flagship, 2 per legacy) and G2 comparison board."""

    deck = Path(deck_dir).expanduser().resolve()
    deck.mkdir(parents=True, exist_ok=True)
    sample = extract_sample_text(
        deck,
        title=title,
        subtitle=subtitle,
        points=points,
    )
    recommendations: dict[str, dict[str, Any]] = {}
    ranking: list[dict[str, Any]] = []
    if candidates is None and ((deck / "brief.json").is_file() or (deck / "content_map.json").is_file()):
        # M12.4: default candidates are the top-3 flagships for this material
        import style_recommend  # noqa: PLC0415

        scores = style_recommend.recommend_for_deck(deck)
        ranking = [item.to_dict() for item in scores]
        for rank, item in enumerate(ranking, 1):
            recommendations[item["preset"]] = {"rank": rank, **item}
        candidates = [item["preset"] for item in ranking[:3]]
    resolved = _resolve_candidates(candidates, deck)
    sample_root = deck / "style_samples"
    sample_root.mkdir(parents=True, exist_ok=True)

    brief = _read_json(deck / "brief.json")
    entries: list[dict[str, Any]] = []
    for candidate in resolved:
        slug = candidate["slug"]
        style, brand_notes = brand_apply.dress(candidate["style"], brief)
        candidate_root = sample_root / slug
        svg_dir = candidate_root / "svg_output"
        validation_dir = candidate_root / "validation"
        svg_dir.mkdir(parents=True, exist_ok=True)
        validation_dir.mkdir(parents=True, exist_ok=True)

        rendered_slides = render_style_slides(style, sample)
        slide_entries: list[dict[str, Any]] = []
        slide_by_id: dict[str, dict[str, Any]] = {}
        for slide in rendered_slides:
            slide_path = svg_dir / slide["file"]
            slide_path.write_text(slide["svg"], encoding="utf-8")
            record = {
                "id": slide["id"],
                "label": slide["label"],
                "file": slide["file"],
                "path": str(slide_path),
                "svg": slide["svg"],
            }
            slide_entries.append(record)
            slide_by_id[slide["id"]] = record

        cover_rec = slide_by_id["cover"]
        second_rec = slide_by_id.get("content") or slide_by_id.get("data") or slide_entries[1]
        data_rec = slide_by_id.get("data")
        media_rec = slide_by_id.get("media")

        entry: dict[str, Any] = {
            "index": candidate["index"],
            "slug": slug,
            "preset": candidate["preset"],
            "name": candidate["name"],
            "tier": str(style.get("tier") or "legacy"),
            "source": candidate["source"],
            "cover": cover_rec["path"],
            "content": second_rec["path"],
            "cover_svg": cover_rec["svg"],
            "content_svg": second_rec["svg"],
            "slides": slide_entries,
            "style": style,
        }
        if brand_notes:
            entry["brand_notes"] = brand_notes
        if candidate["preset"] in recommendations:
            entry["recommendation"] = recommendations[candidate["preset"]]
        if data_rec:
            entry["data"] = data_rec["path"]
            entry["data_svg"] = data_rec["svg"]
        if media_rec:
            entry["media"] = media_rec["path"]
            entry["media_svg"] = media_rec["svg"]
        entries.append(entry)

    manifest = {
        "version": 1,
        "deck": str(deck),
        "sample": sample.to_dict(),
        "selected": None,
        "candidates": [_public_candidate(entry) for entry in entries],
    }
    if ranking:
        manifest["recommendation"] = ranking
    _write_json(sample_root / "candidates.json", manifest)
    index_path = sample_root / "index.html"
    index_path.write_text(
        render_comparison_board(deck, sample, entries),
        encoding="utf-8",
    )
    return {
        "ok": True,
        "deck": str(deck),
        "index": str(index_path),
        "manifest": str(sample_root / "candidates.json"),
        "sample": sample.to_dict(),
        "candidates": [_public_candidate(entry) for entry in entries],
    }


def _match_candidate(
    entries: Sequence[dict[str, Any]],
    selection: str | int,
) -> dict[str, Any]:
    if not entries:
        raise StyleSampleError("no generated style candidates are available")
    index: int | None = None
    if isinstance(selection, int) and not isinstance(selection, bool):
        index = selection
    elif isinstance(selection, str) and selection.strip().isdigit():
        index = int(selection.strip())
    if index is not None:
        if index < 1 or index > len(entries):
            raise StyleSampleError(
                f"selection index {index} is out of range 1..{len(entries)}"
            )
        return entries[index - 1]

    needle = str(selection).strip().casefold()
    for entry in entries:
        values = {
            str(entry.get("slug") or "").casefold(),
            str(entry.get("preset") or "").casefold(),
            str(entry.get("name") or "").casefold(),
        }
        source = entry.get("source")
        if source:
            values.add(Path(str(source)).stem.casefold())
        if needle in values:
            return entry
    choices = ", ".join(
        f"{entry.get('index')}:{entry.get('slug')}" for entry in entries
    )
    raise StyleSampleError(
        f"unknown style selection {selection!r}; choose one of {choices}"
    )


def _hydrate_entries(entries: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    hydrated: list[dict[str, Any]] = []
    for entry in entries:
        item = copy.deepcopy(entry)
        for key in ("cover", "content", "data", "media"):
            path = item.get(key)
            if path:
                item[f"{key}_svg"] = (
                    Path(str(path)).read_text(encoding="utf-8")
                    if Path(str(path)).is_file()
                    else ""
                )
        raw_slides = item.get("slides")
        if isinstance(raw_slides, list) and raw_slides:
            hydrated_slides: list[dict[str, Any]] = []
            for slide in raw_slides:
                if not isinstance(slide, dict):
                    continue
                slide_copy = copy.deepcopy(slide)
                slide_path = slide_copy.get("path")
                slide_copy["svg"] = (
                    Path(str(slide_path)).read_text(encoding="utf-8")
                    if slide_path and Path(str(slide_path)).is_file()
                    else ""
                )
                hydrated_slides.append(slide_copy)
            item["slides"] = hydrated_slides
        item["style"] = _validate_style_dict(
            item.get("style") or {},
            f"candidate {item.get('index')}",
        )
        hydrated.append(item)
    return hydrated


def select_style(
    deck_dir: Path | str,
    selection: str | int,
    candidates: Sequence[Any] | str | Path | None = None,
    *,
    update_board: bool = False,
) -> dict[str, Any]:
    """Persist the selected candidate as ``<deck>/style.json`` and validate it.

    By default ``update_board=False`` so selecting a style never overwrites an
    existing multi-style comparison ``style_samples/index.html``.
    """

    deck = Path(deck_dir).expanduser().resolve()
    sample_root = deck / "style_samples"
    manifest_path = sample_root / "candidates.json"
    manifest = _read_json(manifest_path)

    selected: dict[str, Any] | None = None
    entries: list[dict[str, Any]] = []
    if manifest and manifest.get("candidates"):
        entries = _hydrate_entries(manifest["candidates"])
        sample = (
            SampleContent.from_dict(manifest["sample"])
            if isinstance(manifest.get("sample"), dict)
            else extract_sample_text(deck)
        )
        try:
            selected = _match_candidate(entries, selection)
        except StyleSampleError:
            selected = None
    else:
        sample = extract_sample_text(deck)

    if selected is None and candidates is not None:
        resolved = _resolve_candidates(candidates, deck)
        fallback_entries: list[dict[str, Any]] = []
        for candidate in resolved:
            style_obj = candidate["style"]
            candidate_root = sample_root / candidate["slug"]
            svg_dir = candidate_root / "svg_output"
            if is_flagship_style(style_obj):
                slides = [
                    {"id": "cover", "label": "Cover", "file": FLAGSHIP_SAMPLE_FILES[0], "path": str(svg_dir / FLAGSHIP_SAMPLE_FILES[0])},
                    {"id": "data", "label": "Data / KPI", "file": FLAGSHIP_SAMPLE_FILES[1], "path": str(svg_dir / FLAGSHIP_SAMPLE_FILES[1])},
                    {"id": "media", "label": "Image + Text", "file": FLAGSHIP_SAMPLE_FILES[2], "path": str(svg_dir / FLAGSHIP_SAMPLE_FILES[2])},
                ]
                entry_dict: dict[str, Any] = {
                    "index": candidate["index"],
                    "slug": candidate["slug"],
                    "preset": candidate["preset"],
                    "name": candidate["name"],
                    "tier": "flagship",
                    "source": candidate["source"],
                    "cover": slides[0]["path"],
                    "content": slides[1]["path"],
                    "data": slides[1]["path"],
                    "media": slides[2]["path"],
                    "slides": slides,
                    "style": style_obj,
                }
            else:
                slides = [
                    {"id": "cover", "label": "Cover", "file": SAMPLE_FILES[0], "path": str(svg_dir / SAMPLE_FILES[0])},
                    {"id": "content", "label": "Content", "file": SAMPLE_FILES[1], "path": str(svg_dir / SAMPLE_FILES[1])},
                ]
                entry_dict = {
                    "index": candidate["index"],
                    "slug": candidate["slug"],
                    "preset": candidate["preset"],
                    "name": candidate["name"],
                    "tier": "legacy",
                    "source": candidate["source"],
                    "cover": slides[0]["path"],
                    "content": slides[1]["path"],
                    "slides": slides,
                    "style": style_obj,
                }
            fallback_entries.append(entry_dict)
        fallback_entries = _hydrate_entries(fallback_entries)
        selected = _match_candidate(fallback_entries, selection)
        if not entries:
            entries = fallback_entries

    if selected is None:
        # Allow direct selection by built-in preset name or style JSON path without prior generation
        if isinstance(selection, str) and not selection.strip().isdigit():
            loaded_style = load_preset(selection.strip())
            preset_name = str(loaded_style.get("preset") or selection.strip())
            slug = _slugify(preset_name)
            selected = {
                "index": 1,
                "slug": slug,
                "preset": preset_name,
                "name": str(loaded_style.get("name") or preset_name),
                "style": loaded_style,
            }
        else:
            raise StyleSampleError(
                "no style candidates found; run style_samples.py first or pass a preset name"
            )

    style = _validate_style_dict(
        brand_apply.dress(selected["style"], _read_json(deck / "brief.json"))[0],
        f"selected candidate {selected.get('slug')}",
    )
    style_path = deck / "style.json"
    _write_json(style_path, style)
    validation = validate_file(style_path, "style")
    if not validation.ok:
        try:
            style_path.unlink()
        except OSError:
            pass
        detail = "\n".join(f"- {error}" for error in validation.errors)
        raise StyleSampleError(f"style.json failed validation:\n{detail}")

    if update_board and entries and any(Path(str(entry.get("cover") or "")).is_file() for entry in entries):
        manifest = manifest or {}
        manifest.update(
            {
                "version": 1,
                "deck": str(deck),
                "sample": sample.to_dict(),
                "selected": selected["slug"],
                "candidates": [_public_candidate(entry) for entry in entries],
            }
        )
        _write_json(manifest_path, manifest)
        index_path = sample_root / "index.html"
        index_path.write_text(
            render_comparison_board(
                deck,
                sample,
                entries,
                selected_slug=selected["slug"],
            ),
            encoding="utf-8",
        )
    elif manifest and isinstance(manifest.get("candidates"), list):
        manifest["selected"] = selected["slug"]
        _write_json(manifest_path, manifest)

    return {
        "ok": True,
        "deck": str(deck),
        "selection": selection,
        "slug": selected["slug"],
        "preset": selected["preset"],
        "name": selected["name"],
        "path": str(style_path),
        "style": style,
        "validation": validation.to_dict(),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Generate G2 style sample SVGs (3 slides per flagship style, 2 per legacy) "
            "and a side-by-side comparison board."
        )
    )
    parser.add_argument(
        "deck_dir",
        nargs="?",
        help="working deck directory (contains or will contain outline.md / brief.json)",
    )
    parser.add_argument(
        "--presets",
        help=(
            "comma-separated preset names or style JSON paths; "
            "default: the top-3 flagships recommended from brief.json + content_map.json "
            "(keynote-apple,editorial-magazine,swiss-data when neither exists)"
        ),
    )
    parser.add_argument(
        "--recommend",
        action="store_true",
        help="print the content-driven ranking of the flagship styles and exit",
    )
    parser.add_argument(
        "--select",
        help="candidate slug or 1-based index to persist as <deck>/style.json",
    )
    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="print the built-in preset inventory and exit",
    )
    parser.add_argument("--title", help="override the cover title")
    parser.add_argument("--subtitle", help="override the cover subtitle")
    parser.add_argument(
        "--points",
        help="override the three content points, separated by | or newlines",
    )
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    return parser


def _print_preset_list(as_json: bool) -> None:
    infos = [preset_info(name) for name in list_presets()]
    if as_json:
        print(
            json.dumps(
                {"ok": True, "presets": infos},
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    print("Built-in style presets:")
    for info in infos:
        print(
            f"- [{info['tier']}] {info['name']}: {info['display_name']} "
            f"({info['visual_style']} / {info['mode']}, "
            f"motion={info['motion_language']})"
        )


def _print_generation_summary(result: dict[str, Any], selection: dict[str, Any] | None) -> None:
    print(f"[OK] style samples: {result['index']}")
    for candidate in result.get("candidates", []):
        slide_paths = [
            slide["path"]
            for slide in (candidate.get("slides") or [])
            if slide.get("path")
        ]
        summary_paths = " | ".join(slide_paths) if slide_paths else f"{candidate['cover']} | {candidate['content']}"
        print(
            f"  {candidate['index']}. {candidate['slug']} "
            f"({candidate['preset']}, {candidate.get('tier', 'legacy')}) -> "
            f"{summary_paths}"
        )
    if selection:
        print(
            f"[OK] selected {selection['slug']} -> {selection['path']}"
        )


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list_presets:
        _print_preset_list(args.json)
        return 0
    if not args.deck_dir:
        parser.error("deck_dir is required unless --list-presets is used")
    deck = Path(args.deck_dir).expanduser().resolve()
    if args.recommend:
        import style_recommend  # noqa: PLC0415

        scores = style_recommend.recommend_for_deck(deck)
        if args.json:
            print(json.dumps([item.to_dict() for item in scores], ensure_ascii=False, indent=2))
        else:
            print(style_recommend.render_markdown(scores))
        return 0
    if not deck.is_dir():
        message = f"deck directory does not exist: {deck}"
        if args.json:
            print(json.dumps({"ok": False, "errors": [message]}, ensure_ascii=False))
        else:
            print(f"ERROR: {message}", file=sys.stderr)
        return 1

    selection: dict[str, Any] | None = None
    try:
        sample_root = deck / "style_samples"
        manifest_path = sample_root / "candidates.json"
        index_path = sample_root / "index.html"
        existing = _read_json(manifest_path)
        has_existing_board = index_path.is_file() and bool(existing and existing.get("candidates"))
        has_copy_overrides = bool(args.title or args.subtitle or args.points)
        select_only = bool(args.select) and not has_copy_overrides and (
            not args.presets or has_existing_board
        )
        if select_only:
            selection = select_style(
                deck,
                args.select or "",
                candidates=args.presets if not has_existing_board else None,
                update_board=False,
            )
            result = {
                "ok": True,
                "deck": str(deck),
                "index": str(index_path),
                "manifest": str(manifest_path),
                "sample": (existing or {}).get("sample"),
                "candidates": [
                    _public_candidate(entry)
                    for entry in _hydrate_entries((existing or {}).get("candidates", []))
                ],
            }
        else:
            result = generate_style_samples(
                deck,
                candidates=args.presets,
                title=args.title,
                subtitle=args.subtitle,
                points=args.points,
            )
            if args.select:
                selection = select_style(deck, args.select, update_board=True)
    except (StyleSampleError, OSError, ValueError) as exc:
        if args.json:
            print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False))
        else:
            print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    payload = dict(result)
    if selection:
        payload["selection"] = selection
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        _print_generation_summary(result, selection)
    return 0


if __name__ == "__main__":
    import host

    host.use_utf8_stdio()
    raise SystemExit(main())







