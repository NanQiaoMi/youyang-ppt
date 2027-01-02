"""Paper notes on a wall, used for collecting what many people think.

``memo`` is one of them, ``gap`` the place for one and ``heart`` many together. ``piles`` compares numbers by how high the notes reach,
``pad`` counts, and ``lanes`` moves a note across the wall.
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

WALL, INK, SHADE, EDGE, WHITE = "#DCE6EA", "#1E2A3A", "#B9C7CE", "#8FA3AE", "#FFFFFF"
YELLOW, PINK, CORAL, MINT, SKY = "#FFD84D", "#FF8FB1", "#FF7A59", "#7FD6C2", "#8AB8FF"
PAPERS = (YELLOW, PINK, CORAL, MINT, SKY)
HEART = ("..##...##..", ".####.####.", "###########", "###########", ".#########.", "..#######..", "...#####...", "....###....", ".....#.....")


class NotesError(ValueError):
    """The notes do not fit on the wall like this; the message says what to change."""


def mix(a: str, b: str, k: float) -> str:
    """``k`` of the way from one colour to the other."""
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return "#" + "".join(f"{round(u + (v - u) * k):02X}" for u, v in zip(p, q))


def memo(paper, x: float, y: float, size: float, color: str = YELLOW, *, turn: float = 0, seed: int = 0, written: bool = True) -> None:
    """A note with its middle on (x, y), ``size`` to a side, one corner coming loose; its shadow takes a tenth more."""
    a, k, q = math.radians(turn), size / 100, random.Random(seed)
    f = lambda s: Shape(s.path.transform(k * math.cos(a), k * math.sin(a), -k * math.sin(a), k * math.cos(a), x, y))  # noqa: E731
    put(paper, f(poly([(-44, -42), (52, -42), (54, 4), (58, 54), (20, 50), (-44, 50)])), SHADE)
    body = blob([(50, 26), (42, 42), (26, 50)], 3) | poly([(-50, -50), (50, -50), (50, 26), (42, 41), (26, 50), (-50, 50)])
    put(paper, f(body), color)
    put(paper, f(body & rect(-50, -50, 100, 15)), mix(color, "#000000", .07))
    put(paper, f(poly([(50, 26), (36, 30), (21, 29), (26, 38), (26, 50), (40, 43), (47, 35)])), mix(color, WHITE, .5))
    if written:
        n = q.choice((2, 3))
        put(paper, f(join(stroke([(-34, -18 + i * 19), (-34 + q.uniform(30, 64) * (1 if i < 2 else .6), -18 + i * 19)], 6.5) for i in range(n))), mix(color, INK, .74))


def gap(paper, x: float, y: float, size: float, color: str = EDGE) -> None:
    """Dashes around the place where a note is missing."""
    r, d = size / 2, size / 7
    w = max(2, size * .035)
    line = [rect(x - r + d * 2 * i, y + s * (r - w / 2) - w / 2, d, w) for s in (-1, 1) for i in range(4)] + [rect(x + s * (r - w / 2) - w / 2, y - r + d * 2 * i, w, d) for s in (-1, 1) for i in range(4)]
    put(paper, join(line), color)


def heart(paper, x: float, y: float, step: float, *, missing: tuple[int, int] | None = (8, 2), seed: int = 12) -> Point | None:
    """Sixty-odd notes in the shape of a heart, its left upper corner at (x, y); returns where one is missing."""
    q, hole, sheets = random.Random(seed), None, []
    for j, row in enumerate(HEART):
        for i, mark in enumerate(row):
            if mark != "#":
                continue
            a, b = x + step * (i + .5), y + step * 1.06 * (j + .5)
            color = q.choice((PINK, CORAL, PINK) if j > 3 else (YELLOW, CORAL, PINK, YELLOW))
            sheet, turn = Print(), q.uniform(-5, 5)
            if (i, j) == missing:
                hole = (a, b)
                gap(sheet, a, b, step * .84)
            else:
                memo(sheet, a, b, step * .88, color, turn=turn, seed=i * 20 + j)
            sheets.append(sheet)
    side_by_side(paper, sheets)
    return hole


def piles(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """Notes one over the other for each number, the topmost edge exactly as high as the number is large; those that matter are coral.
    Returns the middle of each and its top."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise NotesError("要 2–7 个大于 0 的数")
    most, step, foot = max(values), w / len(values), y + h - 10
    tall, side = foot - y, min(step * .56, 118)
    if side < 24 or tall * min(values) / most < 14:
        raise NotesError("便签太小，看不清；少放几摞、把 box 放大，或者别把相差太多的数放在一起")
    sheets, out, others = [], [], iter((YELLOW, SKY, MINT, PINK) * 2)
    for i, v in enumerate(values, 1):
        sheet, mid, high, color = Print(), x + step * (i - .5), tall * v / most, CORAL if i == focus else next(others)
        n = max(1, round(high / (side * .62)))
        pitch = high / n
        put(sheet, rect(mid - side / 2 + side * .07, foot - high + side * .05, side, high - side * .05), SHADE)
        for j in range(n - 1, -1, -1):
            lip = foot - pitch * (j + 1)
            shift = 0 if j == n - 1 else ((j * 7 + i) % 3 - 1) * side * .025
            put(sheet, rect(mid - side / 2 + shift, lip, side, pitch), color)
            put(sheet, rect(mid - side / 2 + shift, lip, side, min(pitch * .3, side * .15)), mix(color, "#000000", .09))
            if pitch > side * .4:
                put(sheet, join(rect(mid - side * .34 + shift, lip + pitch * t, side * m, max(2.5, pitch * .07)) for t, m in ((.48, .6), (.7, .36))), mix(color, INK, .74))
        sheets.append(sheet)
        out.append((mid, foot - high))
    side_by_side(paper, sheets)
    put(paper, rect(x, foot, w, 10), EDGE)
    return out


