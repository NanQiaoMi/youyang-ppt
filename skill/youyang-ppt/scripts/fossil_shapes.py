"""A skeleton in a museum, used for putting back together what happened long ago.

``skeleton`` stands on two legs and can lack some of its parts, ``bone`` is a single one. ``upright`` compares numbers by how long a bone is,
``shells`` counts, and ``rebuilt`` adds a part of the skeleton with every step.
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

HALL, FLOOR, BONE, OLD, WHITE, GOLD = "#7A2C22", "#551B15", "#F5E6C8", "#D9BF93", "#FFF4DD", "#FFC757"
HOLLOW, HOLLOW_DARK, STEEL = "#93443A", "#672219", "#A3552F"
PARTS = ("spine", "legs", "ribs", "skull", "jaw", "arms")
SPINE = ((1262, 520), (1150, 470), (1040, 400), (930, 352), (820, 338), (720, 322), (650, 262), (606, 190))
EXTENT = (396.0, 98.0, 1272.0, 676.0)


class DigError(ValueError):
    """These bones do not fit together; the message says what to change."""


def bone(x: float, y: float, u: float, v: float, width: float, knob: float = 1.0) -> Shape:
    """A long bone from one point to another with a knuckle at each end; the knuckles reach 1.15 ``width`` out and .8 ``width`` past."""
    long = math.hypot(u - x, v - y)
    dx, dy = (u - x) / long, (v - y) / long
    ends = [oval(p - dy * width * .5 * m + dx * e * width * .12, q + dx * width * .5 * m + dy * e * width * .12, width * .6 * knob, sides=20) for p, q, e in ((x, y, -1), (u, v, 1)) for m in (-1, 1)]
    w = width / 2
    return join([poly([(x - dy * w, y + dx * w), (x + dy * w, y - dx * w), (u + dy * w, v - dx * w), (u - dy * w, v + dx * w)]), *ends])


def _along(t: float) -> Point:
    n = len(SPINE) - 1
    i = min(int(t * n), n - 1)
    u, g = t * n - i, lambda j: SPINE[max(0, min(n, j))]
    return tuple(.5 * (2 * g(i)[k] + (g(i + 1)[k] - g(i - 1)[k]) * u + (2 * g(i - 1)[k] - 5 * g(i)[k] + 4 * g(i + 1)[k] - g(i + 2)[k]) * u * u + (3 * g(i)[k] - g(i - 1)[k] - 3 * g(i + 1)[k] + g(i + 2)[k]) * u**3) for k in (0, 1))  # type: ignore[return-value]


def _parts(fine: bool = True) -> dict[str, list[tuple[str, Shape]]]:
    """Every part as (bone or old, shape), where it stands at full size."""
    out: dict[str, list[tuple[str, Shape]]] = {}
    n, backs, spikes = 40 if fine else 22, [], []
    for i in range(n):
        t = i / (n - 1) * .985
        (x, y), (u, v) = _along(t), _along(min(1, t + .01))
        a, z = math.atan2(v - y, u - x), 6 + 13 * math.sin(math.pi * min(1, t * .62 + .06)) ** 1.2
        wide = z * (.62 if fine else 1.05)
        backs.append(rect(-wide, -z * .72, wide * 2, z * 1.44, z * .3).turn(a).move(x, y))
        spikes.append(poly([(-z * .3, 0), (z * .3, 0), (z * .5, z * 1.9), (z * .05, z * 1.9)]).turn(a).move(x, y))
    out["spine"] = [("old", join(spikes)), ("bone", join(backs)), ("bone", blob([(850, 340), (930, 330), (976, 366), (930, 398), (880, 396), (846, 374)], 5) - oval(906, 372, 13, sides=20))]
    far = join([bone(905, 388, 838, 492, 24), bone(838, 492, 892, 588, 19), bone(892, 588, 850, 646, 13), stroke([(850, 648), (800, 660)], 10), stroke([(850, 648), (812, 670)], 10)])
    near = join([bone(908, 384, 954, 506, 29), bone(954, 506, 1000, 590, 22), bone(1000, 590, 954, 650, 15), stroke([(954, 652), (894, 662)], 12), stroke([(954, 652), (908, 670)], 12), stroke([(954, 652), (974, 670)], 9)])
    out["legs"] = [("old", far), ("bone", near)]
    ribs = []
    for i in range(0, 9, 1 if fine else 2):
        p, long = _along(.475 + i * .036), 150 - abs(i - 4) * 13
        ribs.append(stroke([p, (p[0] - 22, p[1] + long * .45), (p[0] + 4, p[1] + long)], 9 if fine else 13, smooth=True, fine=5))
    out["ribs"] = [("old", stroke([(712, 452), (770, 486), (842, 478)], 10, smooth=True)), ("bone", join(ribs))]
    out["arms"] = [("bone", join([bone(716, 404, 690, 452, 11), bone(690, 452, 656, 446, 8), stroke([(656, 446), (636, 458)], 6), stroke([(656, 446), (640, 440)], 6)]))]
    jaw = blob([(612, 206), (600, 250), (540, 262), (470, 262), (420, 246), (416, 232), (470, 236), (540, 230), (584, 208)], 5)
    head = blob([(628, 150), (604, 112), (548, 100), (480, 116), (416, 140), (398, 170), (404, 194), (470, 200), (540, 206), (590, 216), (630, 196)], 5)
    eyes = join([oval(566, 146, 22, 17, sides=24), blob([(500, 140), (536, 136), (534, 172), (496, 172)], 4), oval(432, 158, 11, 8, sides=16), blob([(592, 160), (612, 158), (606, 192), (590, 188)], 4)])
    out["jaw"] = [("bone", jaw), ("teeth", join(poly([(428 + i * 19, 240), (442 + i * 19, 240), (436 + i * 19, 220)]) for i in range(7)))]
    out["skull"] = [("bone", head - eyes), ("teeth", join(poly([(410 + i * 19, 194), (426 + i * 19, 195), (417 + i * 19, 220 + (i % 3) * 6)]) for i in range(8)))]
    return out


def skeleton(paper, x: float, y: float, k: float = 1.0, *, parts: Sequence[str] = PARTS, fresh: Sequence[str] = (), ghost: bool = False, fine: bool | None = None) -> None:
    """The skeleton looking left, its left upper corner at (x, y), 876 wide and 578 high at ``k`` 1. What is not in ``parts`` is missing, or
    with ``ghost`` only its place is there; ``fresh`` parts are golden."""
    wrong = [p for p in (*parts, *fresh) if p not in PARTS]
    if wrong:
        raise DigError(f"骨架只有这几部分：{'、'.join(PARTS)}")
    place = lambda s: Shape(s.path.transform(k, 0, 0, k, x - EXTENT[0] * k, y - EXTENT[1] * k))  # noqa: E731
    every = _parts(k > .5 if fine is None else fine)
    if ghost and len(set(parts)) < len(PARTS):
        put(paper, join(place(s) for p in PARTS if p not in parts for _, s in every[p]), HOLLOW)
    for layer in ("old", "bone", "teeth"):
        for new in (False, True):
            shapes = [place(s) for p in ("legs", "ribs", "spine", "arms", "jaw", "skull") if p in parts and (p in fresh) == new for kind, s in every[p] if kind == layer]
            if shapes:
                put(paper, join(shapes), {"old": "#C98F2C" if new else OLD, "bone": GOLD if new else BONE, "teeth": WHITE}[layer])


def upright(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """A bone standing on end for each number, exactly as long as the number is large; the one that matters is golden. Returns the middle
    of each and its top."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise DigError("要 2–7 个大于 0 的数")
    most, step, foot = max(values), w / len(values), y + h - 12
    tall = foot - y
    width = min(step * .26, 52, tall * min(values) / most / 2.6)
    if width < 9:
        raise DigError("骨头太短，看不清；少放几根、把 box 放大，或者别把相差太多的数放在一起")
    sheets, out, reach = [], [], width * .72
    for i, v in enumerate(values, 1):
        sheet, mid, high = Print(), x + step * (i - .5), tall * v / most
        shape = bone(mid, foot - high + reach, mid, foot - reach, width)
        put(sheet, shape, GOLD if i == focus else BONE)
        put(sheet, shape - shape.move(-width * .2, 0), "#D9992B" if i == focus else OLD)
        sheets.append(sheet)
        out.append((mid, foot - high))
    side_by_side(paper, sheets)
    put(paper, rect(x, foot, w, 12), FLOOR)
    return out


