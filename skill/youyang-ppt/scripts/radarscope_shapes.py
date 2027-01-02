"""A round green screen with a beam going about, used for seeing early what is coming close.

``scope`` is the screen, ``echo`` something on it and ``on_scope`` the place for it. ``heights`` compares numbers by how high an echo stands,
``contacts`` counts, and ``sweeps`` turns the beam a little further with each step.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

from cut_shapes import Shape, blob, join, oval, poly, put, rect, stroke
from cyanotype_shapes import Print
from elevator_shapes import side_by_side
from garden_shapes import tidy  # noqa: F401 - pages tidy up with it
from honeycomb_shapes import Trimmed, Turned  # noqa: F401 - pages cut and turn with them
from jigsaw_shapes import grid

Point = tuple[float, float]
Box = tuple[float, float, float, float]

ROOM, SCREEN, GREEN, GLOW, MIDDLE, WEAK = "#07130F", "#0A2219", "#3DF29A", "#1FAE73", "#1E7A55", "#14513A"
WHITE, AMBER, GRID = "#E9FFF3", "#FFB63C", "#123A2A"


class ScopeError(ValueError):
    """Nothing shows up like this; the message says what to change."""


def mix(a: str, b: str, k: float) -> str:
    """``k`` of the way from one colour to the other."""
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(u + (v - u) * k):02X}" for u, v in zip(p, q))


def on_scope(x: float, y: float, r: float, turn: float) -> Point:
    """The place ``r`` from the middle; ``turn`` is 0 at the top and goes clockwise."""
    a = math.radians(turn - 90)
    return x + r * math.cos(a), y + r * math.sin(a)


def wedge(x: float, y: float, r: float, start: float, end: float) -> Shape:
    n = max(2, math.ceil((end - start) / 5))
    return poly([(x, y), *(on_scope(x, y, r, start + (end - start) * i / n) for i in range(n + 1))])


def ring(x: float, y: float, r: float, width: float) -> Shape:
    sides = 96 if r > 80 else 48
    return oval(x, y, r + width / 2, sides=sides) - oval(x, y, r - width / 2, sides=sides)


def scope(paper, x: float, y: float, r: float, *, sweep: float | None = 52, span: float = 78, rings: int = 4, ticks: bool = True, on: bool = True) -> None:
    """A screen ``r`` round with its beam at ``sweep`` degrees and the glow it leaves over ``span`` degrees behind it. ``ticks`` around it
    take another 34; switched off it is only dim lines."""
    thin = max(1.6, r * .006)
    put(paper, oval(x, y, r, sides=96), SCREEN)
    if sweep is not None and on:
        n = max(6, math.ceil(span / 8))
        for i in range(n):
            put(paper, wedge(x, y, r, sweep - span + span * i / n, sweep), mix(SCREEN, GLOW, ((i + 1) / n) ** 2 * .8))
    lines = [ring(x, y, r * i / rings, thin) for i in range(1, rings)] + [rect(x - thin / 2, y - r, thin, 2 * r), rect(x - r, y - thin / 2, 2 * r, thin)]
    put(paper, join(lines), MIDDLE if on else WEAK)
    if sweep is not None and on:
        put(paper, stroke([(x, y), on_scope(x, y, r, sweep)], max(3, r * .013)), GREEN)
    put(paper, ring(x, y, r - max(1.5, r * .008), max(3, r * .016)), GREEN if on else MIDDLE)
    if ticks:
        put(paper, join(stroke([on_scope(x, y, r + 14, d), on_scope(x, y, r + (32 if d % 30 == 0 else 24), d)], 3, round_ends=False) for d in range(0, 360, 10)), MIDDLE)


def echo(paper, x: float, y: float, r: float, *, hot: bool = False, back: str = SCREEN) -> None:
    """Something that the beam has met; its glow reaches 2.6 times as far as ``r``."""
    color = AMBER if hot else GREEN
    put(paper, oval(x, y, r * 2.6, sides=36), mix(back, color, .18))
    put(paper, oval(x, y, r * 1.75, sides=32), mix(back, color, .4))
    put(paper, oval(x, y, r, sides=28), color)
    put(paper, oval(x - r * .22, y - r * .22, r * .42, sides=16), WHITE)


def lock(x: float, y: float, r: float, width: float = 4) -> Shape:
    """The mark around what is being watched; it reaches 1.45 times as far as ``r``."""
    return join([ring(x, y, r, width), *(stroke([(x + r * u, y + r * v), (x + r * 1.45 * u, y + r * 1.45 * v)], width, round_ends=False) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)))])


def heights(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """An echo for each number, its middle exactly as high above the ground line as the number is large, over the fainter ones it left
    while climbing; the one that matters is amber. Returns the middle of each and the top of its glow."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise ScopeError("要 2–7 个大于 0 的数")
    most, step = max(values), w / len(values)
    r = min(17, step * .12, h * .045)
    foot = y + h - 6
    tall = foot - y - r * 2.6
    if r < 5 or tall * min(values) / most < r * 2.6:
        raise ScopeError("亮点太小或贴到地上，看不清；少放几个、把 box 放大，或者别把相差太多的数放在一起")
    put(paper, join(rect(x, foot - tall * i / 4 - 1, w, 2) for i in range(1, 5)), GRID)
    sheets, out = [], []
    for i, v in enumerate(values, 1):
        sheet, mid, top, color = Print(), x + step * (i - .5), foot - tall * v / most, AMBER if i == focus else GREEN
        gap = r * 1.9
        n = int((foot - top - r * 2.6) / gap)
        trail: dict[str, list[Shape]] = {}
        for j in range(n):
            far = (j + 1) / (n + 1)
            trail.setdefault(mix(SCREEN, color, round(.75 - .5 * far, 1)), []).append(rect(mid - r * .9, top + r * 2.6 + j * gap + gap * .2, r * 1.8, gap * .45, r * .2))
        for tone, shapes in trail.items():
            put(sheet, join(shapes), tone)
        echo(sheet, mid, top, r, hot=i == focus, back=ROOM)
        sheets.append(sheet)
        out.append((mid, top - r * 2.6))
    side_by_side(paper, sheets)
    put(paper, rect(x, foot, w, 6), MIDDLE)
    return out