def small(paper, x: float, y: float, size: float, color: str = YELLOW, *, on: bool = True, turn: float = 0, seed: int = 0) -> None:
    """A note, or a pale one with nothing on it."""
    if on:
        memo(paper, x, y, size, color, turn=turn, seed=seed)
    else:
        put(paper, rect(x - size / 2, y - size / 2, size, size), "#C9D6DC")
        put(paper, rect(x - size / 2, y - size / 2, size, size * .15), "#BACAD2")


def pad(paper, count: int, lit: int, box: Box, *, across: int | None = None, colors: Sequence[str] = PAPERS) -> list[Point]:
    """``count`` notes in rows; the first ``lit`` have been written on. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise NotesError("要 1–100 张，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, 1.0, 190, across)
    if wide < 22:
        raise NotesError("便签太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b, wide * .8, colors[i % len(colors)], on=i < lit, turn=(i * 37 % 9 - 4) * .9 if i < lit else 0, seed=i)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


def lanes(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A lane on the wall for every step; the note hangs in lane ``focus``, those before it are ticked off and those after it have only the
    place. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise NotesError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise NotesError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    wide = step - min(22, step * .1)
    side = min(wide * .66, h * .6)
    if side < 32:
        raise NotesError("地方太小，看不清便签；把 box 放大")
    sheets, out, head = [], [], min(26, h * .09)
    for i in range(1, count + 1):
        sheet, mid = Print(), x + step * (i - .5)
        put(sheet, rect(mid - wide / 2, y, wide, h, 10), "#EEF4F6")
        put(sheet, rect(mid - wide / 2, y, wide, head, 8), PINK if i == now else MINT if i < now else "#C9D6DC")
        cy = y + head + (h - head) / 2
        if i == now:
            memo(sheet, mid, cy, side, PINK, turn=-5, seed=3)
        elif i < now:
            memo(sheet, mid, cy, side * .84, MINT, written=False)
            put(sheet, stroke([(mid - side * .2, cy + side * .02), (mid - side * .05, cy + side * .17), (mid + side * .21, cy - side * .15)], side * .08), INK)
        else:
            gap(sheet, mid, cy, side * .84)
        sheets.append(sheet)
        out.append((mid, y + h))
    side_by_side(paper, sheets)
    return out


__all__ = ["CORAL", "EDGE", "HEART", "INK", "MINT", "NotesError", "PAPERS", "PINK", "Print", "SHADE", "SKY", "WALL", "WHITE", "YELLOW", "blob", "gap", "heart", "join", "lanes", "mix", "memo", "oval", "pad", "piles", "poly", "put", "rect", "side_by_side", "small", "stroke"]
