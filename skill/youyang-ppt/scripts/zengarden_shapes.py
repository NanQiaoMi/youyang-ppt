"""A dry garden of a few stones in raked sand, used for leaving things out and for putting what is left in the right place.

``rock`` is a stone with moss at its foot, ``rake`` draws the sand around all of them. ``standing`` compares numbers by how high a stone
stands, ``pebbles`` counts, and ``path`` is a way of flat stones, one for each step.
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

SANDY, LINE, SHADE, INK, MAPLE = "#EAE2D2", "#CDBFA5", "#BCAD92", "#2B2A28", "#A32B1E"
STONE, LIGHT, DARK, MOSS, MOSS_LIGHT, FAINT = "#4A4B4C", "#85877F", "#2F3133", "#5F7D3A", "#87A24E", "#D3C7B0"
REDS = ("#B23A2A", "#CB6B58", "#7E2318")
_ROCK = ((-1, .1), (-.78, -.5), (-.3, -.95), (.2, -.78), (.62, -.86), (.95, -.2), (1, .35), (.55, .62), (-.1, .7), (-.72, .6))
_TALL = ((-1, 1), (-.96, .66), (-.74, .22), (-.3, 0), (.16, .05), (.6, .2), (.9, .58), (1, 1))


class GardenOfStonesError(ValueError):
    """The stones cannot lie like this; the message says what to change."""


def rock(paper, x: float, y: float, w: float, h: float, *, flip: bool = False, moss: bool = True, red: bool = False) -> None:
    """A stone ``w`` to each side of ``x``, about ``h`` above and .7 ``h`` below ``y``."""
    f = -1 if flip else 1
    at = lambda points: [(x + f * a * w, y + b * h) for a, b in points]  # noqa: E731
    main, light, dark = REDS if red else (STONE, LIGHT, DARK)
    body = blob(at(_ROCK), 4)
    put(paper, oval(x + w * .2, y + h * .56, w * 1.02, h * .3, sides=40), SHADE)
    put(paper, body, main)
    put(paper, body & poly(at(((-.9, -.3), (-.3, -1.1), (.2, -.85), (.05, -.3), (-.45, .05), (-.8, .1)))), light)
    put(paper, body & poly(at(((.62, -1), (1.1, -.3), (1.1, .5), (.5, .8), (.3, .2), (.45, -.35)))), dark)
    if moss:
        green = join(oval(x + f * p * w, y + h * q, w * z, h * z * .75, sides=20) for p, q, z in ((-.75, .6, .2), (-.5, .68, .25), (-.2, .72, .2), (.05, .7, .14)))
        put(paper, green, MOSS)
        put(paper, green & green.move(-w * .05, -h * .09), MOSS_LIGHT)


def rake(paper, stones: Sequence[tuple[float, float, float, float, int]], box: Box, *, gap: float = 17, width: float = 5) -> None:
    """Lines across ``box``, and around every stone, given as (x, y, half as wide, half as high, how many), rings that the lines stop
    at. Where rings meet, the stone named first keeps its own."""
    x, y, w, h = box
    lines, taken = [], Shape()
    for a, b, p, q, count in stones:
        flat = q / p
        rings = [oval(a, b, p + i * gap + width / 2, (p + i * gap) * flat + width / 2, sides=72) - oval(a, b, p + i * gap - width / 2, (p + i * gap) * flat - width / 2, sides=72) for i in range(count)]
        lines.append(join(rings) - taken)
        taken = taken | oval(a, b, p + (count - .45) * gap, (p + (count - .45) * gap) * flat, sides=72)
    n = int((h - width) // gap) + 1
    put(paper, join([*lines, *(rect(x, y + i * gap, w, width) - taken for i in range(n))]), LINE)


def upright(paper, x: float, foot: float, w: float, h: float, *, red: bool = False) -> None:
    """A stone set on end, exactly ``h`` high and at most ``w`` wide."""
    main, light, dark = REDS if red else (STONE, LIGHT, DARK)
    at = lambda points: [(x + a * w / 2, foot - h + b * h) for a, b in points]  # noqa: E731
    body = poly(at(_TALL))
    put(paper, body, main)
    put(paper, body & poly(at(((-.96, .66), (-.74, .22), (-.3, 0), (.16, .05), (.02, .3), (-.42, .52)))), light)
    put(paper, body & poly(at(((.16, .05), (.6, .2), (.9, .58), (1, 1), (.52, 1), (.34, .5)))), dark)
    r = min(w * .13, h * .2)
    green = join(oval(x - w * .5 + r * (1 + i * 1.15), foot - r * .55, r, r * .6, sides=18) for i in range(3)) & rect(x - w, foot - h, w * 2, h)
    put(paper, green, MOSS)


def standing(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """A stone on end for each number, exactly as high above the sand as the number is large; the one that matters is red. Returns the
    middle of each and its top."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise GardenOfStonesError("要 2–7 个大于 0 的数")
    most, step = max(values), w / len(values)
    sand = min(44, h * .12)
    foot, tall, wide = y + h - sand, h - sand, min(step * .5, 128)
    if wide < 26 or tall * min(values) / most < 12:
        raise GardenOfStonesError("石头太小，看不清；少放几块、把 box 放大，或者别把相差太多的数放在一起")
    put(paper, join(rect(x, foot + i * sand / 4, w, min(4, sand / 9)) for i in range(4)), LINE)
    sheets, out = [], []
    for i, v in enumerate(values, 1):
        sheet, mid, high = Print(), x + step * (i - .5), tall * v / most
        put(sheet, oval(mid + wide * .08, foot + 3, min(step * .48, wide * .62), sand * .2, sides=32), SHADE)
        upright(sheet, mid, foot, wide, high, red=i == focus)
        sheets.append(sheet)
        out.append((mid, foot - high))
    side_by_side(paper, sheets)
    return out


