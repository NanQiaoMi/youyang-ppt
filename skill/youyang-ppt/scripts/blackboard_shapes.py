"""Chalk on a blackboard, used for lessons and for explaining something by drawing it.

``chalk`` is a rough line, ``board`` the wooden frame with its ledge. ``bars`` compares numbers by hatched columns, ``stars`` counts, and
``drawing`` adds something to a house with every step.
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

BOARD, SMEAR, WHITE, YELLOW, PINK, BLUE, DIM = "#1F5145", "#245B4E", "#F4F1E4", "#FFDE78", "#FF9E9E", "#8FD0F0", "#3F7466"
WOOD, WOOD_LIGHT, WOOD_DARK, FELT = "#B9783F", "#D59A5B", "#7C4A22", "#3A3E46"
CHALKS = (WHITE, BLUE, PINK, YELLOW)


class LessonError(ValueError):
    """This cannot be drawn on the board; the message says what to change."""


def _walk(line: Sequence[Point], step: float) -> list[Point]:
    out = [line[0]]
    for a, b in zip(line, line[1:]):
        n = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def rough(line: Sequence[Point], width: float, seed: int = 1, *, smooth: bool = False) -> Shape:
    """A line as chalk leaves it: never wider than ``width``, with an edge that crumbles."""
    from cut_shapes import curve  # noqa: PLC0415

    q = random.Random(seed)
    walk = _walk(curve(line, False, 5) if smooth else line, max(7, width * 1.1))
    left, right = [], []
    for i, (x, y) in enumerate(walk):
        a, b = walk[max(0, i - 1)], walk[min(len(walk) - 1, i + 1)]
        long = math.dist(a, b) or 1
        u, v = (b[1] - a[1]) / long, (a[0] - b[0]) / long
        p, s = (width / 2 * q.uniform(.68, 1) for _ in range(2))
        left.append((x + u * p, y + v * p))
        right.append((x - u * s, y - v * s))
    pieces = [poly([left[i], left[i + 1], right[i + 1], right[i]]) for i in range(len(walk) - 1)]
    knots = [oval(*p, width * .4, sides=8) for p in ([walk[0], *line[1:-1], walk[-1]] if not smooth else (walk[0], walk[-1]))]
    return join([*pieces, *knots])


def chalk(paper, line: Sequence[Point], color: str = WHITE, width: float = 8, *, seed: int = 1, smooth: bool = False, back: str = BOARD) -> None:
    """A chalk line with grains missing, through which the board shows."""
    shape, q = rough(line, width, seed, smooth=smooth), random.Random(seed + 99)
    put(paper, shape, color)
    if width < 4:
        return
    walk = _walk(line, max(9, width * 1.5))
    grains = []
    for x, y in walk[1:-1]:
        a, b, r = x + q.uniform(-.3, .3) * width, y + q.uniform(-.3, .3) * width, q.uniform(.09, .19) * width
        grains.append(poly([(a - r, b), (a, b - r * .7), (a + r, b), (a, b + r * .7)]))
    if grains:
        put(paper, join(grains) & shape, back)


def arc(x: float, y: float, r: float, start: float, end: float, flat: float = 1, n: int = 16) -> list[Point]:
    return [(x + r * math.cos(math.radians(start + (end - start) * i / n)), y + r * flat * math.sin(math.radians(start + (end - start) * i / n))) for i in range(n + 1)]


def board(paper, *, frame: bool = True, sticks: bool = True, seed: int = 4) -> None:
    """The whole page: smears left by the eraser, and with ``frame`` wood 22 wide around it and a ledge 44 high with chalk on it."""
    q = random.Random(seed)
    for _ in range(7):
        x, y = q.uniform(160, 1100), q.uniform(90, 580)
        put(paper, blob([(x + u, y + v) for u, v in ((-190, 10), (-60, -30), (120, -22), (210, 8), (60, 34), (-90, 30))], 5), SMEAR)
    if not frame:
        return
    put(paper, join([rect(0, 0, 1280, 22), rect(0, 0, 22, 720), rect(1258, 0, 22, 720)]), WOOD)
    put(paper, join([rect(22, 22, 1236, 6), rect(22, 22, 6, 654)]), WOOD_DARK)
    put(paper, rect(0, 676, 1280, 26), WOOD_LIGHT)
    put(paper, rect(0, 702, 1280, 18), WOOD)
    if sticks:
        for x, w, color in ((868, 74, WHITE), (956, 52, YELLOW), (1022, 62, PINK)):
            put(paper, rect(x, 661, w, 15, 5), color)
        put(paper, rect(1112, 642, 110, 24, 5), FELT)
        put(paper, rect(1112, 662, 110, 14, 3), "#D8D2C2")


def hatch(x: float, y: float, w: float, h: float, seed: int = 1, gap: float = 17, width: float = 7) -> Shape:
    """Slanting chalk strokes that fill a box."""
    n = math.ceil((h + w * .8) / gap)
    return join(rough([(x - 8, y + i * gap), (x + w + 8, y + i * gap - (w + 16) * .8)], width, seed * 50 + i) for i in range(n + 1)) & rect(x, y, w, h)


def bars(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """A hatched column for each number, exactly as high as the number is large; the one that matters is yellow. Returns the middle of
    each and its top."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise LessonError("要 2–7 个大于 0 的数")
    most, step = max(values), w / len(values)
    wide, tall, foot = min(step * .62, 130), h - 8, y + h - 8
    if wide < 24 or tall * min(values) / most < 16:
        raise LessonError("柱子太小，看不清；少放几根、把 box 放大，或者别把相差太多的数放在一起")
    sheets, out, thick = [], [], min(8, wide * .1)
    others = iter((WHITE, BLUE, PINK) * 3)
    for i, v in enumerate(values, 1):
        sheet, mid, high = Print(), x + step * (i - .5), tall * v / most
        color, left, top = YELLOW if i == focus else next(others), mid - wide / 2, foot - high
        put(sheet, hatch(left + thick, top + thick, wide - 2 * thick, high - thick, i, max(13, wide * .15), thick * .9), color)
        half = thick / 2
        frame = [(left + half, foot), (left + half, top + half), (left + wide - half, top + half), (left + wide - half, foot)]
        put(sheet, (rough(frame, thick, i) | rect(mid - wide * .3, top, wide * .5, half)) & rect(left, top, wide, high), color)
        sheets.append(sheet)
        out.append((mid, top))
    side_by_side(paper, sheets)
    put(paper, rough([(x + 4, y + h - 4), (x + w - 4, y + h - 4)], 8, 7), WHITE)
    return out