def small(paper, x: float, y: float, r: float, *, on: bool = True, hot: bool = False) -> None:
    """A little screen ``r`` round with an echo on it, or with nothing."""
    put(paper, oval(x, y, r, sides=32), MIDDLE if on else WEAK)
    put(paper, oval(x, y, r * .88, sides=32), SCREEN)
    if on:
        color = AMBER if hot else GREEN
        put(paper, oval(x, y, r * .58, sides=24), mix(SCREEN, color, .4))
        put(paper, oval(x, y, r * .34, sides=20), color)
    else:
        put(paper, oval(x, y, r * .14, sides=12), WEAK)


def contacts(paper, count: int, lit: int, box: Box, *, across: int | None = None, hot: int = 0) -> list[Point]:
    """``count`` little screens in rows; the first ``lit`` have found something, the first ``hot`` of them in amber. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise ScopeError("要 1–100 个，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, 1.0, 190, across)
    if wide < 22:
        raise ScopeError("亮点太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b, wide * .42, on=i < lit, hot=i < hot)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


def sweeps(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A screen for every step, its beam a little further round each time; at ``focus`` it has found something, and the screens after it
    are off. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise ScopeError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise ScopeError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    r = min(step * .43, h * .48)
    if r < 30:
        raise ScopeError("地方太小，看不清屏幕；把 box 放大")
    sheets, out, mid = [], [], y + h / 2
    for i in range(1, count + 1):
        sheet, a = Print(), x + step * (i - .5)
        turn = 360 * i / count - 30
        scope(sheet, a, mid, r, sweep=turn, span=min(110, turn + 24), rings=3, ticks=False, on=i <= now)
        if i == now:
            echo(sheet, *on_scope(a, mid, r * .52, turn - 24), r * .12, hot=True)
        sheets.append(sheet)
        out.append((a, y + h))
    side_by_side(paper, sheets)
    return out


__all__ = ["AMBER", "GLOW", "GREEN", "GRID", "MIDDLE", "Print", "ROOM", "SCREEN", "ScopeError", "WEAK", "WHITE", "blob", "contacts", "echo", "heights", "join", "lock", "mix", "on_scope", "oval", "poly", "put", "rect", "ring", "scope", "side_by_side", "small", "stroke", "sweeps", "wedge"]