def small(paper, x: float, y: float, w: float, *, on: bool = True, red: bool = False) -> None:
    """A pebble in its own ring of sand, or just the place for one; ``w`` across."""
    r = w / 2
    put(paper, oval(x, y, r, r * .8, sides=32) - oval(x, y, r * .9, r * .7, sides=32), LINE)
    if not on:
        put(paper, oval(x, y, r * .6, r * .44, sides=24), FAINT)
        return
    body = blob([(x + a * r * .62, y + b * r * .52) for a, b in _ROCK], 3)
    main, light, _ = REDS if red else (STONE, LIGHT, DARK)
    put(paper, body, main)
    put(paper, body & poly([(x + a * r * .62, y + b * r * .52) for a, b in ((-.9, -.3), (-.3, -1.1), (.2, -.85), (.05, -.3), (-.45, .05), (-.8, .1))]), light)


def pebbles(paper, count: int, lit: int, box: Box, *, across: int | None = None) -> list[Point]:
    """``count`` places in rows; on the first ``lit`` lies a stone. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise GardenOfStonesError("要 1–100 个，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, .9, 190, across)
    if wide < 22:
        raise GardenOfStonesError("石子太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b, wide * .88, on=i < lit)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


def slab(paper, x: float, y: float, w: float, h: float, *, red: bool = False, faint: bool = False, seed: int = 0) -> None:
    """A flat stone to step on, ``w`` across and ``h`` high with its edge."""
    q = random.Random(seed)
    top = [(x + w * .5 * math.cos(a) * k, y - h * .06 + h * .44 * math.sin(a) * k) for a, k in ((math.pi * 2 * (i + q.uniform(-.2, .2)) / 8, q.uniform(.8, 1)) for i in range(8))]
    main, light, dark = (FAINT, FAINT, LINE) if faint else REDS if red else (STONE, LIGHT, DARK)
    face = blob(top, 4) & rect(x - w / 2, y - h / 2, w, h)
    put(paper, (face.move(0, h * .1) | face) & rect(x - w / 2, y - h / 2, w, h), dark)
    put(paper, face, light if not red else main)
    if not faint:
        put(paper, face & face.move(w * .05, h * .1), main if not red else light)


def path(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A flat stone for every step, one a little higher than the next; the way has come to ``focus``, which is red and lies in rings of
    sand. Later ones are only marked. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise GardenOfStonesError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise GardenOfStonesError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    wide = min(step * .66, h * .8)
    if wide < 44:
        raise GardenOfStonesError("地方太小，看不清石头；把 box 放大")
    high, lift = wide * .5, min(h * .16, 50)
    mid = y + h / 2
    at = [(x + step * (i + .5), mid + (lift if i % 2 == 0 else -lift)) for i in range(count)]
    gap = max(8, wide * .075)
    room = min(step * .5 - 2, (h / 2 - lift - 3) / .62)
    rings = max(1, min(4, int((room - wide * .56) / gap) + 1)) if room > wide * .56 else 1
    a, b = at[now - 1]
    width = max(2.5, gap * .3)
    for i in range(rings):
        r = min(room, wide * .56 + i * gap)
        put(paper, oval(a, b, r, r * .62, sides=64) - oval(a, b, r - width, r * .62 - width, sides=64), LINE)
    sheets = []
    for i, (p, q) in enumerate(at, 1):
        sheet = Print()
        slab(sheet, p, q, wide * .94, high, red=i == now, faint=i > now, seed=i)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return [(p, y + h) for p, _ in at]


__all__ = ["DARK", "FAINT", "GardenOfStonesError", "INK", "LIGHT", "LINE", "MAPLE", "MOSS", "MOSS_LIGHT", "Print", "REDS", "SANDY", "SHADE", "STONE", "blob", "join", "oval", "path", "pebbles", "poly", "put", "rake", "rect", "rock", "side_by_side", "slab", "small", "standing", "stroke", "upright"]