def small(paper, x: float, y: float, r: float, *, on: bool = True, color: str = YELLOW) -> None:
    """A star as a teacher gives it, or only its outline; ``r`` from the middle to a point."""
    at = lambda k: [(x + k * r * (1 if i % 2 == 0 else .46) * math.sin(math.pi * i / 5), y - k * r * (1 if i % 2 == 0 else .46) * math.cos(math.pi * i / 5)) for i in range(10)]  # noqa: E731
    star = poly(at(1))
    if not on:
        put(paper, star - poly(at(.76)), DIM)
        return
    put(paper, star, color)
    q = random.Random(round(x * 7 + y))
    marks = [stroke([(x - r + i * r * .42, y + r * .8), (x - r * .4 + i * r * .42 + q.uniform(-.06, .06) * r, y - r * .7)], r * .07, round_ends=False) for i in range(1, 5)]
    put(paper, join(marks) & poly(at(.74)), BOARD)


def stars(paper, count: int, lit: int, box: Box, *, across: int | None = None) -> list[Point]:
    """``count`` stars in rows; the first ``lit`` are filled in. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise LessonError("要 1–100 个，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, 1.0, 190, across)
    if wide < 22:
        raise LessonError("星星太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b + wide * .03, wide * .44, on=i < lit)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


_HOUSE: tuple[tuple[tuple[Point, ...], ...], ...] = (
    (((-.62, .9), (-.62, .02), (.62, .02), (.62, .9), (-.62, .9)),),
    (((-.84, .04), (0, -.62), (.84, .04)),),
    (((-.14, .9), (-.14, .4), (.2, .4), (.2, .9)),),
    (((-.5, .54), (-.5, .24), (-.24, .24), (-.24, .54), (-.5, .54)), ((-.37, .24), (-.37, .54))),
    (((.36, -.36), (.36, -.74), (.58, -.74), (.58, -.18)),),
    (((-.9, -.62), (-.78, -.76), (-.64, -.62), (-.78, -.48), (-.9, -.62)), ((-.78, -.9), (-.78, -.84)), ((-.5, -.62), (-.56, -.62))),
)


def house(paper, x: float, y: float, r: float, parts: int = 6, *, fresh: int = 0, seed: int = 1) -> None:
    """A house as a child draws it, its first ``parts`` lines of six: walls, roof, door, window, chimney, sun. The last ``fresh`` are yellow."""
    for i, lines in enumerate(_HOUSE[:parts]):
        for j, line in enumerate(lines):
            chalk(paper, [(x + a * r, y + b * r) for a, b in line], YELLOW if i >= parts - fresh else WHITE, max(4, r * .062), seed=seed * 10 + i * 3 + j)


def drawing(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A house for every step, each with a little more on it; what is new at ``focus`` is yellow, and after that only a dotted place is
    left. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise LessonError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise LessonError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    r = min(step * .44, h * .48)
    if r < 30:
        raise LessonError("地方太小，看不清画；把 box 放大")
    sheets, out, mid = [], [], y + h / 2
    for i in range(1, count + 1):
        sheet, a = Print(), x + step * (i - .5)
        if i <= now:
            had, parts = math.ceil(6 * (i - 1) / count), math.ceil(6 * i / count)
            house(sheet, a, mid, r, parts, fresh=parts - had if i == now else 0, seed=i)
        else:
            dash = lambda p, s: [stroke([(p[0] + (s[0] - p[0]) * (k + .2) / 7, p[1] + (s[1] - p[1]) * (k + .2) / 7), (p[0] + (s[0] - p[0]) * (k + .7) / 7, p[1] + (s[1] - p[1]) * (k + .7) / 7)], max(3, r * .04)) for k in range(7)]  # noqa: E731
            corners = [(a + u * r, mid + v * r) for u, v in ((-.62, .9), (-.62, .02), (0, -.5), (.62, .02), (.62, .9), (-.62, .9))]
            put(sheet, join(s for p, q in zip(corners, corners[1:]) for s in dash(p, q)), DIM)
        sheets.append(sheet)
        out.append((a, y + h))
    side_by_side(paper, sheets)
    return out


def figure(paper, x: float, foot: float, k: float = 1.0, *, color: str = WHITE, reach: Sequence[Point] = ((62, -232), (-52, -96)), seed: int = 5) -> None:
    """Somebody made of a few lines, 250 high at ``k`` 1; ``reach`` says where the two hands are, from the feet."""
    at = lambda *points: [(x + u * k, foot + v * k) for u, v in points]  # noqa: E731
    chalk(paper, [(x + (p - 0) * k, foot + q * k) for p, q in arc(0, -214, 32, 0, 360)], color, 8 * k, seed=seed)
    chalk(paper, at((0, -180), (-4, -86)), color, 9 * k, seed=seed + 1)
    chalk(paper, at((-4, -86), (-30, -2)), color, 9 * k, seed=seed + 2)
    chalk(paper, at((-4, -86), (28, -2)), color, 9 * k, seed=seed + 3)
    for i, (u, v) in enumerate(reach):
        chalk(paper, at((0, -160), ((u + 6) / 2 + (10 if u > 0 else -10), (v - 150) / 2 + 16), (u, v)), color, 8 * k, seed=seed + 4 + i, smooth=True)
    put(paper, rough([(x + p * k, foot + q * k) for p, q in arc(0, -212, 15, 25, 155)], 5 * k, seed + 8), color)


__all__ = ["BLUE", "BOARD", "CHALKS", "DIM", "LessonError", "PINK", "Print", "SMEAR", "WHITE", "WOOD", "WOOD_DARK", "WOOD_LIGHT", "YELLOW", "arc", "bars", "blob", "board", "chalk", "drawing", "figure", "hatch", "house", "join", "oval", "poly", "put", "rect", "rough", "side_by_side", "small", "stars", "stroke"]
