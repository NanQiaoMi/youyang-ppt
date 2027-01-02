"""Ivory tiles with a green back, used for a hand that lacks only one and for playing together.

``tile`` stands with its face to the front; ``face`` names are "1筒" to "9筒", "2条" to "9条", "1万" to "9万", 中, 發 and 白. ``walls`` compares
numbers by how high tiles are stacked, ``row`` counts, and ``turns`` turns over one tile for each step.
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

PEACH, TABLE, INK, IVORY, CREASE, GREEN, GREEN_DARK = "#F6B8A0", "#E58E74", "#26221F", "#FFF9EA", "#E4D7BC", "#16876A", "#0D5F4A"
RED, BLUE, SHADOW, GONE = "#C9202D", "#1B4E9B", "#D9896F", "#B85E46"
_DOTS = {
    1: ((0, 0),), 2: ((0, -32), (0, 32)), 3: ((-27, -44), (0, 0), (27, 44)), 4: ((-22, -32), (22, -32), (-22, 32), (22, 32)), 5: ((-26, -42), (26, -42), (0, 0), (-26, 42), (26, 42)),
    6: tuple((a, b) for b in (-44, 0, 44) for a in (-22, 22)), 7: ((-27, -50), (0, -38), (27, -26), (-21, 12), (21, 12), (-21, 48), (21, 48)), 8: tuple((a, b) for b in (-51, -17, 17, 51) for a in (-21, 21)),
    9: tuple((a, b) for b in (-44, 0, 44) for a in (-27, 0, 27)),
}
_SIZES = {1: 40, 2: 25, 3: 18, 4: 19, 5: 17, 6: 16, 7: 12.5, 8: 13.5, 9: 12.5}
_STICKS = {2: ((0, -26), (0, 26)), 3: ((0, -28), (-22, 24), (22, 24)), 4: ((-20, -26), (20, -26), (-20, 26), (20, 26)), 5: ((-28, -28), (28, -28), (0, 0), (-28, 28), (28, 28)), 6: tuple((a, b) for b in (-26, 26) for a in (-28, 0, 28)),
           7: ((0, -46), *((a, b) for b in (0, 44) for a in (-28, 0, 28))), 8: tuple((a, b) for b in (-26, 26) for a in (-33, -11, 11, 33)), 9: tuple((a, b) for b in (-44, 0, 44) for a in (-28, 0, 28))}


class TableError(ValueError):
    """There is no such hand; the message says what to change."""


def sign(char: str, x: float, y: float, high: float) -> Shape:
    """A character as a shape, its middle on (x, y)."""
    import glyph_shapes as gs  # noqa: PLC0415

    drawn = gs.strokes(char, 6)
    left, top, w, h = gs.extent(drawn)
    placed = gs.place(drawn, x - w / h * high / 2, y - high / 2, high)
    return join(poly(s[0]) - join(poly(hole) for hole in s[1:]) if len(s) > 1 else poly(s[0]) for s in placed)


def _pattern(face: str) -> list[tuple[str, Shape]]:
    """What is painted on a tile, around (0, 0), within 50 to the sides and 66 up and down."""
    if face in ("中", "發"):
        return [(RED if face == "中" else GREEN, sign(face, 0, 0, 92))]
    if face == "白":
        return [(BLUE, rect(-38, -56, 76, 112, 6) - rect(-31, -49, 62, 98, 3))]
    kind, n = face[-1:], int(face[0]) if len(face) == 2 and face[0].isdigit() else 0
    if kind == "万" and 1 <= n <= 9:
        high = (10, 26, 40, 44, 46, 44, 46, 42, 46)[n - 1]
        return [(BLUE, sign("一二三四五六七八九"[n - 1], 0, -32, high)), (RED, sign("萬", 0, 30, 56))]
    parts: dict[str, list[Shape]] = {}
    if kind == "筒" and n in _DOTS:
        r = _SIZES[n]
        for i, (a, b) in enumerate(_DOTS[n]):
            red = n == 1 or (n in (3, 5) and (a, b) == (0, 0)) or (n == 9 and b == 0) or (n in (6, 7) and b > 0)
            parts.setdefault(RED if red else GREEN if (i + n) % 2 else BLUE, []).append((oval(a, b, r, sides=32) - oval(a, b, r * .72, sides=28)) | (oval(a, b, r * .5, sides=24) - oval(a, b, r * .2, sides=12)))
    elif kind == "条" and n in _STICKS:
        high = 36 if n in (7, 9) else 44
        for i, (a, b) in enumerate(_STICKS[n]):
            red = (a == 0 and n in (5, 9)) or (n == 7 and b == -46)
            parts.setdefault(RED if red else GREEN if i % 3 else BLUE, []).append(join([rect(a - 5, b - high / 2, 10, high, 4), *(rect(a - 7.5, b + d * (high / 2 - 3.5) - 3.5, 15, 7, 3) for d in (-1, 0, 1))]))
    else:
        raise TableError("没有这张牌；筒和万是 1–9，条是 2–9，再加 中、發、白")
    return [(color, join(shapes)) for color, shapes in parts.items()]


def tile(paper, x: float, y: float, k: float = 1.0, face: str = "1筒", *, turn: float = 0, shadow: float = 10, shade: str = SHADOW, back: bool = False) -> None:
    """A tile on end, the middle of its face on (x, y): at ``k`` 1 from 56 left to 56 right, 90 up and 76 down. Its shadow falls ``shadow`` to
    the right and below; with ``back`` only the green back shows."""
    a = math.radians(turn)
    f = lambda s: Shape(s.path.transform(k * math.cos(a), k * math.sin(a), -k * math.sin(a), k * math.cos(a), x, y))  # noqa: E731
    if shadow:
        put(paper, f(rect(-56 + shadow, -84 + shadow, 112, 160, 14)), shade)
    if back:
        put(paper, f(rect(-56, -90, 112, 166, 14)), GREEN_DARK)
        put(paper, f(rect(-56, -90, 112, 156, 14)), GREEN)
        put(paper, f(rect(-42, -76, 84, 128, 8) - rect(-37, -71, 74, 118, 5)), "#3FA98C")
        return
    put(paper, f(rect(-56, -90, 112, 166, 14)), GREEN)
    put(paper, f(rect(-56, -74, 112, 150, 14)), CREASE)
    put(paper, f(rect(-56, -74, 112, 142, 14)), IVORY)
    for color, shape in _pattern(face):
        put(paper, f(shape.move(0, -3)), color)


def hand(paper, faces: Sequence[str | None], x: float, y: float, k: float = 1.0, *, step: float = 114) -> list[Point]:
    """Tiles side by side, the middle of the first at (x, y); where there is ``None`` one is missing. Returns their middles."""
    sheets, out = [], []
    for i, face in enumerate(faces):
        sheet, a = Print(), x + i * step * k
        if face is None:
            missing(sheet, a, y, k)
        else:
            tile(sheet, a, y, k, face, shadow=0)
        sheets.append(sheet)
        out.append((a, y))
    side_by_side(paper, sheets)
    return out


def missing(paper, x: float, y: float, k: float = 1.0, color: str = GONE) -> None:
    """Dashes where a tile should stand."""
    left, top, w, h, d = x - 52 * k, y - 84 * k, 104 * k, 156 * k, max(2.5, 5 * k)
    across = [rect(left + w * (i + .2) / 5, b, w * .12, d) for b in (top, top + h - d) for i in range(5)]
    down = [rect(a, top + h * (i + .2) / 7, d, h * .085) for a in (left, left + w - d) for i in range(7)]
    put(paper, join([*across, *down]), color)


def walls(paper, values: Sequence[float], box: Box, *, focus: int | None = None) -> list[Point]:
    """Tiles lying on each other for each number, exactly as high as the number is large; the stack that matters has red backs. Returns the
    middle of each and its top."""
    x, y, w, h = box
    if not 2 <= len(values) <= 7 or min(values) <= 0:
        raise TableError("要 2–7 个大于 0 的数")
    most, step, foot = max(values), w / len(values), y + h - 12
    tall, wide = foot - y, min(step * .58, 136)
    if wide < 28 or tall * min(values) / most < 14:
        raise TableError("牌墙太小，看不清；少放几摞、把 box 放大，或者别把相差太多的数放在一起")
    sheets, out = [], []
    for i, v in enumerate(values, 1):
        sheet, mid, high = Print(), x + step * (i - .5), tall * v / most
        n = max(1, round(high / (wide * .36)))
        each = high / n
        green, dark = (RED, "#8E1420") if i == focus else (GREEN, GREEN_DARK)
        backs, bellies, seams = [], [], []
        for j in range(n):
            top = foot - each * (j + 1)
            backs.append(rect(mid - wide / 2, top, wide, each, min(8, each * .25)))
            bellies.append(rect(mid - wide / 2, top + each * .42, wide, each * .58, min(8, each * .25)))
            seams.append(rect(mid - wide / 2 + 2, top + each - max(1.6, each * .07), wide - 4, max(1.6, each * .07)))
        put(sheet, join(backs), green)
        put(sheet, join(bellies), IVORY)
        put(sheet, join(seams), CREASE if each < 14 else dark)
        sheets.append(sheet)
        out.append((mid, foot - high))
    side_by_side(paper, sheets)
    put(paper, rect(x, foot, w, 12), TABLE)
    return out


def small(paper, x: float, y: float, high: float, *, on: bool = True, face: str = "1筒") -> None:
    """A tile ``high`` high, turned up, or a pale one lying on its face."""
    k = high / 166
    if on:
        tile(paper, x, y + 7 * k, k, face, shadow=0)
    else:
        put(paper, rect(x - 56 * k, y - 83 * k, 112 * k, 166 * k, 14 * k), TABLE)
        put(paper, rect(x - 56 * k, y - 83 * k, 112 * k, 152 * k, 14 * k), "#EFA68C")


def row(paper, count: int, lit: int, box: Box, *, across: int | None = None) -> list[Point]:
    """``count`` tiles in rows; the first ``lit`` are turned up. Returns their middles."""
    if not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TableError("要 1–100 张，算数的不能比一共的多")
    spots, wide, _ = grid(count, box, 1.4, 150, across)
    if wide < 20:
        raise TableError("牌太小，数不清；把 box 放大")
    sheets = []
    for i, (a, b) in enumerate(spots):
        sheet = Print()
        small(sheet, a, b, wide * 1.26, on=i < lit)
        sheets.append(sheet)
    side_by_side(paper, sheets)
    return spots


def turns(paper, count: int, box: Box, *, focus: int | None = None) -> list[Point]:
    """A tile for every step with as many circles as the steps so far; the one at ``focus`` is drawn up out of the row, and those after it show
    their backs. Returns the middle of each and the lower edge."""
    x, y, w, h = box
    if not 2 <= count <= 6:
        raise TableError("要 2–6 步")
    if focus is not None and not 1 <= focus <= count:
        raise TableError("focus 是第几步，从 1 数起")
    step, now = w / count, focus or count
    k = min(step * .74 / 112, (h - 10) / 166 / 1.2)
    if k < .3:
        raise TableError("地方太小，看不清牌；把 box 放大")
    sheets, out, foot = [], [], y + h - 10
    for i in range(1, count + 1):
        sheet, mid = Print(), x + step * (i - .5)
        rise = min((h - 10) - 166 * k, 40 * k) if i == now else 0
        tile(sheet, mid, foot - 76 * k - rise, k, f"{i}筒", shadow=0, back=i > now)
        sheets.append(sheet)
        out.append((mid, y + h))
    put(paper, rect(x, foot, w, 10), TABLE)
    side_by_side(paper, sheets)
    return out


__all__ = ["BLUE", "CREASE", "GONE", "GREEN", "GREEN_DARK", "INK", "IVORY", "PEACH", "Print", "RED", "SHADOW", "TABLE", "TableError", "blob", "hand", "join", "missing", "oval", "poly", "put", "rect", "row", "side_by_side", "sign", "small", "stroke", "tile", "turns", "walls"]