def small(paper, x: float, y: float, r: float, *, on: bool = True, gold: bool = False) -> None:
    """A coiled shell in stone, or only the hollow it left; ``r`` round."""
    main, dark = (GOLD, "#B87A1E") if gold else (BONE, "#B8935F") if on else (HOLLOW, HOLLOW_DARK)
    put(paper, oval(x, y, r, sides=36), main)
    parts, ribs = (44, 16) if r > 40 else (26, 9)
    turns = [(x + r * .88 * (1 - t) ** 1.15 * math.cos(4.4 * math.pi * t + .2), y + r * .88 * (1 - t) ** 1.15 * math.sin(4.4 * math.pi * t + .2)) for t in (i / parts for i in range(parts - 1))]
    thick = max(1.6, r * .075)
    coil = [poly([(a[0] + u, a[1] + v), (b[0] + u, b[1] + v), (b[0] - u, b[1] - v), (a[0] - u, a[1] - v)]) for a, b in zip(turns, turns[1:]) for u, v in [((b[1] - a[1]) / (math.dist(a, b) or 1) * thick / 2, (a[0] - b[0]) / (math.dist(a, b) or 1) * thick / 2)]]
    if on:
        for i in range(ribs):
            a = .2 + 2 * math.pi * i / ribs
            coil.append(stroke([(x + r * .7 * math.cos(a), y + r * .7 * math.sin(a)), (x + r * .93 * math.cos(a + .1), y + r * .93 * math.sin(a + .1))], thick * .8, round_ends=False))
    put(paper, join(coil) & oval(x, y, r, sides=36), dark)


def shells(paper, count: int, lit: int, box: Box, *, across: int | None = None) -> list[Point]:
    """``count`` shells in rows; the first ``lit`` have been found. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise DigError("要 1–100 枚，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, 1.0, 190, across)
    if wide < 22:
        raise DigError("化石太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b, wide * .43, on=i < lit)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


def rebuilt(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A little skeleton for every step, each with more of its parts; what is new at ``focus`` is golden, and after that there is only the
    place for it. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise DigError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise DigError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    k = min(step * .94 / 876, (h - 10) / 578)
    if k * 876 < 100:
        raise DigError("地方太小，看不清骨架；把 box 放大")
    sheets, out = [], []
    for i in range(1, count + 1):
        sheet, mid = Print(), x + step * (i - .5)
        had, have = PARTS[:math.ceil(6 * (i - 1) / count)], PARTS[:math.ceil(6 * i / count)]
        foot = y + h - 8
        put(sheet, rect(mid - step * .47, foot, step * .94, 8), FLOOR)
        skeleton(sheet, mid - 438 * k, foot - 578 * k, k, parts=have if i <= now else (), fresh=[p for p in have if p not in had] if i == now else (), ghost=True, fine=False)
        sheets.append(sheet)
        out.append((mid, y + h))
    side_by_side(paper, sheets)
    return out


__all__ = ["BONE", "DigError", "FLOOR", "GOLD", "HALL", "HOLLOW", "HOLLOW_DARK", "OLD", "PARTS", "Print", "STEEL", "WHITE", "blob", "bone", "join", "oval", "poly", "put", "rebuilt", "rect", "shells", "side_by_side", "skeleton", "small", "stroke", "upright"]
