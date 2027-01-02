#!/usr/bin/env python3
"""Hand-made materials as plain vector shapes: dots, brush, wash, knife, scissors, line drawing (M14 PR N1).

    texture_kit.py render data.json --style style.json --into svg_output/01_x.svg
    texture_kit.py specimens --out DIR                 # one page per material

Data JSON (``id`` is ``texture-diagram`` or ends in ``-diagram``; ``box`` is [x, y, width, height];
``color`` is ink, accent, muted or context; the same data and ``seed`` always draw the same picture)::

    {"material": "halftone", "box": [...], "shape": "circle", "fade": "down", "cell": 12}
    {"material": "brush", "box": [...], "share": 0.341}
    {"material": "wash", "box": [...], "peaks": [[0.3, 1.0, 0.12], [0.6, 0.5, 0.15]]}
    {"material": "carve", "box": [...], "pattern": "rings"}
    {"material": "carve", "box": [...], "pattern": "light", "from": [0.5, 0.4], "lit": 0.8}   # light cut out of a black block
    {"material": "carve", "box": [...], "pattern": "tally", "count": 41, "every": 10}          # one cut each
    {"material": "scissor", "box": [...], "points": [[0, 0], [1, 0.1], [0.9, 1], [0, 0.9]]}
    {"material": "scissor", "box": [...], "share": 0.34, "angle": 0}         # a paper disc with that share of its area cut off
    {"material": "scissor", "box": [...], "focus": "没有树荫",               # one strip cut to length
     "items": [{"name": "有树荫", "value": 270, "label": "270 米"}, {"name": "没有树荫", "value": 530}]}
    {"material": "isometric", "box": [...], "focus": "停一下", "layers": [{"name": "按下", "note": "动作发生"}]}
    {"material": "isometric", "box": [...], "focus": "座面",                  # an object built from blocks, see iso_kit.py
     "parts": [{"name": "座面", "at": [0, 0, 43], "size": [44, 40, 3], "move": [0, 0, 30], "label": "座面 ×1"}]}
    {"material": "dimension", "box": [...], "unit": "年", "mark": 30, "focus": "座面",
     "items": [{"name": "座面", "value": 6, "repeat": 5}, {"name": "后腿", "value": 40}]}
    {"material": "rays", "box": [...], "count": 100, "lit": 34}
    {"material": "rays", "box": [...], "count": 60, "lit": 42, "full": true}  # a whole ring, clockwise from twelve
    {"material": "seats", "box": [...], "count": 1200, "lit": 1032}         # one cell for one person
    {"material": "heap", "box": [...], "count": 91, "passed": 9}            # one ball for one, held up by a wall
    {"material": "gauge", "box": [...], "share": 0.786}                     # a half disc cut at that share
    {"material": "peaks", "box": [...], "focus": "2023",                     # mountains; the height is the value
     "items": [{"name": "2014", "value": 41, "label": "41"}, {"name": "2023", "value": 286, "bare": true}]}
    {"material": "river", "box": [...], "items": [{"value": 100}, {"value": 34, "color": "accent"}]}  # its width is the value
    {"material": "track", "box": [...], "unit": "天", "ticks": true, "scale": 23,  # a transit line; left to right is the value
     "items": [{"name": "工商", "value": 3}, {"name": "消防", "value": 5, "line": 2}], "rest": 15}   # rest: the dashed part not travelled
    {"material": "merge", "box": [...], "main": "工商", "stops": [0.2, 0.6, 1],    # lines that become one
     "items": [{"name": "工商"}, {"name": "消防", "line": 2}]}
    {"material": "bricks", "box": [...], "columns": 10, "focus": "第三关", "hero": "第三关",  # one brick for one
     "items": [{"name": "第二关", "value": 91, "label": "91"}, {"name": "第三关", "value": 29, "lit": 21}]}
    {"material": "level", "box": [...], "tile": 32, "depth": 5,              # a strip of level; a pit is exactly that many tiles wide
     "items": [{"land": 6, "hero": "walk"}, {"pit": 10, "jump": 8, "pad": 2, "bricks": 12}, {"land": 4, "flag": true}]}
    {"material": "panes", "box": [...], "focus": "住户",                     # leaded glass; the glass you see is the share
     "items": [{"name": "住户", "value": 46, "pieces": 4}, {"name": "街道", "value": 27}, {"name": "没着落", "value": 12, "todo": true}]}
    {"material": "window", "box": [...], "light": true,                       # one pane for one: broken, being mended, lit
     "items": [{"panes": 5, "loose": true}, {"panes": 8, "lit": 5}, {"panes": 11, "lit": [{"color": 1, "count": 6}, {"color": 2, "count": 5}]}]}
    {"material": "panels", "box": [...], "unit": "秒", "focus": "找杯子",       # comic panels; the area is the value, the order is the time
     "items": [{"name": "点单", "value": 6, "scene": "person"}, {"name": "找杯子", "value": 18, "scene": "cup", "count": 18}, {"name": "拿走", "value": 4, "cut": true}]}
    {"material": "burst", "box": [...], "subject": "grip", "out": 0.12, "lines": 64, "slant": 90}  # one thing that breaks out of its panel
    {"material": "patches", "box": [...], "unit": "次", "focus": "手肘",       # cross-stitched patches; one cross is one (or `each`)
     "items": [{"name": "领口", "value": 8}, {"name": "手肘", "value": 64, "done": 40}]}   # done: the rest is still only needle holes
    {"material": "darn", "box": [...], "share": 0.46, "strung": 0.75, "from": "left"}  # a hole mended so far; the woven area is the share
    {"material": "leaves", "box": [...], "species": "chilli", "fruit": true,  # one branch, one leaf for one; withered leaves are gone
     "items": [{"name": "第一年", "green": 3, "withered": 3}, {"name": "第二年", "green": 12, "withered": 1}]}
    {"material": "plant", "box": [...], "species": "coffee", "focus": "外卖",   # a specimen; every branch is as long as its value
     "items": [{"name": "堂食", "value": 8120, "withered": true}, {"name": "外卖", "value": 6350, "fruit": 6}]}
    {"material": "glyph_count", "box": [...], "char": "人", "value": 64, "shape": "64", "lit": 1, "unit": "个人"}  # one character for one (or `each`)
    {"material": "glyph_count", "box": [...], "char": "人", "arrange": "pile", "items": [{"name": "第一年", "value": 3}, {"name": "第二年", "value": 21}]}
    {"material": "glyph_giant", "box": [...], "char": "工", "scale": 1.6, "at": [0.5, 0.5], "title": ["慢一点的", "工具"]}  # cut by the page; the words live in its empty room
    {"material": "core", "box": [...], "body": "puddle", "share": 0.27,         # one thing and what is inside it; the inside takes that share of its area
     "inner": {"name": "加蛋的收入", "label": "27%"}, "rest": {"name": "其余收入", "label": "73%"}}
    {"material": "slices", "box": [...], "body": "egg", "focus": "留下",          # one thing cut into pieces; the area of a piece is its value
     "items": [{"name": "进货", "value": 100, "label": "1 元"}, {"name": "留下", "value": 60, "label": "6 角"}]}
    {"material": "ribbon_length", "box": [...], "unit": "小时", "focus": "自己",   # one folded ribbon; every stretch is as long as its value
     "items": [{"name": "睡觉", "value": 7}, {"name": "通勤", "value": 1}, {"name": "自己", "value": 2}], "way": "fold"}  # or "steps"
    {"material": "split", "box": [...], "edge": "cup", "share": 0.62,          # one area, two colours: the dark side covers exactly share
     "dark": {"name": "晚上的酒", "label": "62%"}, "light": {"name": "白天的咖啡", "label": "38%"}}   # edge: cup, fingers, sun, swell, roofs, plain
    {"material": "tide", "box": [...], "total": 100, "unit": "%", "rest": "纸单", # the line moves on, one row for each period
     "items": [{"name": "三月", "value": 20}, {"name": "六月", "value": 55}, {"name": "九月", "value": 90}]}
    {"material": "size_words", "box": [...], "unit": "分钟", "focus": "实习生",        # words only; two font sizes compare as their two values
     "items": [{"name": "组长", "value": 30}, {"name": "实习生", "value": 2, "label": "2"}], "way": "row"}  # or "lead", "stairs"
    {"material": "word_wall", "box": [...], "lead": "你", "rows": ["先说", "下次周会"], "focus": "你"}      # rows of words filling one block
    {"material": "ribbon_digits", "box": [...], "text": "24", "focus": 2}      # a number folded out of ribbon; the focus digit's own strip is the accent
    {"material": "ridges", "box": [0, 0, 1280, 720], "focus": "周四", "clear": [[800, 300, 400, 190]],  # a field of lines; the hump is as high as the value
     "items": [{"name": "周一", "value": 48, "at": 0.3}, {"name": "周四", "value": 60, "at": 0.31}]}
    {"material": "calm", "box": [0, 0, 1280, 720], "unit": "分钟",           # the same lines settle down; the swing is the value
     "items": [{"name": "第 1 周", "value": 52}, {"name": "第 3 周", "value": 27}, {"name": "第 6 周", "value": 8}]}
    {"material": "shadows", "box": [...], "thing": "coins", "form": "tower", "each": 1, "focus": "8 年",   # the same thing, a shadow as long as each value
     "items": [{"name": "2 年", "value": 2, "label": "1.46 万"}, {"name": "8 年", "value": 8, "label": "5.84 万"}]}
    {"material": "gnomon", "box": [...], "thing": "pencil", "unit": "周", "focus": "成书",   # one thing, one long shadow as a ruler for time or shares
     "items": [{"name": "提纲", "value": 2}, {"name": "成书", "value": 6}], "total": 12, "goal": "目标 12 周"}
    {"material": "shade", "box": [...], "thing": "seedling", "shadow": "tree"}  # what a small thing will become; it carries no value
    {"material": "tiles", "box": [...], "per": 200, "unit": "人", "focus": "挪走以后",   # one cell is one share, the legend says how much
     "items": [{"name": "挪走以前", "value": 11000}, {"name": "挪走以后", "value": 5400}]}   # "of": 30 also draws the cells that are missing
    {"material": "layers", "box": [...], "unit": "小时", "focus": "找人",      # ground seen from the side; every layer is as thick as its value, the first one on top
     "items": [{"name": "改按钮", "value": 6}, {"name": "找人", "value": 22}]}
    {"material": "shaft", "box": [...], "unit": "小时", "each": 1, "focus": "没留话",   # wells from one ground line; the depth is the value, one rung for ``each``
     "items": [{"name": "留了话", "value": 4}, {"name": "没留话", "value": 22}]}
    {"material": "mobile", "box": [...], "unit": "%", "focus": "音乐学校", "items": [{"name": "音乐学校", "value": 30}, …]}   # 2–5 circles on one level beam, the area is the value, the pivot is worked out
    {"material": "counterweight", "box": [...], "unit": "%", "sides": [{"name": "一家大客户", "items": [{"name": "音乐学校", "value": 30}]}, {"name": …}]}   # which way the beam goes down, and how far
    {"material": "offset", "box": [...], "object": "clock", "unit": "天", "items": [{"name": "排产", "value": 11}, …]}   # one thing cut into 2–6 strips; a strip is pushed as far as its value, 0 stays in place
    {"material": "realign", "box": [...], "object": "parcel", "unit": "单", "titles": ["改造前", "改造后"], "items": [{"name": "拣货", "before": 12, "after": 1}, …]}
    {"material": "stream", "box": [...], "total": 100, "name": "报名费", "lost": [{"name": "平台抽成", "value": 30}], "rest": {"name": "花在跑步上", "value": 70}}      # one wide river, as wide as the value; what is lost turns off, in = out + lost
    {"material": "confluence", "box": [...], "unit": "万元", "items": [{"name": "外卖", "value": 6350}, {"name": "堂食", "value": 8120}]}   # 2–6 streams that lie down side by side into one river
    {"material": "doors", "box": [...], "unit": "人", "shadow": "paper", "items": [{"name": "路过", "value": 240}, …]}   # 2–5 openings, one inside the other; the area of each is its value, the last one is lit
    {"material": "litwindows", "box": [...], "count": 52, "dark": 3, "columns": 13, "shadow": "paper"}   # one window is one; "shadow" names a filter of the page (`paper_shapes.shadow_defs()`), leave it out for flat paper
    {"material": "weave", "box": [...], "per": 10, "unit": "位", "focus": 3, "show": [0, 3, 7, 11], "items": [{"name": "第 1 年", "value": 30}, …]}   # numbers that only grow: a thread joins for every ``per``; the width is the number too; the first ``focus`` threads stay in the accent
    {"material": "stamps", "box": [...], "count": 100, "missing": 3, "columns": 10}   # one laced stamp is one; the ones that never came are open dashed rings, "which" says where
    {"material": "galaxy", "box": [...], "unit": "位", "per": 1, "first": "第一位", "show": [0, 5, 11], "items": [{"name": "1 月", "value": 1}, …]}   # one star is one (or ``per``); 2–24 periods side by side, 400 stars at most
    {"material": "constellation", "box": [...], "focus": "老周", "links": [["老周", "小林"], …], "items": [{"name": "老周", "at": [0.5, 0.4]}, …]}   # 3–16 named stars, "at" is 0–1 inside the box; only real relations are linked
    {"material": "moons", "box": [...], "focus": "九月", "items": [{"name": "三月", "value": 23}, …]}   # 1–6 moons; the lit area is exactly that percentage
    {"material": "vase", "box": [...], "unit": "年", "focus": "我", "items": [{"name": "太奶奶", "value": 31}, …]}   # 1–5 bands from the foot up; a band is as high as its value, the bare neck is what is still to come
    {"material": "sea", "box": [...], "count": 110, "last": 12}   # one wave is one, 1–400 of them, bottom row first; the last ones in the accent
    {"material": "bowl", "box": [...], "staples": [4, 3, 4]}   # 1–3 cracks, 1–6 staples each: what broke and was mended
    {"material": "rooms", "box": [...], "unit": "%", "focus": "空调", "items": [{"name": "空调", "value": 42, "scene": "sofa"}, …]}   # 2–8 rooms in a house cut open; a room is as large as its value. "scene": sofa, cook, bath, desk, read, dinner, cat, paint, repair, meet, tv, plant, store; "shape": [1, 2, 2] rooms per floor
    {"material": "households", "box": [...], "count": 12, "lit": 9, "which": [1, 2, 4, …], "columns": 3}   # 1–60 equal rooms, the lit ones are awake; "which" counts from 1
    {"material": "lid", "box": [...], "unit": "天", "focus": "动手", "items": [{"name": "等漆干", "value": 31}, {"name": "动手", "value": 9}]}   # one petal is one, 6–60 in all, 1–6 groups; the focus is gold
    {"material": "polish", "box": [...], "items": [{"name": "三月", "value": 25}, {"name": "六月", "value": 100}]}   # 1–3 butterflies of 96 pieces; that percentage is polished free
    {"material": "tesserae", "box": [...], "count": 1200, "last": 12}   # one piece of shell is one, up to 1,500; the last ones in gold
    {"material": "waves", "box": [...], "unit": "米", "focus": "第三道", "items": [{"name": "第一道", "value": 3}, …]}   # 2–5 breaking waves, each as high as its value; the smallest at least a tenth of the largest
    {"material": "draught", "box": [...], "unit": "米", "items": [{"name": "空船", "value": 0.6, "load": 0}, {"name": "装满", "value": 1.8, "load": 15}]}   # 1–3 boats as deep in the water as their value; "load" is 0–15 crates on deck
    {"material": "adrift", "box": [...], "count": 12}   # one crate in the sea is one, up to 40
    {"material": "beam", "box": [...], "unit": "天", "items": [{"name": "需求", "value": 4}, …]}   # 2–5 stages as one timber in pieces: a piece is as long as its number, red where it meets the next
    {"material": "fit", "box": [...], "items": [{"name": "接口对齐", "value": 60}]}   # 1–3 joints; the tenon is that percentage of the way in, what is still out is red
    {"material": "pegs", "box": [...], "count": 36, "done": 30}   # one peg is one, up to 60; those not done are open holes
    {"material": "nest", "box": [...], "unit": "件", "items": [{"name": "提出来", "value": 48}, {"name": "留下来", "value": 24}, …]}   # 2–6 numbers from large to small as squares in one painted well: a square covers as much as its number, the flower is the last
    {"material": "coffers", "box": [...], "count": 25, "done": 18}   # one ceiling panel is one, up to 100; those not done are bare; "fallen": true for lost ones (a dark hole)
    {"material": "petals", "box": [...], "count": 12, "done": 9}   # one great flower, one petal is one, 3–24; those not done have no colour yet
    {"material": "gates", "box": [...], "focus": 4, "items": [{"name": "北门", "value": 180}, {"name": "东门", "value": 1200}, …]}   # 2–5 numbers as round gates in one white wall: an opening covers as much as its number
    {"material": "passage", "box": [...], "unit": "分", "items": [{"name": "进园", "value": 0}, {"name": "见到水", "value": 7}, …]}   # 2–5 doors one behind another, value = how far from the start; a door looks as small as it is far
    {"material": "windows", "box": [...], "count": 24, "done": 17}   # one lattice window is one, up to 60; those not open yet are blind niches
    {"material": "exposure", "box": [...], "unit": "分", "items": [{"name": "", "value": 2}, {"name": "", "value": 16}]}   # 2–5 strips of one sun print: a strip is as wide as its number and as blue, one fern lies across them all
    {"material": "fronds", "box": [...], "unit": "%", "focus": "四月", "items": [{"name": "一月", "value": 12}, …]}   # 2–5 ferns on one sun print, each as high as its number; "as" picks another thing (fern, umbel, sprig, feather, key, bottle, bulb …)
    {"material": "pressed", "box": [...], "count": 36, "done": 30}   # one white shadow is one, up to 60; those not done are only a faint trace; "as" picks one thing for all
    {"material": "troupe", "box": [...], "unit": "人", "items": [{"name": "第一年", "value": 1200}, {"name": "第三年", "value": 8600, "as": "rooster"}]}   # 2–4 shadow puppets on one stage, each as tall as its number; "as" picks the character (chick, hen, rooster, general, elder, keeper)
    {"material": "lanterns", "box": [...], "count": 18, "done": 16}   # one lantern is one, up to 40; those not done are not lit
    {"material": "audience", "box": [...], "count": 1200}   # one head is one person, up to 1500
    {"material": "bloom", "box": [...], "unit": "%", "items": [{"name": "修旧书", "value": 46}, …]}   # 2–5 shares as one flower of marbled colour: every colour covers exactly its share, the first outermost; "legend": "right" or "none"
    {"material": "combed", "box": [...], "items": [{"name": "排好序的", "value": 60}]}   # 1–3 papers; the comb has gone that percentage of the way, the rest is still loose drops
    {"material": "papers", "box": [...], "count": 12, "done": 9}   # one small paper is one, up to 40; those not done are blank
    {"material": "assemble", "box": [...], "count": 5, "rows": ["◜◝◤", "■■·"], "marks": ["aaf", "ab·"]}   # "loose": true takes the same blocks apart
    {"material": "drops", "box": [...], "items": [{"name": "沤竹", "value": 60, "label": "60 天", "dark": true}]}
    {"material": "seal", "box": [...], "text": "等"}
    {"material": "overprint", "box": [...], "share": 0.4}                    # two circles; the overlap is 40% of each
    {"material": "overprint", "box": [...], "left": "剩", "right": "缺",      # bars; the overlap is the smaller value
    {"material": "gearing", "box": [...], "focus": 3, "unit": "分", "items": [{"name": "验光", "value": 24}, {"name": "磨片", "value": 60}, …]}   # 2–6 numbers as wheels that really mesh: one tooth is one unit (`per` when a tooth stands for more)
    {"material": "drivetrain", "box": [...], "unit": "圈", "focus": 4, "items": [{"name": "一周", "value": 1}, {"name": "一天", "value": 5}, …]}   # 2–5 shafts, value = turns in the same while; the teeth are worked out so that the ratios are exact
    {"material": "handsweep", "box": [...], "focus": 3, "unit": "分", "items": [{"name": "验光", "value": 24}, …]}   # 2–6 stretches of time on one dial: the angle the hand passes is the number (`whole` when once around is more than the sum)
    {"material": "tubes", "box": [...], "focus": 2, "items": [{"name": "面档", "value": 460, "goal": 500}, …]}   # 2–6 neon tubes as long as their goals, lit as far as was reached; the rest is grey glass
    {"material": "nightline", "box": [...], "unit": "小时", "items": [{"name": "串最忙", "value": 3, "shape": "skewers"}, {"name": "收摊", "value": 1, "shape": "cat", "off": true}, …]}   # one neon tube through 2–6 spells of time; equal glass is equal time; shapes: bulb pot skewers bowl cup cat hill
    {"material": "signs", "box": [...], "count": 48, "done": 36}   # one small neon sign is one, up to 60; those without current are grey glass
    {"material": "trays", "box": [...], "focus": 1, "unit": "人", "items": [{"name": "桥头街", "value": 96}, {"name": "镇外", "value": 18}, …]}   # 2–5 whole numbers as round bamboo trays: one end sticking out round the edge is one, every tenth is dark
    {"material": "baskets", "box": [...], "unit": "天", "items": [{"name": "打桥墩", "value": 6}, {"name": "铺桥面", "value": 14}, …]}   # 2–4 whole numbers as baskets of one width: one round of weaving is one, so the height is the number
    {"material": "mats", "box": [...], "unit": "户", "items": [{"name": "去年", "value": 12}, {"name": "今年", "value": 31}, …]}   # 2–4 whole numbers as flat woven pieces of one height: one upright strip is one, so the width is the number
    {"material": "flocks", "box": [...], "focus": 4, "items": [{"name": "老码头", "value": 58}, {"name": "老砖窑", "value": 552}, …]}   # 2–5 numbers as flocks: one bird is one (or `each`), all birds have the same room, so a flock is as large as its number
    {"material": "skein", "box": [...], "count": 16, "joined": 4}   # geese in a V, 3–40, one is one; the last `joined` ones in the accent colour
    {"material": "perch", "box": [...], "count": 48, "marked": 1}   # swallows on wires, one is one, up to 60; the last `marked` ones in the accent colour
    {"material": "vessels", "box": [...], "focus": 4, "items": [{"name": "夏", "value": 60}, {"name": "冬", "value": 320}, …]}   # 2–5 numbers as vessels of one width on one table: a vessel is as high as its number
    {"material": "daylight", "box": [...], "items": [{"name": "搬出来", "value": 9}, {"name": "收回去", "value": 15}, …]}   # 2–5 hours of one day, value = the hour (8–16, halves allowed); one bottle and its shadow, as long as the autumn sun makes it
    {"material": "shelf", "box": [...], "count": 36, "done": 31}   # something to count: one cup is one, a ring on the board is one that is missing (1–60)
    {"material": "lanes", "box": [...], "focus": 2, "total": 50, "unit": "米", "items": [{"name": "小何", "value": 23}, …]}   # 1–6 swimmers towards one goal: the fingertip is exactly at the number, "total" is the length of the pool
    {"material": "depths", "box": [...], "focus": 3, "unit": "米", "items": [{"name": "儿童区", "value": 0.6}, …]}   # 2–6 parts of a pool cut open: each floor lies as deep as its number
    {"material": "floats", "box": [...], "count": 24, "done": 21}   # one float on the rope is one, up to 100; those still to come lie on the floor
    {"material": "summits", "box": [...], "focus": 4, "unit": "米", "items": [{"name": "云台山", "value": 1200}, …]}   # 2–6 mountains on one level ground: the peak is exactly as high as the number
    {"material": "ropeway", "box": [...], "total": 40, "done": 26, "unit": "家店", "stops": [{"name": "上半年", "value": 18}]}   # how far something has come: the cable car hangs after exactly done of total
    {"material": "pinewood", "box": [...], "count": 60, "standing": 47}   # one tree is one, up to 120; those that are gone are stumps
    {"material": "wedges", "box": [...], "focus": 4, "unit": "%", "items": [{"name": "原料", "value": 35}, …]}   # 2–6 shares: a round cake cut so that every piece is exactly as large as its number
    {"material": "sponge", "box": [...], "focus": 1, "items": [{"name": "底胚", "value": 40}, …]}   # 2–6 layers from the bottom up: a cut cake, every layer exactly as thick as its number
    {"material": "candles", "box": [...], "count": 12, "lit": 9}   # one candle is one, up to 60; those that are done burn
    {"material": "burnt", "box": [...], "total": 100, "focus": 2, "unit": "%", "items": [{"name": "线上课", "value": 80}, …]}   # 1–6 matches as long as total, burnt exactly as far as each number
    {"material": "matchbox", "box": [...], "count": 20, "used": 17}   # one match is one, up to 60; those that are used are black and the last one burns
    {"material": "kindle", "box": [...], "focus": 4, "steps": ["写下来", "算成本", …]}   # 2–5 steps: each match lights the next, the first has burnt down furthest
    {"material": "paddies", "box": [...], "count": 40, "done": 31}   # one field is one, up to 100, from the top row down; those not done yet lie dry
    {"material": "stairfields", "box": [...], "focus": 4, "unit": "斤", "items": [{"name": "第 10 年", "value": 210}, …]}   # 2–6 steps cut into a hill, each exactly as high as its number
    {"material": "cascade", "box": [...], "focus": 4, "unit": "%", "items": [{"name": "山泉", "value": 100}, …]}   # 2–5 levels: the water falling over each bank is exactly as wide as its number
    {"material": "openfans", "box": [...], "focus": 4, "unit": "把", "items": [{"name": "2022", "value": 1200}, …]}   # 2–5 folding fans, each opened exactly as far as its number; the largest is half a circle
    {"material": "pleats", "box": [...], "count": 36, "done": 28}   # one pleat of a big fan is one, 2–100, from the left; those not done yet are bare paper
    {"material": "foldscreen", "box": [...], "focus": 3, "items": ["裁纸", "折纸", …]}   # 2–6 panels of a folding screen, one after another; the one that matters is painted
    {"material": "divebells", "box": [...], "focus": 4, "unit": "人", "items": [{"name": "第一轮", "value": 4}, …]}   # 2–6 diving bells on lines from the surface, each hanging exactly as deep as its number
    {"material": "shoal", "box": [...], "count": 100, "lit": 4}   # one fish is one, up to 120; the lit ones shine and swim the other way
    {"material": "sounding", "box": [...], "focus": 4, "unit": " 米", "items": [{"name": "为什么买得少了", "value": 10}, …]}   # 2–6 floats on one plumb line, shallow to deep, each exactly at its depth; leave out unit to hide the depths
    {"material": "bookspines", "box": [...], "focus": 4, "unit": "本", "items": [{"name": "春天", "value": 14}, …]}   # 2–7 books standing on a shelf, each exactly as high as its number
    {"material": "bookpile", "box": [...], "focus": 1, "unit": "%", "items": [{"name": "小说", "value": 45}, …]}   # 2–7 books lying on each other, each exactly as thick as its share; the first lies on top
    {"material": "bookrack", "box": [...], "count": 106, "done": 92, "rest": "wrapped"}   # one book is one, up to 120, from the top left; the rest are still wrapped, or dark gaps with "rest": "gap"
    {"material": "brollies", "box": [...], "count": 100, "lit": 64}   # one umbrella from above is one person, up to 120; the first "lit" are coloured, the rest pale
    {"material": "canopyshares", "box": [...], "focus": 1, "unit": "%", "items": [{"name": "躲雨", "value": 45}, …]}   # one umbrella from above, 2–6 shares clockwise from the top, each exactly as wide as its number
    {"material": "raingauges", "box": [...], "focus": 3, "unit": "毫米", "items": [{"name": "四月", "value": 90}, …]}   # 2–7 rain gauges, each filled exactly as high as its number
    {"material": "boardsquares", "box": [...], "count": 64, "marked": 5}   # a board from above, one square is one, 4–120; the marked ones are red
    {"material": "boardlanes", "box": [...], "focus": 4, "unit": "%", "items": [{"name": "甲家", "value": 8}, …]}   # 2–6 lanes of squares, each pawn has walked exactly as far as its number
    {"material": "chesslineup", "box": [...], "focus": 4, "items": [{"name": "守老客户", "piece": "rook"}, …]}   # 2–6 pieces to one scale; piece: pawn, rook, knight, bishop, queen, king
    {"material": "stampsheet", "box": [...], "count": 36, "done": 11, "gone": 0}   # one stamp is one matter, up to 100, from the top left; "done" are cancelled, "gone" are torn out
    {"material": "stampstrips", "box": [...], "focus": 4, "unit": "家", "items": [{"name": "今年", "value": 4}, …]}   # 2–7 strips of stamps, each torn off exactly at its number
    {"material": "postroute", "box": [...], "focus": 4, "items": ["写", "封", "寄", "拆"]}   # 2–6 stops, a dashed line swings from postmark to postmark
    {"material": "kiteheights", "box": [...], "focus": 4, "unit": "万", "items": [{"name": "第一座城", "value": 120}, …]}   # 2–7 kites, each flying exactly as high as its number
    {"material": "kiteflock", "box": [...], "count": 40, "lit": 31}   # one small kite is one, up to 100; the first "lit" are coloured, the rest pale
    {"material": "kitetail", "box": [...], "focus": 4, "items": ["扎", "糊", "绘", "放"]}   # 2–6 steps, one bow on the tail for each
    {"material": "vinylstacks", "box": [...], "focus": 4, "unit": "张", "items": [{"name": "第一年", "value": 600}, …]}   # 2–7 piles of records, each exactly as high as its number
    {"material": "vinylcrate", "box": [...], "count": 40, "lit": 31}   # one sleeve is one, up to 100; the first "lit" keep their covers, the rest are empty squares
    {"material": "vinylsongs", "box": [...], "focus": 1, "items": ["开场", "三支乐队", "换台", "返场"]}   # 2–6 steps, one ring for each from the rim to the label
    {"material": "flapstrips", "box": [...], "focus": 4, "unit": "人", "items": [{"name": "三月", "value": 120}, …]}   # 2–6 rows of flaps, each lit exactly as far as its number
    {"material": "flapwall", "box": [...], "count": 90, "lit": 52}   # one flap is one, up to 100; the first "lit" have turned yellow, the rest are dark
    {"material": "flaptable", "box": [...], "focus": 1, "items": [{"time": "09:05", "name": "先立项目", "state": "正点"}, …]}   # 2–6 departures: a time, a name and, if there is one, how it stands
    {"material": "tangramshare", "box": [...], "focus": 1, "items": [{"name": "产品", "value": 40}, …]}   # a square cut into 2–7 parts, each exactly its share of the area
    {"material": "tangrambars", "box": [...], "focus": 4, "unit": "件", "items": [{"name": "春", "value": 9}, …]}   # 2–7 columns of paired triangles, each exactly as high as its number
    {"material": "tangramcount", "box": [...], "count": 40, "lit": 31}   # one small square is one, up to 100; the first "lit" are coloured, of the rest only the place is left
    {"material": "harborstacks", "box": [...], "focus": 4, "unit": "箱", "items": [{"name": "第一年", "value": 420}, …]}   # 2–7 piles of containers, each exactly as high as its number
    {"material": "harboryard", "box": [...], "count": 40, "lit": 37}   # one container is one, up to 100; the first "lit" are here, of the rest only the marked place is left
    {"material": "harborroute", "box": [...], "focus": 3, "items": ["装箱", "上船", "过海", "到港"]}   # 2–6 steps along the water, a buoy for each, the ship at "focus"
    {"material": "lampstrings", "box": [...], "focus": 4, "unit": "家", "items": [{"name": "第一年", "value": 14}, …]}   # 2–7 strings of lanterns, each exactly as long as its number
    {"material": "lampwall", "box": [...], "count": 48, "lit": 41}   # one lantern is one, up to 100; the first "lit" are burning, the others are dark
    {"material": "lamprope", "box": [...], "focus": 3, "items": ["修", "通", "挂", "开"]}   # 2–6 steps on one line, a lantern for each, lit as far as "focus"
    {"material": "flasklevels", "box": [...], "focus": 4, "unit": "时", "items": [{"name": "第一次", "value": 1}, …]}   # 2–7 equal measuring glasses, in each the liquid exactly as high as its number
    {"material": "flaskrack", "box": [...], "count": 60, "lit": 9}   # one test tube is one, up to 100; the first "lit" are filled, the others stay empty
    {"material": "flaskchain", "box": [...], "focus": 3, "items": ["称", "混", "热", "等"]}   # 2–6 flasks joined by pipes, filled as far as "focus"
    {"material": "steampiles", "box": [...], "focus": 4, "unit": "笼", "items": [{"name": "第一周", "value": 120}, …]}   # 2–7 piles of steamers, each exactly as high as its number
    {"material": "steamspread", "box": [...], "count": 36, "lit": 33}   # one steamer from above is one, up to 100; the first "lit" are full, the others are empty rings
    {"material": "steamcourse", "box": [...], "focus": 3, "items": ["揉", "包", "蒸", "端"]}   # 2–6 steamers on one table, the lid off as far as "focus"
    {"material": "herbjars", "box": [...], "focus": 1, "unit": "条", "items": [{"name": "等太久", "value": 46}, …]}   # 2–7 equal jars, in each the herbs exactly as high as their number
    {"material": "drawerwall", "box": [...], "count": 48, "lit": 6}   # one drawer is one, up to 100; the last "lit" stand open with a red slip
    {"material": "herbpackets", "box": [...], "focus": 3, "items": ["问", "抓", "煎", "服"]}   # 2–6 paper packets along a counter, tied up as far as "focus"
    {"material": "pianostrings", "box": [...], "focus": 4, "unit": "件", "items": [{"name": "第一月", "value": 12}, …]}   # 2–7 standing strings, each exactly as long as its number
    {"material": "pianokeys", "box": [...], "count": 28, "lit": 3}   # one white key is one, up to 100; the first "lit" are pressed and red
    {"material": "melody", "box": [...], "focus": 3, "items": ["听", "调", "练", "合"]}   # 2–6 notes climbing a staff, the one that matters red
    {"material": "honeyjars", "box": [...], "focus": 4, "unit": "篇", "items": [{"name": "春天", "value": 12}, …]}   # 2–7 jars of one size, the honey exactly as high as its number
    {"material": "combfill", "box": [...], "count": 100, "lit": 93}   # one cell is one, up to 100; the first "lit" hold honey, the rest are empty
    {"material": "beeline", "box": [...], "focus": 3, "items": ["采", "割", "摇", "装"]}   # 2–6 clovers, the bee flies from one to the next and lands on the one that matters
    {"material": "wheelturns", "box": [...], "total": 100, "focus": 3, "unit": "%", "items": [{"name": "冬", "value": 22}, …]}   # 2–5 small wheels, each turned by exactly its share of "total"
    {"material": "gondolas", "box": [...], "count": 30, "lit": 5}   # one cabin hung on a rail is one, up to 100; the first "lit" are orange and lit
    {"material": "ferrisrim", "box": [...], "focus": 3, "items": ["冬", "春", "夏", "秋"]}   # 2–6 cabins on a piece of the rim, the one that matters orange
    {"material": "capsulejar", "box": [...], "focus": 4, "unit": "颗", "items": [{"name": "小鸭", "value": 45}, …]}   # 2–4 kinds mixed in one globe, one capsule is one, up to 100 in all
    {"material": "capsuletubes", "box": [...], "focus": 2, "each": 200, "unit": "人", "items": [{"name": "改版前", "value": 11000}, …]}   # 2–7 equal jars, one capsule for every "each"
    {"material": "capsuleslide", "box": [...], "focus": 2, "items": ["抽", "拧", "数", "记"]}   # 2–6 capsules rolling down a chute, the one that matters open
    {"material": "dominolanes", "box": [...], "total": 12, "focus": 4, "unit": "个", "items": [{"name": "一小时", "value": 2}, …]}   # 2–5 equal rows of dominoes, as many down as the number says
    {"material": "dominorun", "box": [...], "count": 36, "lit": 4}   # one tile is one, up to 100, in a winding run; the first "lit" have fallen
    {"material": "knockon", "box": [...], "focus": 3, "items": ["看", "抽", "扶", "摆"]}   # 2–6 dominoes in a row, those before "focus" down, the red one holding
    {"material": "ballroll", "box": [...], "focus": 4, "unit": "家", "items": [{"name": "第一周", "value": 4}, …]}   # 2–6 balls played from one line, each exactly as far as its number
    {"material": "tenrack", "box": [...], "count": 40, "lit": 6, "gone": false}   # one ball is one, ten to a triangle, up to 100; the last "lit" are chalk blue, or empty rings when "gone"
    {"material": "cushionroute", "box": [...], "focus": 4, "items": ["看", "瞄", "打", "停"]}   # 2–6 cushions a ball touches one after another, angle in = angle out, the last step a pocket
    {"material": "beamreach", "box": [...], "focus": 4, "unit": "分钟", "items": [{"name": "一季度", "value": 8}, …]}   # 2–6 beams on a night sea, each exactly as long as its number
    {"material": "beamsweep", "box": [...], "count": 25, "lit": 18}   # from above: the light turns through lit/count of the circle and falls on that many of up to 100 boats
    {"material": "lampstairs", "box": [...], "focus": 3, "items": ["看", "叫", "守", "记"]}   # 2–6 landings up a stair, a lamp on each, the one that matters burning
    {"material": "zipbars", "box": [...], "focus": 4, "unit": "项", "items": [{"name": "一月", "value": 9}, …]}   # 2–7 zippers of one length, each closed exactly as high as its number
    {"material": "ziprun", "box": [...], "count": 30, "lit": 21}   # one pair of teeth is one, up to 100; the first "lit" are closed
    {"material": "zipsteps", "box": [...], "focus": 3, "items": ["对", "扣", "拉", "收"]}   # 2–6 steps on one zipper, the slider at the end of the one that matters, a press stud for each
    {"material": "pencilbars", "box": [...], "focus": 1, "unit": "%", "items": [{"name": "差旅", "value": 20}, …]}   # 2–7 standing pencils, each exactly as long as its number
    {"material": "pencilrun", "box": [...], "count": 10, "lit": 5}   # one pencil out of "count" parts, "lit" of them left; the outline is the whole, a tenth used is one turn of the shaving
    {"material": "pencilsteps", "box": [...], "focus": 3, "items": ["挑", "削", "画", "收"]}   # 2–6 steps on one drawn line, the pencil at the one that matters
    {"material": "platestack", "box": [...], "focus": 4, "items": [{"name": "三季度", "value": 9}, …]}   # 2–7 stacks of plates, each exactly as high as its number
    {"material": "beltseats", "box": [...], "count": 12, "lit": 7}   # "count" places on belts, plates on the first "lit", a ring on every other
    {"material": "beltsteps", "box": [...], "focus": 3, "items": ["摆", "标", "拿", "收"]}   # 2–6 steps along the belt, plates as far as it has got, the red one matters
    {"material": "sandtubes", "box": [...], "focus": 1, "unit": "天", "items": [{"name": "联调", "value": 20}, …]}   # 2–7 glasses, the sand in each exactly as high as its number
    {"material": "sandglass", "box": [...], "count": 10, "lit": 3}   # one hourglass of "count" equal layers (1–30), "lit" of them still above
    {"material": "sandsteps", "box": [...], "focus": 3, "items": ["砍", "联调", "测试", "上线"]}   # 2–6 hourglasses, run out before the step that matters, running at it, full after it
    {"material": "targetstrips", "box": [...], "focus": 4, "unit": "%", "items": [{"name": "华东", "value": 3}, …]}   # 2–7 slices of a target, each arrow exactly as far from the middle as its number
    {"material": "targethits", "box": [...], "count": 12, "lit": 9}   # "count" arrows (1–60), "lit" of them on the target, the others in the grass
    {"material": "targetsteps", "box": [...], "focus": 3, "items": ["射", "量", "调", "再射"]}   # 2–6 targets, the arrows closer to the middle at every step, empty after the step that matters
    {"material": "balloonclimb", "box": [...], "focus": 1, "unit": "件", "items": [{"name": "运营", "value": 5}, …]}   # 2–7 balloons, each basket exactly as high as its number
    {"material": "ballast", "box": [...], "count": 6, "lit": 3}   # one balloon with "count" sacks (1–12), "lit" of them still on board, the others on the ground
    {"material": "balloonsteps", "box": [...], "focus": 3, "items": ["摆", "问", "扔", "看"]}   # 2–6 balloons, a sack lighter and a piece higher at every step, on the ground after the step that matters
    {"material": "blocktowers", "box": [...], "focus": 1, "unit": "道", "items": [{"name": "法务", "value": 11}, …]}   # 2–7 towers of blocks, each exactly as high as its number
    {"material": "blockcount", "box": [...], "count": 36, "lit": 32}   # a tower built of "count" blocks (3–54), "lit" of them still in it, the others beside it
    {"material": "blocksteps", "box": [...], "focus": 3, "items": ["推", "问", "抽", "等"]}   # 2–6 towers, one block more out of each; whole after the step that matters
    {"material": "dollrow", "box": [...], "focus": 1, "unit": "单", "items": [{"name": "尺码不准", "value": 120}, …]}   # 2–7 nesting dolls, each exactly as tall as its number
    {"material": "dollcount", "box": [...], "count": 30, "lit": 12}   # "count" small nesting dolls (1–80), "lit" of them in red
    {"material": "dollsteps", "box": [...], "focus": 3, "items": ["看", "问", "再问", "改"]}   # 2–6 dolls, each a size smaller; open up to the step that matters, shut after it
    {"material": "scarfrow", "box": [...], "focus": 1, "unit": "小时", "items": [{"name": "需求没说清", "value": 18}, …]}   # 2–7 scarves on one needle, each hanging down exactly as far as its number
    {"material": "stitchcount", "box": [...], "count": 60, "lit": 24}   # "count" stitches (1–100), ten to a row, "lit" of them red
    {"material": "knitsteps", "box": [...], "focus": 3, "items": ["停", "找", "拆", "补"]}   # 2–6 pieces, four rows longer each time; after the step that matters only the stitches on the needle
    {"material": "carqueue", "box": [...], "focus": 1, "unit": "个", "items": [{"name": "产品组", "value": 9}, …]}   # 2–7 lines of parked cars, each exactly as long as its number
    {"material": "lotcount", "box": [...], "count": 24, "lit": 18}   # "count" places in a car park (1–100), cars in "lit" of them
    {"material": "lotsteps", "box": [...], "focus": 3, "items": ["数", "排", "走", "停"]}   # 2–6 places; empty before the step that matters, a yellow car driving out at it, still parked after it
    {"material": "lollyrow", "box": [...], "focus": 4, "unit": "天", "items": [{"name": "会员券", "value": 24}, …]}   # 2–7 ice lollies, the ice of each exactly as high as its number
    {"material": "lollycount", "box": [...], "count": 30, "lit": 20}   # "count" ice lollies (1–100), "lit" of them whole, bare sticks for the others
    {"material": "lollysteps", "box": [...], "focus": 3, "items": ["列", "挑", "用", "提醒"]}   # 2–6 ice lollies, a layer shorter each time; after the step that matters only the outline
    {"material": "tuberow", "box": [...], "focus": 1, "unit": "万", "items": [{"name": "服务器", "value": 8}, …]}   # 2–7 lying tubes, each exactly as long as its number
    {"material": "tubecount", "box": [...], "count": 10, "lit": 6}   # "count" tubes (1–100), "lit" of them full, the others rolled up
    {"material": "tubesteps", "box": [...], "focus": 3, "items": ["列", "排", "挤", "留"]}   # 2–6 tubes, a cell shorter each time; those after the step that matters are pale
    {"material": "beadrow", "box": [...], "focus": 1, "unit": "元", "items": [{"name": "电费", "value": 4800}, …]}   # 2–7 rods, the beads on each together exactly as high as its number
    {"material": "beadcount", "box": [...], "count": 30, "lit": 22}   # "count" beads (1–100), ten to a wire, "lit" of them red and pushed to the left
    {"material": "beadsteps", "box": [...], "focus": 3, "items": ["记", "归", "拨", "对"]}   # 2–6 frames, one more bead at the beam each time; after the step that matters none has moved
    {"material": "pinrow", "box": [...], "focus": 1, "unit": "家", "items": [{"name": "东区", "value": 48}, …]}   # 2–7 pins, each exactly as high as its number
    {"material": "pincount", "box": [...], "count": 40, "lit": 31}   # "count" pins (1–100), the first "lit" of them lying down
    {"material": "pinsteps", "box": [...], "focus": 3, "items": ["看", "瞄", "推", "补"]}   # 2–6 pins: before the step that matters they lie, at it the ball hits, after it they stand
    {"material": "towelrow", "box": [...], "focus": 4, "unit": "小时", "items": [{"name": "衬衫", "value": 3}, …]}   # 2–7 towels on one rope, each hanging down exactly as far as its number
    {"material": "sockcount", "box": [...], "count": 20, "lit": 12}   # "count" socks (1–100), the first "lit" of them dry, the others dripping
    {"material": "drysteps", "box": [...], "focus": 3, "items": ["洗", "晾", "等", "收"]}   # 2–6 tees, one drop less each time; after the step that matters only the pegs
    {"material": "caserow", "box": [...], "focus": 1, "unit": "公斤", "items": [{"name": "妈妈", "value": 23}, …]}   # 2–7 suitcases, each exactly as high as its number
    {"material": "rollcount", "box": [...], "count": 24, "lit": 18}   # a case with "count" places (1–100), the first "lit" of them taken
    {"material": "packsteps", "box": [...], "focus": 3, "items": ["摊", "挑", "叠", "合"]}   # 2–6 cases, one layer more each time; after the step that matters they are empty
    {"material": "eggrow", "box": [...], "focus": 1, "unit": "只", "items": [{"name": "四月", "value": 48}, …]}   # 2–7 eggs, each exactly as high as its number
    {"material": "broodcount", "box": [...], "count": 24, "lit": 5}   # "count" eggs (1–100), the first "lit" of them are chicks by now
    {"material": "hatchsteps", "box": [...], "focus": 3, "items": ["挑", "焐", "等", "出"]}   # 2–6 nests: a whole egg first, a chick last; after the step that matters the nests are empty
    {"material": "shaftrow", "box": [...], "focus": 1, "unit": "秒", "items": [{"name": "早上", "value": 95}, …]}   # 2–7 lifts, each cabin exactly as high as its number
    {"material": "buttoncount", "box": [...], "count": 24, "lit": 9}   # a brass plate with "count" buttons (1–100), the first "lit" of them glowing
    {"material": "ridesteps", "box": [...], "focus": 3, "items": ["按", "等", "进", "到"]}   # 2–6 doors: open up to the step that matters, the cat is inside that one, the rest are shut
    {"material": "piecerow", "box": [...], "focus": 1, "unit": "项", "items": [{"name": "会场", "value": 8}, …]}   # 2–7 piles of puzzle pieces, each exactly as high as its number
    {"material": "piececount", "box": [...], "count": 20, "lit": 19}   # a puzzle of "count" pieces (1–100), the first "lit" in place, the others still holes
    {"material": "piecesteps", "box": [...], "focus": 3, "items": ["边", "块", "对", "补"]}   # 2–6 small puzzles, one more piece in place each time; after the step that matters they are empty
    {"material": "cargorow", "box": [...], "focus": 1, "unit": "项", "items": [{"name": "数据", "value": 9}, …]}   # 2–7 coupled wagons, the crates on each exactly as high as its number
    {"material": "wagoncount", "box": [...], "count": 40, "lit": 28}   # "count" wagons (1–100), the first "lit" red and loaded, the others empty
    {"material": "couplesteps", "box": [...], "focus": 3, "items": ["排", "接", "试", "开"]}   # 2–6 wagons on one track, coupled and loaded up to the step that matters, the others stand empty
    {"material": "boardrow", "box": [...], "focus": 4, "unit": "%", "items": [{"name": "设计", "value": 92}, …]}   # 2–7 boards, each exactly as high as its number; "focus" is usually the shortest
    {"material": "pailcount", "box": [...], "count": 24, "lit": 17}   # "count" buckets (1–100), the first "lit" full of water, the others empty
    {"material": "mendsteps", "box": [...], "focus": 3, "items": ["量", "找", "补", "装"]}   # 2–6 buckets, the red board and the water rise with every step; after the step that matters they are dry
    {"material": "keyrow", "box": [...], "focus": 4, "unit": "天", "items": [{"name": "换供应商", "value": 5}, …]}   # 2–7 keys standing on their heads, each exactly as long as its number
    {"material": "keycount", "box": [...], "count": 24, "lit": 3}   # "count" keys on hooks (1–100), the first "lit" golden, the others dull
    {"material": "locksteps", "box": [...], "focus": 3, "items": ["找", "试", "开", "配"]}   # 2–6 padlocks, open up to the step that matters where the key is still in, the others shut
    {"material": "postrow", "box": [...], "focus": 1, "unit": "组", "items": [{"name": "总部", "value": 42}, …]}   # 2–7 street lamps, each exactly as high as its number; only the one at "focus" shines
    {"material": "bulbcount", "box": [...], "count": 24, "lit": 18}   # "count" bulbs (1–100), the first "lit" shining, the others dark
    {"material": "lightsteps", "box": [...], "focus": 3, "items": ["量", "接", "试", "开"]}   # 2–6 bulbs on one cord, shining up to the step that matters, the others still dark
    {"material": "neckrow", "box": [...], "focus": 1, "unit": "%", "items": [{"name": "城东", "value": 42}, …]}   # 2–7 giraffes behind a hedge, each exactly as high as its number; "focus" wears a scarf
    {"material": "birdcount", "box": [...], "count": 24, "lit": 16}   # "count" birds (1–100), the first "lit" blue, the others cream
    {"material": "tallsteps", "box": [...], "focus": 3, "items": ["量", "定", "长", "比"]}   # 2–6 giraffes, each taller than the last; after the step that matters they are only shapes
    {"material": "ballrow", "box": [...], "focus": 1, "unit": " 人", "items": [{"name": "城东店", "value": 260}, …]}   # 2–7 snowballs on one line; the area of each, not its width, is as large as its number
    {"material": "snowmen", "box": [...], "count": 24, "lit": 17}   # "count" snowmen (1–100), the first "lit" with a red scarf, the others only a pale shape
    {"material": "rollsteps", "box": [...], "focus": 3, "items": ["捏", "推", "滚", "看"]}   # 2–6 snowballs, each larger than the last; the penguin stands on the one at "focus", later ones are only shapes
    {"material": "coinrow", "box": [...], "focus": 1, "unit": " 元", "items": [{"name": "外卖", "value": 420}, …]}   # 2–7 piles of coins on a table, each exactly as high as its number; "focus" is gold, the others silver
    {"material": "coincount", "box": [...], "count": 24, "lit": 16}   # "count" places for a coin (1–100), the first "lit" with a gold coin in it
    {"material": "fillsteps", "box": [...], "focus": 3, "items": ["定", "存", "数", "用"]}   # 2–6 piggy banks, each fuller than the last; a coin falls into the one at "focus", later ones are only shapes
    {"material": "lamprow", "box": [...], "focus": 4, "unit": " 个", "items": [{"name": "第 1 周", "value": 5}, …]}   # 2–7 sets of lights, each exactly as high as its number (its lamps are only a pattern); "focus" is lit in green
    {"material": "lampcount", "box": [...], "count": 24, "lit": 15}   # "count" lamps (1–100), the first "lit" green, the others off
    {"material": "gosteps", "box": [...], "focus": 3, "items": ["看", "排", "放", "记"]}   # 2–6 sets of lights: green before "focus", amber at it, red after it
    {"material": "armrow", "box": [...], "focus": 1, "unit": " 时", "items": [{"name": "客服", "value": 42}, …]}   # 2–7 arms out of the water, each exactly as high as its number; "focus" is coral, the others pale
    {"material": "pupcount", "box": [...], "count": 24, "lit": 19}   # "count" small octopuses (1–100), the first "lit" coral, the others pale
    {"material": "holdsteps", "box": [...], "focus": 3, "items": ["列", "分", "接", "放"]}   # 2–6 octopuses, each holding more than the last; those after "focus" are only shapes
    {"material": "barrow", "box": [...], "focus": 1, "unit": " 位", "items": [{"name": "朋友介绍", "value": 12}, …]}   # 2–7 bar magnets, each exactly as high as its number; "focus" is red and blue, the others grey
    {"material": "clipcount", "box": [...], "count": 24, "lit": 17}   # "count" paper clips (1–100), the first "lit" blue, the others dull gold
    {"material": "pullsteps", "box": [...], "focus": 3, "items": ["找", "谢", "邀", "留"]}   # 2–6 magnets, each holding more clips than the last; those after "focus" are only shapes
    {"material": "climbrow", "box": [...], "focus": 4, "unit": " 公里", "items": [{"name": "一月", "value": 2}, …]}   # 2–7 snails that climbed a stalk, each exactly as high as its number; "focus" has a red shell
    {"material": "snailcount", "box": [...], "count": 30, "lit": 26}   # "count" snails (1–100), the first "lit" on their way, the others only a shell
    {"material": "crawlsteps", "box": [...], "focus": 3, "items": ["看", "分", "走", "到"]}   # one branch, 2–6 steps along it; the snail has come to "focus", its trail shines behind it
    {"material": "groundrow", "box": [...], "focus": 3, "unit": " 万", "items": [{"name": "上海", "value": 36}, …]}   # 2–7 blocks, each exactly as high as its number, a chameleon on each; only "focus" is in colour
    {"material": "chameleoncount", "box": [...], "count": 24, "lit": 18}   # "count" chameleons (1–100), the first "lit" in colour, the others grey
    {"material": "groundsteps", "box": [...], "focus": 3, "items": ["看", "问", "换", "守"]}   # 2–6 grounds side by side; the chameleon has come to "focus" and wears its colour
    {"material": "antpiles", "box": [...], "focus": 3, "unit": " 箱", "items": [{"name": "第一天", "value": 260}, …]}   # 2–7 ants, each holding a pile exactly as high as its number; "focus" holds biscuits, the rest pale slabs
    {"material": "antcount", "box": [...], "count": 40, "lit": 34}   # "count" ants (1–100), the first "lit" carry a crumb, the others have nothing
    {"material": "antsteps", "box": [...], "focus": 3, "items": ["切", "分", "搬", "清"]}   # 2–6 pieces along the ground; ants have picked them up as far as "focus", their hill is at the end
    {"material": "owlposts", "box": [...], "focus": 3, "unit": " 通", "items": [{"name": "23 点", "value": 6}, …]}   # 2–7 posts, each exactly as high as its number, an owl on each; only the owl at "focus" is awake
    {"material": "owlcount", "box": [...], "count": 26, "lit": 24}   # "count" owls (1–100), the first "lit" awake, the others asleep
    {"material": "moonsteps", "box": [...], "focus": 3, "items": ["听", "看", "叫", "记"]}   # 2–6 steps over one branch; the full moon and the owl are at "focus", small moons where it has been, rings where it will be
    {"material": "coffeefunnel", "box": [...], "focus": 4, "unit": " 人", "items": [{"name": "线索", "value": 1000}, …]}   # 2–7 layers, each exactly as wide as its number, darker and darker; "focus" is cream
    {"material": "beancount", "box": [...], "count": 100, "lit": 9}   # "count" beans (1–100), the first "lit" roasted, the others dark
    {"material": "poursteps", "box": [...], "focus": 3, "items": ["磨", "闷", "倒", "等"]}   # 2–6 cups; full up to "focus", where the kettle is pouring, empty after it
    {"material": "leaprow", "box": [...], "focus": 4, "unit": " 百万", "items": [{"name": "一季度", "value": 1}, …]}   # 2–7 kangaroos, the toes of each exactly as high as its number; only "focus" is in colour
    {"material": "kangaroocount", "box": [...], "count": 24, "lit": 20}   # "count" kangaroos (1–100), the first "lit" in colour, the others dark silhouettes
    {"material": "hopsteps", "box": [...], "focus": 3, "items": ["蹲", "蹬", "跃", "落"]}   # 2–6 jumps along the ground; the kangaroo is in the one at "focus"
    {"material": "cratepiles", "box": [...], "focus": 4, "unit": " 成", "items": [{"name": "第一批", "value": 1}, …]}   # 2–7 piles, each exactly as high as its number; "focus" is of wood with a blue band, the rest are pale
    {"material": "parachutecount", "box": [...], "count": 36, "lit": 35}   # "count" parachutes (1–100), the first "lit" in colour, the others faint
    {"material": "landsteps", "box": [...], "focus": 3, "items": ["查", "放", "看", "落"]}   # 2–6 steps, each lower than the one before, the last on the target; in colour at "focus"
    {"material": "tornstrips", "box": [...], "focus": 3, "unit": " 人", "items": [{"name": "说满意", "value": 62}, …]}   # 2–7 strips, each torn off exactly at its number; "focus" is blue with a face, the rest are pale
    {"material": "tornscraps", "box": [...], "count": 36, "lit": 8}   # "count" pieces (1–100), the first "lit" with a face, the others blank
    {"material": "tornlayers", "box": [...], "focus": 3, "items": ["问", "听", "撕", "改"]}   # 2–6 steps, one layer deeper each; in colour at "focus", untouched after it
    {"material": "opartbulges", "box": [...], "focus": 2, "unit": "%", "items": [{"name": "老客推荐", "value": 18}, …]}   # 2–7 balls that push the stripes apart, each with an area as large as its number; "focus" is blue
    {"material": "opartdiscs", "box": [...], "count": 36, "lit": 7}   # "count" discs (1–100), the first "lit" swollen, the others small and grey
    {"material": "opartswell", "box": [...], "focus": 3, "items": ["列", "比", "盯", "押"]}   # 2–6 steps, each ball larger than the one before; blue at "focus", still level after it
    {"material": "heatspots", "box": [...], "focus": 3, "unit": "%", "items": [{"name": "商品图", "value": 17}, …]}   # 2–7 warm spots, each covering as much as its number, hotter the larger it is
    {"material": "heatcount", "box": [...], "count": 36, "lit": 28}   # "count" spots (1–100), the first "lit" still warm, the others cold
    {"material": "heatsteps", "box": [...], "focus": 3, "items": ["邀", "聊", "留", "约"]}   # 2–6 steps, each hotter than the one before; hottest at "focus", cold after it
    {"material": "dottrees", "box": [...], "focus": 4, "unit": "", "items": [{"name": "地推", "value": 220}, …]}   # 2–7 trees, their dots in proportion to the numbers; "focus" is red, the others green
    {"material": "dotflowers", "box": [...], "count": 36, "lit": 31}   # "count" flowers (1–100), the first "lit" in colour, the others pale
    {"material": "dotsteps", "box": [...], "focus": 3, "items": ["点", "攒", "连", "看"]}   # 2–6 steps, more dots at each; whole at "focus", only a few pale ones after it
    {"material": "scanbottles", "box": [...], "focus": 2, "unit": " 项", "items": [{"name": "流程", "value": 12}, …]}   # 2–7 bottles, each exactly as high as its number; "focus" is seen through, the rest are pale
    {"material": "scanthings", "box": [...], "count": 35, "lit": 32}   # "count" things (1–100), the first "lit" seen through, the others pale
    {"material": "scanbelt", "box": [...], "focus": 3, "items": ["放", "过", "看", "开"]}   # 2–6 bags; the one at "focus" is seen through, those before are closed, those after pale
    {"material": "receiptslips", "box": [...], "focus": 1, "unit": " 万", "items": [{"name": "差旅", "value": 48}, …]}   # 2–7 receipts, each exactly as long as its number; "focus" is white with a red total, the rest are pale
    {"material": "receiptcount", "box": [...], "count": 52, "lit": 26}   # "count" receipts (1–100), the first "lit" printed, the others pale
    {"material": "receiptprint", "box": [...], "focus": 3, "items": ["记", "加", "看", "删"]}   # 2–6 steps, one line more at each; white at "focus", the till has not started after it
    {"material": "lightdoors", "box": [...], "focus": 2, "unit": " 万", "items": [{"name": "春天", "value": 12}, …]}   # 2–7 doorways, each exactly as high as its number; daylight comes through "focus", the rest are shut
    {"material": "lightpanes", "box": [...], "count": 30, "lit": 9}   # "count" windows (1–100), the first "lit" open to the sky, the others shut
    {"material": "lightopening", "box": [...], "focus": 3, "items": ["关", "看", "开", "守"]}   # 2–6 steps; the blind is all the way up at "focus", still down after it
    {"material": "cowedges", "box": [...], "focus": 2, "unit": " 天", "items": [{"name": "招聘", "value": 6}, …]}   # 2–7 wedges standing on their broad end, each exactly as high as its number; "focus" is red
    {"material": "cosplits", "box": [...], "count": 27, "lit": 9}   # "count" blocks (1–100), the first "lit" split by a wedge, the others whole and pale
    {"material": "codriving", "box": [...], "focus": 3, "items": ["找", "问", "砍", "并"]}   # 2–6 steps; at "focus" the block comes apart, after it the block is still whole
    {"material": "memphistowers", "box": [...], "focus": 2, "unit": " 个", "items": [{"name": "散步", "value": 16}, …]}   # 2–7 crooked blocks, each exactly as high as its number; "focus" is in its pattern, the rest are plain
    {"material": "memphistiles", "box": [...], "count": 40, "lit": 5}   # "count" small blocks (1–100), the first "lit" in their patterns, the others plain and pale
    {"material": "memphisstack", "box": [...], "focus": 3, "items": ["攒", "挑", "搭", "试"]}   # 2–6 steps, one more block on the pile each time up to "focus"; after it one plain block
    {"material": "linkclimbs", "box": [...], "focus": 2, "unit": " 步", "items": [{"name": "会员日", "value": 13}, …]}   # 2–7 lines of dots, each exactly as high as its number; "focus" is joined in blue with a red dot on top
    {"material": "linkstars", "box": [...], "count": 24, "lit": 14}   # "count" stars (1–100), the first "lit" joined and blue, the others still ten dots
    {"material": "linkboat", "box": [...], "focus": 3, "items": ["点", "连", "猜", "涂"]}   # 2–6 steps; the boat is whole and coloured at "focus", nothing but dots after it
    {"material": "mazetowers", "box": [...], "focus": 2, "unit": " 步", "items": [{"name": "合同", "value": 48}, …]}   # 2–7 mazes, each exactly as high as its number; "focus" is white and walked through in red
    {"material": "mazeknots", "box": [...], "count": 30, "lit": 7}   # "count" small mazes (1–100), the first "lit" walked through in red, the others dim
    {"material": "mazewalk", "box": [...], "focus": 3, "items": ["画", "走", "拆", "看"]}   # 2–6 steps; the line comes out at "focus", nobody has been in after it
    {"material": "foldstrips", "box": [...], "focus": 2, "unit": " 步", "items": [{"name": "采购", "value": 8}, …]}   # 2–7 folded strips, each exactly as high as its number; "focus" is red paper, the rest white
    {"material": "foldplanes", "box": [...], "count": 28, "lit": 16}   # "count" sheets (1–100), the first "lit" folded into red planes, the others still flat
    {"material": "foldsteps", "box": [...], "focus": 3, "items": ["压", "折", "飞", "教"]}   # 2–6 steps; at "focus" it is a crane, after it the sheet is still flat
    {"material": "impossiblepillars", "box": [...], "focus": 4, "unit": " 小时", "items": [{"name": "不催", "value": 10}, …]}   # 2–7 pillars, each exactly as high as its number; "focus" is orange red
    {"material": "impossiblecount", "box": [...], "count": 36, "lit": 29}   # "count" triangles (1–100), the first "lit" in colour, the others pale
    {"material": "impossiblestairs", "box": [...], "focus": 3, "items": ["列", "排", "放", "说"]}   # 2–6 blocks, one step higher each; the ball at "focus", pale after it
    {"material": "kaleidoflowers", "box": [...], "focus": 4, "unit": " 种", "items": [{"name": "满意吗", "value": 4}, …]}   # 2–7 flowers on one line, the room each takes is exactly as large as its number; "focus" is in colour
    {"material": "kaleidocount", "box": [...], "count": 30, "lit": 24}   # "count" flowers (1–100), the first "lit" in colour, the others dark
    {"material": "kaleidoopen", "box": [...], "focus": 3, "items": ["记", "换", "试", "留"]}   # 2–6 steps, three petals more at each; in colour at "focus", only a dark disc after it
    {"material": "popupstacks", "box": [...], "focus": 1, "unit": " 次", "items": [{"name": "群消息", "value": 21}, …]}   # 2–7 piles of windows, each exactly as high as its number; "focus" has red title bars
    {"material": "popupcount", "box": [...], "count": 60, "lit": 23}   # "count" windows (1–100), the first "lit" open, the others dimmed
    {"material": "popuploading", "box": [...], "focus": 3, "items": ["数", "关", "静", "留"]}   # 2–6 windows, the bar fuller at each; bright at "focus", dimmed before and after it
    {"material": "headhorizons", "box": [...], "focus": 4, "unit": " 人", "items": [{"name": "研发", "value": 1}, …]}   # 2–7 heads of one size, the land in each exactly as high as its number; the sun is out at "focus"
    {"material": "headcount", "box": [...], "count": 26, "lit": 7}   # "count" heads (1–100), the first "lit" with a landscape in them, the others empty
    {"material": "headfilling", "box": [...], "focus": 3, "items": ["约", "看", "问", "写"]}   # 2–6 heads, one range more at each; the sun is out at "focus", empty after it
    {"material": "clipsizes", "box": [...], "focus": 1, "unit": " 条", "items": [{"name": "慢", "value": 42}, …]}   # 2–7 scraps, each with exactly as much paper as its number; "focus" is yellow
    {"material": "cutoutcount", "box": [...], "count": 60, "lit": 37}   # "count" scraps (1–100), the first "lit" in colour, the others faded
    {"material": "clippasting", "box": [...], "focus": 3, "items": ["剪", "贴", "读", "改"]}   # 2–6 sheets, one scrap more on each; in colour at "focus", bare after it
    {"material": "explodedlayers", "box": [...], "focus": 1, "unit": " 元", "items": [{"name": "房租", "value": 12}, …]}   # 2–7 layers from top to bottom, each exactly as thick as its number; "focus" is red
    {"material": "burgercount", "box": [...], "count": 38, "lit": 3}   # "count" burgers (1–100), the first "lit" in colour, the others faded
    {"material": "burgerbuilding", "box": [...], "focus": 3, "items": ["拆", "标", "比", "砍"]}   # 2–6 steps, one layer more at each; in colour at "focus", only a plate after it
    {"material": "blackoutbars", "box": [...], "focus": 1, "unit": " 字", "items": [{"name": "方案", "value": 3000}, …]}   # 2–7 columns of crossed out text, each exactly as high as its number; "focus" is yellow
    {"material": "blackoutpages", "box": [...], "count": 40, "lit": 3}   # "count" pages (1–100), the first "lit" yellow and readable, the others crossed out
    {"material": "blackoutdrafts", "box": [...], "focus": 3, "items": ["通读", "划掉", "留下", "念"]}   # 2–6 pages, more crossed out at each; what is left is yellow at "focus", empty after it
    {"material": "cluestrips", "box": [...], "focus": 1, "unit": " 次", "items": [{"name": "交接班", "value": 19}, …]}   # 2–7 strips of paper, each exactly as long as its number; "focus" is yellow
    {"material": "cluepins", "box": [...], "count": 31, "lit": 19}   # "count" pins (1–100), the first "lit" red and strung together, the others faded into the cork
    {"material": "cluetrail", "box": [...], "focus": 3, "items": ["摆", "标", "拉", "去"]}   # 2–6 snapshots, the red string has reached "focus", whose rim is yellow; the ones after it are faded
    {"material": "tarotcards", "box": [...], "focus": 1, "unit": " 成", "items": [{"name": "老客户", "value": 9}, …]}   # 2–7 cards, each pulled up exactly as high as its number; "focus" shows its face
    {"material": "tarotcount", "box": [...], "count": 10, "lit": 7}   # "count" cards (1–100), the first "lit" face up, the others face down
    {"material": "tarotspread", "box": [...], "focus": 3, "items": ["摊开", "估", "翻", "再洗"]}   # 2–6 cards, turned over as far as "focus", which lies a little higher; face down after it
    {"material": "scratchpiles", "box": [...], "focus": 1, "unit": " 条", "items": [{"name": "跟着干", "value": 34}, …]}   # 2–7 stacks of scratches, each exactly as high as its number; "focus" shows all the colours
    {"material": "scratchcount", "box": [...], "count": 30, "lit": 3}   # "count" patches (1–100), the first "lit" scratched through to the colour, the others grey
    {"material": "scratchsteps", "box": [...], "focus": 3, "items": ["问事", "问难处", "问办法", "去看看"]}   # 2–6 round windows, each scratched further than the last; in colour at "focus", only an outline after it
    {"material": "pipetowers", "box": [...], "focus": 1, "unit": " 人", "items": [{"name": "填资料", "value": 41}, …]}   # 2–7 standing pipes on one main, each exactly as high as its number; "focus" is red
    {"material": "dropcount", "box": [...], "count": 100, "lit": 41}   # "count" drops (1–100), the first "lit" blue, the others faded
    {"material": "pipesteps", "box": [...], "focus": 3, "items": ["关阀", "听", "换", "开闸"]}   # 2–6 joints on one pipe, blue as far as "focus", which has a red wheel; dry after it
    {"material": "greekcolumns", "box": [...], "focus": 1, "unit": " 家", "items": [{"name": "第一年", "value": 12}, …]}   # 2–7 fluted columns, each exactly as high as its number; "focus" is red
    {"material": "runnercount", "box": [...], "count": 12, "lit": 3}   # "count" runners (1–100), the first "lit" black, the others faded
    {"material": "torchrelay", "box": [...], "focus": 3, "items": ["定配速", "跑", "交棒", "再跑"]}   # 2–6 runners on a track, the torch in the hand of "focus"; the ones before and after it are faded
    {"material": "facepaint", "box": [...], "focus": 1, "unit": " 成", "items": [{"name": "客服", "value": 9}, …]}   # 2–7 faces of one size, painted from the chin up; "focus" is red
    {"material": "facecount", "box": [...], "count": 12, "lit": 4}   # "count" faces (1–100), the first "lit" painted, the others bare
    {"material": "facesteps", "box": [...], "focus": 3, "items": ["听完", "看眼神", "照着说", "换班"]}   # 2–6 faces, painted further up to "focus", which is red; bare after it
    {"material": "treestumps", "box": [...], "focus": 1, "unit": " 家", "items": [{"name": "城南店", "value": 9}, …]}   # 2–7 trunks, each cut as high as its number; "focus" glows
    {"material": "treecount", "box": [...], "count": 12, "lit": 7}   # "count" logs (1–100), the first "lit" of wood, the others a faint mark
    {"material": "treegrow", "box": [...], "focus": 3, "items": ["扎根", "抽条", "分枝", "成材"]}   # 2–6 cuts, one ring more each time as far as "focus", whose newest ring glows; only an outline after it
    {"material": "coasterheights", "box": [...], "focus": 4, "unit": " 万", "items": [{"name": "一季度", "value": 5}, …]}   # 2–7 towers, the rail passes exactly as high as each number; the tower of "focus" is yellow
    {"material": "coastercount", "box": [...], "count": 12, "lit": 8}   # "count" cars (1–100), somebody in the first "lit", the others empty
    {"material": "coasterride", "box": [...], "focus": 3, "items": ["爬坡", "冲下去", "翻上来", "进站"]}   # 2–6 hills, the car on top of "focus"; the track after it is pale
    {"material": "butterflycases", "box": [...], "focus": 1, "unit": " 位", "items": [{"name": "老客", "value": 9}, …]}   # 2–7 cases, each as high as its number; the butterfly of "focus" is orange
    {"material": "butterflycount", "box": [...], "count": 20, "lit": 6}   # "count" butterflies (1–100), the first "lit" in colour, the others a pale shape
    {"material": "butterflygrow", "box": [...], "focus": 3, "items": ["看见", "喂养", "等一等", "飞起来"]}   # 2–6 steps from egg to butterfly; pale after "focus"
    {"material": "rocketlaunch", "box": [...], "focus": 3, "unit": " 万", "items": [{"name": "一月", "value": 4}, …]}   # 2–7 rockets, each as high as its number; "focus" leaves yellow smoke
    {"material": "rocketcount", "box": [...], "count": 10, "lit": 3}   # "count" rockets (1–100), the first "lit" with their engines on, the others pale
    {"material": "rocketvoyage", "box": [...], "focus": 3, "items": ["点火", "甩空壳", "变轨", "入轨"]}   # 2–6 planets with a dotted way between them, the rocket on "focus"; pale after it
    {"material": "discocolumns", "box": [...], "focus": 1, "unit": " 人", "items": [{"name": "销售", "value": 9}, …]}   # 2–7 columns of lit tiles, each as high as its number; "focus" is yellow
    {"material": "discocount", "box": [...], "count": 20, "lit": 9}   # "count" balls (1–100), the first "lit" catch the light, the others dark
    {"material": "discolamps", "box": [...], "focus": 3, "items": ["开灯", "点名", "上台", "跳舞"]}   # 2–6 lamps on a bar, lit up to "focus", which is yellow; dark after it
    {"material": "zenstones", "box": [...], "focus": 1, "unit": " 天", "items": [{"name": "想清楚", "value": 9}, …]}   # 2–7 stones on end, each as high as its number; "focus" is red
    {"material": "zenpebbles", "box": [...], "count": 12, "lit": 3}   # "count" rings of sand (1–100), the first "lit" with a stone in them, the others empty
    {"material": "zenpath", "box": [...], "focus": 3, "items": ["数一遍", "搬走", "摆好", "别再添"]}   # 2–6 flat stones, the one at "focus" red in rings of sand; only marked after it
    {"material": "radarheights", "box": [...], "focus": 1, "unit": " 起", "items": [{"name": "仓库", "value": 9}, …]}   # 2–7 echoes, each as high as its number; "focus" is amber
    {"material": "radarcount", "box": [...], "count": 12, "lit": 3}   # "count" little screens (1–100), the first "lit" have found something, the others off
    {"material": "radarsweep", "box": [...], "focus": 3, "items": ["开机", "扫一圈", "锁住", "转舵"]}   # 2–6 screens, the beam further round each time, an amber echo at "focus"; off after it
    {"material": "chalkbars", "box": [...], "focus": 1, "unit": " 分", "items": [{"name": "自己画", "value": 9}, …]}   # 2–7 hatched columns, each as high as its number; "focus" is yellow
    {"material": "chalkstars", "box": [...], "count": 24, "lit": 17}   # "count" stars (1–100), the first "lit" filled in, the others outlines
    {"material": "chalkhouse", "box": [...], "focus": 3, "items": ["先问", "边画边讲", "换他画", "讲回来"]}   # 2–6 houses, each with more on it, what is new at "focus" yellow; dotted after it
    {"material": "notepiles", "box": [...], "focus": 1, "unit": " 条", "items": [{"name": "太慢", "value": 9}, …]}   # 2–7 columns of notes, each as high as its number; "focus" is coral
    {"material": "notecount", "box": [...], "count": 30, "lit": 27}   # "count" notes (1–100), the first "lit" written on, the others blank
    {"material": "notelanes", "box": [...], "focus": 3, "items": ["写", "贴", "挑", "认领"]}   # 2–6 lanes, ticked off before "focus", the note hanging in it, only a place after it
    {"material": "bonelength", "box": [...], "focus": 1, "unit": " 天", "items": [{"name": "等审批", "value": 9}, …]}   # 2–7 bones on end, each as long as its number; "focus" is golden
    {"material": "shellcount", "box": [...], "count": 80, "lit": 62}   # "count" shells (1–100), the first "lit" found, the others only hollows
    {"material": "bonerebuilt", "box": [...], "focus": 3, "items": ["摊开", "编号", "试着拼", "请人看"]}   # 2–6 skeletons, each with more parts, what is new at "focus" golden; only a place after it
    {"material": "tilewalls", "box": [...], "focus": 1, "unit": " 单", "items": [{"name": "三组", "value": 9}, …]}   # 2–7 stacks of tiles, each as high as its number; "focus" has red backs
    {"material": "tilecount", "box": [...], "count": 14, "lit": 11}   # "count" tiles (1–100), the first "lit" turned up, the others face down
    {"material": "tileturns", "box": [...], "focus": 3, "items": ["理牌", "看差谁", "等一张", "摊开"]}   # 2–6 tiles, turned up to "focus", which is drawn out of the row; backs after it
     "items": [{"name": "漫画", "a": 90, "b": 150}]}

Charts use the same materials through ``kit.chart.texture`` (see ``bar_texture``): the bar keeps its
exact rectangle, and a material only removes ink inside it. See references/textures.md.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import random
import re
import sys
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Iterable
from xml.sax.saxutils import escape, quoteattr

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import slice_shapes  # noqa: E402

Point = tuple[float, float]
W, H = 1280.0, 720.0
MAX_DOTS = 3000
BAR_TEXTURES = ("halftone", "brush", "carve", "scissor", "flute")


class TextureError(ValueError):
    """The material cannot be drawn like this; the message says what to change."""


def _n(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".") if round(value, 1) % 1 else f"{value:.0f}"


# ---------------------------------------------------------------- geometry: every function returns one path


def polygon(points: Iterable[Point]) -> str:
    return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in points) + "Z"


def dots(spots: Iterable[tuple[float, float, float]]) -> str:
    """Circles (x, y, radius) as one path, so a whole screen of dots is a single shape."""
    return "".join(
        f"M{_n(x - r)} {_n(y)}a{r:.2f} {r:.2f} 0 1 0 {2 * r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2 * r:.2f} 0Z" for x, y, r in spots
    )


def halftone(box: tuple[float, float, float, float], tone: Callable[[float, float], float], cell: float) -> list[tuple[float, float, float]]:
    """Dots on a staggered screen; ``tone`` gives darkness 0-1 at a point. No dot leaves the box."""
    x, y, w, h = box
    out, row, cy = [], 0, y + cell / 2
    while cy <= y + h - cell / 4:
        cx = x + cell * (0.5 if row % 2 == 0 else 1.0)
        while cx <= x + w - cell / 4:
            dark = max(0.0, min(1.0, tone(cx, cy)))
            r = min(cell * 0.56 * math.sqrt(dark), cx - x, x + w - cx, cy - y, y + h - cy)
            if dark > 0.05 and r > 0.4:
                out.append((cx, cy, r))
            cx += cell
        cy += cell * 0.866
        row += 1
    return out


def cut(start: Point, end: Point, width: float) -> str:
    """One stroke of a knife: full in the middle, pointed at both ends."""
    (x1, y1), (x2, y2) = start, end
    length = math.dist(start, end) or 1.0
    nx, ny = (y1 - y2) / length * width, (x2 - x1) / length * width  # a quadratic reaches half its control offset
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return f"M{_n(x1)} {_n(y1)}Q{_n(mx + nx)} {_n(my + ny)} {_n(x2)} {_n(y2)}Q{_n(mx - nx)} {_n(my - ny)} {_n(x1)} {_n(y1)}Z"


def overlap(shape: list[Point], window: list[Point]) -> list[Point]:
    """The part of a convex polygon inside another one: where two inks really print over each other."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(window, window[1:] + window[:1])) < 0:
        window = window[::-1]
    out = shape
    for (px, py), (qx, qy) in zip(window, window[1:] + window[:1]):
        source, out = out, []
        for start, end in zip(source, source[1:] + source[:1]):
            u, v = ((qx - px) * (y - py) - (qy - py) * (x - px) for x, y in (start, end))
            if u >= 0:
                out.append(start)
            if u * v < 0:
                k = u / (u - v)
                out.append((start[0] + (end[0] - start[0]) * k, start[1] + (end[1] - start[1]) * k))
        if len(out) < 3:
            return []
    return out


def circle(cx: float, cy: float, r: float, sides: int = 120) -> list[Point]:
    return [(cx + r * math.cos(2 * math.pi * i / sides), cy + r * math.sin(2 * math.pi * i / sides)) for i in range(sides)]


def lens_distance(share: float) -> float:
    """How far apart two circles of radius 1 stand when their overlap is ``share`` of one circle."""
    low, high = 0.0, 2.0
    for _ in range(50):
        d = (low + high) / 2
        area = (2 * math.acos(d / 2) - d / 2 * math.sqrt(4 - d * d)) / math.pi
        low, high = (d, high) if area > share else (low, d)
    return (low + high) / 2


def rough(points: list[Point], amplitude: float, rnd: random.Random, step: float = 30.0) -> list[Point]:
    """The outline as scissors would cut it: short straight snips, never outside the given shape's reach."""
    out: list[Point] = []
    cx, cy = sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)
    for a, b in zip(points, points[1:] + points[:1]):
        count = max(1, round(math.dist(a, b) / step))
        for i in range(count):
            x, y = a[0] + (b[0] - a[0]) * i / count, a[1] + (b[1] - a[1]) * i / count
            pull = rnd.uniform(0, amplitude) / (math.dist((x, y), (cx, cy)) or 1.0)  # inwards only
            out.append((x + (cx - x) * pull, y + (cy - y) * pull))
    return out


def area(points: list[Point]) -> float:
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2


def snip(points: list[Point], rnd: random.Random, step: float = 34.0, wobble: float = 1.6, closed: bool = True) -> list[Point]:
    """A smooth outline cut with scissors: straight snips of uneven length, with a soft corner between them.

    Give it many close points. ``closed=False`` keeps both ends where they are, so two sheets can share one cut.
    """
    out, walked, due = [], 0.0, 0.0
    ahead = points[1:] + points[:1] if closed else points[1:]
    for index, (a, b) in enumerate(zip(points, ahead)):
        if walked >= due:
            loose = wobble if closed or index else 0.0
            out.append((a[0] + rnd.uniform(-loose, loose), a[1] + rnd.uniform(-loose, loose)))
            due = walked + step * rnd.uniform(0.55, 1.5)
        walked += math.dist(a, b)
    return out if closed else [*out, points[-1]]


def leaf(x: float, y: float, length: float, angle: float, rnd: random.Random, width: float = 0.2) -> list[Point]:
    """One leaf from its stalk at (x, y); cut it out of a crown with ``fill-rule="evenodd"``."""
    side = ((0, 0), (0.2, 0.62), (0.45, 1), (0.7, 0.78), (1, 0), (0.74, -0.72), (0.42, -1), (0.17, -0.55))
    spots = [(length * t, width * length * v * rnd.uniform(0.9, 1.1)) for t, v in side]
    c, k = math.cos(angle), math.sin(angle)
    return [(x + u * c - v * k, y + u * k + v * c) for u, v in spots]


def bitten(cx: float, cy: float, r: float, share: float, angle: float, seed: str) -> tuple[list[Point], list[Point]]:
    """A paper disc with one curved cut: (what is left, the piece). The piece is ``share`` of the disc's area."""
    bite = r * max(0.66, math.sqrt(share) + 0.12)
    turn = lambda px, py: (cx + px * math.cos(angle) - py * math.sin(angle), cy + px * math.sin(angle) + py * math.cos(angle))  # noqa: E731

    def halves(apart: float) -> tuple[list[Point], list[Point]]:
        along = (r * r - bite * bite + apart * apart) / (2 * apart)
        wide = math.acos(max(-1.0, min(1.0, along / r)))  # half the disc's edge that goes with the piece
        inner = math.acos(max(-1.0, min(1.0, (apart - along) / bite)))
        arc = lambda ox, rad, a, b: [turn(ox + rad * math.cos(a + (b - a) * i / 200), rad * math.sin(a + (b - a) * i / 200)) for i in range(201)]  # noqa: E731
        rnd, step = random.Random(seed), max(16.0, r * 0.19)
        keep = snip(arc(0, r, wide, 2 * math.pi - wide), rnd, step, 1.4, closed=False)
        gone = snip(arc(0, r, -wide, wide), rnd, step, 1.4, closed=False)
        seam = snip(arc(apart, bite, math.pi + inner, math.pi - inner), rnd, step, 1.0, closed=False)  # one cut, two edges
        return keep + seam[1:-1], gone + seam[::-1][1:-1]

    near, far = abs(r - bite) + 0.01 * r, r + bite - 0.01 * r
    for _ in range(40):
        middle = (near + far) / 2
        rest, piece = halves(middle)
        near, far = (middle, far) if area(piece) > share * (area(rest) + area(piece)) else (near, middle)
    return halves((near + far) / 2)


def bar_texture(kind: str, box: tuple[float, float, float, float], seed: str, standing: bool | None = None) -> str:
    """Background-coloured marks (or dots, for halftone) laid over one chart bar.

    They stay at least 2px inside the ends that carry the value, so its length reads as without them.
    ``standing``: the bar grows upwards, even while it is still wider than tall.
    """
    if kind not in BAR_TEXTURES:
        raise TextureError(f"unknown bar texture {kind!r}; use one of {', '.join(BAR_TEXTURES)}")
    x, y, w, h = box
    rnd = random.Random(seed)
    if kind == "halftone":
        return dots(halftone(box, lambda *_: 0.34, 10.0)) if min(w, h) >= 10 else ""
    across = h > w if standing is None else standing  # a standing column: work along its height, then swap the axes back
    length, thick = (h, w) if across else (w, h)

    def at(along: float, over: float) -> Point:
        return (x + over, y + h - along) if across else (x + along, y + over)

    if length < 24 or thick < 10:
        return ""
    marks: list[str] = []
    if kind == "carve":
        rows = max(2, round(thick / 11))
        for i in range(rows):
            over, along = thick * (i + 0.5) / rows, rnd.uniform(3, 20)
            while along < length - 14:
                end = min(along + rnd.uniform(26, 90), length - 3)
                if end - along > 10:
                    marks.append(cut(at(along, over + rnd.uniform(-1, 1)), at(end, over + rnd.uniform(-1, 1)), 2.6))
                along = end + rnd.uniform(8, 22)
    elif kind == "brush":  # the brush runs dry towards the end of the stroke
        for i in range(max(3, round(thick / 6))):
            over = rnd.uniform(3, thick - 3)
            start = length * rnd.uniform(0.35, 0.8)
            end = min(length - 3, start + length * rnd.uniform(0.15, 0.5))
            if end - start > 8:
                marks.append(cut(at(start, over), at(end, over + rnd.uniform(-1, 1)), rnd.uniform(0.8, 2.2)))
    elif kind == "flute":  # straight grooves along the bar, closed at both ends, so the length stays whole
        lines = max(1, round(thick / 16) - 1)
        for i in range(lines):
            over = thick * (i + 1) / (lines + 1)
            start, end = 10.0, length - 10.0
            if end - start > 12:
                marks.append(polygon([at(start, over - 1.2), at(end, over - 1.2), at(end, over + 1.2), at(start, over + 1.2)]))
    else:  # scissor: only the long sides are cut unevenly
        for side in (0.0, thick):
            count = max(2, round(length / 110))
            inner = [at(length * (i + rnd.uniform(-0.22, 0.22)) / count, abs(side - rnd.uniform(0.4, 2.6))) for i in range(1, count)]
            marks.append(polygon([at(0, side), *inner, at(length, side)]))
    return "".join(marks)


# ---------------------------------------------------------------- materials


@dataclass
class Sheet:
    raw: dict[str, Any]
    box: tuple[float, float, float, float]
    id: str
    theme: Any  # chart_kit.Theme
    rnd: random.Random
    accent: str  # the palette accent, also where charts focus in ink
    surface: str = ""
    parts: list[str] = field(default_factory=list)

    def color(self, default: str, key: str = "color") -> str:
        name = str(self.raw.get(key) or default)
        colors = {"ink": self.theme.text, "accent": self.theme.accent, "muted": self.theme.muted, "context": self.theme.context, "border": self.theme.rule, "surface": self.surface or self.theme.context, "line": self.theme.context_line}
        if name not in colors:
            raise TextureError(f"{key} 要是 {'、'.join(colors)} 之一")
        return colors[name]

    def number(self, key: str, default: float, low: float, high: float) -> float:
        value = self.raw.get(key, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
            raise TextureError(f"`{key}` 要是 {low:g}–{high:g} 之间的数字")
        return float(value)

    def fill(self, d: str, color: str, extra: str = "") -> None:
        self.parts.append(f'<path d="{d}" fill="{color}"{extra}/>')

    def text(self, x: float, y: float, text: str, size: float, color: str, weight: int = 400, anchor: str = "start") -> None:
        self.parts.append(
            f'<text x="{_n(x)}" y="{_n(y)}" font-family={quoteattr(self.theme.body_font)} font-size="{_n(size)}" '
            f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(text)}</text>'
        )


def draw_halftone(s: Sheet) -> None:
    x, y, w, h = s.box
    shape, fade, cell = str(s.raw.get("shape") or "rect"), str(s.raw.get("fade") or "none"), s.number("cell", 12, 8, 32)
    ramps: dict[str, Callable[[float, float], float]] = {
        "none": lambda u, v: 0.5, "down": lambda u, v: v, "up": lambda u, v: 1 - v, "right": lambda u, v: u, "left": lambda u, v: 1 - u,
        "center": lambda u, v: 1 - 2 * math.hypot(u - 0.5, v - 0.5),
    }
    if shape not in ("rect", "circle") or fade not in ramps:
        raise TextureError(f"shape 要是 rect 或 circle；fade 要是 {'、'.join(ramps)} 之一")
    if w * h / (cell * cell * 0.866) > MAX_DOTS:
        raise TextureError(f"网点超过 {MAX_DOTS} 个，会拖慢 PPT；请把 cell 调大到 {math.ceil(math.sqrt(w * h / 0.866 / MAX_DOTS))} 以上")
    r = min(w, h) / 2

    def tone(px: float, py: float) -> float:
        if shape == "circle" and math.hypot(px - x - w / 2, py - y - h / 2) > r - cell / 2:
            return 0.0
        return ramps[fade]((px - x) / w, (py - y) / h)

    s.fill(dots(halftone(s.box, tone, cell)), s.color("ink"))


def draw_brush(s: Sheet) -> None:
    x, y, w, h = s.box
    if h > 160 or w < 3 * h:
        raise TextureError("brush 是一笔横画：高度不超过 160，宽度至少是高度的 3 倍")

    def stroke(left: float, width: float, color: str) -> None:
        def side(edge: float, inward: float) -> list[Point]:
            return [(left + width * i / 24, edge + inward * h * (0.03 + 0.05 * s.rnd.random())) for i in range(1, 24)]

        # A round head and a frayed tail, both reaching the exact ends; only the long sides breathe.
        reach = min(0.3 * h, 0.2 * width)
        inside = lambda points: [p for p in points if left + reach < p[0] < left + width - 0.8 * reach]  # noqa: E731
        head = [(left + reach * (1 - math.sin(a)), y + h * (0.5 - 0.44 * math.cos(a))) for a in (math.pi * i / 10 for i in range(10, -1, -1))]
        tips = [0.0 if i == 4 else reach * (0.7 if i % 2 else 0.12) * s.rnd.uniform(0.5, 1) for i in range(9)]
        tail = [(left + width - tip, y + h * (0.1 + 0.8 * i / 8)) for i, tip in enumerate(tips)]
        s.fill(polygon([*head, *inside(side(y, 1)), *tail, *reversed(inside(side(y + h, -1)))]), color)
        hairs = []
        for _ in range(round(h / 3)):
            over, start = s.rnd.uniform(0.12, 0.88) * h, s.rnd.uniform(0.45, 0.85)
            end = min(0.995, start + s.rnd.uniform(0.12, 0.5))
            hairs.append(cut((left + start * width, y + over), (left + end * width, y + over + s.rnd.uniform(-2, 2)), s.rnd.uniform(0.7, 2.6)))
        s.fill("".join(hairs), s.theme.bg)

    if "share" not in s.raw:
        stroke(x, w, s.color("ink"))
        return
    share, gap = s.number("share", 0, 0.02, 0.98), 4.0
    stroke(x + w * share + gap / 2, w * (1 - share) - gap / 2, s.theme.context)
    stroke(x, w * share - gap / 2, s.color("accent"))


def draw_wash(s: Sheet) -> None:
    x, y, w, h = s.box
    peaks = s.raw.get("peaks") or [[0.3, 1.0, 0.12], [0.55, 0.55, 0.14], [0.78, 0.3, 0.1]]
    if not 1 <= len(peaks) <= 6 or any(
        len(p) != 3 or not (0 <= p[0] <= 1 and 0 < p[1] <= 1 and 0.03 <= p[2] <= 0.4) for p in peaks
    ):
        raise TextureError("peaks 要 1–6 座山，每座是 [位置 0–1, 高度 0–1, 宽度 0.03–0.4]")
    raw = [sum(a * math.exp(-(((i / 120) - m) / sp) ** 2) for m, a, sp in peaks) for i in range(121)]
    phase = s.rnd.uniform(0, 6)
    # Sines are zero at both ends, so the ridge melts into the paper instead of being cut off.
    heights = [v * math.sin(math.pi * i / 120) ** 0.4 * (1 + 0.03 * math.sin(i * 0.9 + phase)) for i, v in enumerate(raw)]
    top = max(heights)
    ridge = [(x + w * i / 120, y + h * (1 - 0.98 * v / top)) for i, v in enumerate(heights)]
    color, name = s.color("muted"), f"{s.id}-fade"
    s.parts.append(
        f'<defs><linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity="0.6"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
    )
    s.fill(polygon([*ridge, (x + w, y + h), (x, y + h)]), f"url(#{name})")


def draw_carve(s: Sheet) -> None:
    x, y, w, h = s.box
    pattern, rnd = str(s.raw.get("pattern") or "rings"), s.rnd
    if pattern == "lines":
        s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), s.color("ink"))
        marks, over = [], 12.0
        while over < h - 10:
            along = rnd.uniform(8, 40)
            while along < w - 30:
                end = min(along + rnd.uniform(40, 150), w - 8)
                marks.append(cut((x + along, y + over), (x + end, y + over + rnd.uniform(-1.5, 1.5)), 3.4))
                along = end + rnd.uniform(12, 34)
            over += 14
        s.fill("".join(marks), s.theme.bg)
        return
    if pattern == "light":
        _carve_light(s)
        return
    if pattern == "tally":
        _carve_tally(s)
        return
    if pattern != "rings":
        raise TextureError("pattern 要是 rings、lines、light 或 tally")
    cx, cy, radius = x + w / 2, y + h / 2, min(w, h) / 2
    waves = [(2, 0.05), (3, 0.032), (7, 0.014)]
    phases = [rnd.uniform(0, 6.3) for _ in waves]
    limit = 1 + sum(a for _, a in waves)

    def at(angle: float, r: float) -> Point:
        r *= (1 + sum(a * math.sin(k * angle + p) for (k, a), p in zip(waves, phases))) / limit
        return cx + r * math.cos(angle), cy + r * math.sin(angle)

    turn = 2 * math.pi
    s.fill(polygon(at(turn * i / 200, radius) for i in range(200)), s.color("ink"))
    grooves, r = [], radius * 0.96
    while r > radius * 0.08:
        angle, left = rnd.uniform(0, turn), turn
        gap = radius * (0.026 + 0.042 * rnd.random() ** 2)
        while left > 0.25:  # each groove is cut in several strokes, thin at both ends
            span = min(left, rnd.uniform(0.5, 1.7))
            steps = max(6, int(span * 12))
            bend = [(angle + span * 0.955 * i / steps, gap * 0.26 * min(1, 3.2 * math.sin(math.pi * i / steps)) + 0.1) for i in range(steps + 1)]
            grooves.append(polygon([at(a, r + half) for a, half in bend] + [at(a, r - half) for a, half in reversed(bend)]))
            angle, left = angle + span, left - span
        r -= gap
    s.fill("".join(grooves), s.theme.bg)
    s.fill(dots([(*at(0, 0), radius * 0.03)]), s.theme.accent)


def _carve_light(s: Sheet) -> None:
    """A black block and one lamp: the light is what the knife took away. ``lit`` is how much of it is cut."""
    x, y, w, h = s.box
    lit, spot = s.number("lit", 0.8, 0.1, 1), s.raw.get("from") or [0.5, 0.4]
    if not isinstance(spot, list) or len(spot) != 2 or not all(isinstance(v, (int, float)) and 0.1 <= v <= 0.9 for v in spot):
        raise TextureError("from 要是 [横, 纵]，都在 0.1–0.9 之间")
    cx, cy, lamp = x + w * spot[0], y + h * spot[1], max(10.0, 0.05 * min(w, h))
    s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), s.color("ink"))
    count = max(36, min(96, round(math.hypot(w, h) / 10)))
    cuts = []
    for index in range(count):
        angle = 2 * math.pi * (index + s.rnd.uniform(-0.18, 0.18)) / count
        dx, dy = math.cos(angle), math.sin(angle)
        # how far this ray may run before it leaves the block
        reach = min((x + w - cx if dx > 0 else cx - x) / max(abs(dx), 1e-6), (y + h - cy if dy > 0 else cy - y) / max(abs(dy), 1e-6)) - 9
        r = lamp * s.rnd.uniform(1.9, 2.6)
        while r < reach - 40:
            end = min(reach, r + s.rnd.uniform(0.14, 0.42) * math.hypot(w, h))
            if reach - end < 40:
                end = reach  # no stubs along the edge
            if s.rnd.random() < lit:
                half = (r + end) / 2
                mx, my = cx + dx * half, cy + dy * half
                room = 2 * (min(mx - x, x + w - mx, my - y, y + h - my) - 3)  # the belly of the cut keeps off the edge
                cuts.append(cut((cx + dx * r, cy + dy * r), (cx + dx * end, cy + dy * end), min(1.2 + 2.6 * half / count, (end - r) / 9, room)))
            r = end + s.rnd.uniform(6, 20)
    s.fill("".join(cuts), s.theme.bg)
    s.fill(dots([(cx, cy, lamp)]), s.accent)


def _carve_tally(s: Sheet) -> None:
    """One cut for each thing counted, the way years are kept on a door frame."""
    x, y, w, h = s.box
    count, every = s.raw.get("count"), s.raw.get("every", 10)
    if isinstance(count, bool) or not isinstance(count, int) or not 3 <= count <= 100:
        raise TextureError("tally 的 count 要是 3–100 的整数：一刀代表一个")
    if isinstance(every, bool) or not isinstance(every, int) or every < 2:
        raise TextureError("every 要是大于 1 的整数：每几刀刻一道长的")
    pitch = (w - 40) / count
    if pitch < 9:
        raise TextureError(f"刻痕太挤，数不清；把 box 加宽到 {math.ceil(9 * count + 40)} 以上")
    s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), s.color("ink"))
    cuts = []
    for index in range(count):
        cx, long = x + 20 + pitch * (index + 0.5), (index + 1) % every == 0
        inset = h * (0.09 if long else 0.23) + s.rnd.uniform(-0.02, 0.02) * h
        lean = s.rnd.uniform(-0.06, 0.06) * pitch
        cuts.append(cut((cx - lean, y + inset), (cx + lean, y + h - inset), pitch * (0.5 if long else 0.32)))
    s.fill("".join(cuts), s.theme.bg)


def draw_scissor(s: Sheet) -> None:
    x, y, w, h = s.box
    if "items" in s.raw:
        _scissor_strip(s)
        return
    if "share" in s.raw:
        share, angle = s.number("share", 0.3, 0.03, 0.6), math.radians(s.number("angle", 0, -180, 180))
        r = min(w, h) / 2 / (1 + 0.5 * 0.16)
        away = 0.16 * r
        cx, cy = x + w / 2 - away / 2 * math.cos(angle), y + h / 2 - away / 2 * math.sin(angle)
        rest, piece = bitten(cx, cy, r - 1.5, share, angle, s.rnd.random().hex())
        s.fill(polygon(rest), s.color("context"))
        s.fill(polygon([(px + away * math.cos(angle), py + away * math.sin(angle)) for px, py in piece]), s.accent)
        return
    points = s.raw.get("points") or [[0, 0], [1, 0], [1, 1], [0, 1]]
    if not 3 <= len(points) <= 12 or any(len(p) != 2 or not all(0 <= v <= 1 for v in p) for p in points):
        raise TextureError("points 要 3–12 个点，每个是 [横 0–1, 纵 0–1]")
    s.fill(polygon(rough([(x + w * u, y + h * v) for u, v in points], s.number("amplitude", 5, 0, 12), s.rnd, 90.0)), s.color("accent"))


def _scissor_strip(s: Sheet) -> None:
    """One strip of paper cut into lengths: half way up, every piece is exactly as long as its value."""
    import chart_kit  # noqa: PLC0415
    import page_visuals  # noqa: PLC0415

    x, y, w, h = s.box
    items, focus = s.raw["items"], str(s.raw.get("focus") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(
        isinstance(i, dict) and i.get("name") and isinstance(i.get("value"), (int, float)) and not isinstance(i["value"], bool) and i["value"] > 0 for i in items
    ):
        raise TextureError("scissor 要 2–6 个 items，每个写 name 和大于 0 的 value，可加 label")
    if focus and focus not in [i["name"] for i in items]:
        raise TextureError(f"focus {focus!r} 不在 items 里")
    if h < 84:
        raise TextureError("放不下：纸条要至少 84px 高")
    words = [f"{i['name']} {i.get('label') or format(i['value'], 'g')}" for i in items]
    fills = [s.accent if i["name"] == focus else s.theme.context for i in items]
    inks = [max((s.theme.text, s.theme.bg), key=lambda c: chart_kit.contrast(c, fill)) for fill in fills]  # noqa: B023
    sizes = [26 if chart_kit.contrast(ink, fill) >= 4.5 else 32 for ink, fill in zip(inks, fills)]  # weaker contrast, bigger words
    wide = [1.05 * page_visuals.text_width(text, size, bold=True) for text, size in zip(words, sizes)]
    gap, lean, j = 10.0, min(18.0, h * 0.12), 4.0
    room = w - lean - gap * (len(items) - 1)
    whole = sum(i["value"] for i in items)
    outside = [n for n, i in enumerate(items) if i["value"] / whole * room < wide[n] + 2 * lean + 20]
    tall = h - (48 if outside else 0) - 2 * j
    top, base, left, edge = y + j, y + j + tall, x + lean / 2, -1e9
    for n, item in enumerate(items):
        long = item["value"] / whole * room
        if long < 2 * lean:
            raise TextureError(f"{item['name']!r} 太短，剪不出来：把几个小项合并，或者改用条图")
        tilt = [0.0 if n == 0 else lean / 2, 0.0 if n == len(items) - 1 else lean / 2]
        sway = lambda at: at + s.rnd.uniform(-j, j)  # noqa: E731
        a, b = left, left + long
        sheet = [(a + tilt[0], top), (a + long * 0.42, sway(top)), (b + tilt[1], top), (b - tilt[1], base), (a + long * 0.6, sway(base)), (a - tilt[0], base)]
        s.fill(polygon(sheet), fills[n])
        if n in outside:
            start = max(x, min(left + long / 2 - wide[n] / 2, x + w - wide[n]))
            if start < edge + 16:
                raise TextureError("放不下：短的几段文字会挤在一起，合并小项或加宽 box")
            edge = start + wide[n]
            s.text(start, y + h - 8, words[n], sizes[n], s.theme.text, 700)
        else:
            s.text(left + lean / 2 + 14, top + tall / 2 + 0.36 * sizes[n], words[n], sizes[n], inks[n], 700)
        left += long + gap


def draw_isometric(s: Sheet) -> None:
    import page_visuals  # noqa: PLC0415

    if s.raw.get("parts") is not None:
        draw_parts(s)
        return
    x, y, w, h = s.box
    layers, focus = s.raw.get("layers") or [], str(s.raw.get("focus") or "")
    if not 2 <= len(layers) <= 5 or not all(isinstance(item, dict) and item.get("name") for item in layers):
        raise TextureError("isometric 要 2–5 层 layers（每层写 name，可加 note），或者用 parts 搭一件东西")
    if focus and focus not in [item["name"] for item in layers]:
        raise TextureError(f"focus {focus!r} 不在 layers 里")
    label_w = 1.05 * max(max(page_visuals.text_width(str(i["name"]), 26, bold=True), page_visuals.text_width(str(i.get("note") or ""), 22)) for i in layers)
    half, thick, line = min((w - label_w - 104) / 2, h * 0.36), 14.0, 2.5
    pitch = (h - half - thick - line) / (len(layers) - 1)
    if half < 80 or pitch < 72:
        raise TextureError("放不下：加大 box、减少层数或缩短文字")
    cx, ink, paper = x + half + line, s.theme.text, s.theme.bg

    def face(points: list[Point], fill: str) -> None:
        s.fill(polygon(points), fill, f' stroke="{ink}" stroke-width="{line}" stroke-linejoin="round"')

    import chart_kit  # noqa: PLC0415

    side, dark = chart_kit._mix(paper, ink, 0.12), chart_kit._mix(paper, ink, 0.26)
    centers = [y + line / 2 + half / 2 + pitch * i for i in range(len(layers))]
    if len(layers) > 1:
        s.parts.append(f'<line x1="{_n(cx)}" y1="{_n(centers[0])}" x2="{_n(cx)}" y2="{_n(centers[-1])}" stroke="{ink}" stroke-width="1.5" stroke-dasharray="6 6"/>')
    for index in range(len(layers) - 1, -1, -1):  # from the bottom, so upper plates cover lower ones
        cy = centers[index]
        west, north, east, south = (cx - half, cy), (cx, cy - half / 2), (cx + half, cy), (cx, cy + half / 2)
        face([west, south, (cx, south[1] + thick), (west[0], cy + thick)], side)
        face([south, east, (east[0], cy + thick), (cx, south[1] + thick)], dark)
        face([north, east, south, west], s.theme.accent if layers[index]["name"] == focus else paper)
    left = x + 2 * half + line
    for index, (item, cy) in enumerate(zip(layers, centers), 1):
        hot = item["name"] == focus
        badge = s.theme.accent if hot else ink
        s.parts.append(f'<line x1="{_n(left + 4)}" y1="{_n(cy)}" x2="{_n(left + 40)}" y2="{_n(cy)}" stroke="{ink}" stroke-width="2"/>')
        s.fill(dots([(left + 60, cy, 20)]), badge)
        s.text(left + 60, cy + 8, str(index), 22, paper, 700, "middle")
        note = str(item.get("note") or "")
        s.text(left + 96, cy + (-3 if note else 9), str(item["name"]), 26, ink, 700)
        if note:
            s.text(left + 96, cy + 27, note, 22, s.theme.muted)


def _numbers(value: Any, count: int) -> bool:
    return isinstance(value, list) and len(value) == count and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)


def draw_parts(s: Sheet) -> None:
    """An object from blocks: taken apart by ``move``, named by leader lines, one part lit."""
    import chart_kit  # noqa: PLC0415
    import iso_kit  # noqa: PLC0415
    import page_visuals  # noqa: PLC0415

    x, y, w, h = s.box
    parts = s.raw["parts"]
    if not isinstance(parts, list) or not 1 <= len(parts) <= 40 or not all(
        isinstance(p, dict) and p.get("name") and _numbers(p.get("at"), 3) and _numbers(p.get("size"), 3) and min(p["size"]) > 0 and _numbers(p.get("move", [0, 0, 0]), 3)
        for p in parts
    ):
        raise TextureError("parts 要 1–40 块，每块写 name、at [x, y, z]、size [长, 宽, 高]，可加 move 和 label")
    home = {str(p["name"]): (*map(float, p["at"]), *map(float, p["size"])) for p in parts}
    if len(home) != len(parts):
        raise TextureError("parts 的 name 不能重复")
    names = list(home)
    for i, one in enumerate(names):
        for two in names[i + 1:]:
            if iso_kit.collide(home[one], home[two]):
                raise TextureError(f"{one!r} 和 {two!r} 占了同一块地方，检查 at 和 size")
    focus = s.raw.get("focus") or []
    hot = {str(f) for f in (focus if isinstance(focus, list) else [focus])}
    if hot - set(home):
        raise TextureError(f"focus {sorted(hot - set(home))} 不在 parts 里")
    apart = {str(p["name"]): iso_kit.move(home[str(p["name"])], p.get("move", [0, 0, 0])) for p in parts}
    labels = [(str(p["name"]), str(p["label"])) for p in parts if p.get("label")]
    label_w = 1.05 * max((page_visuals.text_width(text, 24, bold=True) for _, text in labels), default=0) + (72 if labels else 0)
    line, room = 2.0, 3.0
    edges = [iso_kit.outline(b) for b in apart.values()]
    left, top, right, bottom = (f(e[i] for e in edges) for i, f in enumerate((min, min, max, max)))
    if w - label_w < 80:
        raise TextureError("放不下：加大 box 或缩短 label")
    scale = min((w - label_w - 2 * room) / (right - left), (h - 2 * room) / (bottom - top))
    origin = (x + room + (w - label_w - 2 * room - (right - left) * scale) / 2 - left * scale, y + room + (h - 2 * room - (bottom - top) * scale) / 2 - top * scale)
    ink, paper, accent = s.theme.text, s.theme.bg, s.accent
    mix = chart_kit._mix
    tones = (mix(paper, "#FFFFFF", 0.5), mix(paper, ink, 0.28), mix(paper, ink, 0.12))
    warm = (mix(accent, "#FFFFFF", 0.3), mix(accent, "#000000", 0.2), accent)
    center = lambda b: iso_kit.project(b[0] + b[3] / 2, b[1] + b[4] / 2, b[2] + b[5] / 2, scale, origin)  # noqa: E731
    routes = "".join(
        "M{} {}L{} {}".format(*map(_n, (*center(home[n]), *center(apart[n])))) for n in names if math.dist(center(home[n]), center(apart[n])) > 12
    )
    if routes:
        s.parts.append(f'<path d="{routes}" fill="none" stroke="{ink}" stroke-width="1.5" stroke-dasharray="6 6"/>')
    for color, group in iso_kit.merge(iso_kit.picture(apart, tones, hot, warm, scale, origin)):
        s.fill("".join(polygon(f) for f in group), color, f' stroke="{ink}" stroke-width="{line:g}" stroke-linejoin="round"')
    if not labels:
        return
    anchors = []
    for name, _ in labels:
        bx, by, bz, a, b, c = apart[name]
        anchors.append(iso_kit.project(bx + a, by + b / 2, bz + c / 2, scale, origin))
    column = x + w - label_w + 60
    found = iso_kit.leaders(anchors, column, y + 18, y + h - 18, 44)
    if found is None:
        raise TextureError("引线会交叉或排不下：减少 label、加高 box，或给挡住的零件加 move")
    d = "".join("M" + "L".join(f"{_n(px)} {_n(py)}" for px, py in points) for points in found)
    s.parts.append(f'<path d="{d}" fill="none" stroke="{paper}" stroke-width="8"/>')
    s.parts.append(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2"/>')
    s.fill(dots((*p, 4.5) for p in anchors), ink)
    for (name, text), points in zip(labels, found):
        s.text(column, points[-1][1] + 8, text, 24, ink, 700 if name in hot else 500)


def draw_dimension(s: Sheet) -> None:
    """A bar chart drawn as dimension lines on a ruler: what is measured does not have to be a length."""
    import page_visuals  # noqa: PLC0415

    x, y, w, h = s.box
    items, focus, unit = s.raw.get("items") or [], str(s.raw.get("focus") or ""), str(s.raw.get("unit") or "")
    good = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0  # noqa: E731
    if not isinstance(items, list) or not 2 <= len(items) <= 7 or not all(
        isinstance(i, dict) and i.get("name") and good(i.get("value")) and isinstance(i.get("repeat", 1), int) and 1 <= i.get("repeat", 1) <= 12 for i in items
    ):
        raise TextureError("dimension 要 2–7 个 items，每个写 name 和大于 0 的 value，可加 repeat（1–12 的整数）")
    if focus and focus not in [i["name"] for i in items]:
        raise TextureError(f"focus {focus!r} 不在 items 里")
    longest = max(i["value"] * i.get("repeat", 1) for i in items)
    mark = s.raw.get("mark")
    if mark is not None and (not good(mark) or mark > longest * 1.2):
        raise TextureError("mark 要大于 0，且不能远远超出数据")
    longest = max(longest, mark or 0)
    step = next(m * 10 ** e for e in range(-3, 12) for m in (1, 2, 5) if longest / (m * 10 ** e) <= 5.001)
    end = math.ceil(longest / step - 1e-9) * step
    name_w = max(1.05 * page_visuals.text_width(str(i["name"]), 24, bold=True) for i in items) + 28
    tail = page_visuals.text_width(f"{end:g} {unit}".strip(), 20, bold=True) / 2 + 4
    start, scale = x + name_w, (w - name_w - tail) / end
    ruler = y + h - 52
    pitch = (ruler - y - 6) / len(items)
    if pitch < 44 or scale <= 0:
        raise TextureError("放不下：加大 box 或减少项目")
    ink = s.theme.text
    if mark is not None:
        at = start + mark * scale
        s.parts.append(f'<line x1="{_n(at)}" y1="{_n(y)}" x2="{_n(at)}" y2="{_n(ruler)}" stroke="{ink}" stroke-width="2" stroke-dasharray="2 7"/>')
    lines: dict[str, list[str]] = {}
    heads: dict[str, list[str]] = {}
    texts = []
    for index, item in enumerate(items):
        cy, color, label = y + pitch * (index + 0.5), s.accent if item["name"] == focus else ink, f"{item['value']:g}"
        s.text(x, cy + 8, str(item["name"]), 24, ink, 700 if item["name"] == focus else 500)
        half = page_visuals.text_width(label, 24, bold=True) / 2 + 9
        for turn in range(item.get("repeat", 1)):
            a, b = (start + item["value"] * k * scale for k in (turn, turn + 1))
            if b - a < 2 * half + 28:
                raise TextureError(f"{item['name']!r} 的一段太短，写不下数字：加宽 box 或减少 repeat")
            mid = (a + b) / 2
            lines.setdefault(color, []).extend(
                [f"M{_n(a)} {_n(cy - 17)}V{_n(cy + 17)}", f"M{_n(b)} {_n(cy - 17)}V{_n(cy + 17)}", f"M{_n(a + 10)} {_n(cy)}H{_n(mid - half)}", f"M{_n(mid + half)} {_n(cy)}H{_n(b - 10)}"])
            heads.setdefault(color, []).extend([polygon([(a, cy), (a + 13, cy - 5), (a + 13, cy + 5)]), polygon([(b, cy), (b - 13, cy - 5), (b - 13, cy + 5)])])
            texts.append((mid, cy + 9, label))
    for color, ds in lines.items():
        s.parts.append(f'<path d="{"".join(ds)}" fill="none" stroke="{color}" stroke-width="{3 if color != ink else 2}"/>')
        s.fill("".join(heads[color]), color)
    for tx, ty, label in texts:
        s.text(tx, ty, label, 24, ink, 700, "middle")
    count = round(end / step) * 5
    ticks = "".join(f"M{_n(start + end * scale * i / count)} {_n(ruler)}v{16 if i % 5 == 0 else 8}" for i in range(count + 1))
    s.parts.append(f'<path d="M{_n(start)} {_n(ruler)}H{_n(start + end * scale)}{ticks}" fill="none" stroke="{ink}" stroke-width="2"/>')
    for i in range(count // 5 + 1):
        value = step * i
        s.text(start + value * scale, ruler + 40, f"{value:g} {unit}".strip() if i else "0", 20, ink, 700 if value == mark else 400, "middle")


def draw_rays(s: Sheet) -> None:
    x, y, w, h = s.box
    count, lit = s.raw.get("count", 100), s.raw.get("lit", 0)
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (count, lit)) or not 8 <= count <= 120 or not 0 <= lit <= count:
        raise TextureError("count 要是 8–120 的整数，lit 是其中发亮的根数")
    full = s.raw.get("full", False)  # a whole ring that fills clockwise from twelve, or a half ring from the left
    outer = min(w, h) / 2 if full else min(w / 2, h)
    cx, cy, inner = x + w / 2, y + h / 2 if full else y + h, outer * 0.5
    step = (2 if full else 1) * math.pi / count

    def ray(index: int, reach: float, width: float) -> str:
        a = (-math.pi / 2 if full else math.pi) + step * (index + 0.5)
        half = step * width / 2
        return polygon([(cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in ((inner, a - half), (reach, a - half), (reach, a + half), (inner, a + half))])

    if lit < count:
        s.fill("".join(ray(i, outer * 0.86, 0.35) for i in range(lit, count)), s.theme.context_line)
    if lit:
        s.fill("".join(ray(i, outer, 0.7) for i in range(lit)), s.color("accent"))


def fan_rows(count: int, rows: list[float]) -> list[int]:
    """``count`` split over rows in proportion to their length; the parts always add up to ``count``."""
    whole, done, out = sum(rows), 0.0, [0]
    for row in rows:
        done += row
        out.append(round(count * done / whole))
    return [b - a for a, b in zip(out, out[1:])]


def heap_columns(count: int) -> list[int]:
    """Column heights that climb by one towards the wall; a number that is no full triangle lacks single balls on the slope."""
    size = math.ceil((math.sqrt(8 * count + 1) - 1) / 2)
    missing = size * (size + 1) // 2 - count
    return [height - (height <= missing) for height in range(1, size + 1)]


def draw_heap(s: Sheet) -> None:
    """Balls piled against a wall, one ball for one: those held up on the left, those that got past on the right."""
    x, y, w, h = s.box
    count, passed = s.raw.get("count"), s.raw.get("passed", 0)
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (count, passed)) or not 3 <= count <= 300 or not 0 <= passed <= 100:
        raise TextureError("count 要是 3–300 的整数（被挡住的），passed 是 0–100 的整数（过去的）")
    left = heap_columns(count)
    side = math.ceil(math.sqrt(passed))
    wall = 3.2  # in ball widths
    pitch = min(w / (len(left) + wall + (side + 0.4 if side else 0)), h / (max(left[-1], 1) + 0.3))
    if pitch < 9:
        raise TextureError("放不下：球会小到数不清，加大 box 或让一颗代表 10 个")
    floor, edge = y + h, x + pitch * len(left)

    def ball(column: float, row: int) -> str:
        return polygon(circle(column + pitch / 2, floor - pitch * (row + 0.5), pitch * 0.46, 32))

    s.fill("".join(ball(x + pitch * c, r) for c, height in enumerate(left) for r in range(height)), s.color("accent"))
    if passed:
        start = edge + pitch * (wall + 0.2)
        s.fill("".join(ball(start + pitch * (i // side), i % side) for i in range(passed)), s.color("accent"))
    top = floor - pitch * (left[-1] + 0.3)
    s.fill(polygon([(edge + pitch * 0.1, top), (edge + pitch * (wall - 0.1), top), (edge + pitch * (wall - 0.1), floor), (edge + pitch * 0.1, floor)]), s.color("context", "wall"))


def draw_gauge(s: Sheet) -> None:
    """A half disc on the floor; the sector from the left is exactly ``share`` of it."""
    x, y, w, h = s.box
    share = s.number("share", 0.5, 0.01, 0.99)
    radius, cx, cy = min(w / 2, h), x + w / 2, y + h

    def sector(a: float, b: float) -> str:
        steps = max(2, math.ceil((b - a) / math.pi * 60))
        return polygon([(cx, cy), *((cx - radius * math.cos(a + (b - a) * i / steps), cy - radius * math.sin(a + (b - a) * i / steps)) for i in range(steps + 1))])

    s.fill(sector(math.pi * share, math.pi), s.color("context", "rest"))
    s.fill(sector(0, math.pi * share), s.color("accent"))


def mountain(cx: float, base: float, h: float, w: float, colors: tuple[str, str, str, str], ribs: str = "", gold: str = "", seed: float = 0.0, skew: float = 0.0) -> list[tuple[str, str]]:
    """One mountain as (path, colour) pairs, exactly ``h`` high: an ochre foot, then three coats that hang down in lobes."""
    steps = 120
    shape = []
    for i in range(steps + 1):
        t = i / steps * 2 - 1
        u = min(1.0, abs(t - skew) / (1 - skew if t > skew else 1 + skew))
        v = (1 - u) ** 1.25 * (1 + 0.55 * u)
        v += 0.05 * math.sin(math.pi * u) * (abs(math.sin(u * 9 + seed)) - 0.5) * min(1.0, u * 5)
        shape.append((t, cx + t * w / 2, max(0.0, min(1.0, v))))
    parts = [(polygon([(x, base - h * v) for _, x, v in shape] + [(cx + w / 2, base), (cx - w / 2, base)]), colors[3])]
    lobes = max(3, round(w / 75))
    for level, (low, color) in enumerate(((0.30, colors[2]), (0.52, colors[1]), (0.75, colors[0]))):
        edge = [(x, v, low + 0.10 - 0.13 * abs(math.sin(math.pi * lobes * (1 - 0.18 * level) * (t - skew) / 2 + seed + level * 0.9))) for t, x, v in shape]
        coat = [point for point in edge if point[1] > point[2] + 0.002]
        if len(coat) > 2:
            parts.append((polygon([(x, base - h * v) for x, v, _ in coat] + [(x, base - h * hem) for x, _, hem in reversed(coat)]), color))
    if ribs and h > 90:
        path, top = "", cx + skew * w / 2
        for lean in (-0.62, -0.3, 0.04, 0.36, 0.66):
            left, right = [], []
            for step in range(13):
                q = step / 12
                down = 0.06 + q * (0.62 - 0.16 * abs(lean))
                x = top + lean * w * 0.36 * down**1.25 + math.sin(q * 5 + seed + lean * 4) * w * 0.008
                half = w * 0.0048 * math.sin(math.pi * min(1.0, q + 0.02))
                left.append((x - half, base - h * (1 - down) * 0.97))
                right.append((x + half, base - h * (1 - down) * 0.97))
            path += polygon(left + right[::-1])
        parts.append((path, ribs))
    if gold:
        crest = [(x, base - h * v) for _, x, v in shape if v > 0.3]
        parts.append((polygon(crest + [(x, y + 5) for x, y in reversed(crest)]), gold))
    return parts


def draw_peaks(s: Sheet) -> None:
    """Mountains on one horizon: the height is the value, the azurite one with a gold ridge is the point."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 10 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–10 座山")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每座山的 value 要是大于 0 的数字")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    spread = s.number("spread", 1.7, 0.8, 3.0)
    labels = any(i.get("label") for i in items)
    foot, head = 40.0 if any(names) else 0.0, 46.0 if labels else 0.0
    slot = w / (len(items) - 1 + spread)
    unit = (h - foot - head) / max(values)
    import chart_kit  # noqa: PLC0415

    base, c, mix = y + h - foot, s.theme, chart_kit._mix
    green, moss, border, paper = c.context_line, c.context, c.rule, c.bg
    s.parts.append(f'<path d="M{_n(x)} {_n(base)}H{_n(x + w)}" stroke="{border}" stroke-width="2" fill="none"/>')
    texts = []
    for i, item in enumerate(items):
        cx, tall = x + slot * (spread / 2 + i), values[i] * unit
        if item.get("bare"):
            coats, ribs = (mix(border, c.text, 0.28), mix(border, c.text, 0.12), border, mix(border, paper, 0.4)), mix(border, c.text, 0.45)
        elif names[i] == focus and focus:
            coats, ribs = (s.accent, green, moss, border), mix(s.accent, green, 0.35)
        else:
            coats, ribs = (green, moss, mix(moss, border, 0.5), border), mix(green, c.text, 0.2)
        gold = mix(border, "#8A5200", 0.4) if names[i] == focus and focus else ""
        for path, color in mountain(cx, base, tall, slot * spread, coats, ribs, gold, seed=i * 1.7 + float(s.raw.get("seed", 1)) - 1):
            s.fill(path, color)
        if item.get("label"):
            texts.append((cx, base - tall - 14, str(item["label"]), 32, 900))
        if names[i]:
            texts.append((cx, base + 32, names[i], 24, 700))
    for cx, ty, text, size, weight in texts:
        s.text(cx, ty, text, size, c.text, weight, "middle")


def draw_river(s: Sheet) -> None:
    """One stream from left to right; at each stop its width is the value, and between stops it changes smoothly."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–6 段水")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每段水的 value 要是大于 0 的数字")
    sway = s.number("sway", 14, 0, 80)
    if h - 2 * sway < 12:
        raise TextureError("box 太矮，放不下水的起伏；调小 sway 或加高 box")
    unit, part, phase = (h - 2 * sway) / max(values), w / len(items), float(s.raw.get("seed", 1))

    def bank(at: float) -> tuple[float, float]:
        place = at * len(items)  # the middle 60% of a stretch keeps its exact width
        i = min(len(items) - 1, int(place))
        inside, wide = place - i, values[i]
        near = i + 1 if inside > 0.8 else i - 1 if inside < 0.2 else i
        if 0 <= near < len(items) and near != i:
            share = (inside - 0.8) / 0.4 if inside > 0.8 else (0.2 - inside) / 0.4
            wide += (values[near] - wide) * (share * share * (3 - 2 * share))
        middle = y + h / 2 + sway * math.sin(at * w / 150 + phase)
        return middle - wide * unit / 2, middle + wide * unit / 2

    for i, item in enumerate(items):
        name = str(item.get("color") or s.raw.get("color") or "accent")
        color = "#8A6B3C" if name == "mud" else Sheet({"color": name}, s.box, s.id, s.theme, s.rnd, s.accent, s.surface).color("accent")
        edge = [(part * (i + k / 40) / w, x + part * (i + k / 40)) for k in range(41)]
        s.fill(polygon([(px, bank(at)[0]) for at, px in edge] + [(px, bank(at)[1]) for at, px in reversed(edge)]), color)


RAIL, RING = 26.0, 7.0  # how thick a transit line and the ring of a station are


def rail(points: list[Point], radius: float = 34.0) -> str:
    """The centre line of a transit line: straight runs at 0, 45 or 90 degrees, rounded where it turns."""
    path = f"M{_n(points[0][0])} {_n(points[0][1])}"
    for before, corner, after in zip(points, points[1:], points[2:]):
        reach = min(radius, math.dist(before, corner) / 2, math.dist(corner, after) / 2)
        (ax, ay), (bx, by) = ((corner[0] + (p[0] - corner[0]) * reach / math.dist(p, corner), corner[1] + (p[1] - corner[1]) * reach / math.dist(p, corner)) for p in (before, after))
        path += f"L{_n(ax)} {_n(ay)}Q{_n(corner[0])} {_n(corner[1])} {_n(bx)} {_n(by)}"
    return path + f"L{_n(points[-1][0])} {_n(points[-1][1])}"


def _run(s: Sheet, points: list[Point], color: str, width: float = RAIL) -> None:
    s.parts.append(f'<path d="{rail(points)}" fill="none" stroke="{color}" stroke-width="{_n(width)}"/>')


def _station(s: Sheet, x: float, y: float, r: float = 21.0) -> None:
    s.parts.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="#FFFFFF" stroke="{s.theme.text}" stroke-width="{_n(RING)}"/>')


def _line_color(s: Sheet, item: dict[str, Any]) -> str:
    number = item.get("line", 1)
    if isinstance(number, bool) or not isinstance(number, int) or not 1 <= number <= 1 + len(s.theme.context_ramp):
        raise TextureError(f"line 要是 1–{1 + len(s.theme.context_ramp)} 的整数，1 是主线")
    return (s.accent, *s.theme.context_ramp)[number - 1]


def draw_track(s: Sheet) -> None:
    """One trip from left to right: every stretch is as long as its value, and a new line starts at each station."""
    from page_visuals import text_width  # noqa: PLC0415

    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 7 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–7 段路")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每段路的 value 要是大于 0 的数字")
    rest = s.number("rest", 0, 0, 1e9)
    total = sum(values) + rest
    scale = s.number("scale", total, 1e-9, 1e12)
    if total > scale * 1.0001:
        raise TextureError(f"整条线合计 {total:g}，超过了 scale {scale:g}；两条线要比长短时，scale 都写最长那条的合计")
    pad = 21.0 + RING / 2  # the end stations stay inside the box
    unit = (w - 2 * pad) / scale
    named = any(i.get("name") for i in items)
    climb = s.number("climb", 60 if len(items) > 1 else 0, 0, 160)
    need = climb + 2 * pad + (named + (named and climb > 0)) * 40
    if h < need:
        raise TextureError(f"box 高度至少要 {math.ceil(need)}")
    high = y + (h - climb) / 2
    levels = [high + (climb if i % 2 == 0 else 0) for i in range(len(items))] if len(items) > 1 else [y + h / 2 + (20 if named else 0)]
    ticks = bool(s.raw.get("ticks"))
    if ticks and (any(v != int(v) for v in values) or unit < 22):
        raise TextureError("ticks 是一个白点一个单位：value 要是整数，而且每个单位至少 22px 宽")
    at, height, spots, stations, words = x + pad, levels[0], [], [(x + pad, levels[0])], []
    for item, value, level in zip(items, values, levels):
        end, slope = at + value * unit, abs(level - height)
        if end - at < slope + 24:
            raise TextureError(f"「{item.get('name') or value}」这段太短，放不下转弯；调小 climb 或加宽 box")
        _run(s, [(at, height), (at + slope, level), (end, level)] if slope else [(at, level), (end, level)], _line_color(s, item))
        if ticks:
            for step in range(1, int(value)):
                along = step * unit
                spots.append((at + along, height + (level - height) * min(1.0, along / slope) if slope else level, 5.0))
        if item.get("name"):
            text = f"{item['name']} {item.get('label') or f'{value:g} ' + str(s.raw.get('unit') or '')}".strip()
            below = climb > 0 and level > high
            words.append(((at + slope + end) / 2, level + 52 if below else level - 32, text, end - at - slope))
        at, height = end, level
        stations.append((at, height))
    if rest:
        s.parts.append(f'<path d="M{_n(at)} {_n(height)}L{_n(at + rest * unit)} {_n(height)}" fill="none" stroke="{s.theme.rule}" stroke-width="10" stroke-dasharray="1 22" stroke-linecap="round"/>')
        if s.raw.get("rest_end", True):
            stations.append((at + rest * unit, height))
    if spots:
        s.fill(dots(spots), "#FFFFFF")
    for sx, sy in stations:
        _station(s, sx, sy)
    for cx, ty, text, room in words:
        size = s.number("size", 26, 20, 40)
        if text_width(text, size, bold=True) > room + 40:
            raise TextureError(f"「{text}」比这段路还宽；写短一点，或加宽 box")
        s.text(cx, ty, text, size, s.theme.text, 900, "middle")


def draw_merge(s: Sheet) -> None:
    """Several lines run into the main one, and it goes on alone from stop to stop: one line for one thing merged."""
    from page_visuals import text_width  # noqa: PLC0415

    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 7 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–7 条线")
    names = [str(i.get("name") or "") for i in items]
    main = str(s.raw.get("main") or names[len(names) // 2])
    if main not in names:
        raise TextureError(f"main「{main}」不在 items 里")
    stops = s.raw.get("stops") or [1]
    if not isinstance(stops, list) or len(stops) > 6 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in stops) or stops != sorted(set(stops)):
        raise TextureError("stops 是 1–6 个站的位置，0 是并线处，1 是终点，从小到大")
    gap = (h - 60) / (len(items) - 1)
    if gap < RAIL + 12:
        raise TextureError(f"{len(items)} 条线挤在一起了；box 高度至少要 {math.ceil((RAIL + 12) * (len(items) - 1) + 60)}")
    keep = names.index(main)
    rows = [y + 30 + gap * i for i in range(len(items))]
    room = max(text_width(n, 26, bold=True) for n in names)
    left = x + (room + 18 if room else 0)
    joined = left + s.number("lead", 90, 40, 600) + max(abs(r - rows[keep]) for r in rows)
    end = x + w - 32
    if joined + 60 > end:
        raise TextureError("box 太窄，并线以后没有地方走了")
    for i in sorted(range(len(items)), key=lambda i: (i == keep, -abs(i - keep))):
        drop = abs(rows[i] - rows[keep])
        bend = joined - max(abs(r - rows[keep]) for r in rows)
        path = [(left, rows[i]), (bend, rows[i]), (bend + drop, rows[keep]), (min(end, bend + drop + 50), rows[keep])] if drop else [(left, rows[i]), (joined + (end - joined) * stops[-1], rows[i])]
        _run(s, path, _line_color(s, items[i]))
        if names[i]:
            s.text(x, rows[i] + 9, names[i], 26, s.theme.text, 900)
    for stop in stops:
        _station(s, joined + (end - joined) * stop, rows[keep], 28.0 if stop == 0 else 21.0)


# --- pixel art: every shape is a set of cells on one grid, and all cells of a colour are one path

SPRITES: dict[str, tuple[str, ...]] = {  # V hood, D its shadow, C face, K eyes, Y belt; P pole, R flag; X heart
    "stand": (".V......V.", ".VV.VV.VV.", ".VVVVVVVV.", ".VCCCCCCV.", ".VCKCCKCV.", ".VCCCCCCV.", "..VVVVVV..", "..VYYYYV..", "..DD..DD.."),
    "walk": (".V......V.", ".VV.VV.VV.", ".VVVVVVVV.", ".VCCCCCCV.", ".VCCKCKCV.", ".VCCCCCCV.", "..VVVVVVV.", "..VYYYYV..", ".DD...DD.."),
    "jump": (".V......V.", ".VV.VV.VV.", "VVVVVVVVVV", "VVCCCCCCVV", ".VCCKCKCV.", ".VCCCCCCV.", "..VVVVVV..", "..VYYYYVD.", ".DD......."),
    "fall": ("V.V....V.V", "V.VVVVVV.V", "VVVVVVVVVV", ".VCCCCCCV.", ".VCKCCKCV.", ".VCCKKCCV.", "..VVVVVV..", "..VYYYYV..", "..D....D.."),
    "flag": ("PRRRR..", "PRRRRR.", "PRRRRRR", "PRRRRR.", "PRRRR..", "P......", "P......", "P......", "P......", "P......"),
    "heart": (".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."),
}
HOOD, HOOD_SHADE, SUN = "#8F7BFF", "#5E4BC4", "#FFC93C"


def pixels(cells: Iterable[tuple[int, int]], size: float, x: float = 0.0, y: float = 0.0) -> str:
    """One path for a set of (column, row) cells; equal runs in neighbouring rows become one rectangle."""
    rows: dict[int, set[int]] = {}
    for column, row in cells:
        rows.setdefault(row, set()).add(column)
    runs: dict[tuple[int, int], list[int]] = {}
    for row, columns in rows.items():
        for column in columns:
            if column - 1 not in columns:
                end = column
                while end in columns:
                    end += 1
                runs.setdefault((column, end), []).append(row)
    out = []
    for (a, b), lines in runs.items():
        lines.sort()
        for row in lines:
            if row - 1 not in lines:
                last = row
                while last in lines:
                    last += 1
                out.append((row, a, f"M{_n(x + a * size)} {_n(y + row * size)}H{_n(x + b * size)}V{_n(y + last * size)}H{_n(x + a * size)}Z"))
    return "".join(path for *_, path in sorted(out))


def sprite(name: str, x: float, y: float, size: float, theme: Any, mirror: bool = False, color: str = "") -> list[tuple[str, str]]:
    """A figure as (path, colour) pairs. ``x, y`` is the top left; ``color`` replaces the flag or the heart's own colour."""
    from chart_kit import contrast  # noqa: PLC0415

    light, dark = (theme.text, theme.bg) if contrast(theme.text, "#000000") > contrast(theme.bg, "#000000") else (theme.bg, theme.text)
    colors = {"V": HOOD, "D": HOOD_SHADE, "C": light, "K": dark, "Y": SUN, "P": theme.text, "R": color or theme.context, "X": color or theme.accent}
    art = [row[::-1] if mirror else row for row in SPRITES[name]]
    return [(pixels([(i, j) for j, row in enumerate(art) for i, cell in enumerate(row) if cell == key], size, x, y), colors[key]) for key in colors if any(key in row for row in art)]


def brick_wall(count: int, columns: int, x: float, base: float, size: float, first: int = 0) -> str:
    """``count`` separate bricks, row by row from the floor, left to right; ``first`` skips the places already taken."""
    side = size - 2
    return "".join(
        f"M{_n(x + i % columns * size + 1)} {_n(base - (i // columns + 1) * size + 1)}h{_n(side)}v{_n(side)}h-{_n(side)}Z" for i in range(first, first + count))


def _whole(value: Any, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def draw_bricks(s: Sheet) -> None:
    """Stacks of bricks on one floor, one brick for one; the hero can stand on top of a stack."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 8 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–8 堆砖")
    if any(not _whole(i.get("value"), 1, 400) for i in items) or sum(i["value"] for i in items) > 600:
        raise TextureError("一块砖代表一个：value 要是 1–400 的整数，合计不超过 600；数目太大时让一块代表 10 个或 100 个，并写进注脚")
    if any(not _whole(i.get("lit", 0), 0, i["value"]) for i in items):
        raise TextureError("lit 是其中变成重点色的块数，要是 0 到 value 之间的整数")
    names = [str(i.get("name") or "") for i in items]
    focus, hero = str(s.raw.get("focus") or ""), str(s.raw.get("hero") or "")
    for key, name in (("focus", focus), ("hero", hero)):
        if name and name not in names:
            raise TextureError(f"{key}「{name}」不在 items 里")
    wide = [i.get("columns", s.raw.get("columns", 5)) for i in items]
    if any(not _whole(c, 1, 40) for c in wide):
        raise TextureError("columns（每排几块）要是 1–40 的整数")
    gap, pixel = s.number("gap", 1, 0, 12), s.number("cell", 8, 3, 16)
    rows = [math.ceil(i["value"] / c) for i, c in zip(items, wide)]
    foot, head = 44.0 if any(names) else 0.0, 56.0 if any(i.get("label") for i in items) else 0.0
    figure = [9 * pixel if hero and n == hero else 0.0 for n in names]
    size = math.floor(min(w / (sum(wide) + gap * (len(items) - 1)), *((h - foot - head - f) / r for r, f in zip(rows, figure))))
    if size < 7:
        raise TextureError("放不下：砖会小到数不清，加大 box、调整 columns，或让一块代表 10 个")
    base = y + h - foot
    left = x
    normal, lit, texts = "", "", []
    figures: list[tuple[str, str]] = []
    for item, name, columns, tall, body in zip(items, names, wide, rows, figure):
        value, red = item["value"], item["value"] if focus and name == focus else item.get("lit", 0)
        normal += brick_wall(value - red, columns, left, base, size)
        lit += brick_wall(red, columns, left, base, size, value - red)
        top = base - tall * size
        if body:
            top_row = value - (tall - 1) * columns  # stand on the unfinished top row when it carries the hero, else beside it
            span, feet, start = top_row * size, top, left
            if top_row < columns and span < 8 * pixel <= (columns - top_row) * size:
                span, feet, start = (columns - top_row) * size, top + size, left + span
            figures += sprite("stand", start + (span - 10 * pixel) / 2, feet - 9 * pixel, pixel, s.theme)
            top = min(top, feet - 9 * pixel)
        middle = left + columns * size / 2
        if item.get("label"):
            texts.append((middle, top - 16, str(item["label"]), 40, 900))
        if name:
            texts.append((middle, base + 34, name, 24, 700))
        left += (columns + gap) * size
    for path, color in ((normal, s.color("context")), (lit, s.color("accent", "lit_color")), *figures):
        if path:
            s.fill(path, color)
    for cx, ty, text, letters, weight in texts:
        s.text(cx, ty, text, letters, s.theme.text, weight, "middle")


def draw_level(s: Sheet) -> None:
    """A strip of a side-scrolling level: every pit is exactly as many tiles wide as its number."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 24 or not all(isinstance(i, dict) and ("land" in i) != ("pit" in i) for i in items):
        raise TextureError("items 要有 1–24 段，每段写 land（地面格数）或 pit（坑的格数）其中一个")
    counts = [i.get("land", i.get("pit")) for i in items]
    if any(not _whole(c, 1, 60) for c in counts):
        raise TextureError("land 和 pit 是格数，要是 1–60 的整数")
    tile, pixel, depth = s.number("tile", 32, 8, 96), s.number("cell", 8, 3, 16), s.number("depth", 4, 1, 20)
    if sum(counts) * tile > w + 0.5:
        raise TextureError(f"{sum(counts)} 格放不进 box；tile 最大 {math.floor(w / sum(counts))}")
    top = y + h - depth * tile
    if top - y < 0:
        raise TextureError("depth 太深，地面高过了 box；减少 depth 或调小 tile")
    from chart_kit import _mix  # noqa: PLC0415

    grass, shade, soil = s.color("context"), s.theme.context_line, s.theme.rule
    cells: list[tuple[str, list[tuple[int, int]]]] = [(grass, []), (shade, []), (_mix(soil, "#1E0010", 1 / 3), [])]
    dirt, fill, pads, dots = "", "", "", ""
    figures: list[tuple[str, str]] = []
    left, high = x, round(depth * tile / pixel)
    for number, (item, count) in enumerate(zip(items, counts)):
        right = x + w if number == len(items) - 1 and "land" in item else left + count * tile
        middle, pose = (left + right) / 2, item.get("hero")
        if pose is not None and (pose not in ("stand", "walk", "jump", "fall", "back")):
            raise TextureError("hero 要是 stand、walk、back、jump 或 fall")
        if "land" in item:
            dirt += f"M{_n(left)} {_n(top)}H{_n(right)}V{_n(y + h)}H{_n(left)}Z"
            a, b = round((left - x) / pixel), round((right - x) / pixel)
            for i in range(a, b):
                cells[0][1].extend([(i, 0), (i, 1)])
                cells[1][1].extend([(i, 2)] + ([(i, 3)] if i % 5 in (1, 2) else []))
                cells[2][1].extend((i, j) for j in range(5, high) if (i // 2 * 7919 ^ j * 104729) % 101 < 7)
            if item.get("flag"):
                at = right - 9 * pixel if pose in ("stand", "walk") else middle - 3 * pixel
                figures += sprite("flag", at, top - 10 * pixel, pixel, s.theme, color=s.theme.context_line if item["flag"] == "off" else "")
            if pose:
                at = min(right - 12 * pixel, middle) - 8 * pixel if item.get("flag") else right - 11 * pixel if pose == "walk" else middle - 5 * pixel
                figures += sprite("walk" if pose == "back" else pose, at, top - (14 if pose == "jump" else 9) * pixel, pixel, s.theme, mirror=pose == "back")
        else:
            inside, pad, jump = item.get("bricks", 0), item.get("pad", 0), item.get("jump", 0)
            if not _whole(inside, 0, count * int(depth)):
                raise TextureError(f"坑里最多放 {count * int(depth)} 块砖（宽 × depth）")
            if not _whole(pad, 0, count - 2 if count > 2 else 0):
                raise TextureError("pad 是坑中间垫的格数，两边至少各留一格")
            if not _whole(jump, 0, 60):
                raise TextureError("jump 是一次能跳的格数，要是 0–60 的整数")
            fill += brick_wall(inside, count, left, y + h, tile)
            pads += brick_wall(pad, pad or 1, left + (count - pad) // 2 * tile, top + tile, tile)
            if jump:  # a dotted jump, taken from the left edge and exactly that long at ground level
                reach, tall = jump * tile, min(top - y - 10 * pixel, jump * tile * 0.36)
                if tall < pixel * 3:
                    raise TextureError("地面上方太矮，画不下跳跃的弧线；加高 box 或减少 depth")
                steps = max(6, round(reach / (pixel * 4)))
                for k in range(1, steps + 1):
                    u = k / steps
                    px, py = left + reach * u - pixel / 2, top - 4 * tall * u * (1 - u) - pixel
                    dots += f"M{_n(px)} {_n(round((py - top) / pixel) * pixel + top)}h{_n(pixel)}v{_n(pixel)}h-{_n(pixel)}Z"
            if pose == "fall":
                figures += sprite("fall", middle - 5 * pixel, min(top + 2 * pixel, y + h - 9 * pixel), pixel, s.theme)
            elif pose:
                figures += sprite(pose if pose != "back" else "walk", middle - 5 * pixel, top - (9 if pad else 15) * pixel, pixel, s.theme, mirror=pose == "back")
        left = right
    if dirt:
        s.fill(dirt, soil)
    for color, group in cells:
        if group:
            s.fill(pixels(group, pixel, x, top), color)
    for path, color in ((fill, s.accent), (pads, SUN), (dots, s.theme.text), *figures):
        if path:
            s.fill(path, color)


# ---------------------------------------------------------------- leaded glass

UNLIT = "#8E9096"  # glass that is not there yet; the same grey in every style
Pane = list[tuple[Point, float]]  # corner, and how wide the lead is on the edge that starts there


def _centre(points: list[Point]) -> Point:
    return sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)


def _split(pane: Pane, normal: Point, share: float, lead: float) -> tuple[Pane, Pane]:
    """One straight cut across a convex pane; the first part has ``share`` of the area."""
    corners = [p for p, _ in pane]
    along = [p[0] * normal[0] + p[1] * normal[1] for p in corners]

    def parts(at: float) -> list[Pane]:
        out: list[Pane] = []
        for sign in (-1, 1):
            side: Pane = []
            for (a, width), (b, _), u, v in zip(pane, pane[1:] + pane[:1], along, along[1:] + along[:1]):
                u, v = sign * (u - at), sign * (v - at)
                if u >= 0:
                    side.append((a, width))
                if u * v < 0:
                    k = u / (u - v)
                    side.append(((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), lead if u > 0 else width))
            out.append(side)
        return out

    low, high, whole = min(along), max(along), area(corners)
    for _ in range(34):
        middle = (low + high) / 2
        low, high = (low, middle) if area([p for p, _ in parts(middle)[0]]) > share * whole else (middle, high)
    first, second = parts((low + high) / 2)
    return first, second


def seen(pane: Pane) -> list[Point]:
    """The glass that is left once the lead has covered half its width along every edge."""
    out = corners = [p for p, _ in pane]
    turn = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(corners, corners[1:] + corners[:1])) > 0 else -1
    for (a, width), (b, _) in zip(pane, pane[1:] + pane[:1]):
        length = math.dist(a, b)
        if length < 1e-6 or not width:
            continue
        nx, ny = -(b[1] - a[1]) / length * turn, (b[0] - a[0]) / length * turn
        ox, oy, far = a[0] + nx * width / 2, a[1] + ny * width / 2, 4000.0
        ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        out = overlap(out, [(ox - ux * far, oy - uy * far), (ox + ux * far, oy + uy * far), (ox + ux * far + nx * far, oy + uy * far + ny * far), (ox - ux * far + nx * far, oy - uy * far + ny * far)])
    return out


def _plan(pane: Pane, weights: list[float], rnd: random.Random, lead: float, upright: bool = False) -> Any:
    """Where to cut, decided once: (how many go to the first side, direction of the cut, first side, second side)."""
    if len(weights) == 1:
        return None
    total, best = sum(weights), 1
    for k in range(1, len(weights)):
        if abs(sum(weights[:k]) / total - 0.5) < abs(sum(weights[:best]) / total - 0.5):
            best = k
    xs, ys = [p[0] for p, _ in pane], [p[1] for p, _ in pane]
    across = upright or max(xs) - min(xs) >= 1.05 * (max(ys) - min(ys))
    tilt = math.radians(rnd.choice((-1, 1)) * (rnd.uniform(3, 7) if upright else rnd.uniform(8, 22)))
    normal = (math.cos(tilt), math.sin(tilt)) if across else (math.sin(tilt), math.cos(tilt))
    first, second = _split(pane, normal, sum(weights[:best]) / total, lead)
    return best, normal, _plan(first, weights[:best], rnd, lead, upright), _plan(second, weights[best:], rnd, lead, upright)


def _cut_up(pane: Pane, weights: list[float], plan: Any, lead: float) -> list[Pane]:
    if plan is None:
        return [pane]
    k, normal, one, two = plan
    first, second = _split(pane, normal, sum(weights[:k]) / sum(weights), lead)
    return _cut_up(first, weights[:k], one, lead) + _cut_up(second, weights[k:], two, lead)


def leaded(pane: Pane, shares: list[float], pieces: list[int], rnd: random.Random, lead: float = 16.0, thin: float = 8.0, upright: bool = False) -> list[list[Pane]]:
    """Cut one window into a pane per share, each again into ``pieces``.

    What is exact is the glass you can see: the lead takes more from small panes than from big ones, so the
    cuts are moved until the visible areas, not the cut ones, are in proportion.
    """
    plan = _plan(pane, shares, rnd, lead, upright)
    parts = [[1.0] if n == 1 else [rnd.uniform(1.5, 1.9) * (n - 1), *(rnd.uniform(0.6, 1.0) for _ in range(n - 1))] for n in pieces]
    inner = [_plan(p, w, rnd, thin) for p, w in zip(_cut_up(pane, shares, plan, lead), parts)]
    aim, out = list(shares), []
    for _ in range(60):
        out = [_cut_up(p, w, i, thin) for p, w, i in zip(_cut_up(pane, aim, plan, lead), parts, inner)]
        glass = [sum(area(seen(p)) for p in group) for group in out]
        if min(glass) <= 0:
            raise TextureError("放不下：最小的一块玻璃被铅条盖住了；加大 box，或把小项合并")
        ratio = [s / sum(shares) * sum(glass) / g for s, g in zip(shares, glass)]
        if max(abs(r - 1) for r in ratio) < 2e-5:
            break
        aim = [a * r for a, r in zip(aim, ratio)]
    return out


def seat(glass: list[Point], width: float, height: float, pad: float = 24.0) -> Point | None:
    """Top left corner of a block of words that fits on this pane, near its middle; None when it does not fit."""
    (cx, cy), inside = _centre(glass), []
    xs, ys = [p[0] for p in glass], [p[1] for p in glass]
    turn = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(glass, glass[1:] + glass[:1])) > 0 else -1

    def deep(px: float, py: float) -> float:
        return min(turn * ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / (math.dist(a, b) or 1) for a, b in zip(glass, glass[1:] + glass[:1]) if math.dist(a, b) > 0.01)

    for i in range(25):
        for j in range(25):
            left, top = min(xs) + (max(xs) - min(xs)) * i / 24, min(ys) + (max(ys) - min(ys)) * j / 24
            if min(deep(px, py) for px in (left, left + width) for py in (top, top + height)) >= pad:
                inside.append((math.dist((left + width / 2, top + height / 2), (cx, cy)), left, top))
    return min(inside)[1:] if inside else None


def _lead_color(s: Sheet) -> str:
    from chart_kit import _luminance  # noqa: PLC0415

    return min((s.theme.bg, s.theme.text), key=_luminance)


def _ink_on(s: Sheet, color: str) -> str:
    from chart_kit import contrast  # noqa: PLC0415

    return max((s.theme.text, s.theme.bg), key=lambda ink: contrast(ink, color))


def _glass_colors(s: Sheet) -> tuple[str, ...]:
    """Accent first, then the ordinary panes; a pane as dark as the lead would vanish into it, so it is lightened."""
    from chart_kit import _mix, contrast  # noqa: PLC0415

    lead = _lead_color(s)
    return tuple(c if contrast(c, lead) >= 1.35 else _mix(c, "#FFFFFF", 0.3) for c in (s.accent, *s.theme.context_ramp))


def _glass_color(s: Sheet, number: Any) -> str:
    colors = _glass_colors(s)
    if not _whole(number, 1, len(colors)):
        raise TextureError(f"color 要是 1–{len(colors)} 的整数，1 是重点色")
    return colors[number - 1]


def _frame(s: Sheet) -> Pane:
    """The whole window. On a dark page the lead is the page itself; on a light one it is drawn, with a frame."""
    x, y, w, h = s.box
    lead = _lead_color(s)
    edge = 0.0
    if lead != s.theme.bg:
        s.parts.append(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" fill="{lead}"/>')
        edge = 24.0
    return [((x, y), edge), ((x + w, y), edge), ((x + w, y + h), edge), ((x, y + h), edge)]


def sunlit(color: str) -> str:
    """The same glass with the sun behind it: one step lighter, just as strong."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, light, strong = colorsys.rgb_to_hls(r, g, b)
    return "#" + "".join(f"{round(c * 255):02X}" for c in colorsys.hls_to_rgb(hue, light + (0.97 - light) * (0.22 if light < 0.45 else 0.32), strong * (0.62 if light < 0.45 else 1)))


def _paint(s: Sheet, panes: list[tuple[list[Point], str]], sun: set[str]) -> None:
    """One shape per colour, and a slanting band of light, coming in from the right, over the colours in ``sun``."""
    x, y, w, h = s.box
    band = [(x + w, y - h * 0.1), (x + w, y + h * 0.36), (x + w - 1.5 * h, y + h * 1.36), (x + w - 2.3 * h, y + h * 1.36)]
    base: dict[str, str] = {}
    lit: dict[str, str] = {}
    for glass, color in panes:
        base[color] = base.get(color, "") + polygon(glass)
        if color in sun and len(ray := overlap(glass, band)) > 2 and area(ray) > 30:
            lit[color] = lit.get(color, "") + polygon(ray)
    for color, d in base.items():
        s.fill(d, color)
    for color, d in lit.items():
        s.fill(d, sunlit(color))


def draw_panes(s: Sheet) -> None:
    """Shares of a whole as leaded glass: the glass you see is exactly the share, grey is what nobody has given yet."""
    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–6 份；再多就看不出谁大谁小，把小项合并成“其他”")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in values):
        raise TextureError("每份的 value 要是大于 0 的数字：玻璃露出来的面积就是它")
    if min(values) < 0.03 * sum(values):
        raise TextureError("有一份不到 3%，切出来是一条缝；合并小项，或改用条形图")
    pieces = [i.get("pieces", 1) for i in items]
    if any(not _whole(p, 1, 6) for p in pieces):
        raise TextureError("pieces 是同一份里再分几块，要是 1–6 的整数")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    ramp, colors = iter(_glass_colors(s)[1:]), []
    for item, name in zip(items, names):
        if item.get("todo") and focus and name == focus:
            raise TextureError("重点那份不能同时是没做到的灰玻璃")
        colors.append(UNLIT if item.get("todo") else s.accent if focus and name == focus else _glass_color(s, item["color"]) if "color" in item else next(ramp, None))
    if None in colors:
        raise TextureError("颜色不够分：最多四份普通玻璃，再加一份重点、一份灰的")
    labels = [str(i["label"]) if i.get("label") is not None else f"{v / sum(values) * 100:.0f}%" for i, v in zip(items, values)]
    whole, lead, big = _frame(s), s.number("lead", 16, 6, 30), s.number("size", 132, 50, 200)
    while True:
        groups = [[seen(p) for p in group] for group in leaded(whole, [float(v) for v in values], pieces, random.Random(f"panes:{s.raw.get('seed', 1)}"), lead)]
        words = [_words(max(group, key=area), label, name, big if color == s.accent else 50.0) for group, label, name, color in zip(groups, labels, names, colors)]
        tight = next((i for i, w in enumerate(words) if w is None), None)
        if tight is None:
            break
        if pieces[tight] == 1:
            raise TextureError(f"「{names[tight] or labels[tight]}」写不进自己那块玻璃；写短一点，加大 box，或把 name、label 留空、字写在窗外")
        pieces[tight] -= 1  # fewer seams, a larger pane for the words
    _paint(s, [(g, c) for group, c in zip(groups, colors) for g in group], {s.accent} if s.raw.get("light", True) else set())
    for (left, top, size), label, name, color in zip(words, labels, names, colors):
        ink, base = _ink_on(s, color), top + (0.74 * size if label else -14)
        if label:
            s.text(left, base, label, size, ink, 900)
        if name:
            s.text(left + (2 if label else 0), base + 38, name, 26, ink, 700)


def _words(glass: list[Point], label: str, name: str, largest: float) -> tuple[float, float, float] | None:
    """Where the number and its name go on a pane, and how large the number can be."""
    from page_visuals import text_width  # noqa: PLC0415

    if not label and not name:
        return 0.0, 0.0, 50.0
    for size in dict.fromkeys(min(z, largest) for z in (largest, 110.0, 92.0, 72.0, 50.0)):
        wide = 1.04 * max(text_width(label, size, bold=True), text_width(name, 26, bold=True))
        if spot := seat(glass, wide, (0.74 * size if label else 0) + (40 if name else 0)):
            return *spot, size
    return None


def draw_window(s: Sheet) -> None:
    """One window in stages, a pane for a pane: loose pieces, then set but still grey, then lit."""
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 5 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–5 段，每段写 panes（几块）和 lit（亮了几块）")
    if any(not _whole(i.get("panes"), 1, 120) for i in items) or sum(i["panes"] for i in items) > 120:
        raise TextureError("一块玻璃代表一个：panes 要是 1–120 的整数，合计不超过 120")
    fill = str(s.raw.get("fill") or "scatter")
    if fill not in ("scatter", "left", "right"):
        raise TextureError("fill 要是 scatter、left 或 right：先亮哪一边")
    plans = []
    for item in items:
        lit = item.get("lit", 0)
        lit = [{"color": item.get("color", 2), "count": lit}] if not isinstance(lit, list) else lit
        if not all(isinstance(g, dict) and _whole(g.get("count"), 0, item["panes"]) for g in lit) or sum(g["count"] for g in lit) > item["panes"]:
            raise TextureError("lit 是亮了的块数，或 [{color, count}]，合计不能超过 panes")
        if item.get("loose") and sum(g["count"] for g in lit):
            raise TextureError("loose 是还散着的碎片，不能同时亮着")
        plans.append([_glass_color(s, g.get("color", 2)) for g in lit for _ in range(g["count"])])
    lead = s.number("lead", 16, 6, 30)
    stages = _cut_up(whole := _frame(s), counts := [float(i["panes"]) for i in items], _plan(whole, counts, s.rnd, lead, True), lead)
    out: list[tuple[list[Point], str]] = []
    holes = ""
    for item, stage, colors in zip(items, stages, plans):
        hand = random.Random(f"window:{s.raw.get('seed', 1)}")  # the same window every time: equal stages are cut alike
        cells = [seen(group[0]) for group in leaded(stage, [1.0] * item["panes"], [1] * item["panes"], hand, s.number("thin", 9, 4, 20))]
        if min(area(c) for c in cells) < 500:
            raise TextureError("放不下：玻璃会小到数不清，加大 box，或让一块代表 10 个")
        if item.get("loose"):
            holes += polygon(seen(stage))
            cells = [_loose(c, seen(stage), hand) for c in cells]
        order = list(range(len(cells)))
        if fill == "scatter":
            hand.shuffle(order)
        else:
            order.sort(key=lambda i: _centre(cells[i])[0], reverse=fill == "right")
        shade = dict(zip(order, colors))
        out += [(c, shade.get(i, UNLIT)) for i, c in enumerate(cells)]
    if holes:  # what is outside: a night sky, darker towards the ground
        from chart_kit import _mix  # noqa: PLC0415

        x, y, w, h = s.box
        night = s.color("surface", "night")
        s.fill(holes, night)
        dusk = [overlap(seen(stage), [(x, y + h * 0.42), (x + w, y + h * 0.42 - w * 0.3), (x + w, y + h), (x, y + h)]) for item, stage in zip(items, stages) if item.get("loose")]
        s.fill("".join(polygon(d) for d in dusk if d), _mix(night, _lead_color(s), 0.3))
    _paint(s, out, set(_glass_colors(s)) if s.raw.get("light", True) else set())


def _loose(glass: list[Point], hole: list[Point], rnd: random.Random) -> list[Point]:
    """A piece that has come out of its place: smaller, turned a little, still inside the hole."""
    (cx, cy), turn, small = _centre(glass), math.radians(rnd.choice((-1, 1)) * rnd.uniform(6, 20)), 0.72
    for _ in range(12):
        c, k = math.cos(turn) * small, math.sin(turn) * small
        piece = [(cx + (x - cx) * c - (y - cy) * k, cy + (x - cx) * k + (y - cy) * c) for x, y in glass]
        if abs(area(overlap(piece, hole)) - area(piece)) < 1:
            return piece
        turn, small = turn * 0.7, small * 0.95
    return piece


# ---------------------------------------------------------------- botanical plates
# half width of a leaf along its midrib, as a share of its widest point
LEAVES: dict[str, tuple[float, float, float, tuple[Point, ...]]] = {  # width ÷ length, wave, waves along one edge, outline
    "chilli": (0.46, 0.0, 0.0, ((0, 0), (0.035, 0.34), (0.1, 0.68), (0.2, 0.93), (0.32, 1), (0.46, 0.92), (0.6, 0.72), (0.73, 0.46), (0.85, 0.22), (0.94, 0.07), (1, 0))),
    "coffee": (0.42, 0.045, 4.5, ((0, 0), (0.05, 0.2), (0.14, 0.52), (0.26, 0.83), (0.4, 0.99), (0.54, 0.98), (0.68, 0.8), (0.8, 0.5), (0.88, 0.22), (0.94, 0.09), (1, 0))),
}


def _between(table: tuple[Point, ...], u: float) -> float:
    for (a, p), (b, q) in zip(table, table[1:]):
        if u <= b:
            k = (u - a) / (b - a)
            return p + (q - p) * k * (1 if p < q else k ** 0.12)
    return 0.0


def _round(points: list[Point], first: bool = True) -> str:
    """A smooth path through the points."""
    ends = [points[0], *points, points[-1]]
    out = f"M{_n(points[0][0])} {_n(points[0][1])}" if first else ""
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        spots = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), (c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6), c
        out += "C" + " ".join(f"{_n(p)} {_n(q)}" for p, q in spots)
    return out


class Stem:
    """A smooth line through a few points, measured along its own length."""

    def __init__(self, points: list[Point]) -> None:
        ends = [points[0], *points, points[-1]]
        self.points: list[Point] = []
        for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
            for i in range(20):
                t = i / 20
                self.points.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d)))  # type: ignore[arg-type]
        self.points.append(points[-1])
        self.marks = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.marks.append(self.marks[-1] + math.dist(a, b))
        self.length = self.marks[-1]

    def at(self, t: float) -> tuple[float, float, float]:
        """x, y and direction at a share ``t`` of the length."""
        reach = max(0.0, min(1.0, t)) * self.length
        i = next((i for i, mark in enumerate(self.marks[1:]) if mark >= reach), len(self.marks) - 2)
        k = (reach - self.marks[i]) / ((self.marks[i + 1] - self.marks[i]) or 1)
        a, b, before, after = self.points[i], self.points[i + 1], self.points[max(0, i - 2)], self.points[min(len(self.points) - 1, i + 3)]
        return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.atan2(after[1] - before[1], after[0] - before[0])

    def shape(self, thick: float, thin: float, knots: Iterable[float] = (), start: float = 0.0, end: float = 1.0) -> str:
        """The stem as an outline that gets thinner; ``knots`` are the swollen places where leaves sit."""
        steps, left, right = max(6, round(self.length * (end - start) / 9)), [], []
        for i in range(steps + 1):
            t = start + (end - start) * i / steps
            x, y, turn = self.at(t)
            half = (thick + (thin - thick) * t) / 2 * (1 + 0.34 * sum(math.exp(-(((t - k) * self.length / 6) ** 2)) for k in knots))
            left.append((x - math.sin(turn) * half, y + math.cos(turn) * half))
            right.append((x + math.sin(turn) * half, y - math.cos(turn) * half))
        return polygon(left + right[::-1])


class Foliage:
    """Leaves of one layer, merged by colour. Every leaf is one closed outline, so they can be counted."""

    def __init__(self, species: str = "chilli") -> None:
        self.ratio, self.wave, self.waves, self.table = LEAVES[species]
        self.whole = self.dark = self.veins = self.ribs = self.stalks = ""
        self.count = 0

    def spot(self, x: float, y: float, angle: float, length: float, bend: float, u: float, v: float) -> Point:
        """Inside the leaf: ``u`` along the bent midrib, ``v`` pixels to its right."""
        b = bend if abs(bend) > 1e-3 else 1e-3
        lx, ly, turn = math.sin(b * u) / b * length, (1 - math.cos(b * u)) / b * length, b * u
        lx, ly = lx - math.sin(turn) * v, ly + math.cos(turn) * v
        return x + math.cos(angle) * lx - math.sin(angle) * ly, y + math.sin(angle) * lx + math.cos(angle) * ly

    def discs(self, x: float, y: float, angle: float, length: float, bend: float = 0.0, width: float = 1.0, stalk: float = 0.12, tilt: float = 0.0) -> list[tuple[float, float, float]]:
        """Circles that cover the leaf: a quick test for two leaves that touch."""
        half, x0, y0 = length * self.ratio * width / 2, x + math.cos(angle) * length * stalk, y + math.sin(angle) * length * stalk
        return [(*self.spot(x0, y0, angle, length, bend, u, half * tilt * _between(self.table, u) * 0.5), half * _between(self.table, u) * (1 + self.wave)) for u in (0.08, 0.2, 0.32, 0.45, 0.58, 0.7, 0.82, 0.92, 1)]

    def add(self, x: float, y: float, angle: float, length: float, bend: float = 0.0, width: float = 1.0, stalk: float = 0.12, tilt: float = 0.0, veins: int = 6) -> None:
        """A leaf on a stalk from (x, y). ``tilt`` turns it: one half looks wider than the other."""
        self.count += 1
        half = length * self.ratio * width / 2
        x0, y0 = x + math.cos(angle) * length * stalk, y + math.sin(angle) * length * stalk
        spot = lambda u, v: self.spot(x0, y0, angle, length, bend, u, v)  # noqa: E731
        sizes = {1: half * (1 + tilt), -1: half * (1 - tilt)}
        lit = -1 if math.cos(angle + bend / 2) >= 0 else 1  # light falls from above

        def edge(u: float, side: int) -> float:
            ripple = 1 + self.wave * math.sin(2 * math.pi * self.waves * u + (0.6 if side > 0 else 2.3)) * min(1, u * 5, (1 - u) * 5) if self.wave else 1
            return side * sizes[side] * _between(self.table, u) * ripple

        steps = [i / 26 for i in range(27)] if self.wave else [u for u, _v in self.table]
        a, b = [spot(u, edge(u, lit)) for u in steps], [spot(u, edge(u, -lit)) for u in steps]
        self.whole += _round(a) + _round(b[::-1], False) + "Z"
        self.dark += _round(b) + _round([spot(u, 0) for u in (1, 0.75, 0.5, 0.25, 0)], False) + "Z"
        for i in range(veins):
            u = 0.09 + 0.7 * (i / max(1, veins - 1)) ** 0.95
            for side in (1, -1):
                root, end = u + (0.02 if side > 0 else 0), min(0.95, u + 0.2 - 0.06 * i / veins)
                p, q, r = spot(root, 0), spot(root + (end - root) * 0.62, edge(root + (end - root) * 0.62, side) * 0.52), spot(end, edge(end, side) * 0.86)
                self.veins += f"M{_n(p[0])} {_n(p[1])}Q{_n(q[0])} {_n(q[1])} {_n(r[0])} {_n(r[1])}"
        rib = [(u, half * 0.075 * (1 - u) + 0.35) for u in (0, 0.25, 0.5, 0.75, 0.96)]
        self.ribs += polygon([spot(u, v) for u, v in rib] + [spot(u, -v) for u, v in rib[::-1]])
        self.stalks += f"M{_n(x)} {_n(y)}L{_n(x0)} {_n(y0)}"

    def shapes(self, light: str, dark: str, vein: str, stalk: str, ink: str, line: float = 1.6) -> list[Shape]:
        if not self.count:
            return []
        return [(self.stalks, "", ink, line * 3.9), (self.stalks, "", stalk, line * 2), (self.whole, light, "", 0.0), (self.dark, dark, "", 0.0), (self.veins, "", vein, line * 0.8), (self.ribs, vein, "", 0.0), (self.whole, "", ink, line)]


def roots(x: float, y: float, reach: float, depth: float, thick: float, rnd: random.Random, count: int = 9) -> tuple[str, str]:
    """A tap root that wanders down, side roots of uneven length that dive, and hairs. Outlines of the roots, lines of the hairs."""
    def walk(x: float, y: float, turn: float, length: float, dive: float, shake: float) -> list[Point]:
        points = [(x, y)]
        while length > 0:
            turn += rnd.gauss(0, shake) + (math.pi / 2 - turn) * dive
            turn = max(-0.12, min(math.pi + 0.12, turn))  # roots do not climb
            x, y, length = x + math.cos(turn) * 14, y + math.sin(turn) * 14, length - 14
            if not (left <= x <= right and y <= bottom):
                break
            points.append((x, y))
        return points if len(points) > 1 else [*points, (points[0][0] + 1, points[0][1])]

    left, right, bottom = x - reach, x + reach, y + depth
    trunk = walk(x, y, math.pi / 2, depth * 0.95, 0.3, 0.13)
    main = Stem([(a, y + (b - y) * depth / (trunk[-1][1] - y)) for a, b in trunk])  # its tip is exactly ``depth`` down
    bodies, hairs = main.shape(thick, 1.6), ""
    for i in range(count):
        t = 0.03 + 0.72 * (i / count) ** 1.15 + rnd.uniform(0, 0.03)
        px, py, _turn = main.at(t)
        side = 1 if (i + (rnd.random() < 0.18)) % 2 else -1
        long = reach * (1.12 - 0.72 * t) * rnd.uniform(0.62, 1.1)
        branch = Stem(walk(px, py, math.pi / 2 - side * rnd.uniform(0.95, 1.45), long, rnd.uniform(0.01, 0.06), 0.15))
        own = thick * (0.5 - 0.3 * t) * rnd.uniform(0.75, 1.15)
        bodies += branch.shape(own, 1.2)
        for j in range(3):
            q = 0.3 + 0.25 * j + rnd.uniform(-0.08, 0.08)
            a, b, turn = branch.at(q)
            hair = Stem(walk(a, b, turn + rnd.choice((-1, 1)) * rnd.uniform(0.4, 0.8), long * rnd.uniform(0.2, 0.42), 0.06, 0.17))
            if j == 0:
                bodies += hair.shape(own * 0.45, 1)
            else:
                hairs += _round([hair.at(k / 5)[:2] for k in range(6)])
    return bodies, hairs


class Fruit:
    """Ripe fruit of one layer, merged by colour: hanging pods or cherries in a cluster."""

    def __init__(self, species: str = "chilli") -> None:
        self.species, self.count = species, 0
        self.body = self.shine = self.cap = self.stalks = ""

    def add(self, x: float, y: float, size: float, lean: float = 0.0, angle: float = 0.0) -> None:
        """``size`` is the length of a pod that hangs from (x, y), or the width of a cherry whose middle is there."""
        self.count += 1
        if self.species == "coffee":  # an oval cherry with the small ring at its free end
            c, k = math.cos(angle), math.sin(angle)
            at = lambda u, v: (x + (u * c - v * k) * size, y + (u * k + v * c) * size)  # noqa: E731
            oval = lambda cu, cv, ru, rv: polygon([at(cu + ru * math.cos(math.pi * i / 14), cv + rv * math.sin(math.pi * i / 14)) for i in range(28)])  # noqa: E731
            self.body += oval(0, 0, 0.56, 0.48)
            self.cap += oval(0.43, 0, 0.055, 0.11)
            lit = -1 if c >= 0 else 1
            self.shine += _round([at(-0.26, 0.24 * lit), at(-0.06, 0.32 * lit), at(0.14, 0.29 * lit)])
            return
        wide, drop = size * 0.31, size * 0.2
        x0, y0 = x + lean * drop, y + drop
        spot = lambda u, v: (x0 + v * wide + lean * size * (0.3 * u + 0.16 * u * u), y0 + u * size)  # noqa: E731
        path = lambda *spots: " ".join(f"{_n(a)} {_n(b)}" for a, b in (spot(u, v) for u, v in spots))  # noqa: E731
        self.stalks += f"M{_n(x)} {_n(y)}C{_n(x + lean * 3)} {_n(y + drop * 0.1)} {_n(x0)} {_n(y0 - drop * 0.6)} {_n(x0)} {_n(y0)}"
        self.body += f"M{path((0.03, -0.36))}C{path((0.02, -0.64), (0.25, -0.6), (0.46, -0.43))}C{path((0.7, -0.26), (0.9, -0.12), (1, 0.03))}C{path((0.95, 0.15), (0.72, 0.31), (0.48, 0.45))}C{path((0.25, 0.6), (0.02, 0.64), (0.03, 0.36))}Z"
        self.shine += f"M{path((0.16, -0.32))}C{path((0.3, -0.36), (0.46, -0.24), (0.62, -0.12))}"
        self.cap += f"M{path((-0.06, -0.12))}C{path((-0.05, -0.36), (0.02, -0.5), (0.1, -0.52))}L{path((0.065, -0.3))}L{path((0.125, -0.16))}L{path((0.075, 0))}L{path((0.125, 0.18))}L{path((0.065, 0.3))}L{path((0.1, 0.52))}C{path((0.02, 0.5), (-0.05, 0.36), (-0.06, 0.12))}Z"

    def shapes(self, fill: str, stem: str, ink: str, paper: str, line: float = 1.8) -> list[Shape]:
        from chart_kit import _mix  # noqa: PLC0415

        if not self.count:
            return []
        shine = _mix(fill, paper, 0.45)
        if self.species == "coffee":
            return [(self.body, fill, ink, line), (self.shine, "", shine, line * 1.5), (self.cap, _mix(fill, ink, 0.55), "", 0.0)]
        return [(self.stalks, "", ink, line * 4.6), (self.stalks, "", stem, line * 3), (self.body, fill, ink, line), (self.shine, "", shine, line * 2.2), (self.cap, stem, ink, line)]


@dataclass(frozen=True)
class Greens:
    """The colours of a plate, taken from the style."""

    light: str
    dark: str
    vein: str
    stem: str
    dry: str
    dry_dark: str
    dry_vein: str
    back: str
    back_dark: str
    back_vein: str
    root: str

    @classmethod
    def of(cls, theme: Any) -> "Greens":
        from chart_kit import _mix, contrast  # noqa: PLC0415

        dark, light, back, dry = (theme.context_ramp * 4)[:4]
        if contrast(dry, light) < 1.7:
            dry = theme.bg  # a style with one family of colours: a withered leaf is an empty one
        return cls(light, dark, _mix(light, theme.bg, 0.72), theme.context_line, dry, _mix(dry, theme.text, 0.18), _mix(dry, theme.text, 0.5) if dry == theme.bg else _mix(dry, theme.bg, 0.6),
                   back, _mix(back, light, 0.3), _mix(back, theme.bg, 0.6), _mix(dry, theme.text, 0.42))


Sprig = tuple[float, float, float, float, float, float, float]  # x, y, angle, length, bend, width, tilt
STALK = 0.14


@lru_cache(maxsize=64)
def _sprigs(box: tuple[float, float, float, float], counts: tuple[tuple[int, int], ...], species: str, seed: str, clear: tuple[float, ...] = ()) -> tuple[Stem, list[Stem], list[Sprig], list[Sprig], list[tuple[float, float]]]:
    """The branch, its twigs, green leaves, withered leaves and the stretch of each part. No two leaves touch."""
    x, y, w, h = box
    totals = [a + b for a, b in counts]
    every, probe = sum(totals), Foliage(species)
    stem = Stem([(x + 4 + (w - 8) * a, y + h * b) for a, b in ((0.0, 0.66), (0.16, 0.54), (0.36, 0.46), (0.56, 0.55), (0.76, 0.52), (0.93, 0.38), (1.0, 0.35))])
    share, at, spans = 0.95 / (every + 3 * len(totals)), 0.01, []
    for total in totals:
        spans.append((at, at + (total + 3) * share))
        at = spans[-1][1]
    base = min(150.0, h * 0.46, 0.86 * math.sqrt(w * h / every))
    for attempt in range(120):
        rnd, size = random.Random(f"{seed}:{attempt}"), base * 0.97 ** (attempt // 2)
        twigs: list[Stem] = []
        taken = [(p, q, 2.0) for p, q in stem.points[::2]]
        placed: list[list[Sprig]] = []

        def free(p: float, q: float, r: float) -> bool:
            return not clear or not (clear[0] - r < p < clear[0] + clear[2] + r and clear[1] - r < q < clear[1] + clear[3] + r)

        def fits(sprig: Sprig, low: float, high: float) -> bool:
            discs = probe.discs(*sprig[:6], STALK, sprig[6])
            if any(p - r < low or p + r > high or q - r < y + 3 or q + r > y + h - 3 or not free(p, q, r) for p, q, r in discs):
                return False
            if any(math.hypot(p - s, q - t) < r + k + 3 for s, t, k in taken for p, q, r in discs[1:]):
                return False
            taken.extend(discs)
            return True

        for part, ((a, b), total) in enumerate(zip(spans, totals)):
            low, high = max(x + 2, stem.at(a)[0] - 10), min(x + w - 2, stem.at(b)[0] + 10)
            nodes: list[tuple[float, float, float, int]] = []
            bundles = max(1, round(total / 4.5))
            for i in range(bundles):
                px, py, turn = stem.at(a + (b - a) * (i + 0.4 + rnd.uniform(-0.1, 0.1)) / bundles)
                side = -1 if (i + part) % 2 else 1
                nodes.append((px, py, turn, -side))
                long, lead = min((y + h - py if side > 0 else py - y) * 0.6, size * rnd.uniform(0.8, 1.3)), turn + side * rnd.uniform(0.85, 1.2)
                twig = Stem([(px, py), (px + math.cos(lead) * long * 0.5, py + math.sin(lead) * long * 0.5), (px + math.cos(lead - side * 0.25) * long, py + math.sin(lead - side * 0.25) * long)])
                if total < 4 or long < 30 or not all(low < p < high and free(p, q, 8) for p, q in twig.points[4:]):
                    continue  # too short for a twig: the leaves sit on the branch itself
                twigs.append(twig)
                taken += [(p, q, 1.0) for p, q in twig.points[::3]]
                nodes += [(*twig.at(1), 0), (*twig.at(0.97), 1), (*twig.at(0.97), -1), (*twig.at(0.5), side), (*twig.at(0.42), -side)]
            nodes += [(*stem.at(a + (b - a) * (i + 0.6) / (total + 0.6)), 1 if i % 2 else -1) for i in range(total)]
            got: list[Sprig] = []
            for tries in range(14):
                for px, py, turn, side in nodes:
                    lean = side * rnd.uniform(0.8, 1.4) if side else rnd.uniform(-0.3, 0.3)
                    sprig = (px, py, turn + lean, size * rnd.uniform(0.7, 1.2) * 0.965 ** tries, rnd.uniform(-0.6, 0.6), rnd.uniform(0.86, 1.08), rnd.uniform(-0.25, 0.25))
                    if len(got) < total and fits(sprig, low, high):
                        got.append(sprig)
            if len(got) < total:
                break
            placed.append(got)
        if len(placed) == len(totals):
            green: list[Sprig] = []
            dry: list[Sprig] = []
            for got, (fresh, _lost) in zip(placed, counts):
                order = sorted(got, key=lambda leaf_: (leaf_[0] * 0.0618 + leaf_[1] * 0.031) % 1)
                green += order[:fresh]
                dry += order[fresh:]
            return stem, twigs, green, dry, [(stem.at(a)[0], stem.at(b)[0]) for a, b in spans]
    raise TextureError(f"{every} 片叶子排不下：加大 box，或让一片叶代表更多")


def _species(s: Sheet) -> str:
    species = str(s.raw.get("species") or "chilli")
    if species not in LEAVES:
        raise TextureError(f"species 要是 {'、'.join(LEAVES)} 之一")
    return species


def draw_leaves(s: Sheet) -> None:
    """One branch, one leaf for one: green leaves stay, withered leaves are gone. The leaves find their own places."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–6 段")
    counts = [(i.get("green", 0), i.get("withered", 0)) for i in items]
    if not all(_whole(n, 0, 90) for pair in counts for n in pair) or any(sum(pair) < 1 for pair in counts):
        raise TextureError("每段的 green（绿叶）和 withered（枯叶）要是整数，合计至少 1：一片叶就是一个")
    if (every := sum(map(sum, counts))) > 90:
        raise TextureError(f"叶子最多 90 片，现在是 {every} 片；让一片叶代表更多，或改用条形图")
    species, size = _species(s), s.number("size", 28, 20, 40)
    lines = max(int(bool(i.get("name"))) + int(bool(i.get("label"))) for i in items)
    words = 22 + lines * size * 1.3 if lines else 0.0
    fruit = 0.0 if not s.raw.get("fruit") else min(130.0, (h - words) * 0.36)
    if h - words < 150 or w < 300:
        raise TextureError("box 太小：叶子那部分至少 300×150")
    clear = s.raw.get("clear") or []
    if not isinstance(clear, list) or len(clear) not in (0, 4) or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in clear):
        raise TextureError("clear 要是 [x, y, 宽, 高]：留给字的地方，叶子会绕开")
    stem, twigs, green, dry, spans = _sprigs((x, y, w - fruit * 0.5, h - words), tuple(counts), species, f"{s.raw.get('seed', 1)}", tuple(clear))
    c, ink = Greens.of(s.theme), s.theme.text
    thick = min(15.0, h * 0.034)
    body = stem.shape(thick, thick * 0.4) + "".join(t.shape(thick * 0.42, thick * 0.26) for t in twigs)
    put(s, [(body, c.stem, ink, 3.2)])
    for group, colors in ((dry, (c.dry, c.dry_dark, c.dry_vein, c.root)), (green, (c.light, c.dark, c.vein, c.stem))):
        layer = Foliage(species)
        for px, py, angle, long, bend, width, tilt in group:
            layer.add(px, py, angle, long, bend, width, STALK, tilt, 5)
        put(s, layer.shapes(*colors, ink, 1.4))
    put(s, [(body, c.stem, "", 0.0)])
    if fruit:
        ripe, (px, py, _turn) = Fruit(species), stem.at(1)
        if species == "coffee":
            for dx, dy in ((0, 0), (0.1, 0.23), (-0.14, 0.2), (0.0, 0.42)):
                ripe.add(px + dx * fruit, py + dy * fruit, fruit * 0.24, angle=0.6 + dx * 5)
        else:
            ripe.add(px - 3, py, fruit, 0.1)
        put(s, ripe.shapes(s.accent, c.stem, ink, s.theme.bg))
    if not lines:
        return
    rule, top = "", y + h - words + 8
    for (a, b), item in zip(spans, items):
        rule += _trace([(a + 6, top - 8), (a + 6, top), (b - 6, top), (b - 6, top - 8)])
        for row, text in enumerate(str(item[key]) for key in ("name", "label") if item.get(key)):
            if _wide(text, size) > b - a + 6:
                raise TextureError(f"「{text}」比它那一段宽：缩短文字、减小 size，或把几段合并")
            s.text((a + b) / 2, top + 10 + size * (0.95 + 1.3 * row), text, size, ink, 700 if row else 400, "middle")
    put(s, [(rule, "", ink, 1.8)])


def draw_plant(s: Sheet) -> None:
    """A whole specimen: every branch is as long as its value, measured along the wood from the stem to the bud."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–6 条枝")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每条枝的 value 要是大于 0 的数字：枝长就是它")
    if any(not _whole(i.get("fruit", 0), 0, 40) for i in items):
        raise TextureError("fruit 是这条枝上结几颗果，要是 0–40 的整数")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    species, big, small = _species(s), s.number("size", 36, 28, 64), s.number("name_size", 26, 20, 36)
    root, leafy = bool(s.raw.get("root", True)), bool(s.raw.get("leaf", True))
    c, ink = Greens.of(s.theme), s.theme.text
    labels = [str(i["label"]) if i.get("label") is not None else f"{v:g}" for i, v in zip(items, values)]
    words = [max(_wide(label, big * (1.25 if name == focus and focus else 1)), _wide(name, small)) + 34 for label, name in zip(labels, names)]
    sides = [-1 if i % 2 == 0 else 1 for i in range(len(items))]
    scale = None
    for i, a in enumerate(values):  # the longest pair of branches and words that has to share the width
        for j, b in enumerate(values):
            if sides[i] < 0 < sides[j]:
                scale = min(scale or 1e9, (w - words[i] - words[j] - 8) / (a + b) / 0.985)
    assert scale is not None
    if scale <= 0 or max(values) * scale < 160:
        raise TextureError("box 太窄，枝和字放不下：加宽，或缩短名字")
    middle = x + 4 + max(words[i] + v * scale * 0.985 for i, v in enumerate(values) if sides[i] < 0)
    deep = min(h * 0.27, 170.0) if root else 6.0
    rows, ground, crown = math.ceil(len(items) / 2), y + h - deep, y + min(96.0, h * 0.2)
    step = (ground - crown) / (rows + 0.35)
    if step < 96:
        raise TextureError("box 太矮，上下两层枝会挤在一起：加高，或减少枝")
    stem = Stem([(middle + 3, ground + 4), (middle - 4, ground - (ground - crown) * 0.4), (middle + 2, crown)])
    levels = [ground - step * (0.72 + i // 2) for i in range(len(items))]
    knots = sorted({(ground - level) / (ground - crown) for level in levels})
    if root:
        bodies, hairs = roots(middle + 3, ground, min(w * 0.3, 300.0), deep - 4, 17, s.rnd, 11)
        put(s, [(hairs, "", c.root, 1.5), (bodies, c.root, ink, 2.4), (bodies, c.root, "", 0.0)])
    back, front, dead = Foliage(species), Foliage(species), Foliage(species)
    wood, bare, ripe = stem.shape(17, 9, knots), "", Fruit(species)
    texts, branches, frames = [], [], []
    for name, label, value, side, level in zip(names, labels, values, sides, levels):
        long, large = value * scale, big * (1.25 if focus and name == focus else 1)
        px = min(stem.points, key=lambda p: abs(p[1] - level))[0]
        rise = 0.14 if species == "coffee" else 0.2
        shape = [(px + side * long * u, level - long * v) for u, v in ((0, 0), (0.3, rise * 0.55), (0.65, rise * 0.92), (0.97, rise))]
        k = long / Stem(shape).length  # the curve is a little longer than its chord: scale it to the exact length
        branches.append(Stem([(px + (a - px) * k, level + (b - level) * k) for a, b in shape]))
        tx, ty, anchor = branches[-1].points[-1][0] + side * 16, branches[-1].points[-1][1] + large * 0.36 - (small * 0.5 if name else 0), "end" if side < 0 else "start"
        texts += [(tx, ty, label, large, 900, anchor)] + ([(tx, ty + small * 1.32, name, small, 400, anchor)] if name else [])
        wide = max(_wide(label, large), _wide(name, small)) + 6
        frames.append((tx - (wide if side < 0 else 6), ty - large - 4, tx + (wide if side > 0 else 6), ty + small * 1.67))
    for index, (item, value, side, level) in enumerate(zip(items, values, sides, levels)):
        long, branch = value * scale, branches[index]
        withered = bool(item.get("withered"))
        pairs = max(1, min(6, round(long / 84)))
        spots = [(i + 0.62) / (pairs + 0.12) for i in range(pairs)] if long > 90 else [0.86]
        outline = branch.shape(10.5 if long > 90 else 8, 4, spots)
        wood, bare = wood + ("" if withered else outline), bare + (outline if withered else "")
        if leafy:
            room = min(step * 1.0, 170.0)
            for i, t in enumerate(spots):
                a, b, turn = branch.at(t)
                near = 1 - 0.22 * i / max(1, pairs - 1) if pairs > 1 else 0.8
                for up in (-1, 1):
                    if withered and (i + (up > 0)) % 2:
                        continue
                    lean = side * up * s.rnd.uniform(0.86, 1.12)
                    own = room * near * s.rnd.uniform(0.86, 1.0) * (0.72 if withered else 1) * (0.62 if long < 90 else 1)
                    layer = dead if withered else front if (i + (up > 0)) % 2 else back
                    while own > 30 and any(p + d > l and p - d < r_ and q + d > t_ and q - d < b_ for p, q, d in layer.discs(a, b, turn + lean, own) for l, t_, r_, b_ in frames):
                        own *= 0.9  # keep off the words
                    if own <= 30:
                        continue
                    layer.add(a, b, turn + lean, own, side * up * s.rnd.uniform(-0.45, 0.1), s.rnd.uniform(0.9, 1.05), 0.1, s.rnd.uniform(-0.3, 0.3))
        for i in range(item.get("fruit", 0)):
            t = spots[i % len(spots)]
            a, b, turn = branch.at(t)
            if species == "coffee":
                ring = ((i // len(spots)) * 2 + 1) * math.pi / 4 * (1 if i % 2 else -1)
                near = i // len(spots) // 4 * 34 * side  # the next four sit a little further along
                ripe.add(a + near + math.cos(ring) * 17, b + math.sin(ring) * 16, 22, angle=ring)
            else:
                ripe.add(a, b, min(92.0, step * 0.5), side * 0.2)
    if leafy:
        a, b, turn = stem.at(1)
        for lean, own in ((-0.95, 0.8), (0.95, 0.86), (0.05, 1.0)):
            front.add(a, b + 4, turn + lean, min(crown - y - 6, 104.0) * own * 0.86, 0.1, 0.95, 0.08)
    put(s, back.shapes(c.back, c.back_dark, c.back_vein, c.stem, ink, 1.3))
    put(s, ([(bare, c.root, ink, 3.0)] if bare else []) + [(wood, c.stem, ink, 3.0)])
    put(s, dead.shapes(c.dry, c.dry_dark, c.dry_vein, c.root, ink, 1.4))
    put(s, ([(bare, c.root, "", 0.0)] if bare else []) + [(wood, c.stem, "", 0.0)])
    put(s, front.shapes(c.light, c.dark, c.vein, c.stem, ink, 1.5))
    put(s, ripe.shapes(s.accent, c.stem, ink, s.theme.bg, 1.5))
    for tx, ty, text, size, weight, anchor in texts:
        s.text(tx, ty, text, size, ink, weight, anchor)
        if weight == 900:
            s.parts[-1] = s.parts[-1].replace(quoteattr(s.theme.body_font), quoteattr(s.theme.number_font), 1)


# ---------------------------------------------------------------- a field of lines (geometry in field_shapes.py)


def _blocks(s: Sheet, pad: float) -> list[Any]:
    """``clear``: the blocks of words the lines have to go around."""
    from field_shapes import Gap  # noqa: PLC0415

    raw = s.raw.get("clear") or []
    if raw and isinstance(raw, list) and not isinstance(raw[0], list):
        raw = [raw]
    x, y, w, h = s.box
    for block in raw if isinstance(raw, list) else [None]:
        if not isinstance(block, list) or len(block) != 4 or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in block):
            raise TextureError("clear 要是 [x, y, 宽, 高]，或几个这样的框：留给字的地方，线会绕开")
        if block[2] <= 0 or block[3] <= 0 or block[0] < x or block[1] < y or block[0] + block[2] > x + w or block[1] + block[3] > y + h:
            raise TextureError("clear 的框要在 box 里面")
    return [Gap(*map(float, block), pad=pad) for block in raw]


def _night(s: Sheet) -> tuple[str, str]:
    """Colours of the lines and of the focus; ``night`` turns the sheet dark, and there the focus is only thicker."""
    if not s.raw.get("night"):
        return s.theme.text, s.accent
    x, y, w, h = s.box
    s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), s.theme.text)
    return s.theme.bg, s.theme.bg


def _field_values(items: Any, low: int, high: int, what: str) -> list[float]:
    if not isinstance(items, list) or not low <= len(items) <= high or not all(isinstance(i, dict) for i in items):
        raise TextureError(f"items 要有 {low}–{high} {what}")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0 for v in values) or not max(values):
        raise TextureError("每个 value 要是不小于 0 的数字，并且至少有一个大于 0")
    return [float(v) for v in values]


def draw_ridges(s: Sheet) -> None:
    """One bundle of lines per number; its first line rises exactly as high as the value, bundles in front hide those behind."""
    from field_shapes import Field, FieldError, swell  # noqa: PLC0415

    x, y, w, h = s.box
    items = s.raw.get("items")
    values = _field_values(items, 2, 14, "组线")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    places = [i.get("at", 0.5) for i in items]
    if any(isinstance(a, bool) or not isinstance(a, (int, float)) or not 0 <= a <= 1 for a in places):
        raise TextureError("at 是拱在哪里，0 是最左，1 是最右")
    each, size = int(s.number("lines", 7, 3, 12)), s.number("size", 26, 20, 40)
    reach, wide = s.number("reach", h * 0.24, 20, h), s.number("wide", w * 0.026, 8, w / 4)
    tall = [v / max(values) * reach for v in values]
    marks = s.raw.get("ticks") or []
    if not isinstance(marks, list) or any(not isinstance(t, dict) or not isinstance(t.get("at"), (int, float)) or not 0 <= t["at"] <= 1 for t in marks):
        raise TextureError('ticks 要是 [{"at": 0.3, "name": "3 点"}] 这样的刻度')
    foot = y + h - 2 if y + h < H else y + h + 6  # a field that touches the page edge runs over it
    group = 0.0
    head = 0.0
    for _ in range(20):  # the last bundles may rise into the ones above; only the page top is a limit
        group = (foot - y - head) / len(items)
        head = max(4.0, *(t + 4 - i * group for i, t in enumerate(tall)))
    pitch = group / each
    if pitch < 7:
        raise TextureError(f"线太密（间距 {pitch:.1f}px，至少 7px），投影会糊成一片：减少 items 或 lines，或加高 box")
    lines = [y + head + k * pitch for k in range(len(items) * each)]
    top = lines[0]

    def bend(px: float, rest: float) -> float:
        i, j = divmod(round((rest - top) / pitch), each)
        return -tall[i] * (1 - j / each) * swell(px, x + w * places[i], wide * (1 + 0.16 * j))

    left = max(x + 8, 64.0 if x < 1 else 0.0)
    words, cuts = [], []
    for i, (item, name) in enumerate(zip(items, names)):
        label = " ".join(t for t in (name, str(item.get("label") or "")) if t)
        if not label:
            continue
        a, b, wd = left, top + i * group + max(3.0, (group - size) / 2 - pitch * 0.3), _wide(label, size)
        if group < size + 8:
            raise TextureError(f"每组线只有 {group:.0f}px 高，放不下 {size:g}px 的名字：减少 items，或只给几组写名字")
        for place, height in zip(places[i:], tall[i:]):
            if height > 2 and abs(x + w * place - min(max(x + w * place, a), a + wd)) < wide * 2.2:
                raise TextureError(f"「{label}」压在拱上了：把 at 往右挪")
        words.append((a, b + size * 0.88, label, i))
        cuts.append((a - 14, b, wd + 28, size + 2))
    for tick in marks:
        text, at = str(tick.get("name") or ""), x + w * tick["at"]
        wd = _wide(text, 20)
        at = min(max(at, x + 14 + wd / 2), x + w - 14 - wd / 2)
        words.append((at - wd / 2, y + h - 9, text, -1))
        cuts.append((at - wd / 2 - 14, y + h - 30, wd + 28, 28))
    color, hot = _night(s)
    drawn = Field(lines, bend, lambda _x, rest: 2.6, _blocks(s, 30), cuts, (x, x + w), (y, y + h), hide=True)
    lead = names.index(focus) * each if focus else -1
    if lead >= 0:
        drawn.weight = lambda _x, rest: 4.4 if round((rest - top) / pitch) == lead else 2.6
    try:
        drawn.check()
    except FieldError as exc:
        raise TextureError(str(exc)) from exc
    s.fill(drawn.path(k for k in range(len(lines)) if k != lead), color)
    if lead >= 0:
        s.fill(drawn.path([lead]), hot)
    for a, b, text, i in words:
        s.text(a, b, text, size if i >= 0 else 20, color, 700 if i >= 0 else 400)


def draw_calm(s: Sheet) -> None:
    """The same lines from left to right; how far they swing in each stretch is exactly its value."""
    from field_shapes import Field, FieldError, Gap, plateaus, rows, wave  # noqa: PLC0415

    x, y, w, h = s.box
    items = s.raw.get("items")
    values = _field_values(items, 2, 5, "段")
    names, focus, unit = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or ""), str(s.raw.get("unit") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    pitch, big, small = s.number("pitch", 16, 11, 30), s.number("size", 84, 40, 140), s.number("name_size", 28, 20, 40)
    swing = s.number("swing", min(58.0, h * 0.13), 6, h / 4)
    slot = w / len(items)
    flat = [(x + slot * (i + 0.2), x + slot * (i + 0.8)) for i in range(len(items))]
    flat[0], flat[-1] = (x, flat[0][1]), (flat[-1][0], x + w)
    over = [8.0 if edge else swing + 3 for edge in (y <= 0, y + h >= H)]  # inside a page the field keeps to its box
    first, last = (y - swing if y <= 0 else y + over[0]), (y + h + swing if y + h >= H else y + h - over[1])
    count = round((last - first) / pitch) + 1
    if count < 6:
        raise TextureError("box 太矮，放不下几条线：加高，或减小 swing 和 pitch")
    lines = rows(count, first, last)
    step = (last - first) / (count - 1)
    peaks = [max(abs(wave(a + (b - a) * i / 60, k)) for i in range(61) for k in range(count)) for a, b in flat]
    size = plateaus([(a, b, v / max(values) * swing / peak) for (a, b), v, peak in zip(flat, values, peaks)])
    gaps, words = _blocks(s, 26), []
    color, hot = _night(s)
    for i, (item, value, name) in enumerate(zip(items, values, names)):
        label = str(item["label"]) if item.get("label") is not None else f"{value:g}"
        if not (label or name):
            continue
        wide = max(_wide(label, big) + (_wide(unit, big * 0.43) + 10 if unit and label else 0), _wide(name, small))
        tall = (big * 0.86 if label else 0) + (small * 1.5 if name else 0)
        if wide + 40 > slot:
            raise TextureError(f"「{label}{unit} {name}」比它那一段宽：缩短文字，减小 size，或减少段数")
        share = item.get("y", (i + 0.6) / (len(items) + 0.2))
        if isinstance(share, bool) or not isinstance(share, (int, float)) or not 0 <= share <= 1:
            raise TextureError("y 是字在多高的地方，0 是最上，1 是最下")
        left = max(x + slot * i + (slot - wide) / 2, 64.0 if x < 1 else x + 20)
        top = min(max(y + h * share - tall / 2, y + 52), y + h - tall - 52)
        room = max(40.0, (slot - wide) / 2 - 10)
        gaps.append(Gap(left, top, wide, tall, 26, (room, room), (min(230.0, top - y + 60), min(230.0, y + h - top - tall + 60))))
        shade = hot if focus and name == focus else color
        if label:
            more = f'<tspan font-size="{_n(big * 0.43)}" dx="8">{escape(unit)}</tspan>' if unit else ""
            s.parts.append(f'<text x="{_n(left)}" y="{_n(top + big * 0.8)}" font-family={quoteattr(s.theme.number_font)} font-size="{_n(big)}" font-weight="900" fill="{shade}">{escape(label)}{more}</text>')
        if name:
            words.append((left + 2, top + tall - small * 0.18, name, small, color, 700))
    letters, s.parts = s.parts[1 if s.raw.get("night") else 0:], s.parts[: 1 if s.raw.get("night") else 0]
    drawn = Field(lines, lambda px, rest: size(px) * wave(px, (rest - first) / step), lambda px, _r: 2 + size(px) * 0.045, gaps, (), (x, x + w), (y, y + h))
    try:
        drawn.check()
    except FieldError as exc:
        raise TextureError(str(exc)) from exc
    s.fill(drawn.path(), color)
    s.parts += letters
    for word in words:
        s.text(*word)


def draw_seats(s: Sheet) -> None:
    """A fan of seats, one cell for one: the dark ones are the ends of the back rows, the same number left and right."""
    x, y, w, h = s.box
    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (count, lit)) or not 40 <= count <= 2000 or not 0 <= lit <= count:
        raise TextureError("count 要是 40–2000 的整数，lit 是其中亮起的格数")
    low = math.radians(12)  # where a row ends, measured from the floor
    outer = min(w / 2 / math.cos(low), h / (1 - 0.48 * math.sin(low)))
    inner, aisle, span = outer * 0.48, 0.055, math.pi - 2 * low - 0.055
    cx, cy = x + w / 2, y + outer

    def shape(n: int) -> tuple[float, list[float]]:
        pitch = (outer - inner) / n
        radii = [inner + pitch * i for i in range(n)]
        return pitch / (sum(radii) * span / count), radii

    _, radii = min((shape(n) for n in range(2, 25)), key=lambda c: abs(c[0] - 2.0))
    deep = (outer - inner) / len(radii) * 0.7
    if sum(radii) * span / count < 4 or deep < 7:
        raise TextureError("放不下：格子会小到数不清，加大 box 或让一格代表 10 个")
    seats = fan_rows(count, radii)
    dark = count - lit
    back = next((k for k in range(1, len(seats)) if dark <= 0.5 * sum(seats[-k:])), len(seats))
    empty = [0] * (len(seats) - back) + fan_rows(dark, [float(n) for n in seats[-back:]])
    on: list[str] = []
    off: list[str] = []
    for radius, total, gone in zip(radii, seats, empty):
        step = span / total
        air = min(1.7 / radius, step * 0.25)
        for index in range(total):
            a = math.pi - low - step * index - (aisle if index >= (total + 1) // 2 else 0)
            ring = [(cx + r * math.cos(t), cy - r * math.sin(t)) for r, t in (
                (radius, a - air / 2), (radius + deep, a - air / 2), (radius + deep, a - step + air / 2), (radius, a - step + air / 2))]
            (off if index < (gone + 1) // 2 or index >= total - gone // 2 else on).append(polygon(ring))
    for cells, color in ((off, s.theme.context), (on, s.color("accent"))):
        if cells:
            s.fill("".join(cells), color)


def drop(cx: float, cy: float, radius: float, rnd: random.Random) -> list[tuple[str, float]]:
    """One drop of ink as (path, opacity): the core keeps the exact radius, two paler rings soak outwards."""
    layers = []
    for reach, wobble, opacity in ((1.085, 0.016, 0.16), (1.04, 0.010, 0.32), (1.0, 0.004, 1.0)):
        waves = [(k, a, rnd.uniform(0, 6)) for k, a in ((4, 0.5), (9, 0.5), (17, 0.6), (31, 0.4))]
        edge = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            r = radius * reach * (1 + wobble * sum(a * math.sin(k * t + phase) for k, a, phase in waves))
            edge.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        layers.append((polygon(edge), opacity))
    return layers


def draw_drops(s: Sheet) -> None:
    import page_visuals  # noqa: PLC0415

    x, y, w, h = s.box
    items = s.raw.get("items") or []
    if not 2 <= len(items) <= 6 or not all(isinstance(i, dict) and i.get("name") for i in items):
        raise TextureError("drops 要 2–6 个 items，每个写 name 和 value")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("drops 的 value 要是大于 0 的数字：墨点面积就是它")
    labels = [(str(i["name"]), str(i.get("label") or f"{i['value']:g}")) for i in items]
    widths = [max(page_visuals.text_width(t, 28) for t in pair) for pair in labels]
    gap, spread = 44.0, 1.11  # the soaked rings reach past the core
    slots = lambda k: [max(2 * spread * k * math.sqrt(v), t) for v, t in zip(values, widths)]  # noqa: E731
    high = (h - 112) / (2 * spread * math.sqrt(max(values)))
    low = 0.0
    room = w - gap * (len(items) - 1)
    if sum(slots(high)) > room:
        for _ in range(40):
            middle = (low + high) / 2
            low, high = (middle, high) if sum(slots(middle)) <= room else (low, middle)
        high = low
    radii = [high * math.sqrt(v) for v in values]
    if min(radii) < 7:
        raise TextureError("放不下，或数值相差太大：加大 box，或改用条形图")
    big = max(radii)
    cy, left = y + spread * big, x
    centers = []
    for slot in slots(high):
        centers.append(left + slot / 2)
        left += slot + gap
    for (a, ra), (b, rb) in zip(zip(centers, radii), list(zip(centers, radii))[1:]):
        start, end = a + ra * spread + 4, b - rb * spread - 4
        s.parts.append(f'<rect x="{_n(start)}" y="{_n(cy - 1)}" width="{_n(end - start)}" height="2" fill="{s.theme.muted}"/>')
    base = cy + spread * big + 44
    for item, (name, label), cx, radius in zip(items, labels, centers, radii):
        dark = bool(item.get("dark"))
        for d, opacity in drop(cx, cy, radius, s.rnd):
            s.fill(d, s.theme.text if dark else s.theme.context, f' fill-opacity="{opacity}"' if opacity < 1 else "")
        s.text(cx, base, name, 28, s.theme.text, 400, "middle")
        s.text(cx, base + 40, label, 28, s.theme.text if dark else s.theme.muted, 400, "middle")


def draw_seal(s: Sheet) -> None:
    x, y, w, h = s.box
    text = str(s.raw.get("text") or "")
    if len(text) != 1 or abs(w - h) > 1 or not 40 <= w <= 96:
        raise TextureError("印章只刻一个字，box 是边长 40–96 的正方形")
    red = s.accent
    s.fill(polygon(rough([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], 1.6, s.rnd, 12)), red)
    s.parts.append(f'<rect x="{_n(x + 3)}" y="{_n(y + 3)}" width="{_n(w - 6)}" height="{_n(h - 6)}" fill="{red}"/>')
    s.text(x + w / 2, y + h * 0.75, text, round(w * 0.7), s.theme.bg, 400, "middle")


def _inks(theme: Any, accent: str) -> tuple[str, str]:
    """The first ink and the colour it makes with the accent. Text that is nearly black (or white) would
    swallow the overlap, so such styles print their secondary text colour, their frame colour, or a thinned text colour instead."""
    import chart_kit  # noqa: PLC0415

    def apart(ink: str) -> float:
        both = chart_kit.overprint(ink, accent, theme.bg)
        return min(chart_kit.contrast(ink, both), chart_kit.contrast(accent, both))

    inks = (theme.text, theme.muted, theme.rule)
    ink = next((i for i in inks if apart(i) >= 1.35), None)
    if ink is None:  # a poster style may own no middle tone: thin the text colour towards the paper
        ink = max((*inks, *(chart_kit._mix(theme.text, theme.bg, k / 10) for k in range(2, 8))), key=apart)
        if apart(ink) < 1.35:  # two light inks on a strong paper: only a dark shade of the paper stands off both
            return ink, chart_kit._mix(theme.bg, "#000000", 0.6)
    return ink, chart_kit.overprint(ink, accent, theme.bg)


def draw_overprint(s: Sheet) -> None:
    import page_visuals  # noqa: PLC0415

    x, y, w, h = s.box
    ink, both = _inks(s.theme, s.accent)
    if "items" not in s.raw:
        share, cell = s.number("share", 0.4, 0.05, 0.95), s.number("cell", 13, 8, 32)
        apart = lens_distance(share)
        r = min(h / 2, w / (2 + apart))
        left, right, cy = x + w / 2 - r * apart / 2, x + w / 2 + r * apart / 2, y + h / 2
        first = circle(left, cy, r)
        spots = halftone((right - r, cy - r, 2 * r, 2 * r), lambda px, py: 0.62 if math.hypot(px - right, py - cy) < r - cell / 2 else 0.0, cell)
        s.fill(polygon(first), ink)
        s.fill(dots(spots), s.accent)
        s.fill("".join(polygon(part) for part in (overlap(circle(*spot, 14), first) for spot in spots) if part), both)
        return
    items = s.raw["items"]
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) and i.get("name") for i in items):
        raise TextureError("overprint 要 2–6 个 items，每个写 name、a 和 b")
    if any(isinstance(i.get(k), bool) or not isinstance(i.get(k), (int, float)) or i[k] < 0 for i in items for k in "ab") or not all(
        i["a"] + i["b"] for i in items
    ):
        raise TextureError("overprint 的 a、b 要是不小于 0 的数字，同一项不能都是 0")
    words = {1: str(s.raw.get("left") or ""), -1: str(s.raw.get("right") or "")}
    note = lambda i: f"{words[1 if i['a'] > i['b'] else -1]} {abs(i['a'] - i['b']):g}".strip() if i["a"] != i["b"] else ""  # noqa: E731
    wide = lambda text: 1.06 * page_visuals.text_width(text, 24, bold=True)  # noqa: E731
    start = x + max(wide(str(i["name"])) for i in items) + 24
    room = min((x + w - start - wide(note(i)) - 14) / max(i["a"], i["b"]) for i in items)
    pitch = h / (len(items) - 0.3)
    bar = 0.7 * pitch
    if room <= 0 or bar < 30:
        raise TextureError("放不下：加大 box 或减少项目")
    for index, item in enumerate(items):
        top, base = y + pitch * index, y + pitch * index + bar / 2 + 9
        shared, whole = min(item["a"], item["b"]) * room, max(item["a"], item["b"]) * room
        s.text(x, base, str(item["name"]), 24, s.theme.text, 500)
        for left, width, color in ((start, shared, both), (start + shared, whole - shared, ink if item["a"] > item["b"] else s.accent)):
            if width > 0.05:
                s.parts.append(f'<rect x="{_n(left)}" y="{_n(top)}" width="{_n(width)}" height="{_n(bar)}" fill="{color}"/>')
        label = f"{min(item['a'], item['b']):g}"
        if shared > wide(label) + 24:
            s.text(start + 16, base, label, 24, s.theme.bg, 700)
        if note(item):
            s.text(start + whole + 14, base, note(item), 24, s.theme.text, 700)

# ---------------------------------------------------------------- comic panels: the size of a panel is its weight


def _gear_labels(s: Sheet, spots: list[float], words: list[str], names: list[str], top: float, size: float, focus: int | None) -> None:
    """Number over name under every wheel, on one line for the whole row."""
    from page_visuals import text_width  # noqa: PLC0415

    big, wide = size * 1.4, []
    for word, name in zip(words, names):
        wide.append(max(text_width(word, big, bold=True), text_width(name, size, bold=True)))
    places = list(spots)
    for i in range(1, len(places)):  # two small wheels stand close together: move their words apart a little
        places[i] = max(places[i], places[i - 1] + (wide[i - 1] + wide[i]) / 2 + 18)
    over = places[-1] + wide[-1] / 2 - (s.box[0] + s.box[2])
    if over > 0:
        places[-1] -= over
        for i in range(len(places) - 2, -1, -1):
            places[i] = min(places[i], places[i + 1] - (wide[i + 1] + wide[i]) / 2 - 18)
    if places[0] - wide[0] / 2 < s.box[0] - 0.5 or any(abs(a - b) > 90 for a, b in zip(places, spots)):
        raise TextureError("名字或数太长，几只轮下面写不开；写短一些，或者把 box 放宽")
    for i, (at, word, name) in enumerate(zip(places, words, names), 1):
        s.text(at, top + big * 0.86, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, top + big * 0.86 + size * 1.4, name, size, s.theme.text, 700, "middle")


def _gear_items(s: Sheet, what: str, least: int, most: int) -> tuple[list[str], list[float], int | None, str, float]:
    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not least <= len(items) <= most:
        raise TextureError(f"items 要是 {least}–{most} {what}，每项有 name 和 value")
    pairs, focus = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几项，从 1 数起")
    return [name for name, _ in pairs], [v[0] for _, v in pairs], focus, unit, s.number("size", 28, 24, 40)


def draw_gearing(s: Sheet) -> None:
    """A few numbers side by side: wheels that mesh, each with as many teeth as its number."""
    import movement_shapes as ms  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415

    names, values, focus, unit, size = _gear_items(s, "只轮", 2, 6)
    per = s.number("per", 1, 0.01, 1e9)
    counts = [round(v / per) for v in values]
    if any(abs(v / per - c) > 1e-6 for v, c in zip(values, counts)):
        raise TextureError("value 除以 per（一齿代表几）要是整数，不然齿数对不上数")
    x, y, w, h = s.box
    room = h - size * 3.4
    if room < 120:
        raise TextureError("box 太矮；轮子下面还要写数和名字")
    tray = ms.Tray()
    try:
        seats = ms.fit_row(counts, (x + 4, y + 4, w - 16, room - 12))
    except ms.MovementError as error:
        raise TextureError(str(error)) from error
    ms.gears(tray, seats, None if focus is None else focus - 1)
    tidy(tray)
    s.parts += tray.paths()
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    _gear_labels(s, [q.x for q in seats], words, names, max(q.y + q.reach for q in seats) + size * 0.7, size, focus)


def draw_drivetrain(s: Sheet) -> None:
    """One turn becomes many: a train of wheels whose teeth give exactly the turns asked for."""
    import movement_shapes as ms  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415

    names, values, focus, unit, size = _gear_items(s, "根轴（同一段时间里各转几圈，从少到多）", 2, 5)
    x, y, w, h = s.box
    room, tray = h - size * 3.4, ms.Tray(fine=False)
    if room < 160:
        raise TextureError("box 太矮；轮子下面还要写圈数和名字")
    try:
        wheels, pinions = ms.train(values)
        left, last = wheels[0].reach, pinions[-1]
        end = max(last.r * 1.9, 11)
        tall = 2 * max(max(q.reach for q in wheels), end)
        module = min((w - 16) / (left + last.x + end), (room - 14) / tall, 9.0)
        if module < 2.2:
            raise ms.MovementError("轮子太小，齿看不清；把 box 放大，或者少几级")
        wide = module * (left + last.x + end)
        start = (x + (w - wide) / 2 + left * module, y + 4 + module * tall / 2)
        wheels, pinions = ms.train(values, module, start)
    except ms.MovementError as error:
        raise TextureError(str(error)) from error
    ms.drive(tray, wheels, pinions)
    tidy(tray)
    s.parts += tray.paths()
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    bottom = max([q.y + q.reach for q in wheels] + [pinions[-1].y + end * module])
    _gear_labels(s, [wheels[0].x, *(p.x for p in pinions)], words, names, bottom + size * 0.7, size, focus)


def draw_handsweep(s: Sheet) -> None:
    """Where the time went: one hand goes around a dial, and the angle it passes is the number."""
    import movement_shapes as ms  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, unit, size = _gear_items(s, "段", 2, 6)
    whole = s.number("whole", sum(values) if min(values) > 0 else 1, 1e-6, 1e12)
    x, y, w, h = s.box
    words, big, step = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values], size * 1.4, min(h / len(values), size * 3.6)
    wide = max(max(text_width(a, big, bold=True), text_width(b, size, bold=True)) for a, b in zip(words, names))
    mark = size * 0.95
    r = min(h - 24, w - wide - 2 * mark - 84) / 2.20
    if r < 100 or step < size * 2.7:
        raise TextureError("box 太小；表盘至少 220 见方，右边还要写得下每一段")
    ticks = int(whole) if whole in (12, 24, 36, 48, 60) else 12  # small ticks only where one of them is one unit
    tray = ms.Tray()
    try:
        parts = ms.sweep(tray, x + r * 1.10, y + h / 2, r, values, whole, None if focus is None else focus - 1, ticks=ticks, accent=s.accent)
    except ms.MovementError as error:
        raise TextureError(str(error)) from error
    left, top = x + 2.2 * r + 48 + mark, y + (h - step * len(values)) / 2
    for i, (a, b) in enumerate(parts):  # beside every name the same piece of the same dial
        middle = top + step * (i + 0.5)
        tray.add(0, ms.STEEL[1], [ms.circle(left, middle, mark)])
        tray.add(1, s.accent if i + 1 == focus else ms.STEEL[3], [ms.sector(left, middle, mark, 0, a - math.pi / 2, b - math.pi / 2)])
    tray.settle()
    tidy(tray)
    s.parts += tray.paths()
    for i, (word, name) in enumerate(zip(words, names), 1):
        middle = top + step * (i - 0.5)
        s.text(left + mark + 24, middle + size * 0.12, word, big, s.accent if i == focus else s.theme.text, 900)
        s.text(left + mark + 24, middle + size * 1.32, name, size, s.theme.text, 700)


# ---------------------------------------------------------------- neon tubes


def _neon_box(s: Sheet) -> tuple[Any, Any]:
    import neon_shapes as ns  # noqa: PLC0415 - only these materials bend tubes
    from chart_kit import contrast  # noqa: PLC0415

    return ns, ns.Sign(day=contrast(s.theme.bg, "#000000") > 8)  # on pale paper there is no night to glow in


def draw_tubes(s: Sheet) -> None:
    """A few amounts against their goals: a tube is as long as the goal and lit as far as it was reached."""
    from page_visuals import text_width  # noqa: PLC0415

    ns, sign = _neon_box(s)
    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 根灯管，每根有 name 和 value，可以有 goal（目标）")
    size, focus, rows = s.number("size", 28, 24, 40), s.raw.get("focus"), []
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(items)):
        raise TextureError("focus 是第几根灯管，从 1 数起")
    for item in items:
        name, (value,) = _strip_label(item, ("value",), "items")
        goal = item.get("goal", value)
        if isinstance(goal, bool) or not isinstance(goal, (int, float)) or value < 0 or goal <= 0:
            raise TextureError("value 不能小于 0，goal 要大于 0")
        rows.append((name, value, goal))
    x, y, w, h = s.box
    big, step = size * 1.5, h / len(rows)
    words = [f"{_amount(value)}{' ' + unit if unit else ''}" for _, value, _ in rows]
    left = x + max(text_width(name, size, bold=True) for name, _, _ in rows) + 36
    long = x + w - max(text_width(word, big, bold=True) for word in words) - 36 - left
    if long < 240 or step < size * 2.2:
        raise TextureError("box 太小，或名字太长；灯管至少要有 240 长，一行至少是字号的 2.2 倍高")
    most, paper = max(max(value, goal) for _, value, goal in rows), ns.Lit()
    for i, (_, value, goal) in enumerate(rows):
        middle, whole = y + step * (i + 0.5), max(value, goal)
        end = left + long * whole / most
        if end - left < 24:
            raise TextureError("有一根灯管短得看不见；分两张图，或者只留差得不太远的几项")
        ns.gauge(sign, (left, middle), (end, middle), value, whole, ns.YELLOW if i + 1 == focus else ns.MINT if focus else ns.RED)
        sign.clip([(left, middle), (end, middle)], min(22, (end - left) / 2), 14)
    sign.hang(paper)
    s.parts += paper.paths()
    for i, ((name, value, goal), word) in enumerate(zip(rows, words)):
        middle, color = y + step * (i + 0.5), s.accent if i + 1 == focus else s.theme.text
        s.text(left - 36, middle + size * 0.36, name, size, s.theme.text, 700, "end")
        s.text(left + long * max(value, goal) / most + 30, middle + big * 0.36, word, big, color, 900)


def draw_nightline(s: Sheet) -> None:
    """One tube through several spells of time: equal glass is equal time, each spell is bent into its own shape."""
    from page_visuals import text_width  # noqa: PLC0415

    ns, sign = _neon_box(s)
    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 段时间，每段有 name 和 value（多久），可以有 shape 和 off")
    pairs, size, focus = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40), s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几段，从 1 数起")
    x, y, w, h = s.box
    big, line = size * 1.5, y + h - size * 4.1
    spells = [(v[0], str(item.get("shape") or "hill"), None if item.get("off") is True else ns.YELLOW if i == focus else ns.RED) for i, (item, (_, v)) in enumerate(zip(items, pairs), 1)]
    paper = ns.Lit()
    try:
        _, starts = ns.nightline(sign, spells, x + 34, line, w - 68, max(1.0, line - y - 36))  # the glow stays in the box too
    except ns.NeonError as error:
        raise TextureError(str(error)) from error
    if line - y < 120:
        raise TextureError("box 太矮；灯管上面要弯得出形，下面还要写两行字")
    words = [f"{_amount(v[0])}{' ' + unit if unit else ''}" for _, v in pairs]
    if any(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) + 12 > b - a for word, (name, _), a, b in zip(words, pairs, starts, starts[1:])):
        raise TextureError("有一段太窄，写不下它的名字；写短一些，或者合并掉太短的段")
    sign.end([(starts[0] + 10, line), (starts[0] + 4, line)], width=10, reach=6)
    sign.end([(starts[-1] - 10, line), (starts[-1] - 4, line)], width=10, reach=6)
    sign.hang(paper)
    s.parts += paper.paths()
    for i, (word, (name, _), at) in enumerate(zip(words, pairs, starts), 1):
        s.text(at + 4, line + big * 1.35, word, big, s.accent if i == focus else s.theme.text, 900)
        s.text(at + 4, line + big * 1.35 + size * 1.45, name, size, s.theme.text, 700)


def draw_signs(s: Sheet) -> None:
    """Something to count one by one: a small neon sign is one, a grey one has no current yet."""
    from cyanotype_shapes import rows_for  # noqa: PLC0415

    ns, sign = _neon_box(s)
    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 60 or not 0 <= done <= count:
        raise TextureError("count 是一共几块（1–60），done 是亮着几块，都要是整数")
    x, y, w, h = (s.box[0] + 16, s.box[1] + 16, max(1.0, s.box[2] - 32), max(1.0, s.box[3] - 32))  # room for the glow
    cell, columns = rows_for(count, w, h)
    if cell < 48:
        raise TextureError("box 放不下这么多招牌；放大一些，或者写明一块代表几个")
    small = min(cell, 170.0) / cell
    sign.glow = max(0.45, min(1.0, cell * small / 150))
    ns.signs(sign, count, done, (x + w * (1 - small) / 2, y + h * (1 - small) / 2, w * small, h * small), columns, max(4.5, min(9.0, cell * small / 15)))
    paper = ns.Lit()
    sign.hang(paper)
    s.parts += paper.paths()


# ---------------------------------------------------------------- bamboo strips, counted


def _basketry_items(s: Sheet, low: int, high: int, most: int, what: str) -> tuple[list[tuple[str, int]], int | None, float]:
    items, focus = s.raw.get("items"), s.raw.get("focus")
    if not isinstance(items, list) or not 2 <= len(items) <= most:
        raise TextureError(f"items 要是 2–{most} 项，每项有 name 和 value")
    pairs = [(name, value[0]) for name, value in (_strip_label(item, ("value",), "items") for item in items)]
    if any(not isinstance(v, int) or not low <= v <= high for _, v in pairs):
        raise TextureError(f"{what}，value 要是 {low}–{high} 的整数；数太大就写明一根代表几个")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几项，从 1 数起")
    return pairs, focus, s.number("size", 28, 24, 40)


def _basketry_words(s: Sheet, pairs: list[tuple[str, int]], size: float) -> tuple[list[str], list[float]]:
    from page_visuals import text_width  # noqa: PLC0415

    unit = str(s.raw.get("unit") or "")
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for _, v in pairs]
    return words, [max(text_width(word, size * 1.6, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)]


def _basketry_row(s: Sheet, things: list[float], words: list[float]) -> list[float]:
    """The middle of each thing in a row, or an explanation why they do not fit."""
    x, _, w, _ = s.box
    wide = [max(a, b) for a, b in zip(things, words)]
    room = w - sum(wide)
    if room < 20 * (len(wide) - 1):
        raise TextureError("名字太长或 box 太窄，几件挤在一起；写短一些，或者把 box 放宽")
    gap = min(90.0, room / (len(wide) - 1))
    left, out = x + (room - gap * (len(wide) - 1)) / 2, []
    for one in wide:
        out.append(left + one / 2)
        left += one + gap
    return out


def draw_trays(s: Sheet) -> None:
    """A few numbers as round bamboo trays: one end sticking out round the edge is one, and the width follows."""
    import basket_shapes as bs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    pairs, focus, size = _basketry_items(s, 8, 120, 5, "匾边一个篾头是一个")
    words, wide = _basketry_words(s, pairs, size)
    x, y, w, h = s.box
    values = [v for _, v in pairs]
    room, across = h - size * 3.6, w - 24 * (len(pairs) - 1) - 34 * len(pairs)
    unit = min(3.2, (room - 34) / 2 / max(values), across / 2 / sum(values))
    if unit * min(values) < 14 or unit < 1.2:
        raise TextureError("最小的匾太小，编纹看不清；放大 box，少放几项，或者写明一个篾头代表几个")
    middles = _basketry_row(s, [2 * unit * v + 34 for v in values], wide)
    paper, layers, foot = Print(), bs.Layers(4), y + room
    for i, (at, v) in enumerate(zip(middles, values), 1):
        paper.fill(circle(at + 7, foot - 17 - unit * v + 10, unit * v + 8, 72), bs.SHADE)
        bs.tray(layers, at, foot - 17 - unit * v, v, unit, seed=i, tip="fresh" if focus in (None, i) else "weft")
    layers.onto(paper)
    s.parts += paper.paths()
    for i, (at, word, (name, _)) in enumerate(zip(middles, words, pairs), 1):
        s.text(at, foot + size * 1.9, word, size * 1.6, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, foot + size * 3.25, name, size, s.theme.text, 700, "middle")


def draw_baskets(s: Sheet) -> None:
    """A few numbers as baskets of one width: each round is one, so the basket is as high as its number."""
    import basket_shapes as bs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    pairs, focus, size = _basketry_items(s, 1, 40, 4, "一圈是一个")
    words, wide = _basketry_words(s, pairs, size)
    x, y, w, h = s.box
    most = max(v for _, v in pairs)
    room, mouth = h - size * 4.2, min(170.0, (w - 40 * (len(pairs) - 1)) / len(pairs) / 2.24, h * 0.26)
    pitch = min(26.0, (room - mouth * 0.95) / 0.906 / (most + 1.5))
    if mouth < 60 or pitch < 5.5:
        raise TextureError("box 太小，一圈一圈看不清；放大一些，少放几项，或者写明一圈代表几个")
    middles = _basketry_row(s, [2.24 * mouth] * len(pairs), wide)
    paper, layers, foot = Print(), bs.Layers(3), y + h - size * 1.9 - mouth * 0.42
    made = []
    for i, (at, (_, v)) in enumerate(zip(middles, pairs), 1):
        made.append(bs.Basket(at, foot, mouth * 0.80, mouth, pitch, v, 32, full=max(most, 6), fresh=range(v) if i == focus else (), fine=False))
        paper.fill([(at + mouth * 0.06 + (a - at) * 1.0, foot + 6 + (b - foot) * 0.42) for a, b in circle(at, foot, mouth * 1.02, 60)], bs.SHADE)
    for one in made:
        one.floor(layers)
        bs.finished(layers, one)
    layers.onto(paper)
    s.parts += paper.paths()
    for i, (at, word, one, (name, _)) in enumerate(zip(middles, words, made, pairs), 1):
        top = one.at(one.radius(one.top), -math.pi / 2, one.top + pitch * 1.5)[1]
        s.text(at, top - size * 0.5, word, size * 1.6, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, y + h - size * 0.35, name, size, s.theme.text, 700, "middle")


def draw_mats(s: Sheet) -> None:
    """A few numbers as flat pieces of one height: one upright strip is one, so a piece is as wide as its number."""
    import basket_shapes as bs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    pairs, focus, size = _basketry_items(s, 2, 80, 4, "一根竖篾是一个")
    words, wide = _basketry_words(s, pairs, size)
    x, y, w, h = s.box
    values, high = [v for _, v in pairs], min(420.0, (h - size * 4.0) * 0.86)
    pitch = min(26.0, (w - 30 * (len(pairs) - 1)) / (sum(values) + 0.7 * len(values)))
    if pitch < 6 or high < 110:
        raise TextureError("box 太小，一根一根看不清；放大一些，少放几项，或者写明一根代表几个")
    middles = _basketry_row(s, [pitch * (v + 0.7) for v in values], wide)
    paper, layers, top = Print(), bs.Layers(4), y + (h - high - size * 4.0) / 2 + size * 2.4
    rows = max(3, round(high / max(pitch * 1.9, 30)))
    out = high / rows / 2
    for i, (at, v) in enumerate(zip(middles, values), 1):
        left = at - pitch * v / 2
        paper.rect(left + 8, top + 8, pitch * v, high, bs.SHADE)
        bs.mat(layers, left, top, v, pitch, rows, height=high / rows, fresh=range(v) if i == focus else (), seed=i)
    layers.onto(paper)
    s.parts += paper.paths()
    for i, (at, word, (name, _)) in enumerate(zip(middles, words, pairs), 1):
        s.text(at, top - out - size * 0.55, word, size * 1.6, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, top + high + out + size * 1.45, name, size, s.theme.text, 700, "middle")


# ---------------------------------------------------------------- birds in a wide sky


def draw_flocks(s: Sheet) -> None:
    """A few numbers side by side: one bird is one (or ``each``), and every bird has the same room, so a flock is as large as its number."""
    import flock_shapes as fs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit, focus = s.raw.get("items"), str(s.raw.get("unit") or ""), s.raw.get("focus")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 群，每群有 name 和 value")
    pairs, size, each = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40), s.number("each", 1, 1e-6, 1e12)
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几群，从 1 数起")
    counts = [round(v[0] / each) for _, v in pairs]
    if min(counts) < 1:
        raise TextureError("最小的一群连一只都不到；把 each（一只代表多少）改小")
    if sum(counts) > 700:
        raise TextureError(f"一共要画 {sum(counts)} 只，最多 700 只；用 each 写明一只代表多少")
    x, y, w, h = s.box
    big, note = size * 1.7, abs(each - 1) > 1e-9
    foot = y + h - size * (3.55 + 1.4 * note)
    words = [f"{_amount(v[0])}{' ' + unit if unit else ''}" for _, v in pairs]
    texts = [max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)]
    gap = 26.0
    widths = lambda room: [max(t, fs.cover(fs.FUNNEL, n, room)[1][2] + 8) for t, n in zip(texts, counts)]  # noqa: E731
    fits = lambda room: sum(widths(room)) + gap * (len(counts) - 1) <= w and fs.cover(fs.FUNNEL, max(counts), room)[1][3] + 24 <= foot - y  # noqa: E731
    if not fits(44.0):
        raise TextureError("box 太小，鸟会画得认不出；放大 box，或者用 each 让一只代表更多")
    low, high = 44.0, 420.0
    for _ in range(24):
        low, high = ((low + high) / 2, high) if fits((low + high) / 2) else (low, (low + high) / 2)
    wide, sky, ground = widths(low), fs.Sky((x, y, w, foot - y)), Print()
    left = x + (w - sum(wide) - gap * (len(wide) - 1)) / 2
    ground.rect(x, foot, w, 4, s.theme.text)
    s.parts += ground.paths()
    for i, (n, room, word, (name, _)) in enumerate(zip(counts, wide, words, pairs), 1):
        _, (a, _, across, _) = fs.cover(fs.FUNNEL, n, low)
        paper, color = Print(), s.accent if i == focus else s.theme.text
        try:
            fs.lay(paper, fs.gather(n, (left + (room - across) / 2 - a, foot - 10), low, sky, seed=i), color)
        except fs.FlockError as error:
            raise TextureError(str(error)) from error
        s.parts += paper.paths()
        s.text(left + room / 2, foot + size * 1.45, name, size, s.theme.text, 700, "middle")
        s.text(left + room / 2, foot + size * 3.2, word, big, color, 900, "middle")
        left += room + gap
    if note:
        exact = all(abs(v[0] / each - n) < 1e-9 for (_, v), n in zip(pairs, counts))
        s.text(x, y + h - size * 0.3, f"一只{'是' if exact else '约'} {_amount(each)}{' ' + unit if unit else ''}", max(22.0, size * 0.8), s.theme.text, 400)


def draw_skein(s: Sheet) -> None:
    """A team on its way: geese in a V, one is one, those who joined last in the accent colour."""
    import flock_shapes as fs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, joined = s.raw.get("count"), s.raw.get("joined", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, joined)) or not 3 <= count <= 40 or not 0 <= joined < count:
        raise TextureError("count 是一共几只（3–40），joined 是后来加入的几只，都要是整数")
    x, y, w, h = s.box
    arm = count - 1 - (count - 1) // 2 + 0.25
    size = min(60.0, w / (arm * 1.6 * math.cos(0.42) + 2.4), h / (2 * arm * 1.6 * math.sin(0.42) + 2.8))
    if size < 12:
        raise TextureError("box 放不下这么多雁；放大一些，或者少画几只")
    try:
        birds = fs.skein(count, (x + w / 2 + arm * 0.8 * size * math.cos(0.42), y + h / 2), 0.0, size, fs.Sky((x, y, w, h)))
    except fs.FlockError as error:
        raise TextureError(str(error)) from error
    for some, color in ((birds[: count - joined], s.theme.text), (birds[count - joined :], s.accent)):
        paper = Print()
        fs.lay(paper, some, color)
        s.parts += paper.paths()


def draw_perch(s: Sheet) -> None:
    """Something to count one by one: swallows on wires, the last few in the accent colour."""
    import flock_shapes as fs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, marked = s.raw.get("count"), s.raw.get("marked", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, marked)) or not 1 <= count <= 60 or not 0 <= marked <= count:
        raise TextureError("count 是一共几只（1–60），marked 是要标出来的几只，都要是整数")
    x, y, w, h = s.box
    size, rows = max((min(90.0, (w - 24) / (math.ceil(count / k) * 0.74 * 1.3), (h - 16) / (1.55 * k)), k) for k in range(1, 7))
    if size < 24:
        raise TextureError("box 放不下这么多燕子；放大一些，或者写明一只代表几个")
    paper, step = Print(), size * 1.55
    top = y + (h - step * rows) / 2 + size * 0.84
    highs = fs.wires(paper, [((x, top + i * step), (x + w, top + i * step)) for i in range(rows)], min(8.0, size * 0.1), s.theme.text, max(1.6, size * 0.036))
    birds = fs.perch(count, highs, (x + 12, x + w - 12), size)
    fs.lay(paper, birds[: count - marked], s.theme.text)
    fs.lay(paper, birds[count - marked :], s.accent)
    s.parts += paper.paths()


# ---------------------------------------------------------------- ceramics on one table


def draw_vessels(s: Sheet) -> None:
    """A few numbers side by side: vessels of one width on one table, each as high as its number."""
    import still_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 件，每件有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几件，从 1 数起")
    x, y, w, h = s.box
    cell, big = w / len(pairs), size * 1.7
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    if any(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) > cell - 16 for word, (name, _) in zip(words, pairs)):
        raise TextureError("名字或数太长，几件器物挤在一起；写短一些，或者把 box 放宽")
    edge = y + h - size * 3.9
    room = edge - y
    if room < 170:
        raise TextureError("box 太矮；器物下面还要写数和名字")
    radius = min(cell * 0.31, room * 0.21, 92.0)
    view = st.View(13, 0, edge - radius * 0.42)
    middles = [x + cell * (i + 0.5) for i in range(len(pairs))]
    quiet = [g for g in ("sage", "cream", "clay", "blue", "pink")]
    try:
        vessels = st.measured(view, values, middles, radius, room - radius * 0.42 + radius * 0.2 - 8, [st.fitting(v, max(values)) for v in values], ["red" if i == focus else quiet[i - 1] for i in range(1, len(pairs) + 1)])
    except st.StillError as error:
        raise TextureError(str(error)) from error
    paper, line = Print(), edge - radius * 1.5
    paper.rect(x, line, w, edge - line, st.TABLE)
    paper.rect(x, edge, w, 9, st.FRONT)
    st.stand(paper, view, vessels, floor=(x, line, w, edge - line))
    tidy(paper)
    s.parts += paper.paths()
    for i, (at, word, (name, _)) in enumerate(zip(middles, words, pairs), 1):
        s.text(at, edge + 9 + size * 1.75, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, edge + 9 + size * 3.2, name, size, s.theme.text, 700, "middle")


def draw_daylight(s: Sheet) -> None:
    """A few hours of one day: one bottle, and its shadow at every hour as the sun throws it."""
    import still_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from garden_shapes import tidy  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 个时刻，每个有 name 和 value（几点，8–16），从早到晚")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    hours = [v[0] for _, v in pairs]
    if any(hour * 2 != int(hour * 2) or not 8 <= hour <= 16 for hour in hours):
        raise TextureError("value 是几点钟，8–16，可以有半点，例如 13.5")
    words = [f"{int(hour)}:{'30' if hour % 1 else '00'}" for hour in hours]
    x, y, w, h = s.box
    first = max(text_width(word, size, bold=True) for word in words) + 24
    label = first + max(text_width(name, size, bold=True) for name, _ in pairs)
    try:
        probe = st.daylight(Print(), st.View(40), hours, 0, 0, 15, 100, plain=True)
        ends = [end for _, end, _ in probe]
        top, bottom = min(-88.0, *(b - 14 for _, b in ends)), max(12.0, *(b + 14 for _, b in ends))
        right = max(a for a, _ in ends) + 17
        k = min(h / (bottom - top), (w - label - 40) / (right + 17), 4.6)
        if k < 1.3:
            raise TextureError("box 太小；影子至少要 260 见方，右边还要写得下时刻和名字")
        if min((b - a) * k for (_, a), (_, b) in zip(ends, ends[1:])) < size * 1.5:
            raise TextureError("两个时刻的影尖挨得太近，字叠在一起；时刻隔开一些，或者把 box 放高")
        left, ground = x + (w - label - 40 - (right + 17) * k) / 2 + 17 * k, y + (h - (bottom - top) * k) / 2 - top * k
        paper = Print()
        found = st.daylight(paper, st.View(40, left, ground), hours, 0, 0, 15 * k, 100 * k, glaze="clay")
    except st.StillError as error:
        raise TextureError(str(error)) from error
    tidy(paper)
    s.parts += paper.paths()
    for i, (word, (name, _), (_, (_, b), _)) in enumerate(zip(words, pairs, found)):
        color = s.accent if i == len(pairs) - 1 else s.theme.text
        at = left + right * k + 28
        s.text(at, b + size * 0.36, word, size, color, 900)
        s.text(at + first, b + size * 0.36, name, size, color, 700)


def draw_shelf(s: Sheet) -> None:
    """Something to count one by one: a cup on the board is one, a ring where a cup should be is one missing."""
    import still_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print, rows_for  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 60 or not 0 <= done <= count:
        raise TextureError("count 是一共几只（1–60），done 是做成几只，都要是整数")
    cell, columns = rows_for(count, s.box[2], s.box[3])
    if cell < 44:
        raise TextureError("box 放不下这么多只；放大一些，或者写明一只代表几个")
    x, y, w, h = s.box
    cell, lines = min(cell, 170.0), -(-count // columns)
    paper = Print()
    st.shelf(paper, count, done, (x + (w - cell * columns) / 2, y + (h - cell * lines) / 2, cell * columns, cell * lines), columns)
    s.parts += paper.paths()


# ---------------------------------------------------------------- a swimming pool


def draw_lanes(s: Sheet) -> None:
    """Who has come how far towards one goal: a swimmer in every lane, the fingertip exactly at the number."""
    import pool_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 1 <= len(items) <= 6:
        raise TextureError("items 要是 1–6 条泳道，每条有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几条泳道，从 1 数起")
    total = s.raw.get("total", max(values))
    if isinstance(total, bool) or not isinstance(total, (int, float)) or total <= 0:
        raise TextureError("total 是泳池全长（目标或满分），要大于 0")
    x, y, w, h = s.box
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    big, lane = size * 1.5, min((h - size * 1.7 - 16) / len(pairs), 130.0)
    left, right = max(text_width(name, size, bold=True) for name, _ in pairs) + 66, max(text_width(word, big, bold=True) for word in words) + 34
    pool = (x + left, y + 16 + (h - size * 1.7 - 16 - lane * len(pairs)) / 2, w - left - right, lane * len(pairs))
    if pool[2] < 420 or lane < 60:
        raise TextureError("box 太小，或者名字太长；泳池至少 420 宽，一条泳道至少 60 高")
    count = next((int(total / k) for k in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500, 1000, 5000, 10000) if total % k == 0 and 5 <= total / k <= min(60, pool[2] / 8)), 0) if total == int(total) else 0
    if any(a + pool[1] > 720 for a in (pool[3],)):
        raise TextureError("box 超出了页面")
    paper = Print()
    try:
        ps.race(paper, values, total, pool, focus=focus, floats=count or 25)
    except ps.PoolError as error:
        raise TextureError(str(error)) from error
    glints = {ps.mix(cap, ps.WHITE, 0.55) for cap, _ in ps.CAPS}  # two pixels wide here: leave them out
    paper.layers = [(color, shapes) for color, shapes in paper.layers if color not in glints]
    ps.tidy(paper)
    s.parts += paper.paths()
    for i, ((name, _), word) in enumerate(zip(pairs, words), 1):
        middle = pool[1] + lane * (i - 0.5)
        s.text(x, middle + size * 0.36, name, size, s.theme.text, 700)
        s.text(pool[0] + pool[2] + 28, middle + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)
    end, foot = _amount(total) + (f" {unit}" if unit else ""), pool[1] + pool[3] + 16 + size * 1.05
    s.text(pool[0], foot, "0", max(22.0, size * 0.8), s.theme.text, 700, "middle")
    s.text(pool[0] + pool[2], foot, end, max(22.0, size * 0.8), s.theme.text, 700, "middle")


def draw_depths(s: Sheet) -> None:
    """How deep each thing lies: a pool cut open, every floor as deep as its number, a weighted line down to it."""
    import pool_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 段水深，每段有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几段，从 1 数起")
    x, y, w, h = s.box
    big, words = size * 1.6, [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    head, part = big + size * 1.75 + 24, (w - 28) / len(pairs)
    if max(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)) > part - 12:
        raise TextureError("名字或数太长，几段挤在一起；写短一些，或者把 box 放宽")
    if h - head < 180:
        raise TextureError("box 太矮；水面上还要写名字和数")
    paper = Print()
    try:
        spots = ps.soundings(paper, values, (x + 14, y + head, w - 28, h - head - 14), focus=focus, ground=s.theme.bg)
    except ps.PoolError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()
    for i, ((at, _), word, (name, _)) in enumerate(zip(spots, words, pairs), 1):
        s.text(at, y + size, name, size, s.theme.text, 700, "middle")
        s.text(at, y + size * 1.35 + big, word, big, s.accent if i == focus else s.theme.text, 900, "middle")


def draw_floats(s: Sheet) -> None:
    """Something to count one by one: one float on the rope is one, what is still to come lies on the floor."""
    import pool_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print, rows_for  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 100 or not 0 <= done <= count:
        raise TextureError("count 是一共几个（1–100），done 是做完几个，都要是整数")
    x, y, w, h = s.box
    inner = (x + 30, y + 26, w - 60, h - 52)
    if inner[2] < 160 or inner[3] < 60:
        raise TextureError("box 太小；泳池至少 220 宽、112 高")
    _, columns = rows_for(count, inner[2], inner[3], 0.62)
    columns = min(columns, 20)
    rows = math.ceil(count / columns)
    high = min(inner[3], rows * inner[2] / (columns + 1.6) * 1.05)
    pool = (x + 14, y + (h - high) / 2 - 12, w - 28, high + 24)
    paper = Print()
    paper.rect(*pool, ps.WATER)
    water = ps.Water(7, 150)
    ps.shine(paper, water, pool, None, (ps.mix(ps.WATER, ps.PALE, 0.30), ps.mix(ps.WATER, ps.PALE, 0.70)))
    try:
        ps.winding(paper, count, done, (inner[0], y + (h - high) / 2, inner[2], high), columns, water=water)
    except ps.PoolError as error:
        raise TextureError(str(error)) from error
    ps.edge(paper, pool, tile=45)
    s.parts += paper.paths()


# ---------------------------------------------------------------- mountains


def draw_summits(s: Sheet) -> None:
    """A few numbers side by side: every mountain exactly as high as its number, name and number above the peak."""
    import alpine_shapes as al  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 座山，每座有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几座山，从 1 数起")
    x, y, w, h = s.box
    big, words = size * 1.6, [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    if max(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)) > w / len(pairs) - 12:
        raise TextureError("名字或数太长，几座山挤在一起；写短一些，或者把 box 放宽")
    head = big + size * 1.5 + 16 + (46 if focus else 0)
    if h - head < 150:
        raise TextureError("box 太矮；山尖上还要写名字和数")
    paper = Print()
    try:
        tops = al.summits(paper, values, (x, y + head, w, h - head - 8), focus=focus, rock=al.Rock(al.SNOW, al.FAR_SHADE, al.FAR_HALF))
        al.woods(paper, y + h - 7, 2, 2, round(w / 26), 26, al.WOODS[1], box=s.box)  # hides the straight foot
    except al.AlpineError as error:
        raise TextureError(str(error)) from error
    al.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, py), word, (name, _)) in enumerate(zip(tops, words, pairs), 1):
        level = py - (62 if i == focus else 18)
        s.text(px, level - big * 1.05, name, size, s.theme.text, 700, "middle")
        s.text(px, level, word, big, s.accent if i == focus else s.theme.text, 900, "middle")


def draw_ropeway(s: Sheet) -> None:
    """How far something has come: a cable car after exactly ``done`` of ``total``; stations stand where they belong."""
    import alpine_shapes as al  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    done, total, unit, stops = s.raw.get("done"), s.raw.get("total"), str(s.raw.get("unit") or ""), s.raw.get("stops") or []
    if any(isinstance(n, bool) or not isinstance(n, (int, float)) for n in (done, total)) or total <= 0 or not 0 <= done <= total:
        raise TextureError("total 是全程，done 是走到哪，要在 0 和 total 之间")
    if not isinstance(stops, list) or len(stops) > 4:
        raise TextureError("stops 是沿途的站，最多 4 个，每个有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "stops") for item in stops], s.number("size", 28, 24, 40)
    if any(not 0 < v[0] <= total for _, v in pairs):
        raise TextureError("每一站都要在 0 和 total 之间")
    x, y, w, h = s.box
    if w < 620 or h < 360:
        raise TextureError("box 太小；索道至少 620 宽、360 高")
    paper, foot = Print(), y + h - size * 1.9
    a, b = (x + 60, foot - 110), (x + w - 150, y + 66)
    al.massif(paper, (b[0], b[1] + 4), x + w * 0.42, x + w, foot, al.Rock(al.SNOW, al.FAR_SHADE, al.FAR_HALF), seed=12)
    line = al.cable(a, b, 0.05)
    for name, v in pairs:
        at = al.along(line, v[0] / total)
        if v[0] < total:
            al.pylon(paper, *at, foot, 0.8, al.mix(al.INK, s.theme.bg, 0.45))
    al.woods(paper, foot + 6, 3, 2, round(w / 24), 30, al.WOODS[1], box=(x, y, w, foot + 14 - y))
    spot = al.ropeway(paper, a, b, done / total, size=1.15, done=s.accent)
    al.flag(paper, b[0], b[1], 0.9)
    al.tidy(paper)
    s.parts += paper.paths()
    last = x - 20.0
    for name, v in sorted(pairs, key=lambda p: p[1][0]):
        at = al.along(line, v[0] / total)[0]
        wide = text_width(name, size, bold=True)
        left = min(at - wide / 2, x + w - wide)
        if left < last + 10:
            raise TextureError("沿途的站离得太近，名字会叠在一起；少写几站，或者把名字写短")
        s.text(left, foot + size * 1.5, name, size, s.theme.text, 700)
        last = left + wide
    word = f"{_amount(done)}{' ' + unit if unit else ''}"
    big = size * 2.2
    s.text(max(x, spot[0] - 60 - text_width(word, big, bold=True)), max(y + big, spot[1] - 24), word, big, s.accent, 900)


def draw_pinewood(s: Sheet) -> None:
    """Something to count one by one: one tree is one, and what is gone is a stump."""
    import alpine_shapes as al  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    standing = s.raw.get("standing", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, standing)) or not 1 <= count <= 120 or not 0 <= standing <= count:
        raise TextureError("count 是一共几棵（1–120），standing 是还站着几棵，都要是整数")
    x, y, w, h = s.box
    fits = lambda c: min(h / (math.ceil(count / c) * 1.06 + 0.04), w / c * 1.75)  # noqa: E731
    columns = max(range(1, min(count, 30) + 1), key=lambda c: (round(fits(c), 1), count % c == 0))
    try:
        paper = Print()
        al.pinewood(paper, count, standing, (x, y, w, h), columns)
    except al.AlpineError as error:
        raise TextureError(str(error)) from error
    s.parts += paper.paths()


# ---------------------------------------------------------------- cakes


def draw_wedges(s: Sheet) -> None:
    """How something is shared out: a round cake cut so that every piece is exactly as large as its number."""
    import cake_shapes as ck  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 份，每份有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几份，从 1 数起")
    x, y, w, h = s.box
    big, words = size * 1.6, [f"{_amount(v)}{unit}" for v in values]
    side = max(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)) + 26
    label = big + size * 1.35
    r = min((w - 2 * side) / 2.7, (h - 2 * label) / 1.80)
    if r < 110:
        raise TextureError("box 太小，或者名字太长；蛋糕至少要 280 宽，四周还要写名字")
    high = r * 0.46
    cake = ck.Cake(x + w / 2, y + label + r * 0.60, r, high, 0.50)
    paper = Print()
    paper.fill(ck._oval(cake.x + 8, cake.y + high + 6, r * 1.22, r * 0.61, sides=60), ck.mix(s.theme.bg, ck.INK, 0.14))
    try:
        parts = ck.sizes(values, 6, "蛋糕")
        lead = parts[focus - 1] if focus else 0
        start = math.pi * 0.36 - math.pi * lead - 2 * math.pi * sum(parts[: focus - 1]) if focus else -math.pi / 2  # the marked piece comes out towards us
        places = ck.slices(paper, cake, values, focus=focus, apart=0.09, pull=0.28, start=start)
    except ck.CakeError as error:
        raise TextureError(str(error)) from error
    ck.tidy(paper)
    s.parts += paper.paths()
    spots = []
    for i, ((_, turn), word, (name, _)) in enumerate(zip(places, words, pairs), 1):
        c, d = math.cos(turn), math.sin(turn)
        out = 1.44 if i == focus else 1.25
        wide = max(text_width(word, big, bold=True), text_width(name, size, bold=True))
        px, py = cake.x + r * out * c, cake.y + r * 0.5 * out * d + (high + 8 if d > 0 else high * 0.3 * (1 - abs(d)))
        anchor = "middle" if abs(c) < 0.35 else "start" if c > 0 else "end"
        left = min(max(px - {"start": 0, "middle": wide / 2, "end": wide}[anchor], x), x + w - wide)
        spots.append([left, min(max(py - label * (0.5 - 0.5 * d), y), y + h - label), wide, anchor, i])
    meet = lambda a, b: a[0] < b[0] + b[2] + 10 and b[0] < a[0] + a[2] + 10 and a[1] < b[1] + label and b[1] < a[1] + label  # noqa: E731
    for _ in range(60):  # names that touch move apart, up and down
        for k, a in enumerate(spots):
            for b in spots[k + 1 :]:
                if meet(a, b):
                    high_one, low_one = sorted((a, b), key=lambda spot: spot[1])
                    push = (high_one[1] + label - low_one[1]) / 2 + 1
                    high_one[1], low_one[1] = max(y, high_one[1] - push), min(y + h - label, low_one[1] + push)
    if any(meet(a, b) for k, a in enumerate(spots) for b in spots[k + 1 :]):
        raise TextureError("几份太小又挨着，名字会叠在一起；把小的合并")
    for left, top, wide, anchor, i in spots:
        at = {"start": left, "middle": left + wide / 2, "end": left + wide}[anchor]
        s.text(at, top + big * 0.86, words[i - 1], big, s.accent if i == focus else s.theme.text, 900, anchor)
        s.text(at, top + big * 0.86 + size * 1.25, pairs[i - 1][0], size, s.theme.text, 700, anchor)


def draw_sponge(s: Sheet) -> None:
    """What something is built from: a cut layer cake, every layer exactly as thick as its number, the first at the bottom."""
    import cake_shapes as ck  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 层，每层有 name 和 value，第一层在最下面")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几层，从 1 数起")
    x, y, w, h = s.box
    big, words = size * 1.35, [f"{_amount(v)}{unit}" for v in values]
    left, right = max(text_width(name, size, bold=True) for name, _ in pairs) + 40, max(text_width(word, big, bold=True) for word in words) + 64
    wide, top, tall = min(w - left - right, 420.0), y + 58, h - 58 - 26
    at = x + left + (w - left - right - wide) / 2
    paper = Print()
    paper.fill(ck._oval(at + wide / 2 + 10, y + h - 14, wide * 0.72, 12, sides=50), ck.STAND_DARK)
    paper.fill(ck._oval(at + wide / 2 + 10, y + h - 20, wide * 0.72, 12, sides=50), ck.STAND_LIGHT)
    try:
        levels = ck.sponge(paper, values, (at, top, wide, tall), focus=focus)
    except ck.CakeError as error:
        raise TextureError(str(error)) from error
    paper.fill([(at, top), (at + wide, top), (at + wide + 32, top - 26), (at + 32, top - 26)], ck.CHOCOLATE)
    paper.fill([(at + wide, top), (at + wide + 32, top - 26), (at + wide + 32, top + tall - 26), (at + wide, top + tall)], "#4A271D")
    ck.berry(paper, at + wide / 2 + 16, top - 20, 24)
    ck.tidy(paper)
    s.parts += paper.paths()
    if min(b - a for a, b in levels) < size * 1.15:
        raise TextureError("最薄的一层放不下名字；把小的合并，或者把图放高")
    for i, ((a, b), (name, _), word) in enumerate(zip(levels, pairs, words), 1):
        color = s.accent if i == focus else s.theme.text
        s.text(at - 24, (a + b) / 2 + size * 0.36, name, size, s.theme.text, 700, "end")
        s.text(at + wide + 50, (a + b) / 2 + big * 0.36, word, big, color, 900)


def draw_candles(s: Sheet) -> None:
    """Something to count one by one: one candle is one, and those that are done burn."""
    import cake_shapes as ck  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    lit = s.raw.get("lit", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 60 or not 0 <= lit <= count:
        raise TextureError("count 是一共几根蜡烛（1–60），lit 是点着几根，都要是整数")
    x, y, w, h = s.box
    r = min(w / 2.72, h / 1.95)  # the shadow falls to the right
    if r < 120:
        raise TextureError("box 太小；蛋糕至少要 320 宽、240 高")
    tall = r * (0.34 if count <= 12 else 0.27)
    cake = ck.Cake(x + w / 2 - r * 0.07, y + (h - r * 1.92) / 2 + r * 0.80, r, r * 0.50, 0.34, ck.VANILLA)
    paper = Print()
    ck.stand(paper, cake, cake.y + cake.high + r * 0.50, shadow=ck.mix(s.theme.bg, ck.INK, 0.14))
    ck.wedge(paper, cake, -math.pi / 2, 1.5 * math.pi)
    candles = Print()
    ck.candles(candles, count, lit, cake, tall)
    ck.tidy(candles)
    paper.layers += candles.layers
    s.parts += paper.paths()


# ---------------------------------------------------------------- matches


def draw_burnt(s: Sheet) -> None:
    """How much is used up: matches as long as ``total``, each burnt exactly as far as its number."""
    import match_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit, total = s.raw.get("items"), str(s.raw.get("unit") or ""), s.raw.get("total", 100)
    if not isinstance(items, list) or not 1 <= len(items) <= 6:
        raise TextureError("items 要是 1–6 根，每根有 name 和 value")
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        raise TextureError("total 是整根火柴代表多少，要是数字")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几根，从 1 数起")
    x, y, w, h = s.box
    big, words = size * 1.6, [f"{_amount(v)}{unit}" for v in values]
    left = max(text_width(name, size, bold=True) for name, _ in pairs) + 34
    right = max(text_width(word, big, bold=True) for word in words) + 44
    paper = Print()
    try:
        tips = ma.burning(paper, values, total, (x + left, y, w - left - right, h), focus=focus, ground=s.theme.bg, window=s.box)
    except ma.MatchError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()
    for i, ((_, level), (name, _), word) in enumerate(zip(tips, pairs, words), 1):
        s.text(x, level + size * 0.36, name, size, s.theme.text, 700)
        s.text(x + w - right + 44, level + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_matchbox(s: Sheet) -> None:
    """Something to count one by one: one match is one; those that are used are black, the last of them still burns."""
    import match_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    used = s.raw.get("used", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, used)) or not 1 <= count <= 60 or not 0 <= used <= count:
        raise TextureError("count 是一共几根火柴（1–60），used 是用掉几根，都要是整数")
    x, y, w, h = s.box

    def grid(columns: int) -> tuple[float, float]:
        return (w - 20) / columns, h / math.ceil(count / columns)

    fits = [c for c in range(1, count + 1) if grid(c)[0] >= 16 and grid(c)[1] >= 104]
    if not fits:
        raise TextureError("box 太小，火柴挤在一起；放大 box，或者少放几根")
    # a stick about five times as long as the room beside it; full drawers first
    columns = min(fits, key=lambda c: (abs(math.log(grid(c)[1] / grid(c)[0] / 5.0)) + (0.1 + 0.6 * (1 - count % c / c) if count % c else 0), c))
    paper = Print()
    try:
        ma.tray(paper, count, used, (x, y, w, h), columns, lit=used > 0)
    except ma.MatchError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()


def draw_kindle(s: Sheet) -> None:
    """How one thing starts the next: a row of matches, the first burnt down furthest."""
    import match_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    steps, size = s.raw.get("steps"), s.number("size", 32, 24, 44)
    if not isinstance(steps, list) or not 2 <= len(steps) <= 5 or any(not isinstance(step, str) or not step.strip() for step in steps):
        raise TextureError("steps 要是 2–5 步，每步是一个短句")
    focus = s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(steps)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    room = w / len(steps)
    if max(text_width(step, size, bold=True) for step in steps) > room - 16:
        raise TextureError("步骤的名字太长，会挨到旁边的；写短一些，或者把 box 放宽")
    paper = Print()
    burnt = [0.60 - 0.55 * i / (len(steps) - 1) for i in range(len(steps))]
    try:
        ma.relay(paper, burnt, (x, y + 64, w, h - size * 2 - 64), ground=s.theme.bg, window=s.box)
    except ma.MatchError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()
    for i, step in enumerate(steps, 1):
        s.text(x + room * (i - 0.5), y + h - size * 0.5, step, size, s.accent if i == focus else s.theme.text, 900, "middle")


# ---------------------------------------------------------------- rice terraces


def draw_paddies(s: Sheet) -> None:
    """Something to count one by one: one field is one, from the top row down; what is not done yet lies dry."""
    import terrace_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 100 or not 0 <= done <= count:
        raise TextureError("count 是一共几块田（1–100），done 是做成几块，都要是整数")
    try:
        land = tr.plots(count, s.box)
    except tr.TerraceError as error:
        raise TextureError(str(error)) from error
    tones = (tr.WATER, tr.WATER_PALE, tr.RICE, tr.WATER_DEEP, tr.RICE)
    look = {spot: tones[(i * 7 + i // 5) % 5] if i < done else tr.DRY for i, spot in enumerate(tr.order(land))}
    paper = Print()
    tr.paint(paper, land, lambda k, j: look[k, j], box=s.box)
    tr.tidy(paper)
    s.parts += paper.paths()


def _terrace_items(s: Sheet, most: int, what: str) -> tuple[list[str], list[float], int | None, float]:
    items, focus = s.raw.get("items"), s.raw.get("focus")
    if not isinstance(items, list) or not 2 <= len(items) <= most:
        raise TextureError(f"items 要是 2–{most} {what}，每{what}有 name 和 value")
    pairs = [_strip_label(item, ("value",), "items") for item in items]
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError(f"focus 是第几{what}，从 1 数起")
    return [name for name, _ in pairs], [v[0] for _, v in pairs], focus, s.number("size", 28, 24, 40)


def draw_stairfields(s: Sheet) -> None:
    """Which is more: a hill cut into steps, each exactly as high as its number."""
    import terrace_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "级")
    unit = str(s.raw.get("unit") or "")
    x, y, w, h = s.box
    step, big = (w - 30) / len(values), size * 1.7
    words = [f"{_amount(v)}{unit}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 14:
        raise TextureError("名字或数字比一级还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper, room, spare = Print(), size * 1.6, big * 1.1
    try:
        tops = tr.stairs(paper, values, (x, y + spare, w, h - room - spare), focus=focus)
    except tr.TerraceError as error:
        raise TextureError(str(error)) from error
    tr.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(tops, names, words), 1):
        inside = y + h - room - top > big + 34  # the number stands on the bank; a low step carries it on top
        color = (tr.SHINE if i != focus else "#FFE3A3") if inside else s.accent if i == focus else s.theme.text
        s.text(mid + (0 if inside else 15), top + 26 + big * 0.86 if inside else top - 44, word, big, color, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_cascade(s: Sheet) -> None:
    """What is left on the way down: the water falling over each bank is exactly as wide as its number."""
    import terrace_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 5, "层")
    x, y, w, h = s.box
    big, words = size * 1.5, [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    left, right = max(text_width(name, size, bold=True) for name in names) + 26, max(text_width(word, big, bold=True) for word in words) * 1.06 + 26
    paper = Print()
    try:
        levels = tr.cascade(paper, values, (x + left, y, w - left - right, h), focus=focus)
    except tr.TerraceError as error:
        raise TextureError(str(error)) from error
    tr.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _, _), name, word) in enumerate(zip(levels, names, words), 1):
        s.text(x, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(x + w - right + 26, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


# ---------------------------------------------------------------- folding fans


def draw_openfans(s: Sheet) -> None:
    """Which is more: folding fans in a row, each opened exactly as far as its number; the largest is half a circle."""
    import fan_shapes as fn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 5, "把")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 14:
        raise TextureError("名字或数字比一把扇子还宽，会叠在一起；写短一些，或者把 box 放宽")
    room = big * 1.35 + size * 1.7
    r = min(step * 0.47, (h - room) / 1.12)
    top = y + (h - room - r * 1.12) / 2
    paper = Print()
    try:
        fn.fans(paper, values, (x, top, w, r * 1.12), focus=focus, ground=s.theme.bg)
    except fn.FanError as error:
        raise TextureError(str(error)) from error
    fn.tidy(paper)
    s.parts += paper.paths()
    for i, (name, word) in enumerate(zip(names, words), 1):
        mid = x + step * (i - 0.5)
        s.text(mid, top + r * 1.12 + big * 1.15, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, top + r * 1.12 + big * 1.35 + size * 1.15, name, size, s.theme.text, 700, "middle")


def draw_pleats(s: Sheet) -> None:
    """Something to count one by one: one pleat of a big fan is one; what is not done yet is bare paper."""
    import fan_shapes as fn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 2 <= count <= 100 or not 0 <= done <= count:
        raise TextureError("count 是一共几折（2–100），done 是画好几折，都要是整数")
    paper = Print()
    try:
        fn.pleated(paper, count, done, s.box)
    except fn.FanError as error:
        raise TextureError(str(error)) from error
    fn.tidy(paper)
    s.parts += paper.paths()


def draw_foldscreen(s: Sheet) -> None:
    """One after another: a folding screen, one panel for each step, the one that matters painted."""
    import fan_shapes as fn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 32, 24, 48)
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(item, str) and item.strip() for item in items):
        raise TextureError("items 要是 2–6 扇，每扇一句短话")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(items)):
        raise TextureError("focus 是第几扇，从 1 数起")
    if max(text_width(item, size, bold=True) for item in items) > s.box[2] / len(items) * 0.80:
        raise TextureError("字比一扇屏风还宽；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        faces = fn.screen(paper, len(items), s.box, focus=focus)
    except fn.FanError as error:
        raise TextureError(str(error)) from error
    fn.tidy(paper)
    s.parts += paper.paths()
    for i, ((x, y, w, h), item) in enumerate(zip(faces, items), 1):
        color = fn.CREAM if i == focus else fn.INK
        s.text(x + w / 2, y + h * 0.36, str(i), size * 1.9, color, 900, "middle")
        s.text(x + w / 2, y + h * 0.36 + size * 1.9, item, size, color, 700, "middle")


# ---------------------------------------------------------------- the deep sea


def draw_divebells(s: Sheet) -> None:
    """Which is more: diving bells on their lines, each hanging exactly as deep as its number."""
    import deepsea_shapes as ds  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "只钟")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    r = min(34.0, step * 0.17)
    if max(text_width(name, size, bold=True) for name in names) > step - 14 or max(text_width(word, big, bold=True) for word in words) > step - r - 22:
        raise TextureError("名字或数字太宽，会碰到旁边的绳子；写短一些，或者把 box 放宽")
    paper, room = Print(), size * 1.9
    try:
        out = ds.dive(paper, values, (x, y + room, w - r * 1.4, h - room - 4), focus=focus, line=s.theme.text)
    except ds.DeepSeaError as error:
        raise TextureError(str(error)) from error
    ds.tidy(paper)
    s.parts += paper.paths()
    for i, ((cx, deep), name, word) in enumerate(zip(out, names, words), 1):
        s.text(cx, y + size * 0.95, name, size, s.theme.text, 700, "middle")
        s.text(cx + r + 12, deep - r + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_shoal(s: Sheet) -> None:
    """Something to count one by one: one fish is one, up to 120; some of them shine and swim the other way."""
    import deepsea_shapes as ds  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 120 or not 0 <= lit <= count:
        raise TextureError("count 是一共几条鱼（1–120），lit 是亮着的几条，都要是整数")
    paper = Print()
    try:
        ds.shoal(paper, count, lit, s.box)
    except ds.DeepSeaError as error:
        raise TextureError(str(error)) from error
    s.parts += paper.paths()


def draw_sounding(s: Sheet) -> None:
    """One after another, deeper and deeper: floats on a plumb line, each exactly at its depth."""
    import deepsea_shapes as ds  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "处")
    x, y, w, h = s.box
    unit = s.raw.get("unit")
    if max(text_width(name, size * 1.25, bold=True) for name in names) > w - 80 - (size * 5 if unit else 0):
        raise TextureError("名字比 box 还宽；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        floats = ds.sounding(paper, values, (x + 14, y + 10, 40, h - 26), focus=focus, line=s.theme.text)
    except ds.DeepSeaError as error:
        raise TextureError(str(error)) from error
    s.parts += paper.paths()
    for i, ((_, at), name, value) in enumerate(zip(floats, names, values), 1):
        color = s.accent if i == focus else s.theme.text
        s.text(x + 80, at + size * 0.45, name, size * 1.25, color, 900)
        if unit:  # without a unit the depths only give the order
            s.text(x + w, at + size * 0.45, f"{_amount(value)}{unit}", size * 1.25, color, 700, "end")


# ---------------------------------------------------------------- books on their shelves


def draw_bookspines(s: Sheet) -> None:
    """Which is more: books standing on one shelf, each exactly as high as its number."""
    import bookshelf_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "本")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一本书的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        tops = bk.spines(paper, values, (x, y + big * 1.25, w, h - big * 1.25 - size * 1.6), focus=focus)
    except bk.BookshelfError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(tops, names, words), 1):
        s.text(mid, top - size * 0.55, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_bookpile(s: Sheet) -> None:
    """What a whole is made of: books lying on each other, each exactly as thick as its number."""
    import bookshelf_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "本")
    x, y, w, h = s.box
    big, words = size * 1.25, [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    side = max(text_width(word, big, bold=True) for word in words) + 26
    paper = Print()
    try:
        books = bk.pile(paper, values, (x, y, w - side, h), focus=focus)
    except bk.BookshelfError as error:
        raise TextureError(str(error)) from error
    if min(thick for _, thick in books) < size * 1.15 or max(text_width(name, size, bold=True) for name in names) > (w - side) * 0.62:
        raise TextureError("有一本太薄或者太短，名字写不下；放大 box、写短一些，或者把小的合并")
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _), name, word) in enumerate(zip(books, names, words), 1):
        s.text(x + (w - side) * 0.52, mid + size * 0.36, name, size, bk.PAGE_LIGHT, 700, "middle")  # as if stamped on the spine
        s.text(x + w - side + 26, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_bookrack(s: Sheet) -> None:
    """Something to count one by one: one book is one; what is missing is a dark gap, what is still to come is wrapped."""
    import bookshelf_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, done, rest = s.raw.get("count"), s.raw.get("done", s.raw.get("count")), s.raw.get("rest", "wrapped")
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 120 or not 0 <= done <= count:
        raise TextureError("count 是一共几本（1–120），done 是有了几本，都要是整数")
    if rest not in ("wrapped", "gap"):
        raise TextureError("rest 是剩下的怎么画：wrapped 还包着，gap 空着")
    left = tuple(range(done + 1, count + 1))
    paper = Print()
    try:
        bk.rack(paper, count, s.box, gone=left if rest == "gap" else (), closed=left if rest == "wrapped" else ())
    except bk.BookshelfError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()


# ---------------------------------------------------------------- a street in the rain


def draw_brollies(s: Sheet) -> None:
    """How many people out of how many: one umbrella from above is one person, the rest are pale."""
    import umbrella_shapes as um  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 120 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个人（1–120），lit 是有颜色的几个，都要是整数")
    paper = Print()
    try:
        um.crowd(paper, count, lit, s.box, ground=s.theme.bg)
    except um.UmbrellaError as error:
        raise TextureError(str(error)) from error
    um.tidy(paper)
    s.parts += paper.paths()


def draw_canopyshares(s: Sheet) -> None:
    """What a whole is made of: one umbrella from above, divided exactly by the numbers, clockwise from the top."""
    import umbrella_shapes as um  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "份")
    x, y, w, h = s.box
    big, step = size * 1.3, size * 2.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    side = max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) + 26
    r = min(h / 2.16, (w - 2 * side - 40) / 2.12)
    middle, centre = x + w / 2, y + h / 2 - r * 0.03
    paper = Print()
    try:
        shares = um.canopy(paper, values, middle, centre, r, focus=focus, shadow=um.mix(s.theme.bg, um.SHADOW, 0.16))
    except um.UmbrellaError as error:
        raise TextureError(str(error)) from error
    um.tidy(paper)
    s.parts += paper.paths()
    for right in (True, False):  # the words stand beside their share, pushed apart where shares are thin
        rows = sorted((centre + r * math.sin(a), a, i) for i, (_, a) in enumerate(shares) if (math.cos(a) >= 0) is right)
        if not rows:
            continue
        if len(rows) * step > h:
            raise TextureError("一边的文字太多，放不下；把 box 放高，或者把小的合并")
        spots = [max(y + step / 2, min(y + h - step / 2, at)) for at, *_ in rows]
        for k in range(1, len(spots)):
            spots[k] = max(spots[k], spots[k - 1] + step)
        spots[-1] = min(spots[-1], y + h - step / 2)
        for k in range(len(spots) - 2, -1, -1):
            spots[k] = min(spots[k], spots[k + 1] - step)
        edge = middle + (r + 38 if right else -r - 26)
        for at, (_, _, i) in zip(spots, rows):
            s.text(edge, at - size * 0.12, words[i], big, s.accent if i + 1 == focus else s.theme.text, 900, "start" if right else "end")
            s.text(edge, at + size * 1.0, names[i], size, s.theme.text, 700, "start" if right else "end")


def draw_raingauges(s: Sheet) -> None:
    """Which is more: glass tubes in a row, each filled exactly as high as its number."""
    import umbrella_shapes as um  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一个雨量筒的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        tubes = um.gauges(paper, values, (x, y + big * 1.3, w, h - big * 1.3 - size * 1.7), focus=focus)
    except um.UmbrellaError as error:
        raise TextureError(str(error)) from error
    um.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _), name, word) in enumerate(zip(tubes, names, words), 1):
        s.text(mid, y + big * 0.9, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a chessboard


def draw_boardsquares(s: Sheet) -> None:
    """How many out of how many: a board from straight above, one square is one, the marked ones stand out."""
    import chess_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, marked = s.raw.get("count"), s.raw.get("marked", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, marked)) or not 4 <= count <= 120 or not 0 <= marked <= count:
        raise TextureError("count 是一共几格（4–120），marked 是标红的几格，都要是整数")
    if not marked or marked > count * 0.4:
        spots = tuple(range(count - marked + 1, count + 1))  # many: one block at the end
    else:
        spots = tuple(sorted(random.Random(count * 7 + marked).sample(range(1, count + 1), marked)))  # few: here and there, like losses
    paper = Print()
    try:
        cs.squares(paper, count, s.box, marked=spots, light=cs.LIGHT, mark=cs.CLAY)
    except cs.ChessError as error:
        raise TextureError(str(error)) from error
    cs.tidy(paper)
    s.parts += paper.paths()


def draw_boardlanes(s: Sheet) -> None:
    """Which is more: a lane of squares for every number, its pawn has walked exactly that far."""
    import chess_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "条")
    x, y, w, h = s.box
    big, words = size * 1.7, [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    left = max(text_width(name, size, bold=True) for name in names) + 24
    right = max(text_width(word, big, bold=True) for word in words) + 24
    paper = Print()
    try:
        ends = cs.lanes(paper, values, (x + left, y, w - left - right, h - 6), focus=focus, ground=s.theme.bg)
    except cs.ChessError as error:
        raise TextureError(str(error)) from error
    cs.tidy(paper)
    s.parts += paper.paths()
    deep = min(46.0, (h - 6) / len(values) * 0.34)
    for i, ((_, foot), name, word) in enumerate(zip(ends, names, words), 1):  # the numbers stand in one column, clear of the squares
        s.text(x, foot + deep / 2 + size * 0.36, name, size, s.theme.text, 700)
        s.text(x + w, foot + deep / 2 + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900, "end")


def draw_chesslineup(s: Sheet) -> None:
    """Who plays which part: one piece for every name, all to the same scale on one line."""
    import chess_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or any(not isinstance(i, dict) or not str(i.get("name") or "").strip() for i in items):
        raise TextureError("items 要是 2–6 枚，每枚有 name 和 piece")
    kinds = [str(i.get("piece") or "pawn") for i in items]
    if any(kind not in cs.KINDS for kind in kinds):
        raise TextureError("piece 可选：" + "、".join(cs.KINDS))
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(items)):
        raise TextureError("focus 是第几枚，从 1 数起")
    names = [str(i["name"]).strip() for i in items]
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一枚子的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        tops = cs.lineup(paper, kinds, (x, y, w, h - size * 1.7), focus=focus)
    except cs.ChessError as error:
        raise TextureError(str(error)) from error
    cs.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _), name) in enumerate(zip(tops, names), 1):
        s.text(mid, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- letters and stamps


def draw_stampsheet(s: Sheet) -> None:
    """How many out of how many: one stamp is one matter; what is done is cancelled, or what is lost is torn out."""
    import stamp_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, done, gone = s.raw.get("count"), s.raw.get("done", 0), s.raw.get("gone", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done, gone)) or not 1 <= count <= 100 or min(done, gone) < 0 or done + gone > count:
        raise TextureError("count 是一共几枚（1–100），done 是盖了戳的，gone 是撕掉的，都要是整数，合起来不超过 count")
    torn = tuple(sorted(random.Random(count * 5 + gone).sample(range(done + 1, count + 1), gone)))
    paper = Print()
    try:
        ps.sheet(paper, count, s.box, done=range(1, done + 1), gone=torn, ground=s.theme.bg)
    except ps.StampError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()


def draw_stampstrips(s: Sheet) -> None:
    """Which is more: strips of stamps, each torn off exactly at its number."""
    import stamp_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.7
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一条邮票的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        tops = ps.strips(paper, values, (x, y + big * 1.25, w, h - big * 1.25 - size * 1.6), focus=focus, ground=s.theme.bg)
    except ps.StampError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(tops, names, words), 1):
        s.text(mid, top - size * 0.55, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_postroute(s: Sheet) -> None:
    """In which order: a letter travels from postmark to postmark, the name of each stop beneath it."""
    import stamp_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 站，每站一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一站都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几站，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一站的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ps.route(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ps.StampError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()
    r = min(w / len(names) * 0.27, (h - size * 1.7) * 0.34, 70.0)
    for i, ((px, py), name) in enumerate(zip(spots, names), 1):
        tone = s.accent if i == focus else s.theme.text
        s.text(px, py + r * 0.26, str(i), r * 0.74, tone, 900, "middle")
        s.text(px, y + h - size * 0.3, name, size, tone, 700, "middle")


# ---------------------------------------------------------------- kites on their lines


def draw_kiteheights(s: Sheet) -> None:
    """Which is more: one kite for every number, flying exactly that high above the grass."""
    import kite_shapes as kt  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一只风筝的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper, top = Print(), y + big * 1.2
    try:
        spots = kt.heights(paper, values, (x, top, w, h - big * 1.2 - size * 1.6), focus=focus)
    except kt.KiteError as error:
        raise TextureError(str(error)) from error
    kt.tidy(paper)
    s.parts += paper.paths()
    kite = min(step * 0.62, (h - big * 1.2 - size * 1.6) * 0.30, 150.0)
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - kite * 0.44 - size * 0.4, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_kiteflock(s: Sheet) -> None:
    """How many out of how many: one small kite is one, the rest are only pale paper."""
    import kite_shapes as kt  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是飞起来的几只，都要是整数")
    paper = Print()
    try:
        kt.flock(paper, count, lit, s.box, ground=s.theme.bg)
    except kt.KiteError as error:
        raise TextureError(str(error)) from error
    kt.tidy(paper)
    s.parts += paper.paths()


def draw_kitetail(s: Sheet) -> None:
    """In which order: a kite with a long tail, one bow for every step, its name beneath it."""
    import kite_shapes as kt  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    paper = Print()
    try:
        spots = kt.tail(paper, len(names), (x, y, w, h - size * 1.4), focus=focus)
    except kt.KiteError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > spots[1][0] - spots[0][0] - 14:
        raise TextureError("名字比一个结的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    kt.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- records


def draw_vinylstacks(s: Sheet) -> None:
    """Which is more: one pile of records for every number, exactly as high as it."""
    import vinyl_shapes as vs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一摞唱片的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = vs.stacks(paper, values, (x, y + big * 1.4, w, h - big * 1.4 - size * 1.7), focus=focus)
    except vs.VinylError as error:
        raise TextureError(str(error)) from error
    vs.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_vinylcrate(s: Sheet) -> None:
    """How many out of how many: one sleeve is one, of the others only an empty square is left."""
    import vinyl_shapes as vs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是有封面的几张，都要是整数")
    paper = Print()
    try:
        vs.crate(paper, count, s.box, lit=lit, ground=s.theme.bg)
    except vs.VinylError as error:
        raise TextureError(str(error)) from error
    vs.tidy(paper)
    s.parts += paper.paths()


def draw_vinylsongs(s: Sheet) -> None:
    """In which order: one ring for every step, from the rim to the label, its name beside it."""
    import vinyl_shapes as vs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    paper = Print()
    try:
        spots = vs.songs(paper, len(names), (x, y, w, h), focus=focus)
    except vs.VinylError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > x + w - spots[0][0] or spots[1][1] - spots[0][1] < size * 1.2:
        raise TextureError("名字放不下；写短一些，或者把 box 放大")
    vs.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, py), name) in enumerate(zip(spots, names), 1):
        s.text(px, py + size * 0.35, name, size, s.accent if i == focus else s.theme.text, 700, "start")


# ---------------------------------------------------------------- a split-flap board


def draw_flapstrips(s: Sheet) -> None:
    """Which is more: a row of flaps for every number, lit exactly that far."""
    import flap_shapes as fl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "行")
    x, y, w, h = s.box
    big = size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    left = max(text_width(name, size, bold=True) for name in names) + 26
    right = max(text_width(word, big, bold=True) for word in words) + 24
    if w - left - right < 240:
        raise TextureError("名字和数字太长，翻牌放不下；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        ends = fl.strips(paper, values, (x + left, y, w - left - right, h), focus=focus)
    except fl.FlapError as error:
        raise TextureError(str(error)) from error
    fl.tidy(paper)
    s.parts += paper.paths()
    for i, ((_, mid), name, word) in enumerate(zip(ends, names, words), 1):
        s.text(x, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(x + w, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900, "end")


def draw_flapwall(s: Sheet) -> None:
    """How many out of how many: one flap is one, those that have turned are lit."""
    import flap_shapes as fl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是亮的几块，都要是整数")
    paper = Print()
    try:
        fl.wall(paper, count, s.box, lit=range(1, lit + 1))
    except fl.FlapError as error:
        raise TextureError(str(error)) from error
    fl.tidy(paper)
    s.parts += paper.paths()


def draw_flaptable(s: Sheet) -> None:
    """When what leaves: one row is one departure with its time, its name and how it stands."""
    import flap_shapes as fl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 32, 24, 44)
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要是 2–6 行，每行有 time、name，可以有 state")
    lines = [[str(i.get(key) or "").strip() for key in ("time", "name", "state")] for i in items]
    if not all(line[0] and line[1] for line in lines):
        raise TextureError("每一行都要有 time 和 name")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(lines)):
        raise TextureError("focus 是第几行，从 1 数起")
    columns = 3 if any(line[2] for line in lines) else 2
    need = [max(text_width(line[c], size, bold=True) for line in lines) + size * 1.3 for c in range(columns)]
    x, y, w, h = s.box
    spare = w - sum(need) - 12 * (columns - 1)
    if spare < 0:
        raise TextureError("一行放不下；把字写短一些，或者把 box 放宽")
    need[1] += spare
    if h / len(lines) * 0.8 < size * 1.5:
        raise TextureError("一行太矮，字放不下；放高一些，或者少放几行")
    paper = Print()
    try:
        rows = fl.table(paper, len(lines), need, s.box)
    except fl.FlapError as error:
        raise TextureError(str(error)) from error
    fl.tidy(paper)
    s.parts += paper.paths()
    for i, (cells, line) in enumerate(zip(rows, lines), 1):
        for c, ((u, v, a, b), word) in enumerate(zip(cells, line)):
            if word:
                s.text(u + size * 0.6 if c == 1 else u + a / 2, v + b / 2 + size * 0.36, word, size, fl.YELLOW if i == focus else fl.CREAM, 700, "start" if c == 1 else "middle")


# ---------------------------------------------------------------- seven pieces


def draw_tangramshare(s: Sheet) -> None:
    """How a whole is divided: a square cut by straight lines, every part exactly its share of the area."""
    import tangram_shapes as tg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "块")
    x, y, w, h = s.box
    side, whole = min(h, w * 0.56), sum(values)
    row = h / len(values)
    words = [f"{v / whole * 100:.0f}%" for v in values]
    big = min(size * 1.5, row * 0.62)
    if row < size * 1.5 or side < 160:
        raise TextureError("地方太矮，名字排不下；放高一些，或者少分几块")
    if max(text_width(name, size, bold=True) for name in names) + max(text_width(word, big, bold=True) for word in words) + 60 > w - side - 40:
        raise TextureError("名字太长，方块旁边放不下；写短一些，或者把 box 放宽")
    order = sorted(range(len(values)), key=lambda i: -values[i])
    palette = [tg.BLUE, tg.YELLOW, "#3F7F74", tg.SKY, tg.CORAL, tg.MINT, "#7A5230"]
    lead = focus - 1 if focus else order[0]
    tones = {lead: tg.RED, **dict(zip([i for i in order if i != lead], palette))}
    paper = Print()
    try:
        tg.cut_square(paper, values, x, y + (h - side) / 2, side, [tones[i] for i in range(len(values))], ground=s.theme.bg)
    except tg.TangramError as error:
        raise TextureError(str(error)) from error
    left = x + side + 40
    for i in range(len(values)):
        mid = y + row * (i + 0.5)
        paper.fill([(left, mid - 15), (left + 32, mid + 15), (left, mid + 15)], tones[i])
    tg.tidy(paper)
    s.parts += paper.paths()
    for i, (name, word) in enumerate(zip(names, words)):
        mid = y + row * (i + 0.5)
        s.text(left + 50, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(x + w, mid + big * 0.36, word, big, s.accent if i == lead else s.theme.text, 900, "end")


def draw_tangrambars(s: Sheet) -> None:
    """Which is more: columns of paired triangles, each exactly as high as its number."""
    import tangram_shapes as tg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一根的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = tg.columns(paper, values, (x, y + big * 1.4, w, h - big * 1.4 - size * 1.7), focus=focus)
    except tg.TangramError as error:
        raise TextureError(str(error)) from error
    tg.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_tangramcount(s: Sheet) -> None:
    """How many out of how many: one small square is one, of the others only the place is left."""
    import tangram_shapes as tg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是有颜色的几块，都要是整数")
    paper = Print()
    try:
        tg.count(paper, count, lit, s.box, ground=s.theme.bg)
    except tg.TangramError as error:
        raise TextureError(str(error)) from error
    tg.tidy(paper)
    s.parts += paper.paths()


# ---------------------------------------------------------------- a container port


def draw_harborstacks(s: Sheet) -> None:
    """Which is more: one pile of containers for every number, exactly as high as it."""
    import harbor_shapes as hb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一摞箱子的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = hb.stacks(paper, values, (x, y + big * 1.4, w, h - big * 1.4 - size * 1.7), focus=focus)
    except hb.HarborError as error:
        raise TextureError(str(error)) from error
    hb.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_harboryard(s: Sheet) -> None:
    """How many out of how many: one container is one, of those that have not come only the place is left."""
    import harbor_shapes as hb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, here = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, here)) or not 1 <= count <= 100 or not 0 <= here <= count:
        raise TextureError("count 是一共几箱（1–100），lit 是到了的几箱，都要是整数")
    paper = Print()
    try:
        hb.yard(paper, count, here, s.box, ground=s.theme.bg)
    except hb.HarborError as error:
        raise TextureError(str(error)) from error
    hb.tidy(paper)
    s.parts += paper.paths()


def draw_harborroute(s: Sheet) -> None:
    """In which order: a buoy for every step along the water, the ship at the one that matters."""
    import harbor_shapes as hb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 站，每站一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一站都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几站，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一站的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = hb.route(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except hb.HarborError as error:
        raise TextureError(str(error)) from error
    hb.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an old street at night


def draw_lampstrings(s: Sheet) -> None:
    """Which is more: one string of lanterns for every number, exactly as long as it."""
    import lantern_shapes as ln  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "串")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一串灯笼的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ln.strings(paper, values, (x, y + size * 1.6, w, h - size * 1.6 - big * 1.35), focus=focus)
    except ln.LanternError as error:
        raise TextureError(str(error)) from error
    ln.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, y + size, name, size, s.theme.text, 700, "middle")
        s.text(mid, at + big * 1.05, word, big, s.accent if i == focus else s.theme.text, 900, "middle")


def draw_lampwall(s: Sheet) -> None:
    """How many out of how many: one lantern is one, those that are out hang there dark."""
    import lantern_shapes as ln  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几盏（1–100），lit 是亮着的几盏，都要是整数")
    paper = Print()
    try:
        ln.wall(paper, count, lit, s.box)
    except ln.LanternError as error:
        raise TextureError(str(error)) from error
    ln.tidy(paper)
    s.parts += paper.paths()


def draw_lamprope(s: Sheet) -> None:
    """In which order: a lantern for every step on one line, lit as far as we have come."""
    import lantern_shapes as ln  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 盏，每盏一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一盏都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是亮到第几盏，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一盏灯的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ln.rope(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ln.LanternError as error:
        raise TextureError(str(error)) from error
    ln.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a laboratory bench


def draw_flasklevels(s: Sheet) -> None:
    """Which is more: equal measuring glasses, in each the liquid exactly as high as its number."""
    import flask_shapes as fk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    try:
        spots = fk.levels(paper, values, (x, y, w, h - size * 1.7), focus=focus, head=big * 1.5)
    except fk.FlaskError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > spots[0][2] - 6:
        raise TextureError("名字或数字比一个量杯还宽，会压到玻璃上；写短一些，或者把 box 放宽")
    fk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at, _), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_flaskrack(s: Sheet) -> None:
    """How many out of how many: one test tube is one, those that failed stay empty in the rack."""
    import flask_shapes as fk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几支（1–100），lit 是装了的几支，都要是整数")
    paper = Print()
    try:
        fk.rack(paper, count, lit, s.box)
    except fk.FlaskError as error:
        raise TextureError(str(error)) from error
    fk.tidy(paper)
    s.parts += paper.paths()


def draw_flaskchain(s: Sheet) -> None:
    """In which order: a flask for every step, joined by pipes and filled as far as we have come."""
    import flask_shapes as fk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = fk.chain(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except fk.FlaskError as error:
        raise TextureError(str(error)) from error
    fk.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a dim sum table


def draw_steampiles(s: Sheet) -> None:
    """Which is more: a pile of steamers for every number, exactly as high as it, only the marked one still hot."""
    import steamer_shapes as sr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字比一摞蒸笼的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sr.piles(paper, values, (x, y + big * 1.3, w, h - big * 1.3 - size * 1.7), focus=focus)
    except sr.SteamerError as error:
        raise TextureError(str(error)) from error
    sr.tidy(paper)
    s.parts += paper.paths()
    peep = min(step * 0.78, 200.0) / 210 * 54
    for i, ((mid, at), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.4 - (peep if focus is None or i == focus else 0), word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_steamspread(s: Sheet) -> None:
    """How many out of how many: one steamer seen from above is one, those that have not come are empty rings."""
    import steamer_shapes as sr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几笼（1–100），lit 是上了桌的几笼，都要是整数")
    paper = Print()
    try:
        sr.spread(paper, count, lit, s.box, ground=s.theme.bg)
    except sr.SteamerError as error:
        raise TextureError(str(error)) from error
    sr.tidy(paper)
    s.parts += paper.paths()


def draw_steamcourse(s: Sheet) -> None:
    """In which order: one steamer for every step, the lid off as far as we have come."""
    import steamer_shapes as sr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sr.course(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sr.SteamerError as error:
        raise TextureError(str(error)) from error
    sr.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a herbalist's cabinet


def draw_herbjars(s: Sheet) -> None:
    """Which is more: equal jars cut open, in each the herbs exactly as high as their number."""
    import cabinet_shapes as ca  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "罐")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    try:
        spots = ca.jars(paper, values, (x, y, w, h - size * 1.7), focus=focus, head=big * 1.5)
    except ca.CabinetError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > spots[0][2] - 6:
        raise TextureError("名字或数字比一只药罐还宽，会压到罐壁上；写短一些，或者把 box 放宽")
    ca.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, at, _), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, at - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_drawerwall(s: Sheet) -> None:
    """How many out of how many: one drawer is one, the last ones stand open with a red slip."""
    import cabinet_shapes as ca  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几格（1–100），lit 是最后拉开的几格，都要是整数")
    paper = Print()
    try:
        ca.wall(paper, count, lit, s.box)
    except ca.CabinetError as error:
        raise TextureError(str(error)) from error
    ca.tidy(paper)
    s.parts += paper.paths()


def draw_herbpackets(s: Sheet) -> None:
    """In which order: one paper packet for every step, tied up as far as we have come."""
    import cabinet_shapes as ca  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ca.packets(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ca.CabinetError as error:
        raise TextureError(str(error)) from error
    ca.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a grand piano


def draw_pianostrings(s: Sheet) -> None:
    """Which is longer: strings standing on one line, each exactly as long as its number."""
    import piano_shapes as pn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    try:
        spots = pn.strings(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pn.PianoError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一根；写短一些，或者把 box 放宽")
    pn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_pianokeys(s: Sheet) -> None:
    """How many out of how many: one white key is one, the first ones are pressed and red."""
    import piano_shapes as pn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个白键（1–100），lit 是按下的几个，都要是整数")
    paper = Print()
    try:
        pn.octaves(paper, count, lit, s.box)
    except pn.PianoError as error:
        raise TextureError(str(error)) from error
    pn.tidy(paper)
    s.parts += paper.paths()


def draw_melody(s: Sheet) -> None:
    """In which order: one note for every step, climbing a staff, the one that matters red."""
    import piano_shapes as pn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pn.melody(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pn.PianoError as error:
        raise TextureError(str(error)) from error
    pn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a comb out of its hive


def draw_honeyjars(s: Sheet) -> None:
    """Which is more: jars of one size, the honey standing exactly as high as each number."""
    import honeycomb_shapes as hc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "罐")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    try:
        spots = hc.jars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except hc.HoneycombError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一罐；写短一些，或者把 box 放宽")
    hc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_combfill(s: Sheet) -> None:
    """How many out of how many: one cell is one, the first ones hold honey and the rest are empty."""
    import honeycomb_shapes as hc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几格（1–100），lit 是装满的几格，都要是整数")
    paper = Print()
    try:
        hc.fill(paper, count, lit, s.box)
    except hc.HoneycombError as error:
        raise TextureError(str(error)) from error
    hc.tidy(paper)
    s.parts += paper.paths()


def draw_beeline(s: Sheet) -> None:
    """In which order: one clover for every step, the bee landing on the one that matters."""
    import honeycomb_shapes as hc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = hc.beeline(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except hc.HoneycombError as error:
        raise TextureError(str(error)) from error
    hc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a Ferris wheel


def draw_wheelturns(s: Sheet) -> None:
    """How far each has come: one small wheel for every number, turned by exactly its share of the total."""
    import ferris_shapes as fr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 5, "座")
    total = s.raw.get("total", 100)
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        raise TextureError("total 是转满一圈的数，要大于 0，不写就是 100")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    if max(*(text_width(name, size, bold=True) for name in names), *(text_width(word, big, bold=True) for word in words)) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一座；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = fr.dials(paper, values, total, (x, y, w, h - size * 1.7 - big * 1.35), focus=focus)
    except fr.FerrisError as error:
        raise TextureError(str(error)) from error
    fr.tidy(paper)
    s.parts += paper.paths()
    for i, (((mid, _), _), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, y + h - size * 1.75, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_gondolas(s: Sheet) -> None:
    """How many out of how many: one cabin hung on a rail is one, the first ones are orange and lit."""
    import ferris_shapes as fr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个座舱（1–100），lit 是挑出来的几个，都要是整数")
    paper = Print()
    try:
        fr.racks(paper, count, lit, s.box)
    except fr.FerrisError as error:
        raise TextureError(str(error)) from error
    fr.tidy(paper)
    s.parts += paper.paths()


def draw_ferrisrim(s: Sheet) -> None:
    """In which order: one cabin for every step on a piece of the rim, the one that matters orange."""
    import ferris_shapes as fr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = [pin for pin, _ in fr.climb(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)]
    except fr.FerrisError as error:
        raise TextureError(str(error)) from error
    fr.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a capsule machine


def draw_capsulejar(s: Sheet) -> None:
    """Of which kind how many: one capsule is one, all kinds mixed in one globe, the list beside it says the numbers."""
    import gacha_shapes as ga  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 4, "种")
    if any(v != int(v) or v < 0 for v in values) or not 1 <= sum(values) <= 100:
        raise TextureError("每种的颗数要是整数，合起来 1–100 颗；多了就先换成每一百颗里有几颗")
    x, y, w, h = s.box
    unit, big = str(s.raw.get("unit") or ""), min(h / 2.02, w * 0.29)
    if big < 110:
        raise TextureError("地方太小，罐子里的扭蛋看不清；把 box 放大")
    left, num = x + big * 2 + 60, min(size * 2.2, h / len(names) * 0.52)
    words = [f"{int(v)}{unit}" for v in values]
    wide = max(text_width(word, num, bold=True) for word in words) * 1.1 + 24
    if left + 62 + wide + max(text_width(name, size, bold=True) for name in names) * 1.08 > x + w:
        raise TextureError("名字太长，右边写不下；写短一些，或者把 box 放宽")
    tones, plain = [], iter((ga.YELLOW, ga.PINK, ga.BLUE, ga.COUNTER))
    for i in range(1, len(names) + 1):
        tones.append(ga.ACCENT if i == focus else next(plain))
    paper, step = Print(), min(h / len(names), 150.0)
    first = y + h / 2 - step * (len(names) - 1) / 2
    try:
        ga.bowl(paper, x + big, y + (h - big * 2.02) / 2 + big, big, [(tone, int(v)) for tone, v in zip(tones, values)])
    except ga.GachaError as error:
        raise TextureError(str(error)) from error
    for i, tone in enumerate(tones):
        ga.capsule(paper, left + 24, first + step * i, 24, tone, -0.3)
    s.parts += paper.paths()
    for i, (name, word) in enumerate(zip(names, words), 1):
        base = first + step * (i - 1) + num * 0.35
        s.text(left + 62, base, word, num, s.accent if i == focus else s.theme.text, 900)
        s.text(left + 62 + wide, base, name, size, s.theme.text, 700)


def draw_capsuletubes(s: Sheet) -> None:
    """Which is more: equal jars, one capsule for every ``each``."""
    import gacha_shapes as ga  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "罐")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    each = s.raw.get("each", 1)
    if isinstance(each, bool) or not isinstance(each, (int, float)) or not each > 0:
        raise TextureError("each 是一颗代表多少，要大于 0")
    paper = Print()
    try:
        spots = ga.tubes(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), each=each, focus=focus)
    except ga.GachaError as error:
        raise TextureError(str(error)) from error
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一罐；写短一些，或者把 box 放宽")
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - size * 0.5, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_capsuleslide(s: Sheet) -> None:
    """In which order: a capsule for every step, rolling down a chute, the one that matters opened."""
    import gacha_shapes as ga  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ga.slide(paper, len(names), (x, y, w, h - size * 1.2), focus=focus)
    except ga.GachaError as error:
        raise TextureError(str(error)) from error
    ga.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, py), name) in enumerate(zip(spots, names), 1):
        s.text(px, py + size * 1.1, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- dominoes on a table


def draw_dominolanes(s: Sheet) -> None:
    """Which goes further: equal rows of dominoes, as many of them down as the number says."""
    import domino_shapes as dm  # noqa: PLC0415
    from cyanotype_shapes import Print, mix  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 5, "列")
    total, x, y, w, h = s.raw.get("total"), *s.box
    if total is not None and (isinstance(total, bool) or not isinstance(total, int)):
        raise TextureError("total 是每列一共几张，要是整数")
    words, big = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values], size * 1.6
    left, right = max(text_width(name, size, bold=True) for name in names) + 34, max(text_width(word, big, bold=True) for word in words) + 40
    if left + right > w * 0.5:
        raise TextureError("名字或数字太长，牌没有地方摆；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        ends = dm.lanes(paper, values, (x + left, y, w - left - right, h), total=total, focus=focus, floor=mix(s.theme.bg, dm.SHADE, 0.55))
    except dm.DominoError as error:
        raise TextureError(str(error)) from error
    dm.tidy(paper)
    s.parts += paper.paths()
    for i, (((ax, ay), (bx, by)), name, word) in enumerate(zip(ends, names, words), 1):
        s.text(ax - 24, ay + size * 0.7, name, size, s.theme.text, 700, "end")
        s.text(bx + 28, by + big * 0.2, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_dominorun(s: Sheet) -> None:
    """How many out of how many: one tile is one, the fallen ones are the ones meant."""
    import domino_shapes as dm  # noqa: PLC0415
    from cyanotype_shapes import Print, mix  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张牌（1–100），lit 是倒下的几张，都要是整数")
    paper = Print()
    try:
        dm.run(paper, count, lit, s.box, floor=mix(s.theme.bg, dm.SHADE, 0.55))
    except dm.DominoError as error:
        raise TextureError(str(error)) from error
    dm.tidy(paper)
    s.parts += paper.paths()


def draw_knockon(s: Sheet) -> None:
    """In which order: one tile for every step, those already knocked over leaning on the red one that holds."""
    import domino_shapes as dm  # noqa: PLC0415
    from cyanotype_shapes import Print, mix  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = dm.stages(paper, len(names), (x, y, w, h - size * 1.7), focus=focus, floor=mix(s.theme.bg, dm.SHADE, 0.55))
    except dm.DominoError as error:
        raise TextureError(str(error)) from error
    dm.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        half = text_width(name, size, bold=True) / 2
        px = min(max(px, x + half), x + w - half)
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a pool table


def draw_ballroll(s: Sheet) -> None:
    """Which went further: balls played from one line, each exactly as far as its number."""
    import billiards_shapes as bl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "颗")
    x, y, w, h = s.box
    lane, big = h / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    before = max(text_width(name, size, bold=True) for name in names) + 22
    after = max(text_width(word, big, bold=True) for word in words) + 18
    if lane < big * 1.15:
        raise TextureError("每颗球分到的高度不够，数字会叠在一起；把 box 加高，或者少放几颗")
    paper, lanes = Print(), (x + before, y, w - before - after, h)
    try:
        spots, r = bl.rolls(paper, values, lanes, focus=focus), bl.roll_radius(values, lanes)
    except bl.BilliardsError as error:
        raise TextureError(str(error)) from error
    bl.tidy(paper)
    s.parts += paper.paths()
    for i, ((end, mid), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(x, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(end + r + 16, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_tenrack(s: Sheet) -> None:
    """How many out of how many: one ball is one, ten to a triangle, the last ones chalk blue or gone."""
    import billiards_shapes as bl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗球（1–100），lit 是挑出来的几颗，都要是整数")
    paper = Print()
    try:
        bl.racks(paper, count, lit, s.box, gone=s.raw.get("gone") is True, floor=bl.DARK)
    except bl.BilliardsError as error:
        raise TextureError(str(error)) from error
    bl.tidy(paper)
    s.parts += paper.paths()


def draw_cushionroute(s: Sheet) -> None:
    """In which order: a ball touching one cushion after another, the angle in the angle out, the last step a pocket."""
    import billiards_shapes as bl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bl.rails(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bl.BilliardsError as error:
        raise TextureError(str(error)) from error
    bl.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        half = text_width(name, size, bold=True) / 2
        s.text(max(x + half, min(px, x + w - half)), y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a lighthouse


def draw_beamreach(s: Sheet) -> None:
    """Which reaches further: one lighthouse a row on a night sea, each beam exactly as long as its number."""
    import lighthouse_shapes as lh  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 6, "道")
    x, _, _, h = s.box
    big = min(size * 1.6, h / len(values) * 0.5)
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    left, right = max(text_width(name, size, bold=True) for name in names) + 44, max(text_width(word, big, bold=True) for word in words) + 34
    paper = Print()
    try:
        tips = lh.reach(paper, values, s.box, focus=focus, left=left, right=right)
    except lh.LighthouseError as error:
        raise TextureError(str(error)) from error
    lh.tidy(paper)
    s.parts += paper.paths()
    for i, ((tip, mid), name, word) in enumerate(zip(tips, names, words), 1):
        s.text(x + 24, mid + size * 0.36, name, size, lh.CREAM, 700)
        s.text(tip + 14, mid + big * 0.36, word, big, lh.AMBER if i == focus else lh.CREAM, 900)


def draw_beamsweep(s: Sheet) -> None:
    """How many out of how many, from above: the light turns through that share of the circle and falls on that many boats."""
    import lighthouse_shapes as lh  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几条船（1–100），lit 是照到几条，都要是整数")
    paper = Print()
    try:
        x, y, w, h = s.box
        lh.sweep(paper, count, lit, (x + w / 2, y + h / 2), min(w, h) / 2 - 6, box=s.box)
    except lh.LighthouseError as error:
        raise TextureError(str(error)) from error
    lh.tidy(paper)
    s.parts += paper.paths()


def draw_lampstairs(s: Sheet) -> None:
    """In which order: one landing for every step up the stair, a lamp on each, the one that matters burning."""
    import lighthouse_shapes as lh  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = lh.climb(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except lh.LighthouseError as error:
        raise TextureError(str(error)) from error
    lh.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a zipper in denim


def draw_zipbars(s: Sheet) -> None:
    """Which is more: zippers of one length, each closed exactly as high as its number."""
    import zipper_shapes as zs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一条；写短一些，或者把 box 放宽")
    try:
        spots = zs.bars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except zs.ZipperError as error:
        raise TextureError(str(error)) from error
    zs.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, y + big, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_ziprun(s: Sheet) -> None:
    """How many out of how many: one pair of teeth is one, closed as far as it is done."""
    import zipper_shapes as zs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几对（1–100），lit 是合上的几对，都要是整数")
    paper = Print()
    try:
        zs.fill(paper, count, lit, s.box)
    except zs.ZipperError as error:
        raise TextureError(str(error)) from error
    zs.tidy(paper)
    s.parts += paper.paths()


def draw_zipsteps(s: Sheet) -> None:
    """In which order: one zipper for all steps, the slider standing at the end of the one that matters."""
    import zipper_shapes as zs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = zs.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except zs.ZipperError as error:
        raise TextureError(str(error)) from error
    zs.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a pencil on paper


def draw_pencilbars(s: Sheet) -> None:
    """Which is more: pencils standing side by side, each exactly as long as its number."""
    import pencil_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "支")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一支；写短一些，或者把 box 放宽")
    try:
        spots = ps.bars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ps.PencilError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.3, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_pencilrun(s: Sheet) -> None:
    """How much is left out of how much: one pencil against its own outline, a tenth used is one turn of the shaving."""
    import pencil_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几份（1–100），lit 是还剩几份，都要是整数")
    paper = Print()
    try:
        ps.run(paper, count, lit, s.box, plain=True)
    except ps.PencilError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()


def draw_pencilsteps(s: Sheet) -> None:
    """In which order: one line drawn from step to step, the pencil at the one that matters."""
    import pencil_shapes as ps  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ps.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ps.PencilError as error:
        raise TextureError(str(error)) from error
    ps.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- sushi plates on a belt


def draw_platestack(s: Sheet) -> None:
    """Which is more: stacks of plates, each exactly as high as its number."""
    import sushi_shapes as ss  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一摞；写短一些，或者把 box 放宽")
    try:
        spots = ss.bars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus, ground="")
    except ss.SushiError as error:
        raise TextureError(str(error)) from error
    ss.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.3, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_beltseats(s: Sheet) -> None:
    """How many out of how many: places on a belt, plates on the first ones and an empty ring on every other."""
    import sushi_shapes as ss  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个位子（1–100），lit 是几个位子上有碟，都要是整数")
    paper = Print()
    try:
        ss.seats(paper, count, lit, s.box, ground="")
    except ss.SushiError as error:
        raise TextureError(str(error)) from error
    ss.tidy(paper)
    s.parts += paper.paths()


def draw_beltsteps(s: Sheet) -> None:
    """In which order: one place on the belt for each step, the red plate at the one that matters."""
    import sushi_shapes as ss  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ss.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus, ground="")
    except ss.SushiError as error:
        raise TextureError(str(error)) from error
    ss.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- sand running through a glass


def draw_sandtubes(s: Sheet) -> None:
    """Which is more: sand in straight glasses, each standing exactly as high as its number."""
    import hourglass_shapes as hs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "管")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一管；写短一些，或者把 box 放宽")
    try:
        spots = hs.tubes(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except hs.HourglassError as error:
        raise TextureError(str(error)) from error
    hs.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.3, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_sandglass(s: Sheet) -> None:
    """How much is left out of how much: an hourglass in equal layers, some still above and the rest below."""
    import hourglass_shapes as hs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几层（1–30），lit 是上面还剩几层，都要是整数")
    paper = Print()
    try:
        hs.run(paper, count, lit, s.box)
    except hs.HourglassError as error:
        raise TextureError(str(error)) from error
    hs.tidy(paper)
    s.parts += paper.paths()


def draw_sandsteps(s: Sheet) -> None:
    """In which order: one hourglass for each step, run out, still running or not begun."""
    import hourglass_shapes as hs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = hs.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except hs.HourglassError as error:
        raise TextureError(str(error)) from error
    hs.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- arrows in a straw target


def draw_targetstrips(s: Sheet) -> None:
    """Which is further off: a slice of the target for each number, its arrow exactly as far up as the number is large."""
    import archery_shapes as ar  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一条；写短一些，或者把 box 放宽")
    try:
        spots = ar.strips(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4))
    except ar.ArcheryError as error:
        raise TextureError(str(error)) from error
    ar.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.3, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_targethits(s: Sheet) -> None:
    """How many out of how many: the arrows on the target, and those that missed standing in the grass next to it."""
    import archery_shapes as ar  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几支箭（1–60），lit 是上靶几支，都要是整数")
    paper = Print()
    try:
        ar.hits(paper, count, lit, s.box)
    except ar.ArcheryError as error:
        raise TextureError(str(error)) from error
    ar.tidy(paper)
    s.parts += paper.paths()


def draw_targetsteps(s: Sheet) -> None:
    """In which order: one target for each step, the arrows closer to the middle every time, then targets nobody has shot at."""
    import archery_shapes as ar  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ar.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ar.ArcheryError as error:
        raise TextureError(str(error)) from error
    ar.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- hot-air balloons and their sacks of sand


def draw_balloonclimb(s: Sheet) -> None:
    """Which is more: a balloon for each number, its basket exactly as high above the ground as the number is large."""
    import balloon_shapes as bn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一只；写短一些，或者把 box 放宽")
    try:
        spots = bn.climb(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except bn.BalloonError as error:
        raise TextureError(str(error)) from error
    bn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.3, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_ballast(s: Sheet) -> None:
    """How much is still carried: one balloon with a sack for each, some on board and the others on the ground."""
    import balloon_shapes as bn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几袋（1–12），lit 是篮上还挂几袋，都要是整数")
    paper = Print()
    try:
        bn.ballast(paper, count, lit, s.box)
    except bn.BalloonError as error:
        raise TextureError(str(error)) from error
    bn.tidy(paper)
    s.parts += paper.paths()


def draw_balloonsteps(s: Sheet) -> None:
    """In which order: one balloon for each step, a sack lighter and a piece of rope higher every time, then those still on the ground."""
    import balloon_shapes as bn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bn.steps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bn.BalloonError as error:
        raise TextureError(str(error)) from error
    bn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a tower of wooden blocks


def draw_blocktowers(s: Sheet) -> None:
    """Which is more: a tower of blocks for each number, exactly as high as the number is large."""
    import blocks_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "座")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = bk.towers(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus, shadow=None)
    except bk.BlocksError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_blockcount(s: Sheet) -> None:
    """How many are left: one tower of blocks, and those that are out of it beside it."""
    import blocks_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几根（3–54），lit 是塔里还留几根，都要是整数")
    paper = Print()
    try:
        bk.standing(paper, count, lit, s.box, shadow=None)
    except bk.BlocksError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()


def draw_blocksteps(s: Sheet) -> None:
    """In which order: one tower for each step, with one block more out of it every time."""
    import blocks_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bk.pulls(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bk.BlocksError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- nesting dolls


def draw_dollrow(s: Sheet) -> None:
    """Which is more: a nesting doll for each number, exactly as tall as the number is large."""
    import dolls_shapes as dl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = dl.line_up(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus, shadow=None)
    except dl.DollsError as error:
        raise TextureError(str(error)) from error
    dl.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_dollcount(s: Sheet) -> None:
    """How many: rows of small nesting dolls, one for each, some of them in red."""
    import dolls_shapes as dl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–80），lit 是其中穿红衣的几只，都要是整数")
    paper = Print()
    try:
        dl.crowd(paper, count, lit, s.box)
    except dl.DollsError as error:
        raise TextureError(str(error)) from error
    dl.tidy(paper)
    s.parts += paper.paths()


def draw_dollsteps(s: Sheet) -> None:
    """In which order: a doll for each step, each one a size smaller, open as far as you have got."""
    import dolls_shapes as dl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = dl.opens(paper, len(names), (x, y, w, h - size * 1.7), focus=focus, shadow=None)
    except dl.DollsError as error:
        raise TextureError(str(error)) from error
    dl.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- knitting on a needle


def draw_scarfrow(s: Sheet) -> None:
    """Which is more: a knitted scarf for each number, hanging down exactly as far as the number is large."""
    import knit_shapes as kn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = kn.scarves(paper, values, (x, y + size * 1.5, w, h - size * 1.5 - big * 1.3), focus=focus)
    except kn.KnitError as error:
        raise TextureError(str(error)) from error
    kn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, low), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, y + size, name, size, s.theme.text, 700, "middle")
        s.text(mid, low + big * 1.05, word, big, s.accent if i == focus else s.theme.text, 900, "middle")


def draw_stitchcount(s: Sheet) -> None:
    """How many: a piece of knitting, one stitch for each, some of them in red."""
    import knit_shapes as kn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几针（1–100），lit 是其中红的几针，都要是整数")
    paper = Print()
    try:
        kn.swatch(paper, count, lit, s.box)
    except kn.KnitError as error:
        raise TextureError(str(error)) from error
    kn.tidy(paper)
    s.parts += paper.paths()


def draw_knitsteps(s: Sheet) -> None:
    """In which order: a piece of knitting for each step, longer every time; what is not done yet is only on the needle."""
    import knit_shapes as kn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = kn.growing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except kn.KnitError as error:
        raise TextureError(str(error)) from error
    kn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a car park from above


def draw_carqueue(s: Sheet) -> None:
    """Which is more: a line of parked cars for each number, the ground under it exactly as long as the number is large."""
    import parking_shapes as pk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "行")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper, room = Print(), max(text_width(name, size, bold=True) for name in names) + size * 0.8
    tail = max(text_width(word, big, bold=True) for word in words) + big * 0.5
    if room + tail > w * 0.6:
        raise TextureError("名字或数字太长，车没有地方停；写短一些，或者把 box 放宽")
    try:
        spots = pk.queues(paper, values, (x + room, y, w - room - tail, h), focus=focus, shadow=None)
    except pk.ParkingError as error:
        raise TextureError(str(error)) from error
    pk.tidy(paper)
    s.parts += paper.paths()
    for i, ((right, mid), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(x, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(right + big * 0.4, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_lotcount(s: Sheet) -> None:
    """How many are taken: places in a car park, some with a car in them and the others empty."""
    import parking_shapes as pk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个车位（1–100），lit 是停着车的几个，都要是整数")
    paper = Print()
    try:
        pk.lot(paper, count, lit, s.box, shadow=None)
    except pk.ParkingError as error:
        raise TextureError(str(error)) from error
    pk.tidy(paper)
    s.parts += paper.paths()


def draw_lotsteps(s: Sheet) -> None:
    """In which order: one car leaves at every step; the one that matters is just driving out."""
    import parking_shapes as pk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pk.leaving(paper, len(names), (x, y, w, h - size * 1.7), focus=focus, shadow=None)
    except pk.ParkingError as error:
        raise TextureError(str(error)) from error
    pk.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- ice lollies that melt


def draw_lollyrow(s: Sheet) -> None:
    """Which is more: an ice lolly for each number, its ice exactly as high as the number is large."""
    import ice_shapes as ic  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ic.upright(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ic.IceError as error:
        raise TextureError(str(error)) from error
    ic.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_lollycount(s: Sheet) -> None:
    """How many are left: ice lollies in rows; of those that are gone only the stick is left."""
    import ice_shapes as ic  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几根（1–100），lit 是还没化的几根，都要是整数")
    paper = Print()
    try:
        ic.boxful(paper, count, lit, s.box)
    except ic.IceError as error:
        raise TextureError(str(error)) from error
    ic.tidy(paper)
    s.parts += paper.paths()


def draw_lollysteps(s: Sheet) -> None:
    """In which order: an ice lolly for each step, a layer shorter every time."""
    import ice_shapes as ic  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ic.melting(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ic.IceError as error:
        raise TextureError(str(error)) from error
    ic.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a toothpaste tube rolled up from its end


def draw_tuberow(s: Sheet) -> None:
    """Which is more: a tube of toothpaste for each number, its flat part exactly as long as the number is large."""
    import toothpaste_shapes as tp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "行")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper, room = Print(), max(text_width(name, size, bold=True) for name in names) + size * 0.8
    tail = max(text_width(word, big, bold=True) for word in words) + big * 0.5
    if room + tail > w * 0.6:
        raise TextureError("名字或数字太长，牙膏没有地方放；写短一些，或者把 box 放宽")
    try:
        spots = tp.lengths(paper, values, (x + room, y, w - room - tail, h), focus=focus)
    except tp.ToothpasteError as error:
        raise TextureError(str(error)) from error
    tp.tidy(paper)
    s.parts += paper.paths()
    for i, ((right, mid), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(x, mid + size * 0.36, name, size, s.theme.text, 700)
        s.text(right + big * 0.4, mid + big * 0.36, word, big, s.accent if i == focus else s.theme.text, 900)


def draw_tubecount(s: Sheet) -> None:
    """How many are left: tubes on their caps in rows; those squeezed out are rolled up to the neck."""
    import toothpaste_shapes as tp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几支（1–100），lit 是还没挤的几支，都要是整数")
    paper = Print()
    try:
        tp.tray(paper, count, lit, s.box)
    except tp.ToothpasteError as error:
        raise TextureError(str(error)) from error
    tp.tidy(paper)
    s.parts += paper.paths()


def draw_tubesteps(s: Sheet) -> None:
    """In which order: a tube for each step, rolled up by one more cell every time."""
    import toothpaste_shapes as tp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = tp.squeezing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except tp.ToothpasteError as error:
        raise TextureError(str(error)) from error
    tp.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an abacus that says real numbers


def draw_beadrow(s: Sheet) -> None:
    """Which is more: beads on a rod for each number, piled exactly as high as the number is large."""
    import abacus_shapes as ab  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "串")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ab.strung(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ab.AbacusError as error:
        raise TextureError(str(error)) from error
    ab.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_beadcount(s: Sheet) -> None:
    """How many of them: beads on a frame, ten to a wire, those that count pushed to the left."""
    import abacus_shapes as ab  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是拨过去的几颗，都要是整数")
    paper = Print()
    try:
        ab.counted(paper, count, lit, s.box)
    except ab.AbacusError as error:
        raise TextureError(str(error)) from error
    ab.tidy(paper)
    s.parts += paper.paths()


def draw_beadsteps(s: Sheet) -> None:
    """In which order: a small frame for each step, one more bead pushed up every time."""
    import abacus_shapes as ab  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ab.moved(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ab.AbacusError as error:
        raise TextureError(str(error)) from error
    ab.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a bowling lane where every pin is a thing to do


def draw_pinrow(s: Sheet) -> None:
    """Which is more: a bowling pin for each number, exactly as high as the number is large."""
    import bowling_shapes as bw  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "瓶")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = bw.lined(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except bw.BowlingError as error:
        raise TextureError(str(error)) from error
    bw.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_pincount(s: Sheet) -> None:
    """How many are done: that many pins have fallen, the others still stand."""
    import bowling_shapes as bw  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是倒了的几个，都要是整数")
    paper = Print()
    try:
        bw.rack(paper, count, lit, s.box)
    except bw.BowlingError as error:
        raise TextureError(str(error)) from error
    bw.tidy(paper)
    s.parts += paper.paths()


def draw_pinsteps(s: Sheet) -> None:
    """In which order: a pin for each step; those done lie down, a ball is hitting the one it is about."""
    import bowling_shapes as bw  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bw.knocked(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bw.BowlingError as error:
        raise TextureError(str(error)) from error
    bw.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a washing line


def draw_towelrow(s: Sheet) -> None:
    """Which is more: a towel for each number on one rope, hanging down exactly as far as the number is large."""
    import laundry_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ls.towels(paper, values, (x, y + size * 1.5, w, h - size * 1.5 - big * 1.3), focus=focus)
    except ls.LaundryError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, low), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, y + size, name, size, s.theme.text, 700, "middle")
        s.text(mid, low + big * 1.05, word, big, s.accent if i == focus else s.theme.text, 900, "middle")


def draw_sockcount(s: Sheet) -> None:
    """How many are ready: socks on ropes, those that are dry in orange, the others blue and dripping."""
    import laundry_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是干了的几只，都要是整数")
    paper = Print()
    try:
        ls.socks(paper, count, lit, s.box)
    except ls.LaundryError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()


def draw_drysteps(s: Sheet) -> None:
    """In which order: a tee on the rope for each step, one drop less every time."""
    import laundry_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ls.drying(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ls.LaundryError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a suitcase that holds only so much


def draw_caserow(s: Sheet) -> None:
    """Which is more: a standing suitcase for each number, exactly as high as the number is large."""
    import suitcase_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sc.cases(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sc.SuitcaseError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_rollcount(s: Sheet) -> None:
    """How many fit: a case with a place for each, those that are packed hold a rolled-up shirt."""
    import suitcase_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几格（1–100），lit 是装了的几格，都要是整数")
    paper = Print()
    try:
        sc.rolls(paper, count, lit, s.box)
    except sc.SuitcaseError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()


def draw_packsteps(s: Sheet) -> None:
    """In which order: a case for each step with one layer more every time."""
    import suitcase_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sc.packing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sc.SuitcaseError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- eggs that hatch when it is time


def draw_eggrow(s: Sheet) -> None:
    """Which is more: an egg for each number, exactly as high as the number is large."""
    import eggs_shapes as eg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = eg.laid(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except eg.EggsError as error:
        raise TextureError(str(error)) from error
    eg.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_broodcount(s: Sheet) -> None:
    """How many came out: chicks for those that hatched, eggs for the others."""
    import eggs_shapes as eg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是孵出来的几个，都要是整数")
    paper = Print()
    try:
        eg.brood(paper, count, lit, s.box)
    except eg.EggsError as error:
        raise TextureError(str(error)) from error
    eg.tidy(paper)
    s.parts += paper.paths()


def draw_hatchsteps(s: Sheet) -> None:
    """In which order: a nest for each step, from a whole egg to a chick."""
    import eggs_shapes as eg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = eg.hatching(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except eg.EggsError as error:
        raise TextureError(str(error)) from error
    eg.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an old lift with a floor dial


def draw_shaftrow(s: Sheet) -> None:
    """Which is more: a lift for each number, its cabin exactly as high up as the number is large."""
    import elevator_shapes as ev  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "部")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ev.shafts(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ev.ElevatorError as error:
        raise TextureError(str(error)) from error
    ev.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_buttoncount(s: Sheet) -> None:
    """How many are lit: a brass plate of buttons, those that count glowing."""
    import elevator_shapes as ev  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是亮着的几个，都要是整数")
    paper = Print()
    try:
        ev.buttons(paper, count, lit, s.box)
    except ev.ElevatorError as error:
        raise TextureError(str(error)) from error
    ev.tidy(paper)
    s.parts += paper.paths()


def draw_ridesteps(s: Sheet) -> None:
    """In which order: a lift door for each step, those done open, the cat inside the one it is about."""
    import elevator_shapes as ev  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ev.ride(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ev.ElevatorError as error:
        raise TextureError(str(error)) from error
    ev.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a jigsaw whose pieces really fit


def draw_piecerow(s: Sheet) -> None:
    """Which is more: a pile of fitted pieces for each number, exactly as high as the number is large."""
    import jigsaw_shapes as jg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = jg.stacks(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except jg.JigsawError as error:
        raise TextureError(str(error)) from error
    jg.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_piececount(s: Sheet) -> None:
    """How many are in place: pieces that fit together, and holes for those still missing."""
    import jigsaw_shapes as jg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是拼好的几块，都要是整数")
    paper = Print()
    try:
        jg.laid(paper, count, lit, s.box)
    except jg.JigsawError as error:
        raise TextureError(str(error)) from error
    jg.tidy(paper)
    s.parts += paper.paths()


def draw_piecesteps(s: Sheet) -> None:
    """In which order: the same small puzzle for each step with one more piece in it."""
    import jigsaw_shapes as jg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = jg.growing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except jg.JigsawError as error:
        raise TextureError(str(error)) from error
    jg.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a little goods train that grows by one wagon


def draw_cargorow(s: Sheet) -> None:
    """Which is more: a flat wagon for each number, its crates exactly as high as the number is large."""
    import train_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "节")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = tn.cargo(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except tn.TrainError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_wagoncount(s: Sheet) -> None:
    """How many of them: small wagons in rows on their rails, those that count loaded."""
    import train_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几节（1–100），lit 是装好的几节，都要是整数")
    paper = Print()
    try:
        tn.rakes(paper, count, lit, s.box)
    except tn.TrainError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()


def draw_couplesteps(s: Sheet) -> None:
    """In which order: a wagon for each step, coupled up to the one it is about."""
    import train_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = tn.shunt(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except tn.TrainError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a bucket that holds as much as its shortest board allows


def draw_boardrow(s: Sheet) -> None:
    """Which is more, and above all which is least: a board for each number, exactly as high as the number is large."""
    import bucket_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "块")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = bk.boards(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except bk.BucketError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_pailcount(s: Sheet) -> None:
    """How many are full: small buckets in rows, those that count filled to the brim."""
    import bucket_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是装满的几只，都要是整数")
    paper = Print()
    try:
        bk.pails(paper, count, lit, s.box)
    except bk.BucketError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()


def draw_mendsteps(s: Sheet) -> None:
    """In which order: the same bucket for each step, its short board and the water a little higher every time."""
    import bucket_shapes as bk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bk.mending(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bk.BucketError as error:
        raise TextureError(str(error)) from error
    bk.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- one padlock and the key that fits


def draw_keyrow(s: Sheet) -> None:
    """Which is more: a key for each number, exactly as long as the number is large."""
    import keys_shapes as ky  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "把")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ky.standing(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ky.KeysError as error:
        raise TextureError(str(error)) from error
    ky.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_keycount(s: Sheet) -> None:
    """How many of them fit: keys on hooks, those that do in gold."""
    import keys_shapes as ky  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几把（1–100），lit 是能用的几把，都要是整数")
    paper = Print()
    try:
        ky.bunch(paper, count, lit, s.box)
    except ky.KeysError as error:
        raise TextureError(str(error)) from error
    ky.tidy(paper)
    s.parts += paper.paths()


def draw_locksteps(s: Sheet) -> None:
    """In which order: a padlock for each step, open up to the one it is about."""
    import keys_shapes as ky  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ky.unlocking(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ky.KeysError as error:
        raise TextureError(str(error)) from error
    ky.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a plug that lights the lamp at the other end


def draw_postrow(s: Sheet) -> None:
    """Which is more: a street lamp for each number, exactly as high as the number is large."""
    import plug_shapes as pl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "盏")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = pl.posts(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pl.PlugError as error:
        raise TextureError(str(error)) from error
    pl.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_bulbcount(s: Sheet) -> None:
    """How many of them are on: bulbs on their cords, those that count shining."""
    import plug_shapes as pl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几盏（1–100），lit 是亮着的几盏，都要是整数")
    paper = Print()
    try:
        pl.bulbs(paper, count, lit, s.box)
    except pl.PlugError as error:
        raise TextureError(str(error)) from error
    pl.tidy(paper)
    s.parts += paper.paths()


def draw_lightsteps(s: Sheet) -> None:
    """In which order: a bulb for each step on one cord, lit up to the one it is about."""
    import plug_shapes as pl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pl.lighting(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pl.PlugError as error:
        raise TextureError(str(error)) from error
    pl.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a giraffe that has grown against its ruler


def draw_neckrow(s: Sheet) -> None:
    """Which is more: a giraffe behind the hedge for each number, its horns exactly as high as the number is large."""
    import giraffe_shapes as gf  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = gf.necks(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except gf.GiraffeError as error:
        raise TextureError(str(error)) from error
    gf.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_birdcount(s: Sheet) -> None:
    """How many of them: small birds on their wires, those that count in blue."""
    import giraffe_shapes as gf  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        gf.birds(paper, count, lit, s.box)
    except gf.GiraffeError as error:
        raise TextureError(str(error)) from error
    gf.tidy(paper)
    s.parts += paper.paths()


def draw_tallsteps(s: Sheet) -> None:
    """In which order: the same giraffe for each step, a little taller every time."""
    import giraffe_shapes as gf  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = gf.taller(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except gf.GiraffeError as error:
        raise TextureError(str(error)) from error
    gf.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a snowball that grows as it rolls


def draw_ballrow(s: Sheet) -> None:
    """Which is more: a snowball for each number, its face as large as the number, the one that matters fresh white."""
    import snowball_shapes as sb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sb.rolls(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sb.SnowballError as error:
        raise TextureError(str(error)) from error
    sb.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_snowmen(s: Sheet) -> None:
    """How many of them: snowmen in rows, those that count with a hat and a red scarf."""
    import snowball_shapes as sb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        sb.snowmen(paper, count, lit, s.box)
    except sb.SnowballError as error:
        raise TextureError(str(error)) from error
    sb.tidy(paper)
    s.parts += paper.paths()


def draw_rollsteps(s: Sheet) -> None:
    """In which order: the same snowball for each step, a little larger every time."""
    import snowball_shapes as sb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sb.rolling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sb.SnowballError as error:
        raise TextureError(str(error)) from error
    sb.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a piggy bank with a window in its belly


def draw_coinrow(s: Sheet) -> None:
    """Which is more: a pile of coins for each number, exactly as high as the number is large, the one that matters in gold."""
    import piggy_shapes as pb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = pb.stacks(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pb.PiggyError as error:
        raise TextureError(str(error)) from error
    pb.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_coincount(s: Sheet) -> None:
    """How many of them: coins in rows, those that count in gold, the others only the place of a coin."""
    import piggy_shapes as pb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几枚（1–100），lit 是算数的几枚，都要是整数")
    paper = Print()
    try:
        pb.coins(paper, count, lit, s.box)
    except pb.PiggyError as error:
        raise TextureError(str(error)) from error
    pb.tidy(paper)
    s.parts += paper.paths()


def draw_fillsteps(s: Sheet) -> None:
    """In which order: the same piggy bank for each step, fuller every time and full at the last."""
    import piggy_shapes as pb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pb.filling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pb.PiggyError as error:
        raise TextureError(str(error)) from error
    pb.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- traffic lights at a crossing


def draw_lamprow(s: Sheet) -> None:
    """Which is more: a set of lights for each number, exactly as high as the number is large, the one that matters lit."""
    import lights_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ls.towers(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ls.LightsError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_lampcount(s: Sheet) -> None:
    """How many of them: lamps on a board, those that count lit in green."""
    import lights_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几盏（1–100），lit 是算数的几盏，都要是整数")
    paper = Print()
    try:
        ls.lamps(paper, count, lit, s.box)
    except ls.LightsError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()


def draw_gosteps(s: Sheet) -> None:
    """In which order: a set of lights for each step, green where it is done, amber where it is now, red where it is to come."""
    import lights_shapes as ls  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ls.crossing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ls.LightsError as error:
        raise TextureError(str(error)) from error
    ls.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an octopus with something in every hand


def draw_armrow(s: Sheet) -> None:
    """Which is more: an arm out of the water for each number, its tip exactly as high as the number is large."""
    import octopus_shapes as oc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = oc.arms(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except oc.OctopusError as error:
        raise TextureError(str(error)) from error
    oc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_pupcount(s: Sheet) -> None:
    """How many of them: small octopuses in rows, those that count in coral."""
    import octopus_shapes as oc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        oc.pups(paper, count, lit, s.box)
    except oc.OctopusError as error:
        raise TextureError(str(error)) from error
    oc.tidy(paper)
    s.parts += paper.paths()


def draw_holdsteps(s: Sheet) -> None:
    """In which order: the same octopus for each step, with more in its hands every time and all eight full at the last."""
    import octopus_shapes as oc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = oc.juggling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except oc.OctopusError as error:
        raise TextureError(str(error)) from error
    oc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a magnet that paper clips fly to


def draw_barrow(s: Sheet) -> None:
    """Which is more: a bar magnet for each number, exactly as high as the number is large, the one that matters in red and blue."""
    import magnet_shapes as mg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = mg.bars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except mg.MagnetError as error:
        raise TextureError(str(error)) from error
    mg.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_clipcount(s: Sheet) -> None:
    """How many of them: paper clips in rows, those that count in blue."""
    import magnet_shapes as mg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几枚（1–100），lit 是算数的几枚，都要是整数")
    paper = Print()
    try:
        mg.clips(paper, count, lit, s.box)
    except mg.MagnetError as error:
        raise TextureError(str(error)) from error
    mg.tidy(paper)
    s.parts += paper.paths()


def draw_pullsteps(s: Sheet) -> None:
    """In which order: the same magnet for each step, with more clips on it every time."""
    import magnet_shapes as mg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = mg.gathering(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except mg.MagnetError as error:
        raise TextureError(str(error)) from error
    mg.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a snail on its way along a branch


def draw_climbrow(s: Sheet) -> None:
    """Which is more: a snail on a stalk for each number, the stalk exactly as high as the number is large."""
    import snail_shapes as sn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sn.climbs(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sn.SnailError as error:
        raise TextureError(str(error)) from error
    sn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_snailcount(s: Sheet) -> None:
    """How many of them: snails in rows, those that do not count have gone into their shells."""
    import snail_shapes as sn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        sn.snails(paper, count, lit, s.box)
    except sn.SnailError as error:
        raise TextureError(str(error)) from error
    sn.tidy(paper)
    s.parts += paper.paths()


def draw_crawlsteps(s: Sheet) -> None:
    """In which order: one branch with a post for each step, the snail at the step that matters, a flag at the end."""
    import snail_shapes as sn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sn.crawling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sn.SnailError as error:
        raise TextureError(str(error)) from error
    sn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a chameleon that takes the colour of the ground


def draw_groundrow(s: Sheet) -> None:
    """Which is more: a block of ground for each number, exactly as high as the number is large, with a chameleon in its colour on top."""
    import chameleon_shapes as ch  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ch.patches(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ch.ChameleonError as error:
        raise TextureError(str(error)) from error
    ch.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_chameleoncount(s: Sheet) -> None:
    """How many of them: chameleons on tiles in rows, those that do not count are still grey."""
    import chameleon_shapes as ch  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        ch.chameleons(paper, count, lit, s.box)
    except ch.ChameleonError as error:
        raise TextureError(str(error)) from error
    ch.tidy(paper)
    s.parts += paper.paths()


def draw_groundsteps(s: Sheet) -> None:
    """In which order: one ground after another, the chameleon on the one that matters and in its colour."""
    import chameleon_shapes as ch  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ch.changes(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ch.ChameleonError as error:
        raise TextureError(str(error)) from error
    ch.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- ants that carry a big thing away in small pieces


def draw_antpiles(s: Sheet) -> None:
    """Which is more: an ant for each number, holding up a pile exactly as high as the number is large."""
    import ants_shapes as an  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = an.piles(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except an.AntsError as error:
        raise TextureError(str(error)) from error
    an.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_antcount(s: Sheet) -> None:
    """How many of them: ants in rows, those that count hold up a crumb."""
    import ants_shapes as an  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        an.crew(paper, count, lit, s.box)
    except an.AntsError as error:
        raise TextureError(str(error)) from error
    an.tidy(paper)
    s.parts += paper.paths()


def draw_antsteps(s: Sheet) -> None:
    """In which order: a piece for each step along the ground, picked up as far as they have come, their home at the end."""
    import ants_shapes as an  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = an.line_up(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except an.AntsError as error:
        raise TextureError(str(error)) from error
    an.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an owl that is awake while everyone sleeps


def draw_owlposts(s: Sheet) -> None:
    """Which is more: a post for each number, exactly as high as the number is large, with an owl on top."""
    import owl_shapes as ow  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ow.perches(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ow.OwlError as error:
        raise TextureError(str(error)) from error
    ow.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_owlcount(s: Sheet) -> None:
    """How many of them: owls in rows, those that do not count are asleep."""
    import owl_shapes as ow  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        ow.owls(paper, count, lit, s.box)
    except ow.OwlError as error:
        raise TextureError(str(error)) from error
    ow.tidy(paper)
    s.parts += paper.paths()


def draw_moonsteps(s: Sheet) -> None:
    """In which order: the moon goes over one branch, full behind the owl at the step that matters."""
    import owl_shapes as ow  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ow.nightwatch(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ow.OwlError as error:
        raise TextureError(str(error)) from error
    ow.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- coffee filtered drop by drop


def draw_coffeefunnel(s: Sheet) -> None:
    """How much is left: a funnel with a layer for each number, exactly as wide as the number is large."""
    import coffee_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "层")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    left, right = (max(text_width(t, z, bold=True) for t in ts) + 28 for ts, z in ((names, size), (words, big)))
    if w - left - right < 160 or h / len(values) < big * 1.1:
        raise TextureError("名字或数字太长，漏斗放不下；写短一些，或者把 box 放大")
    try:
        layers = co.sieve(paper, values, (x + left, y, w - left - right, h), focus=focus)
    except co.CoffeeError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, _, _), name, word) in enumerate(zip(layers, names, words), 1):
        s.text(x, mid + size * 0.35, name, size, s.theme.text, 700)
        s.text(x + w, mid + big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "end")


def draw_beancount(s: Sheet) -> None:
    """How many of them: coffee beans in rows, those that do not count are almost as dark as the ground."""
    import coffee_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是算数的几颗，都要是整数")
    paper = Print()
    try:
        co.beans(paper, count, lit, s.box)
    except co.CoffeeError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()


def draw_poursteps(s: Sheet) -> None:
    """In which order: a cup for each step, the kettle pours at the step that matters."""
    import coffee_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = co.pouring(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except co.CoffeeError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a kangaroo whose jumps get longer


def draw_leaprow(s: Sheet) -> None:
    """Which is more: a kangaroo in the air for each number, its toes exactly as high above the ground as the number is large."""
    import kangaroo_shapes as kg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = kg.leaps(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except kg.KangarooError as error:
        raise TextureError(str(error)) from error
    kg.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_kangaroocount(s: Sheet) -> None:
    """How many of them: kangaroos in rows, those that do not count are silhouettes."""
    import kangaroo_shapes as kg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        kg.mob(paper, count, lit, s.box)
    except kg.KangarooError as error:
        raise TextureError(str(error)) from error
    kg.tidy(paper)
    s.parts += paper.paths()


def draw_hopsteps(s: Sheet) -> None:
    """In which order: one jump for each step, the kangaroo in the one that matters."""
    import kangaroo_shapes as kg  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = kg.bounds(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except kg.KangarooError as error:
        raise TextureError(str(error)) from error
    kg.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a parachute that comes down on the spot


def draw_cratepiles(s: Sheet) -> None:
    """Which is more: a pile of crates for each number, exactly as high as the number is large."""
    import parachute_shapes as pa  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = pa.loads(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pa.ParachuteError as error:
        raise TextureError(str(error)) from error
    pa.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_parachutecount(s: Sheet) -> None:
    """How many of them: parachutes in rows, those that do not count are faint."""
    import parachute_shapes as pa  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几顶（1–100），lit 是算数的几顶，都要是整数")
    paper = Print()
    try:
        pa.drops(paper, count, lit, s.box)
    except pa.ParachuteError as error:
        raise TextureError(str(error)) from error
    pa.tidy(paper)
    s.parts += paper.paths()


def draw_landsteps(s: Sheet) -> None:
    """In which order: it comes down from step to step and lands on its target at the last."""
    import parachute_shapes as pa  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pa.landing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pa.ParachuteError as error:
        raise TextureError(str(error)) from error
    pa.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- posters torn open, what is under the first layer


def draw_tornstrips(s: Sheet) -> None:
    """Which is more: a strip of poster for each number, torn off exactly as high as the number is large."""
    import torn_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = tn.columns(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except tn.TornError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_tornscraps(s: Sheet) -> None:
    """How many of them: torn pieces in rows, those that do not count are blank."""
    import torn_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        tn.scraps(paper, count, lit, s.box)
    except tn.TornError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()


def draw_tornlayers(s: Sheet) -> None:
    """In which order: the same poster, torn one layer deeper at every step."""
    import torn_shapes as tn  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = tn.peel(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except tn.TornError as error:
        raise TextureError(str(error)) from error
    tn.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- black and white patterns with one blue spot that swells


def draw_opartbulges(s: Sheet) -> None:
    """Which is more: a ball under the stripes for each number, its area as large as the number."""
    import opart_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "颗")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = op.bulges(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except op.OpartError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_opartdiscs(s: Sheet) -> None:
    """How many of them: discs in rows, those that do not count are small."""
    import opart_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        op.discs(paper, count, lit, s.box)
    except op.OpartError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()


def draw_opartswell(s: Sheet) -> None:
    """In which order: under one band of stripes a ball grows from step to step."""
    import opart_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = op.swelling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except op.OpartError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a heat camera, ten colours from cold to hot


def draw_heatspots(s: Sheet) -> None:
    """Which is more: a warm spot for each number; it covers as much as the number says and is hotter the larger it is."""
    import thermal_shapes as th  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "处")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = th.warmth(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except th.ThermalError as error:
        raise TextureError(str(error)) from error
    th.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_heatcount(s: Sheet) -> None:
    """How many of them: warm spots in rows, those that do not count have gone cold."""
    import thermal_shapes as th  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几处（1–100），lit 是算数的几处，都要是整数")
    paper = Print()
    try:
        th.warm_spots(paper, count, lit, s.box)
    except th.ThermalError as error:
        raise TextureError(str(error)) from error
    th.tidy(paper)
    s.parts += paper.paths()


def draw_heatsteps(s: Sheet) -> None:
    """In which order: the same spot gets hotter from step to step."""
    import thermal_shapes as th  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = th.heating(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except th.ThermalError as error:
        raise TextureError(str(error)) from error
    th.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- pictures made of round dots of pure colour


def draw_dottrees(s: Sheet) -> None:
    """Which is more: a tree for each number; how many dots its crown has says how large the number is."""
    import pointillist_shapes as po  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "棵")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = po.trees(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except po.PointillistError as error:
        raise TextureError(str(error)) from error
    po.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_dotflowers(s: Sheet) -> None:
    """How many of them: flowers of seven dots in rows, those that do not count are pale."""
    import pointillist_shapes as po  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几朵（1–100），lit 是算数的几朵，都要是整数")
    paper = Print()
    try:
        po.flowers(paper, count, lit, s.box)
    except po.PointillistError as error:
        raise TextureError(str(error)) from error
    po.tidy(paper)
    s.parts += paper.paths()


def draw_dotsteps(s: Sheet) -> None:
    """In which order: the same round picture gets more dots at every step until it is whole."""
    import pointillist_shapes as po  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = po.filling_in(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except po.PointillistError as error:
        raise TextureError(str(error)) from error
    po.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- what the baggage scanner sees through


def draw_scanbottles(s: Sheet) -> None:
    """Which is more: a bottle for each number, exactly as high as the number is large."""
    import scanner_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sc.bottles(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sc.ScannerError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_scanthings(s: Sheet) -> None:
    """How many of them: things on a tray in rows, those that do not count are pale."""
    import scanner_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几件（1–100），lit 是算数的几件，都要是整数")
    paper = Print()
    try:
        sc.things(paper, count, lit, s.box)
    except sc.ScannerError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()


def draw_scanbelt(s: Sheet) -> None:
    """In which order: bags on the belt; the one inside the machine can be seen through."""
    import scanner_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sc.belt(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sc.ScannerError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- till receipts, one line for each thing and a total at the end


def draw_receiptslips(s: Sheet) -> None:
    """Which is more: a receipt for each number coming out of its till, exactly as long as the number is large."""
    import receipt_shapes as rc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = rc.slips(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except rc.ReceiptError as error:
        raise TextureError(str(error)) from error
    rc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_receiptcount(s: Sheet) -> None:
    """How many of them: small receipts in rows, those that do not count are pale."""
    import receipt_shapes as rc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        rc.tickets(paper, count, lit, s.box)
    except rc.ReceiptError as error:
        raise TextureError(str(error)) from error
    rc.tidy(paper)
    s.parts += paper.paths()


def draw_receiptprint(s: Sheet) -> None:
    """In which order: a receipt gets one line longer at every step."""
    import receipt_shapes as rc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = rc.printing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except rc.ReceiptError as error:
        raise TextureError(str(error)) from error
    rc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an empty room and the light that comes in through one opening


def draw_lightdoors(s: Sheet) -> None:
    """Which is more: a doorway for each number, exactly as high as the number is large."""
    import lightroom_shapes as li  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "扇")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = li.doors(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except li.LightroomError as error:
        raise TextureError(str(error)) from error
    li.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_lightpanes(s: Sheet) -> None:
    """How many of them: windows in rows, those that do not count are shut."""
    import lightroom_shapes as li  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几扇（1–100），lit 是算数的几扇，都要是整数")
    paper = Print()
    try:
        li.panes(paper, count, lit, s.box)
    except li.LightroomError as error:
        raise TextureError(str(error)) from error
    li.tidy(paper)
    s.parts += paper.paths()


def draw_lightopening(s: Sheet) -> None:
    """In which order: one window, its blind raised higher at every step."""
    import lightroom_shapes as li  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = li.opening(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except li.LightroomError as error:
        raise TextureError(str(error)) from error
    li.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- black blocks and the red wedge that splits them


def draw_cowedges(s: Sheet) -> None:
    """Which is more: a wedge for each number, exactly as high as the number is large."""
    import constructivist_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = co.wedges(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except co.ConstructivistError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_cosplits(s: Sheet) -> None:
    """How many of them: blocks in rows, those that do not count are whole and pale."""
    import constructivist_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是算数的几块，都要是整数")
    paper = Print()
    try:
        co.splits(paper, count, lit, s.box)
    except co.ConstructivistError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()


def draw_codriving(s: Sheet) -> None:
    """In which order: the same block at every step, the wedge deeper each time."""
    import constructivist_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = co.driving(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except co.ConstructivistError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- crooked blocks in loud patterns that still stand


def draw_memphistowers(s: Sheet) -> None:
    """Which is more: a crooked block for each number, exactly as high as the number is large."""
    import memphis_shapes as me  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "块")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = me.towers(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except me.MemphisError as error:
        raise TextureError(str(error)) from error
    me.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_memphistiles(s: Sheet) -> None:
    """How many of them: small blocks in rows, those that do not count are plain."""
    import memphis_shapes as me  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是算数的几块，都要是整数")
    paper = Print()
    try:
        me.tiles(paper, count, lit, s.box)
    except me.MemphisError as error:
        raise TextureError(str(error)) from error
    me.tidy(paper)
    s.parts += paper.paths()


def draw_memphisstack(s: Sheet) -> None:
    """In which order: one more odd block on the pile at every step."""
    import memphis_shapes as me  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = me.stacking(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except me.MemphisError as error:
        raise TextureError(str(error)) from error
    me.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- numbered dots and the line that joins them


def draw_linkclimbs(s: Sheet) -> None:
    """Which is more: a line of dots for each number, going up exactly as high as the number is large."""
    import dotlink_shapes as dk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = dk.climbs(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except dk.DotlinkError as error:
        raise TextureError(str(error)) from error
    dk.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_linkstars(s: Sheet) -> None:
    """How many of them: stars in rows, those that do not count are still dots."""
    import dotlink_shapes as dk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是算数的几颗，都要是整数")
    paper = Print()
    try:
        dk.stars(paper, count, lit, s.box)
    except dk.DotlinkError as error:
        raise TextureError(str(error)) from error
    dk.tidy(paper)
    s.parts += paper.paths()


def draw_linkboat(s: Sheet) -> None:
    """In which order: the same picture, joined further at every step."""
    import dotlink_shapes as dk  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = dk.joining(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except dk.DotlinkError as error:
        raise TextureError(str(error)) from error
    dk.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- real mazes and the one way through them


def draw_mazetowers(s: Sheet) -> None:
    """Which is more: a standing maze for each number, exactly as high as the number is large."""
    import maze_shapes as mz  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "座")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = mz.blocks(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except mz.MazeError as error:
        raise TextureError(str(error)) from error
    mz.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_mazeknots(s: Sheet) -> None:
    """How many of them: small mazes in rows, those that do not count have not been solved."""
    import maze_shapes as mz  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几座（1–100），lit 是算数的几座，都要是整数")
    paper = Print()
    try:
        mz.knots(paper, count, lit, s.box)
    except mz.MazeError as error:
        raise TextureError(str(error)) from error
    mz.tidy(paper)
    s.parts += paper.paths()


def draw_mazewalk(s: Sheet) -> None:
    """In which order: the same maze, the red line further in at every step."""
    import maze_shapes as mz  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = mz.walking(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except mz.MazeError as error:
        raise TextureError(str(error)) from error
    mz.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- one sheet of paper, folded, under one lamp


def draw_foldstrips(s: Sheet) -> None:
    """Which is more: a folded strip for each number, standing exactly as high as the number is large."""
    import origami_shapes as og  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = og.strips(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except og.OrigamiError as error:
        raise TextureError(str(error)) from error
    og.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_foldplanes(s: Sheet) -> None:
    """How many of them: sheets in rows, those that do not count have not been folded."""
    import origami_shapes as og  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几架（1–100），lit 是算数的几架，都要是整数")
    paper = Print()
    try:
        og.planes(paper, count, lit, s.box)
    except og.OrigamiError as error:
        raise TextureError(str(error)) from error
    og.tidy(paper)
    s.parts += paper.paths()


def draw_foldsteps(s: Sheet) -> None:
    """In which order: the same sheet, folded once more at every step."""
    import origami_shapes as og  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = og.folding(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except og.OrigamiError as error:
        raise TextureError(str(error)) from error
    og.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- things that look right and cannot be: a triangle of three beams, pillars with one rail, a stair


def draw_impossiblepillars(s: Sheet) -> None:
    """Which is more: a pillar for each number, exactly as high, with one rail that runs in front of one and behind the next."""
    import impossible_shapes as im  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = im.pillars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except im.ImpossibleError as error:
        raise TextureError(str(error)) from error
    im.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_impossiblecount(s: Sheet) -> None:
    """How many of them: small impossible triangles in rows, those that do not count are pale."""
    import impossible_shapes as im  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        im.tribars(paper, count, lit, s.box)
    except im.ImpossibleError as error:
        raise TextureError(str(error)) from error
    im.tidy(paper)
    s.parts += paper.paths()


def draw_impossiblestairs(s: Sheet) -> None:
    """In which order: a block for every step, each one higher than the last, a ball on the one that matters."""
    import impossible_shapes as im  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = im.stairs(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except im.ImpossibleError as error:
        raise TextureError(str(error)) from error
    im.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a kaleidoscope: the same few splinters, another flower at every turn


def draw_kaleidoflowers(s: Sheet) -> None:
    """Which is more: a flower for each number, and the room it takes is exactly as large as the number."""
    import kaleido_shapes as kd  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "朵")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = kd.flowers(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except kd.KaleidoError as error:
        raise TextureError(str(error)) from error
    kd.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_kaleidocount(s: Sheet) -> None:
    """How many of them: small flowers in rows, those that do not count are dark."""
    import kaleido_shapes as kd  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几朵（1–100），lit 是算数的几朵，都要是整数")
    paper = Print()
    try:
        kd.blooms(paper, count, lit, s.box)
    except kd.KaleidoError as error:
        raise TextureError(str(error)) from error
    kd.tidy(paper)
    s.parts += paper.paths()


def draw_kaleidoopen(s: Sheet) -> None:
    """In which order: one flower that opens, with more petals at every step."""
    import kaleido_shapes as kd  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = kd.opening(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except kd.KaleidoError as error:
        raise TextureError(str(error)) from error
    kd.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an old computer screen: every window wants something from you


def draw_popupstacks(s: Sheet) -> None:
    """Which is more: a pile of windows for each number, exactly as high as the number is large."""
    import popups_shapes as pp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "摞")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = pp.stacks(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pp.PopupError as error:
        raise TextureError(str(error)) from error
    pp.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_popupcount(s: Sheet) -> None:
    """How many of them: small windows in rows, those that do not count are dimmed."""
    import popups_shapes as pp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        pp.windows(paper, count, lit, s.box)
    except pp.PopupError as error:
        raise TextureError(str(error)) from error
    pp.tidy(paper)
    s.parts += paper.paths()


def draw_popuploading(s: Sheet) -> None:
    """In which order: the same window at every step, its bar a little fuller each time."""
    import popups_shapes as pp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pp.loading(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pp.PopupError as error:
        raise TextureError(str(error)) from error
    pp.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- two pictures in one: a head, and inside it the place it has been to


def draw_headhorizons(s: Sheet) -> None:
    """Which is more: a head for each number, and the land in it stands exactly as high as the number is large."""
    import doubleexp_shapes as de  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = de.horizons(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except de.DoubleError as error:
        raise TextureError(str(error)) from error
    de.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_headcount(s: Sheet) -> None:
    """How many of them: small heads in rows, those that do not count are empty."""
    import doubleexp_shapes as de  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        de.heads(paper, count, lit, s.box)
    except de.DoubleError as error:
        raise TextureError(str(error)) from error
    de.tidy(paper)
    s.parts += paper.paths()


def draw_headfilling(s: Sheet) -> None:
    """In which order: the same head at every step, one more range of hills in it each time."""
    import doubleexp_shapes as de  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = de.filling(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except de.DoubleError as error:
        raise TextureError(str(error)) from error
    de.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- words cut out of newspapers: hand cut scraps, a printed sheet with holes, scissors


def draw_clipsizes(s: Sheet) -> None:
    """Which is more: a scrap for each number with exactly as much paper as the number is large."""
    import clippings_shapes as cl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = cl.sizes(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except cl.ClippingError as error:
        raise TextureError(str(error)) from error
    cl.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_cutoutcount(s: Sheet) -> None:
    """How many of them: small scraps in rows, those that do not count fade into the wall."""
    import clippings_shapes as cl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        cl.slips(paper, count, lit, s.box)
    except cl.ClippingError as error:
        raise TextureError(str(error)) from error
    cl.tidy(paper)
    s.parts += paper.paths()


def draw_clippasting(s: Sheet) -> None:
    """In which order: a sheet for every step, with one more scrap pasted on it each time."""
    import clippings_shapes as cl  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = cl.pasting(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except cl.ClippingError as error:
        raise TextureError(str(error)) from error
    cl.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an exploded view: a burger taken apart along one line, every layer with its thickness


def draw_explodedlayers(s: Sheet) -> None:
    """Which is more: a layer for each number, exactly as thick, all on one line; the name stands beside it."""
    import exploded_shapes as ex  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "层")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    wide_word, wide_name = max(text_width(word, big, bold=True) for word in words), max(text_width(name, size, bold=True) for name in names)
    beside = 54 + wide_word + 20 + wide_name
    if beside > w * 0.66:
        raise TextureError("名字或数字太长，右边放不下；写短一些，或者把 box 放宽")
    wide = min(w - beside, h * 0.72)
    left = x + (w - wide - beside) / 2
    try:
        spots = ex.layers(paper, values, (left, y, wide, h), focus=focus)
    except ex.ExplodedError as error:
        raise TextureError(str(error)) from error
    if min(b[1] - a[1] for a, b in zip(spots, spots[1:])) < big * 1.02:
        raise TextureError("层太薄，旁边的数字会叠在一起；少放几层、把 box 加高，或者把 size 改小")
    ex.put(paper, ex.join(ex.rect(right + 10, middle - 1.5, 32, 3) for right, middle in spots), ex.INK)
    ex.tidy(paper)
    s.parts += paper.paths()
    for i, ((right, middle), name, word) in enumerate(zip(spots, names, words), 1):
        color = s.accent if i == focus else s.theme.text
        s.text(right + 54, middle + big * 0.35, word, big, color, 900, "start")
        s.text(right + 74 + wide_word, middle + big * 0.35, name, size, color, 700, "start")


def draw_burgercount(s: Sheet) -> None:
    """How many of them: small burgers in rows, those that do not count fade into the page."""
    import exploded_shapes as ex  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        ex.burgers(paper, count, lit, s.box)
    except ex.ExplodedError as error:
        raise TextureError(str(error)) from error
    ex.tidy(paper)
    s.parts += paper.paths()


def draw_burgerbuilding(s: Sheet) -> None:
    """In which order: the same burger at every step, one layer higher each time."""
    import exploded_shapes as ex  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ex.building(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ex.ExplodedError as error:
        raise TextureError(str(error)) from error
    ex.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a page crossed out with a fat marker until only the message is left


def draw_blackoutbars(s: Sheet) -> None:
    """Which is more: a column of crossed out text for each number, exactly as high as the number is large."""
    import blackout_shapes as bo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "栏")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = bo.columns(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except bo.BlackoutError as error:
        raise TextureError(str(error)) from error
    bo.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_blackoutpages(s: Sheet) -> None:
    """How many of them: pages in rows, those that do not count are crossed out."""
    import blackout_shapes as bo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几页（1–100），lit 是算数的几页，都要是整数")
    paper = Print()
    try:
        bo.sheets(paper, count, lit, s.box)
    except bo.BlackoutError as error:
        raise TextureError(str(error)) from error
    bo.tidy(paper)
    s.parts += paper.paths()


def draw_blackoutdrafts(s: Sheet) -> None:
    """In which order: the same page at every step, more of it crossed out each time."""
    import blackout_shapes as bo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bo.drafts(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bo.BlackoutError as error:
        raise TextureError(str(error)) from error
    bo.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- snapshots pinned to a cork board, red string from each to the one thing they share


def draw_cluestrips(s: Sheet) -> None:
    """Which is more: a strip of paper for each number, exactly as long as the number is large."""
    import clueboard_shapes as cb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "条")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = cb.strips(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except cb.ClueError as error:
        raise TextureError(str(error)) from error
    cb.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_cluepins(s: Sheet) -> None:
    """How many of them: pins in rows, one red string through those that count."""
    import clueboard_shapes as cb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是算数的几颗，都要是整数")
    paper = Print()
    try:
        cb.pins(paper, count, lit, s.box)
    except cb.ClueError as error:
        raise TextureError(str(error)) from error
    cb.tidy(paper)
    s.parts += paper.paths()


def draw_cluetrail(s: Sheet) -> None:
    """In which order: a snapshot for every step, the string has got as far as the one that matters."""
    import clueboard_shapes as cb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = cb.trail(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except cb.ClueError as error:
        raise TextureError(str(error)) from error
    cb.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a hand of cards, and the one that is turned over shows a sun with a face


def draw_tarotcards(s: Sheet) -> None:
    """Which is more: a card for each number, pulled up out of the table exactly as far as the number is large."""
    import tarot_shapes as ta  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ta.risen(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ta.TarotError as error:
        raise TextureError(str(error)) from error
    ta.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_tarotcount(s: Sheet) -> None:
    """How many of them: small cards in rows, those that do not count lie face down."""
    import tarot_shapes as ta  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        ta.dealt(paper, count, lit, s.box)
    except ta.TarotError as error:
        raise TextureError(str(error)) from error
    ta.tidy(paper)
    s.parts += paper.paths()


def draw_tarotspread(s: Sheet) -> None:
    """In which order: one card for every step, turned over as far as the one that matters."""
    import tarot_shapes as ta  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ta.spread(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ta.TarotError as error:
        raise TextureError(str(error)) from error
    ta.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- black wax with a rainbow under it, scratched free stroke by stroke


def draw_scratchpiles(s: Sheet) -> None:
    """Which is more: scratches stacked for each number, exactly as high as the number is large."""
    import scratch_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "堆")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sc.piles(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sc.ScratchError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_scratchcount(s: Sheet) -> None:
    """How many of them: round patches in rows, those that do not count stay grey."""
    import scratch_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是算数的几块，都要是整数")
    paper = Print()
    try:
        sc.rubs(paper, count, lit, s.box)
    except sc.ScratchError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()


def draw_scratchsteps(s: Sheet) -> None:
    """In which order: a round window scratched free a little further at every step."""
    import scratch_shapes as sc  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sc.opening(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sc.ScratchError as error:
        raise TextureError(str(error)) from error
    sc.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- thick pipes on a yellow wall, and the one joint that drips


def draw_pipetowers(s: Sheet) -> None:
    """Which is more: a pipe for each number standing on one main, exactly as high as the number is large."""
    import pipes_shapes as pi  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = pi.risers(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except pi.PipeError as error:
        raise TextureError(str(error)) from error
    pi.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_dropcount(s: Sheet) -> None:
    """How many of them: drops in rows, those that do not count are only dents in the wall."""
    import pipes_shapes as pi  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几滴（1–100），lit 是算数的几滴，都要是整数")
    paper = Print()
    try:
        pi.drops(paper, count, lit, s.box)
    except pi.PipeError as error:
        raise TextureError(str(error)) from error
    pi.tidy(paper)
    s.parts += paper.paths()


def draw_pipesteps(s: Sheet) -> None:
    """In which order: one pipe with a joint for every step, the water has got as far as the one that matters."""
    import pipes_shapes as pi  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = pi.mains(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except pi.PipeError as error:
        raise TextureError(str(error)) from error
    pi.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- black runners on terracotta, one behind the other round the jar


def draw_greekcolumns(s: Sheet) -> None:
    """Which is more: a fluted column for each number, exactly as high as the number is large."""
    import amphora_shapes as am  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "根")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = am.pillars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except am.AmphoraError as error:
        raise TextureError(str(error)) from error
    am.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_runnercount(s: Sheet) -> None:
    """How many of them: small runners in rows, those that do not count have faded."""
    import amphora_shapes as am  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        am.runners(paper, count, lit, s.box)
    except am.AmphoraError as error:
        raise TextureError(str(error)) from error
    am.tidy(paper)
    s.parts += paper.paths()


def draw_torchrelay(s: Sheet) -> None:
    """In which order: one runner for every step, the torch has got to the one that matters."""
    import amphora_shapes as am  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = am.relay(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except am.AmphoraError as error:
        raise TextureError(str(error)) from error
    am.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a painted stage face split down the middle, red on one side and blue on the other


def draw_facepaint(s: Sheet) -> None:
    """Which is more: a face for each number, painted from the chin up exactly as far as the number is large."""
    import opera_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = op.painted(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except op.OperaError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_facecount(s: Sheet) -> None:
    """How many of them: small faces in rows, those that do not count are still bare."""
    import opera_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        op.troupe(paper, count, lit, s.box)
    except op.OperaError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()


def draw_facesteps(s: Sheet) -> None:
    """In which order: one face for every step, painted a little further each time."""
    import opera_shapes as op  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = op.makeup(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except op.OperaError as error:
        raise TextureError(str(error)) from error
    op.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- an old tree cut across, one ring for every year, wide in the good ones and narrow in the bad


def draw_treestumps(s: Sheet) -> None:
    """Which is more: a trunk for each number, cut exactly as high as the number is large."""
    import treering_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "截")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = tr.stumps(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except tr.TreeError as error:
        raise TextureError(str(error)) from error
    tr.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_treecount(s: Sheet) -> None:
    """How many of them: small logs in rows, those that do not count are only a faint mark."""
    import treering_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几截（1–100），lit 是算数的几截，都要是整数")
    paper = Print()
    try:
        tr.logs(paper, count, lit, s.box)
    except tr.TreeError as error:
        raise TextureError(str(error)) from error
    tr.tidy(paper)
    s.parts += paper.paths()


def draw_treegrow(s: Sheet) -> None:
    """In which order: one cut for every step, with one ring more each time."""
    import treering_shapes as tr  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = tr.grown(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except tr.TreeError as error:
        raise TextureError(str(error)) from error
    tr.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a red roller coaster whose track is the curve of the year, and a car full of people with their hands up


def draw_coasterheights(s: Sheet) -> None:
    """Which is more: a tower for each number, and the track carried over them exactly as high as the number is large."""
    import coaster_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "座")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = co.heights(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except co.RideError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_coastercount(s: Sheet) -> None:
    """How many of them: small cars in rows, those that do not count are empty."""
    import coaster_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几节（1–100），lit 是算数的几节，都要是整数")
    paper = Print()
    try:
        co.seats(paper, count, lit, s.box)
    except co.RideError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()


def draw_coasterride(s: Sheet) -> None:
    """In which order: one hill for every step, and the car on top of the one that matters."""
    import coaster_shapes as co  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = co.ride(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except co.RideError as error:
        raise TextureError(str(error)) from error
    co.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- butterflies of six colours pinned in a wooden case, one kind to a colour


def draw_butterflycases(s: Sheet) -> None:
    """Which is more: a wooden case for each number, exactly as high as the number is large, with one butterfly in it."""
    import butterflies_shapes as sp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "只")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = sp.cases(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except sp.ButterflyError as error:
        raise TextureError(str(error)) from error
    sp.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_butterflycount(s: Sheet) -> None:
    """How many of them: small butterflies in rows, those that do not count are only a pale shape."""
    import butterflies_shapes as sp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几只（1–100），lit 是算数的几只，都要是整数")
    paper = Print()
    try:
        sp.pinned(paper, count, lit, s.box)
    except sp.ButterflyError as error:
        raise TextureError(str(error)) from error
    sp.tidy(paper)
    s.parts += paper.paths()


def draw_butterflygrow(s: Sheet) -> None:
    """In which order: from the egg to the butterfly, one shape for every step."""
    import butterflies_shapes as sp  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = sp.stages(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except sp.ButterflyError as error:
        raise TextureError(str(error)) from error
    sp.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a cream rocket from an old poster that drops its two empty stages and flies on


def draw_rocketlaunch(s: Sheet) -> None:
    """Which is more: a rocket for each number, its nose exactly as high above the ground as the number is large."""
    import rocket_shapes as ro  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "枚")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ro.launches(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ro.LaunchError as error:
        raise TextureError(str(error)) from error
    ro.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_rocketcount(s: Sheet) -> None:
    """How many of them: small rockets in rows, those that do not count are pale."""
    import rocket_shapes as ro  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几枚（1–100），lit 是算数的几枚，都要是整数")
    paper = Print()
    try:
        ro.fleet(paper, count, lit, s.box)
    except ro.LaunchError as error:
        raise TextureError(str(error)) from error
    ro.tidy(paper)
    s.parts += paper.paths()


def draw_rocketvoyage(s: Sheet) -> None:
    """In which order: a planet for every step, and the rocket on the one it has come to."""
    import rocket_shapes as ro  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ro.voyage(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ro.LaunchError as error:
        raise TextureError(str(error)) from error
    ro.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a big mirror ball in a purple room, every little mirror catching some light


def draw_discocolumns(s: Sheet) -> None:
    """Which is more: lights that climb for each number, exactly as high as the number is large."""
    import disco_shapes as di  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "颗")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = di.columns(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except di.PartyError as error:
        raise TextureError(str(error)) from error
    di.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_discocount(s: Sheet) -> None:
    """How many of them: small mirror balls in rows, those that do not count are dark."""
    import disco_shapes as di  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是算数的几颗，都要是整数")
    paper = Print()
    try:
        di.balls(paper, count, lit, s.box)
    except di.PartyError as error:
        raise TextureError(str(error)) from error
    di.tidy(paper)
    s.parts += paper.paths()


def draw_discolamps(s: Sheet) -> None:
    """In which order: a stage lamp for every step, lit as far as the one that matters."""
    import disco_shapes as di  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = di.lamps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except di.PartyError as error:
        raise TextureError(str(error)) from error
    di.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a dry garden of a few dark stones in raked sand, most of it left empty on purpose


def draw_zenstones(s: Sheet) -> None:
    """Which is more: a stone set on end for each number, exactly as high above the sand as the number is large."""
    import zengarden_shapes as ze  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "块")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ze.standing(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ze.GardenOfStonesError as error:
        raise TextureError(str(error)) from error
    ze.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_zenpebbles(s: Sheet) -> None:
    """How many of them: pebbles in rings of sand, those that do not count are only a place."""
    import zengarden_shapes as ze  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几块（1–100），lit 是算数的几块，都要是整数")
    paper = Print()
    try:
        ze.pebbles(paper, count, lit, s.box)
    except ze.GardenOfStonesError as error:
        raise TextureError(str(error)) from error
    ze.tidy(paper)
    s.parts += paper.paths()


def draw_zenpath(s: Sheet) -> None:
    """In which order: a flat stone for every step, red and ringed where the way has come to."""
    import zengarden_shapes as ze  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ze.path(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ze.GardenOfStonesError as error:
        raise TextureError(str(error)) from error
    ze.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a round green radar screen whose beam goes about and finds what is closest, in amber


def draw_radarheights(s: Sheet) -> None:
    """Which is more: an echo for each number, exactly as high above the line as the number is large."""
    import radarscope_shapes as ra  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "个")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ra.heights(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ra.ScopeError as error:
        raise TextureError(str(error)) from error
    ra.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_radarcount(s: Sheet) -> None:
    """How many of them: little screens in rows, those that do not count are off."""
    import radarscope_shapes as ra  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几个（1–100），lit 是算数的几个，都要是整数")
    paper = Print()
    try:
        ra.contacts(paper, count, lit, s.box)
    except ra.ScopeError as error:
        raise TextureError(str(error)) from error
    ra.tidy(paper)
    s.parts += paper.paths()


def draw_radarsweep(s: Sheet) -> None:
    """In which order: a screen for every step, the beam further round each time."""
    import radarscope_shapes as ra  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ra.sweeps(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ra.ScopeError as error:
        raise TextureError(str(error)) from error
    ra.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- rough chalk drawings on a green classroom board, added to one line at a time


def draw_chalkbars(s: Sheet) -> None:
    """Which is more: a hatched chalk column for each number, exactly as high as the number is large."""
    import blackboard_shapes as bb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "颗")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = bb.bars(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except bb.LessonError as error:
        raise TextureError(str(error)) from error
    bb.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_chalkstars(s: Sheet) -> None:
    """How many of them: chalk stars in rows, those that do not count are only outlines."""
    import blackboard_shapes as bb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几颗（1–100），lit 是算数的几颗，都要是整数")
    paper = Print()
    try:
        bb.stars(paper, count, lit, s.box)
    except bb.LessonError as error:
        raise TextureError(str(error)) from error
    bb.tidy(paper)
    s.parts += paper.paths()


def draw_chalkhouse(s: Sheet) -> None:
    """In which order: a house for every step, a little more drawn on it each time."""
    import blackboard_shapes as bb  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = bb.drawing(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except bb.LessonError as error:
        raise TextureError(str(error)) from error
    bb.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- square paper notes on a wall, one from each person, making one picture together


def draw_notepiles(s: Sheet) -> None:
    """Which is more: notes one over the other for each number, exactly as high as the number is large."""
    import stickies_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = st.piles(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except st.NotesError as error:
        raise TextureError(str(error)) from error
    st.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_notecount(s: Sheet) -> None:
    """How many of them: notes in rows, those that do not count are blank."""
    import stickies_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        st.pad(paper, count, lit, s.box)
    except st.NotesError as error:
        raise TextureError(str(error)) from error
    st.tidy(paper)
    s.parts += paper.paths()


def draw_notelanes(s: Sheet) -> None:
    """In which order: a lane on the wall for every step, and the note hangs in the one that matters."""
    import stickies_shapes as st  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = st.lanes(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except st.NotesError as error:
        raise TextureError(str(error)) from error
    st.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- a cream dinosaur skeleton in a brick red museum hall, put back together bone by bone


def draw_bonelength(s: Sheet) -> None:
    """Which is more: a bone standing on end for each number, exactly as long as the number is large."""
    import fossil_shapes as fo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "枚")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = fo.upright(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except fo.DigError as error:
        raise TextureError(str(error)) from error
    fo.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_shellcount(s: Sheet) -> None:
    """How many of them: coiled shells in rows, those that do not count are only hollows."""
    import fossil_shapes as fo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几枚（1–100），lit 是算数的几枚，都要是整数")
    paper = Print()
    try:
        fo.shells(paper, count, lit, s.box)
    except fo.DigError as error:
        raise TextureError(str(error)) from error
    fo.tidy(paper)
    s.parts += paper.paths()


def draw_bonerebuilt(s: Sheet) -> None:
    """In which order: a little skeleton for every step, each with more of its parts."""
    import fossil_shapes as fo  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = fo.rebuilt(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except fo.DigError as error:
        raise TextureError(str(error)) from error
    fo.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


# ---------------------------------------------------------------- ivory mahjong tiles with green backs, a full hand but for a single tile


def draw_tilewalls(s: Sheet) -> None:
    """Which is more: tiles lying on each other for each number, exactly as high as the number is large."""
    import mahjong_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    names, values, focus, size = _terrace_items(s, 7, "张")
    x, y, w, h = s.box
    step, big = w / len(values), size * 1.6
    words = [f"{_amount(v)}{s.raw.get('unit') or ''}" for v in values]
    paper = Print()
    if max(text_width(name, size, bold=True) for name in names) > step - 12 or max(text_width(word, big, bold=True) for word in words) > step - 12:
        raise TextureError("名字或数字太长，会碰到旁边一个；写短一些，或者把 box 放宽")
    try:
        spots = ma.walls(paper, values, (x, y + big * 1.4, w, h - size * 1.7 - big * 1.4), focus=focus)
    except ma.TableError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()
    for i, ((mid, top), name, word) in enumerate(zip(spots, names, words), 1):
        s.text(mid, top - big * 0.35, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(mid, y + h - size * 0.3, name, size, s.theme.text, 700, "middle")


def draw_tilecount(s: Sheet) -> None:
    """How many of them: tiles in rows, those that do not count lie on their faces."""
    import mahjong_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count, lit = s.raw.get("count"), s.raw.get("lit", s.raw.get("count"))
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 1 <= count <= 100 or not 0 <= lit <= count:
        raise TextureError("count 是一共几张（1–100），lit 是算数的几张，都要是整数")
    paper = Print()
    try:
        ma.row(paper, count, lit, s.box)
    except ma.TableError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()


def draw_tileturns(s: Sheet) -> None:
    """In which order: a tile for every step, turned up as far as the one that matters."""
    import mahjong_shapes as ma  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, focus, size = s.raw.get("items"), s.raw.get("focus"), s.number("size", 28, 24, 40)
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 步，每步一个名字")
    names = [str(i.get("name") if isinstance(i, dict) else i or "").strip() for i in items]
    if not all(names) or names.count("None"):
        raise TextureError("每一步都要有名字")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(names)):
        raise TextureError("focus 是第几步，从 1 数起")
    x, y, w, h = s.box
    if max(text_width(name, size, bold=True) for name in names) > w / len(names) - 14:
        raise TextureError("名字比一步的位置还宽，会叠在一起；写短一些，或者把 box 放宽")
    paper = Print()
    try:
        spots = ma.turns(paper, len(names), (x, y, w, h - size * 1.7), focus=focus)
    except ma.TableError as error:
        raise TextureError(str(error)) from error
    ma.tidy(paper)
    s.parts += paper.paths()
    for i, ((px, _), name) in enumerate(zip(spots, names), 1):
        s.text(px, y + h - size * 0.3, name, size, s.accent if i == focus else s.theme.text, 700, "middle")


Shape = tuple[str, str, str, float]  # path, fill ("" = none), stroke ("" = none), stroke width
FRAME = 7.0
PROPS = {"cup": 0.7, "envelope": 1.56, "person": 0.9, "clock": 1.0, "button": 2.4, "point": 0.72, "grip": 0.9}  # width ÷ height


def _trace(points: Iterable[Point]) -> str:
    return "M" + "L".join(f"{_n(x)} {_n(y)}" for x, y in points)


def prop(name: str, x: float, base: float, h: float, ink: str, paper: str, hot: str = "", edge: float | None = None, share: float = 0.0) -> list[Shape]:
    """One original, very plain object standing on ``base``, ``h`` tall, centred on ``x``. ``hot`` colours its one important
    part; without it that part is ink (or stays paper). ``edge`` is where the sleeve of ``grip`` ends on the right."""
    line = max(2.0, min(8.0, h * (0.05 if name in ("envelope", "button") else 0.026)))

    def at(points: Iterable[Point], k: float) -> list[Point]:
        return [(x + a * k, base + b * k) for a, b in points]

    if name in ("cup", "grip"):
        w = h * 0.62
        foot, top = w * 0.36, w * 0.5
        side = [foot + (top - foot) * q / 0.84 for q in (0.22, 0.62)]
        body = [(x - foot, base), (x + foot, base), (x + top, base - h * 0.84), (x - top, base - h * 0.84)]
        lid = [(x + a * top, base - h * b) for a, b in ((-1.1, 0.83), (1.1, 0.83), (1.1, 0.895), (0.92, 0.9), (0.84, 1), (-0.84, 1), (-0.92, 0.9), (-1.1, 0.895))]
        band = [(x - side[0], base - h * 0.22), (x + side[0], base - h * 0.22), (x + side[1], base - h * 0.62), (x - side[1], base - h * 0.62)]
        out = [(polygon(body), paper, ink, line), (polygon(band), hot or ink, ink, line), (polygon(lid), ink, "", 0.0)]
        if name == "grip":
            out += _grip(x, base, h / 616, edge if edge is not None else x + h * 0.58, ink, paper)
        return out
    if name == "envelope":
        w, half = h * 1.56, h * 0.78
        flap = [(x - half, base - h), (x, base - h * 0.38), (x + half, base - h)]
        return [(polygon([(x - w / 2, base - h), (x + w / 2, base - h), (x + w / 2, base), (x - w / 2, base)]), hot or paper, ink, line), (_trace(flap), "", ink, line)]
    if name == "person":
        head = [(x + a, b) for a, b in circle(0, base - h * 0.78, h * 0.21, 40)]
        chest = [(x - h * 0.44 * math.cos(math.pi * i / 24), base - h * 0.5 * math.sin(math.pi * i / 24)) for i in range(25)]
        return [(polygon(head) + polygon(chest), hot or ink, "", 0.0)]
    if name == "clock":
        c, radius = base - h / 2, h / 2 - line / 2
        wedge = [(x, c)] + [(x + radius * 0.74 * math.sin(2 * math.pi * share * i / 60), c - radius * 0.74 * math.cos(2 * math.pi * share * i / 60)) for i in range(61)]
        ticks = "".join(_trace([(x + radius * q * math.sin(math.pi * i / 6), c - radius * q * math.cos(math.pi * i / 6)) for q in (0.82, 0.93)]) for i in range(12))
        hands = _trace([(x, c - radius * 0.62), (x, c), (x + radius * 0.4, c + radius * 0.22)])
        face = [(polygon(circle(x, c, radius, 72)), paper, ink, line)]
        return face + ([(polygon(wedge), hot or ink, "", 0.0), (ticks, "", ink, line * 0.7)] if share else [(ticks + hands, "", ink, line)])
    if name == "button":
        w = h * 2.4
        cap = [(x + math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)) * w * 0.36, base - h * 0.45 - math.sin(t) ** 0.6 * h * 0.55) for t in (math.pi * i / 24 for i in range(25))]
        return [(polygon(cap), hot or paper, ink, line), (polygon([(x - w / 2, base - h * 0.45), (x + w / 2, base - h * 0.45), (x + w / 2, base), (x - w / 2, base)]), ink, "", 0.0)]
    if name == "point":  # a hand coming down from above; the finger tip touches ``base``
        k = h / 400
        back = at([(-26, -312), (164, -312), (172, -168), (-26, -196)], k)
        finger, curled, thumb = at([(0, -27), (0, -210)], k), [at([(a, -192), (a, b)], k) for a, b in ((57, -146), (110, -150), (153, -164))], at([(-10, -262), (-56, -186)], k)
        limbs = [("".join(_trace(q) for q in (finger, curled[0], curled[1])), 50.0), (_trace(curled[2]), 42.0), (_trace(thumb), 40.0)]
        out = [(d, "", ink, (wide + 2 * FRAME) * k) for d, wide in limbs] + [(polygon(back), paper, ink, 2 * FRAME * k)]
        out += [(d, "", paper, wide * k) for d, wide in limbs] + [(polygon(at([(-19, -318), (157, -318), (165, -168), (-19, -196)], k)), paper, "", 0.0)]
        nail = _trace(at([(0, -22), (0, -38)], k))
        cuff = at([(-44, -304), (182, -304), (194, -400), (-56, -400)], k)
        return out + [(nail, "", ink, 32 * k), (nail, "", paper, 22 * k), (polygon(cuff), ink, "", 0.0)]
    raise TextureError(f"没有「{name}」这个物件；可用 {'、'.join(PROPS)}")


def _grip(ox: float, oy: float, k: float, edge: float, ink: str, paper: str) -> list[Shape]:
    """A right hand around the cup: four fingers in front, the sleeve leaves on the right."""
    def f(x: float, y: float) -> Point:
        return ox + x * k, oy + (y - 652) * k

    tips = ((-78, 316), (-100, 386), (-94, 457), (-68, 525))
    ends = ((210, 300), (210, 372), (210, 444), (210, 515))
    reach = max(230.0, min(300.0, (edge - ox) / k))
    fingers = "".join(_trace([f(*a), f(*b)]) for a, b in zip(tips, ends))
    nails = "".join(_trace([f(a + 2, b), f(a + 20, b - 1)]) for a, b in tips)

    def along(i: int, x: float) -> float:
        return tips[i][1] + (ends[i][1] - tips[i][1]) * (x - tips[i][0]) / (ends[i][0] - tips[i][0])

    def upper(x: float) -> float:
        return 271.5 - (x - 208) * 0.147

    def lower(x: float) -> float:
        return 543.5 + (x - 208) * 0.158

    palm = [f(130, 276.4), f(208, 271.5), f(reach, upper(reach)), f(reach, lower(reach)), f(208, 543.5), f(130, 546.3)]
    gaps = "".join(polygon([f(124, along(i, 124) + 28.5), f(212, (ends[i][1] + ends[i + 1][1]) / 2), f(124, along(i + 1, 124) - 28.5)]) for i in range(3))
    rim = _trace([f(185, 269.6), f(208, 268), f(reach, upper(reach) - 3.5)]) + _trace([f(185, 548), f(208, 547), f(reach, lower(reach) + 3.5)])
    out = [(fingers, "", ink, 71 * k), (fingers, "", paper, 57 * k), (polygon(palm), paper, "", 0.0), (gaps, ink, "", 0.0), (rim, "", ink, FRAME * k),
           (nails, "", ink, 37 * k), (nails, "", paper, 27 * k)]
    left = f(286, 0)[0]
    if edge > left:
        out.append((polygon([f(286, 228), (edge, f(0, 208)[1]), (edge, f(0, 644)[1]), f(286, 614)]), ink, "", 0.0))
    return out


def put(s: Sheet, shapes: Iterable[Shape]) -> None:
    for d, fill, stroke, width in shapes:
        cap = ' stroke-linecap="round"' if stroke and not fill else ""
        s.parts.append(f'<path d="{d}" fill="{fill or "none"}"' + (f' stroke="{stroke}" stroke-width="{_n(width)}"{cap} stroke-linejoin="{"miter" if fill else "round"}"' if stroke else "") + "/>")


def speed_lines(cx: float, cy: float, rx: float, ry: float, panel: list[Point], count: int, rnd: random.Random, thick: float = 0.016) -> str:
    """Wedges that start at the panel's edge and end in a point around the subject: look here. One path, cut to the panel."""
    out = ""
    for i in range(count):
        a, half, start = (i + rnd.uniform(-0.35, 0.35)) * 2 * math.pi / count, rnd.uniform(0.55, 1.45) * thick, rnd.uniform(1, 1.5)
        wedge = [(cx + rx * start * math.cos(a), cy + ry * start * math.sin(a)), (cx + 1500 * math.cos(a - half), cy + 1500 * math.sin(a - half)), (cx + 1500 * math.cos(a + half), cy + 1500 * math.sin(a + half))]
        cut = overlap(wedge, panel)
        out += polygon(cut) if len(cut) > 2 and area(cut) > 6 else ""
    return out


def _wide(text: str, size: float) -> float:
    return sum(1.0 if ord(c) > 0x2E80 else 0.6 for c in text) * size


def _splits(count: int, rows: int) -> list[tuple[int, ...]]:
    if rows == 1:
        return [(count,)]
    return [(first, *rest) for first in range(1, count - rows + 2) for rest in _splits(count - first, rows - 1)]


def panel_strip(values: list[float], cuts: list[bool], box: tuple[float, float, float, float], gap: float, need: list[float], rows: list[int] | None = None) -> list[list[Point]]:
    """Corners of one panel per value, read left to right and then down. Every area is the same multiple of its value:
    a row is as tall as its sum asks for, and a slanted gutter leans around its middle, which moves no area.

    ``need`` is the narrowest each panel may be. One row is tried first, then two, then three."""
    x, y, w, h = box
    options = [tuple(rows)] if rows else [split for n in range(1, min(3, len(values)) + 1) for split in _splits(len(values), n)]
    best: tuple[float, list[list[Point]]] | None = None
    narrow = 0.0
    used = 0
    for split in options:
        if best and len(split) > used:
            break
        starts = [sum(split[:i]) for i in range(len(split))]
        if any(cuts[i] for i in starts):
            continue
        weight = [sum(values[a:a + n]) / (w - gap * (n - 1)) for a, n in zip(starts, split)]
        unit = (h - gap * (len(split) - 1)) / sum(weight)
        top, out, slack = y, [], 9e9
        for start, n, share in zip(starts, split, weight):
            tall = unit * share
            widths = [values[i] * unit / tall for i in range(start, start + n)]
            left = x
            lean = [min(34.0, tall * 0.1, widths[j] * 0.22, widths[j - 1] * 0.22) if j and cuts[start + j] else 0.0 for j in range(n)] + [0.0]
            for j, wide in enumerate(widths):
                a, b = lean[j], lean[j + 1]
                out.append([(left + a, top), (left + wide + b, top), (left + wide - b, top + tall), (left - a, top + tall)])
                slack = min(slack, wide - a - b - need[start + j], (tall - 110) * 2)
                left += wide + gap
            top += tall + gap
        narrow = max(narrow, min(p[1][0] - p[0][0] for p in out))
        if slack >= 0 and (best is None or slack > best[0]):
            best, used = (slack, out), len(split)
    if best is None:
        raise TextureError(f"最窄的格子只有 {narrow:.0f}px，放不下字和画面：加大 box、把相邻的小格合并，或去掉这一格的 scene，把画面放到格外")
    return best[1]


def draw_panels(s: Sheet) -> None:
    """A row of comic panels whose areas are the values. When the smallest would be too narrow, the row breaks into two or three."""
    from chart_kit import contrast  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 8 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–8 格")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每一格的 value 要是大于 0 的数字：格子的面积就是它")
    names, unit = [str(i.get("name") or "") for i in items], str(s.raw.get("unit") or "")
    focus = str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    cuts = [bool(i.get("cut")) for i in items]
    if cuts[0]:
        raise TextureError("cut 让这一格左边的格线斜切，第一格左边没有格线")
    rows = s.raw.get("rows")
    if rows is not None and (not isinstance(rows, list) or not all(_whole(n, 1, 8) for n in rows) or sum(rows) != len(items)):
        raise TextureError("rows 是每一行放几格，例如 [2, 2]，加起来要等于格数")
    if rows and any(cuts[sum(rows[:i])] for i in range(len(rows))):
        raise TextureError("斜切的格线要在同一行的两格之间；这一格排在了行首")
    for item in items:
        if item.get("scene") is not None and item["scene"] not in PROPS:
            raise TextureError(f"scene 要是 {'、'.join(PROPS)} 之一；别的画面自己画在格子里")
        if not _whole(item.get("count", 1), 1, 40):
            raise TextureError("count 是这一格里画几个，要是 1–40 的整数")
    gap, big, small = s.number("gap", 14, 8, 60), s.number("size", 40, 28, 72), s.number("name_size", 26, 20, 40)
    labels = [str(i["label"]) if i.get("label") is not None else f"{v:g}{' ' + unit if unit else ''}" for i, v in zip(items, values)]
    need = [max(s.number("min_width", 130, 60, 400), _wide(label, big) + 44, _wide(name, small) + 44) for label, name in zip(labels, names)]
    panels = panel_strip([float(v) for v in values], cuts, s.box, gap, need, rows)
    ink, paper, hot = s.theme.text, s.theme.bg, s.accent
    looks = ["hot" if focus and name == focus else "dark" if item.get("dark") else "plain" for item, name in zip(items, names)]
    for look, fill in (("plain", paper), ("dark", ink), ("hot", hot)):
        if frames := "".join(polygon(p) for p, own in zip(panels, looks) if own == look):
            put(s, [(frames, fill, ink, FRAME)])
    texts = []
    for panel, item, name, label, look in zip(panels, items, names, labels, looks):
        left, right = max(panel[0][0], panel[3][0]) + 22, min(panel[1][0], panel[2][0]) - 22
        top, bottom = panel[0][1], panel[2][1]
        words = ink if look == "plain" else paper if look == "dark" or contrast(paper, hot) >= contrast(ink, hot) else ink
        texts += [(left, top + 16 + big * 0.9, label, big, words, 900)] + ([(left, top + 24 + big * 0.9 + small * 1.25, name, small, words, 700)] if name else [])
        if item.get("scene"):
            taken = max(_wide(label, big), _wide(name, small)) + 40
            under, beside = (left, top + 44 + big * 0.9 + small * 1.25, right, bottom - 22), (left + taken, top + 26, right, bottom - 22)
            count, wide = item.get("count", 1), PROPS[item["scene"]]

            def fit(region: tuple[float, float, float, float]) -> tuple[float, int]:
                a, b, c, d = region
                return max(((min((c - a) / columns / wide / 1.14, (d - b) / math.ceil(count / columns) / 1.16), columns) for columns in range(1, count + 1)), default=(0.0, 1))

            (tall, columns), region = max(((fit(r), r) for r in (under, beside)), key=lambda q: q[0][0])
            if tall < 34:
                raise TextureError(f"「{name}」这一格放不下画面：加大 box，减少 count，或去掉 scene，把画面放到格外")
            tall = min(tall, 230.0)
            a, b, c, d = region
            deep, layers = math.ceil(count / columns), []
            stepx, stepy = min((c - a) / columns, tall * wide * 1.5), min((d - b) / deep, tall * 1.3)
            for i in range(count):
                cx = (a + c) / 2 + (i % columns - (columns - 1) / 2) * stepx
                edge = min(panel[1][0], panel[2][0]) - FRAME / 2 if item["scene"] == "grip" else None
                foot = (b + d) / 2 + (i // columns - (deep - 1) / 2) * stepy + tall / 2
                layers.append(prop(item["scene"], cx - (0.17 * tall if item["scene"] == "point" else 0.12 * tall if item["scene"] == "grip" else 0), foot, tall, *((paper, ink) if look == "dark" else (ink, paper)), edge=edge))
            put(s, [("".join(one[k][0] for one in layers), *layers[0][k][1:]) for k in range(len(layers[0]))])
    for tx, ty, text, letters, color, weight in texts:
        s.text(tx, ty, text, letters, color, weight)


def draw_burst(s: Sheet) -> None:
    """One subject that breaks out of the top of its panel, with speed lines that end around it."""
    x, y, w, h = s.box
    subject = str(s.raw.get("subject") or "cup")
    if subject not in PROPS:
        raise TextureError(f"subject 要是 {'、'.join(PROPS)} 之一")
    out, slant, at = s.number("out", 0.12, 0.05, 0.5), s.number("slant", 0, 0, 240), s.number("at", 0.5, 0.15, 0.85)
    count, room = s.number("lines", 72, 0, 160), 26.0
    fills = {"accent": s.accent, "bg": s.theme.bg, "ink": s.theme.text}
    fill = str(s.raw.get("fill") or "accent")
    if fill not in fills:
        raise TextureError(f"fill 要是 {'、'.join(fills)} 之一")
    tall = h - room - FRAME
    if (wide := tall * PROPS[subject]) + slant > w - 40:
        raise TextureError(f"box 太窄，放不下 {tall:.0f}px 高的主体；加宽到 {math.ceil(wide + slant + 40)} 以上")
    top = y + FRAME / 2 + tall * out
    a, b, d = x + FRAME / 2, x + w - FRAME / 2, y + h - FRAME / 2
    panel = [(a + slant, top), (b, top), (b, d), (a, d)]
    cx, base = min(max(x + slant / 2 + (w - slant / 2) * at, a + slant + wide / 2), b - wide / 2), y + h - room
    put(s, [(polygon(panel), fills[fill], s.theme.text, FRAME)])
    ink, paper = s.theme.text, s.theme.bg
    if count:
        lines = speed_lines(cx, base - tall / 2, wide * 0.52, tall * 0.44, panel, round(count), s.rnd, 0.02)
        s.fill(lines, paper if fill == "ink" else ink)
    if subject == "point":
        cx -= tall * 0.16
    put(s, prop(subject, cx, base, tall, ink, paper, s.accent if fill != "accent" and subject in ("envelope", "button", "person") else "", b - 3 if subject == "grip" else None, 0.0))


# ---------------------------------------------------------------- needlework: one cross is one, a hole is mended by its area


def spline(*points: Point, steps: int = 24) -> list[Point]:
    """A smooth line through the points, as short straight pieces."""
    around = [points[0], *points, points[-1]]
    out: list[Point] = []
    for a, b, c, d in zip(around, around[1:], around[2:], around[3:]):
        for i in range(steps):
            t = i / steps
            out.append(tuple(0.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t**3) for m in (0, 1)))
    return [*out, points[-1]]


def crosses(points: Iterable[Point], cell: float, rnd: random.Random, reach: float = 0.33) -> str:
    """One cross for each point: two strokes that never lie quite the same."""
    out, k = "", cell * reach

    def end(x: float, y: float) -> str:
        return f"{_n(x + rnd.uniform(-0.04, 0.04) * cell)} {_n(y + rnd.uniform(-0.04, 0.04) * cell)}"

    for x, y in points:
        out += f"M{end(x - k, y + k)}L{end(x + k, y - k)}M{end(x - k, y - k)}L{end(x + k, y + k)}"
    return out


def running(points: list[Point], on: float = 24.0, off: float = 13.0) -> str:
    """Running stitch: the line comes up and goes down, one dash for one stitch."""
    out, gone, last = "", 0.0, None
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        while length > 1e-9:
            phase = gone % (on + off)
            step = min(length, (on if phase < on - 1e-6 else on + off) - phase)
            end = (a[0] + (b[0] - a[0]) * step / length, a[1] + (b[1] - a[1]) * step / length)
            if phase < on - 1e-6:
                out += f"L{_n(end[0])} {_n(end[1])}" if last == a else f"M{_n(a[0])} {_n(a[1])}L{_n(end[0])} {_n(end[1])}"
                last = end
            a, length, gone = end, length - step, gone + step
    return out


def needle(x: float, y: float, angle: float, length: float) -> str:
    """A sewing needle: the eye is at (x, y), the point lies ``length`` away in the direction of ``angle``."""
    a, k = math.radians(angle), min(1.6, max(0.6, length / 96))

    def at(points: Iterable[Point]) -> list[Point]:
        return [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in points]

    body = [(-11 * k, 0), (-8 * k, -5 * k), (0, -7 * k), (22 * k, -6.5 * k), (length * 0.6, -4 * k), (length, 0), (length * 0.6, 4 * k), (22 * k, 6.5 * k), (0, 7 * k), (-8 * k, 5 * k)]
    return polygon(at(body)) + polygon(at([(-4 * k, 0), (0, 3.4 * k), (18 * k, 3.2 * k), (22 * k, 0), (18 * k, -3.2 * k), (0, -3.4 * k)]))


def _within(shape: list[Point], x: float, y: float) -> bool:
    odd = False
    for (a, b), (c, d) in zip(shape, shape[1:] + shape[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            odd = not odd
    return odd


def knit(shape: list[Point], cell: float = 22.0, clear: Callable[[float, float], bool] = lambda x, y: False) -> str:
    """The V of plain knitting, wherever a whole stitch fits into the shape and ``clear`` does not keep it free."""
    left, right = min(p[0] for p in shape), max(p[0] for p in shape)
    y, bottom, out = min(p[1] for p in shape) + cell * 0.7, max(p[1] for p in shape), ""
    k, tall = cell * 0.36, cell * 0.42
    while y < bottom:
        x = left + cell * 0.7
        while x < right:
            if all(_within(shape, x + a, y + b) for a in (-k * 1.3, 0, k * 1.3) for b in (-tall * 1.3, 0, tall * 1.3)) and not clear(x, y):
                out += f"M{_n(x - k)} {_n(y - tall)}L{_n(x)} {_n(y + tall)}L{_n(x + k)} {_n(y - tall)}"
            x += cell
        y += cell * 1.05
    return out


def whip(x: float, y: float, w: float, h: float, reach: float = 9.0) -> str:
    """The short slanted stitches that hold the edge of a patch."""
    out, across, down = "", max(2, round(w / 19)), max(2, round(h / 19))
    for i in range(across):
        u = x + (i + 0.35) * w / across
        out += f"M{_n(u)} {_n(y + reach * 0.7)}L{_n(u + 5)} {_n(y - reach)}M{_n(u + 5)} {_n(y + h - reach * 0.7)}L{_n(u)} {_n(y + h + reach)}"
    for i in range(down):
        v = y + (i + 0.35) * h / down
        out += f"M{_n(x + reach * 0.7)} {_n(v + 5)}L{_n(x - reach)} {_n(v)}M{_n(x + w - reach * 0.7)} {_n(v)}L{_n(x + w + reach)} {_n(v + 5)}"
    return out


def sew(s: Any, d: str, color: str, width: float, cap: str = "round") -> None:
    if d:
        s.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{_n(width)}" stroke-linecap="{cap}" stroke-linejoin="round"/>')


def draw_patches(s: Sheet) -> None:
    """One patch per item, all with the same cross, so the taller patch is the larger number."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–6 块补丁")
    each, unit = s.raw.get("each", 1), str(s.raw.get("unit") or "")
    if not _whole(each, 1, 1_000_000):
        raise TextureError("each 是一针代表几个，要是正整数")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    counts: list[tuple[int, int]] = []
    for item in items:
        value, done = item.get("value"), item.get("done", item.get("value"))
        if not _whole(value, 1, 1_000_000_000) or not _whole(done, 0, value):
            raise TextureError("value 要是正整数；done 是已经缝好的，不能比 value 大")
        if value % each or done % each:
            raise TextureError(f"{value if value % each else done} 不能按每针 {each} 个分完；换一个能整除的 each，或先把数写成约数")
        counts.append((value // each, done // each))
    if (total := sum(c for c, _ in counts)) > 600:
        raise TextureError(f"一共 {total} 针，看不清也拖慢 PPT；让一针代表更多，each 至少写 {each * math.ceil(total / 600)}")
    big, small, note = s.number("size", 40, 26, 90), s.number("name_size", 26, 20, 40), 34.0 if each > 1 else 0.0
    labels = [str(i["label"]) if i.get("label") is not None else f"{i['value']:,}{' ' + unit if unit else ''}" for i in items]
    head, foot, gap = (big * 1.25 if any(labels) else 0) + 14, (small * 1.5 if any(names) else 0) + 14, 44.0
    fixed = s.raw.get("columns")
    if fixed is not None and not _whole(fixed, 1, 60):
        raise TextureError("columns 是每排几针，要是 1–60 的整数")

    def fit(columns: int) -> float:
        wide = sum(min(columns, c) + 1.1 for c, _ in counts)
        return min(46.0, (w - 24 - gap * (len(items) - 1)) / wide, (h - head - foot - note - 20) / (math.ceil(max(c for c, _ in counts) / columns) + 1.1))

    columns = fixed or max(range(1, 41), key=lambda n: (round(fit(n), 3), -abs(n - 8)))
    cell = fit(columns)
    slots = [max((min(columns, c) + 1.1) * cell, _wide(label, big), _wide(name, small)) for (c, _), label, name in zip(counts, labels, names)]
    if cell < 14 or sum(slots) + gap * (len(items) - 1) > w:
        raise TextureError(f"补丁放不下：每针只剩 {max(cell, 0):.0f}px（至少 14px）；加大 box，减少补丁，或让一针代表更多（each）")
    spare = (w - 24 - sum(slots)) / len(items)
    base, left = y + h - foot - note - 10, x + 12 + spare / 2
    sewn: dict[str, list[Point]] = {s.theme.text: [], s.accent: []}
    holes: list[tuple[float, float, float]] = []
    edges, cloth, words, threads = "", "", [], []
    for (count, done), slot, label, name in zip(counts, slots, labels, names):
        across, rows = min(columns, count), math.ceil(count / columns)
        wide, tall = (across + 1.1) * cell, (rows + 1.1) * cell
        px, top = left + (slot - wide) / 2, base - tall
        cloth += polygon([(px + s.rnd.uniform(-2, 2), top + s.rnd.uniform(-2, 2)), (px + wide + s.rnd.uniform(-2, 2), top), (px + wide, base + s.rnd.uniform(-2, 2)), (px, base)])
        edges += whip(px, top, wide, tall)
        spots = [(px + (0.55 + i % columns + 0.5) * cell, base - (0.55 + i // columns + 0.5) * cell) for i in range(count)]
        color = s.accent if focus and name == focus else s.theme.text
        sewn[color] += spots[:done]
        holes += [(a, b, max(1.8, cell * 0.09)) for a, b in spots[done:]]
        if 0 < done < count and cell * across > 70:
            a, b = spots[done - 1]
            room = px + wide - a > a - px
            tip = min(110.0, cell * across * 0.55)
            ex, ey = a + (cell if room else -cell) * 0.9, b - cell * 0.5
            threads.append((_trace([(a, b), (ex, ey)]), needle(ex, ey, -14 if room else 194, min(tip, (px + wide - ex if room else ex - px) - 6)), color))
        mid = left + slot / 2
        if label:
            words.append((mid, top - 14 - big * 0.18, label, big, s.accent if color == s.accent else s.theme.text, 900))
        if name:
            words.append((mid, base + 16 + small, name, small, s.theme.text, 400))
        left += slot + spare
    s.fill(cloth, s.surface or s.theme.bg)
    sew(s, edges, s.theme.text, 3)
    if holes:
        s.fill(dots(holes), s.theme.context)
    for color, points in sewn.items():
        sew(s, crosses(points, cell, s.rnd), color, cell * 0.2)
    for thread, steel, color in threads:
        sew(s, thread, color, 4)
        s.fill(steel, s.theme.text)
    for a, b, text, size, color, weight in words:
        s.text(a, b, text, size, color, weight, "middle")
    if each > 1:
        s.text(x, y + h - 8, f"一针代表 {each:,} {unit or '个'}", 20, s.theme.text)


def torn(box: tuple[float, float, float, float], rnd: random.Random, wobble: float = 0.035) -> list[Point]:
    """The outline of a worn hole: long, uneven, and never a circle."""
    x, y, w, h = box
    waves = [(n, rnd.uniform(0, 6.3), wobble * rnd.uniform(0.6, 1.0) / (n / 3)) for n in (3, 5, 8)]
    out = []
    for i in range(120):
        t = 2 * math.pi * i / 120
        k = 1 - 2 * wobble + sum(a * math.sin(n * t + p) for n, p, a in waves)
        c, q = math.cos(t), math.sin(t)
        out.append((x + w / 2 + w / 2 * k * math.copysign(abs(c) ** 0.72, c), y + h / 2 + h / 2 * k * math.copysign(abs(q) ** 0.72, q)))
    return out


def _side(shape: list[Point], at: float, left: bool) -> list[Point]:
    """What of the shape lies left (or right) of a vertical line."""
    out: list[Point] = []
    keep = (lambda p: p[0] <= at) if left else (lambda p: p[0] >= at)
    for a, b in zip(shape, shape[1:] + shape[:1]):
        if keep(a):
            out.append(a)
        if keep(a) != keep(b):
            out.append((at, a[1] + (b[1] - a[1]) * (at - a[0]) / (b[0] - a[0])))
    return out


def reached(shape: list[Point], share: float, left: bool) -> float:
    """Where the mending stands when exactly that share of the hole's area is done."""
    low, high = min(p[0] for p in shape), max(p[0] for p in shape)
    whole = abs(area(shape))
    for _ in range(50):
        at = (low + high) / 2
        part = _side(shape, at, left)
        more = (abs(area(part)) if len(part) > 2 else 0.0) < share * whole
        low, high = (at, high) if more is left else (low, at)
    return (low + high) / 2


def _span(shape: list[Point], x: float) -> Point | None:
    """Top and bottom of the shape on a vertical line."""
    ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(shape, shape[1:] + shape[:1]) if (a[0] > x) != (b[0] > x)]
    return (min(ys), max(ys)) if ys else None


def draw_darn(s: Sheet) -> None:
    """A hole in knitted cloth, mended from one side: circled, strung, woven. The woven area is the share."""
    x, y, w, h = s.box
    share, side = s.number("share", 0.5, 0, 1), str(s.raw.get("from") or "left")
    strung = s.number("strung", share, 0, 1)
    if strung < share:
        raise TextureError("strung 是搭好线的比例，不能比已经织满的 share 小：先搭线，才织得上去")
    if side not in ("left", "right"):
        raise TextureError("from 要是 left 或 right，是从哪一边开始补")
    if w < 360 or h < 180:
        raise TextureError("darn 要至少 360×180，再小就看不清经线和纬线了")
    left, ink, bg = side == "left", s.theme.text, s.theme.bg
    hole = torn((x + w * 0.07, y + h * 0.17, w * 0.86, h * 0.66), s.rnd)
    if s.raw.get("cloth") is not False:
        cloth = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        s.fill(polygon(cloth), ink)
        near = [(x + w / 2 + (a - x - w / 2) * (1 + 66 / w / 0.86), y + h / 2 + (b - y - h / 2) * (1 + 92 / h / 0.66)) for a, b in hole]
        sew(s, knit(cloth, 24, lambda a, b: _within(near, a, b)), _blend(ink, bg, 0.13), 4)
    s.fill(polygon(hole), bg)
    ring = [(x + w / 2 + (a - x - w / 2) * (1 + 36 / w / 0.86), y + h / 2 + (b - y - h / 2) * (1 + 48 / h / 0.66)) for a, b in hole]
    path = running([*ring, ring[0]], 22, 12)
    sew(s, path, bg, 11)
    sew(s, path, s.accent, 6)
    done, ready = reached(hole, share, left), reached(hole, strung, left)
    way = 1 if left else -1
    warp, frays = "", ""
    low, high = min(p[0] for p in hole), max(p[0] for p in hole)
    if strung > share:
        at = done + way * 16
        while (at < ready) if left else (at > ready):
            if (ends := _span(hole, at)) and ends[1] - ends[0] > 30:
                warp += f"M{_n(at)} {_n(ends[0] + 2)}L{_n(at)} {_n(ends[1] - 2)}"
            at += way * 18
    if 0 < share:
        patch = hole if share == 1 else _side(hole, done, left)
        s.fill(polygon(patch), s.accent)
        weft, row, turn = "", y + h * 0.17, 0
        while row < y + h * 0.83:
            at, line = low + 9.0, []
            while at < high:
                ends = _span(patch, at)
                if ends and ends[0] + 7 < row < ends[1] - 7:
                    line.append((at, row + (3.4 if (round((at - low) / 9) // 2 + turn) % 2 else -3.4)))
                elif len(line) > 1:
                    weft, line = weft + _trace(line), []
                at += 9
            weft += _trace(line) if len(line) > 1 else ""
            row, turn = row + 13, turn + 1
        sew(s, weft, _blend(s.accent, bg, 0.45), 3.4)
    sew(s, warp, s.accent, 5)
    for i in range(0, 120, 6):
        a, b = hole[i]
        if (a > ready + 14 if left else a < ready - 14) or share == strung == 0:
            pull, lean = s.rnd.uniform(0.1, 0.26), s.rnd.uniform(-0.5, 0.5)
            c, d = x + w / 2, y + h / 2
            size = min(h * 0.5, w * 0.5)
            r = math.hypot(c - a, d - b) or 1
            u, v = (c - a) / r, (d - b) / r
            tip = (a + size * pull * (u - v * lean), b + size * pull * (v + u * lean))
            bend = (a + size * pull * 0.55 * (u + v * lean * 0.6), b + size * pull * 0.55 * (v - u * lean * 0.6))
            frays += _trace(spline((a, b), bend, tip, steps=6))
    sew(s, frays, ink, 4)
    room = (high - ready if left else ready - low) - 60
    if s.raw.get("needle") is not False and 0 < share < 1 and room > 70:
        ex, ey, mid = ready + way * 44, y + h * 0.5, _span(hole, done - way * 4)
        start = (done, (mid[0] + mid[1]) / 2 + 26 if mid else ey)
        sew(s, _trace(spline(start, ((start[0] + ex) / 2, ey + 34), (ex, ey), steps=10)), s.accent, 4.5)
        s.fill(needle(ex, ey, -16 if left else 196, min(130.0, room)), ink)


def _blend(a: str, b: str, share: float) -> str:
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - share) + int(b[i:i + 2], 16) * share):02X}" for i in (1, 3, 5))


def _one_char(s: Sheet, default: str = "人") -> str:
    char = s.raw.get("char", default)
    if not isinstance(char, str) or len(char) != 1 or char.isspace():
        raise TextureError("char 要正好是一个字")
    return char


def _count_of(s: Sheet, value: Any, each: int, what: str) -> int:
    if not _whole(value, 1, 10_000_000):
        raise TextureError(f"{what} 的 value 要是正整数")
    if value % each:
        raise TextureError(f"{what} 的 {value} 除不尽 {each}：一个字代表几个（each）必须除得尽，不能取整")
    return value // each


def _each(s: Sheet) -> int:
    each = s.raw.get("each", 1)
    if not _whole(each, 1, 1_000_000):
        raise TextureError("each 是一个字代表几个，要是正整数")
    return each


def draw_glyph_count(s: Sheet) -> None:
    """Characters that are counted: one for one, or one for ``each``. They write a number, fill a shape or stand in piles."""
    import glyph_shapes as g  # noqa: PLC0415

    x, y, w, h = s.box
    char, each, unit = _one_char(s), _each(s), str(s.raw.get("unit") or "")
    plain, hot, small = s.color("ink"), s.accent, s.number("size", 24, 20, 40)
    if each > 1 and not unit:
        raise TextureError(f"一个字代表 {each} 个时要写 unit（例如“人”），图例里要说明")
    items = s.raw.get("items")
    if items is None:
        items = [{"value": s.raw.get("value"), "lit": s.raw.get("lit", 0)}]
    if not isinstance(items, list) or not 1 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–6 堆")
    counts = [_count_of(s, i.get("value"), each, str(i.get("name") or "画面")) for i in items]
    if sum(counts) > 2000:
        raise TextureError(f"一共要画 {sum(counts)} 个字，数不清也看不清：把 each 调大到至少 {math.ceil(sum(counts) * each / 2000)}，让一个字代表更多")
    lit = [i.get("lit", 0) for i in items]
    if any(not _whole(k, 0, n) for k, n in zip(lit, counts)):
        raise TextureError("lit 是其中变成重点色的字数，要是 0 到总字数之间的整数")
    legend = s.raw.get("legend", True)
    if legend:
        words = legend if isinstance(legend, str) else f"一个“{char}”＝{each} {unit}" if unit else f"一个“{char}”代表一个"
        s.text(x, y + h - 6, words, small, s.theme.text, 500)
        h -= small + 24
    shape = str(s.raw.get("shape") or "")
    arrange = str(s.raw.get("arrange") or "pile")
    try:
        if shape:
            if len(items) != 1 or s.raw.get("items") is not None:
                raise TextureError("shape 只排一个数：写 value，不写 items")
            along = shape.isdigit() and counts[0] <= 45 * len(shape)
            spots, size = (g.written if along else g.filled)(shape, counts[0], char, (x, y, w, h))
            if size < 7:
                raise TextureError(f"每个字只有 {size:.0f}px，看不出是字：把 each 调大，或把画面放大")
            piles = [spots]
        else:
            if arrange not in {"pile", "rows"}:
                raise TextureError("arrange 要是 pile（像“众”一样往上堆）或 rows（一排一排）")
            columns = s.raw.get("columns", 10)
            if arrange == "rows" and not _whole(columns, 1, 100):
                raise TextureError("columns 要是 1–100 的整数")
            rows = [g.pile_rows(n) if arrange == "pile" else g.block_rows(n, columns) for n in counts]
            named = small + 20 if any(i.get("name") for i in items) else 0
            told = small * 1.6 + 16 if any(i.get("label") for i in items) else 0
            wide, gap = g.ratio(char), s.number("gap", 40, 8, 200)
            cells = sum(max(r) for r in rows)
            size = min((w - gap * (len(items) - 1)) / cells / wide / 1.08, (h - named - told) / max(map(len, rows)) / 1.1)
            if size < 7:
                raise TextureError(f"每个字只有 {size:.0f}px，看不出是字：把 each 调大，或把画面放大")
            dx, dy, base = size * wide * 1.08, size * 1.1, y + h - named
            piles, at = [], x + (w - dx * cells - gap * (len(items) - 1)) / 2
            for item, r in zip(items, rows):
                piles.append(g.stacked(r, at, base, dx, dy, arrange == "pile"))
                middle = at + max(r) * dx / 2
                if item.get("name"):
                    s.text(middle, base + small + 10, str(item["name"]), small, s.theme.text, 500, "middle")
                if item.get("label"):
                    s.text(middle, base - len(r) * dy - 16, str(item["label"]), round(small * 1.6), s.theme.text, 900, "middle")
                at += max(r) * dx + gap
        for d in g.crowd(char, [p for spots, k in zip(piles, lit) for p in spots[k:]], size):
            s.fill(d, plain)
        for d in g.crowd(char, [p for spots, k in zip(piles, lit) for p in spots[:k]], size):
            s.fill(d, hot)
    except g.GlyphError as exc:
        raise TextureError(str(exc)) from exc


def draw_glyph_giant(s: Sheet) -> None:
    """One character larger than its box and cut by it; the title sits in the room its strokes leave free."""
    import glyph_shapes as g  # noqa: PLC0415

    x, y, w, h = s.box
    char, plain = _one_char(s), s.color("ink")
    at = s.raw.get("at", [0.5, 0.5])
    if not _numbers(at, 2) or not all(-1 <= v <= 2 for v in at):
        raise TextureError("at 是字的中心在画面里的位置，要是两个 -1 到 2 之间的数字")
    where = str(s.raw.get("room") or "blank")
    if where not in {"blank", "stroke"}:
        raise TextureError("room 要是 blank（标题放在笔画的空处）或 stroke（标题反白写在笔画上）")
    try:
        parts = g.strokes(char, 16)
        lit = s.raw.get("lit", [])
        if not isinstance(lit, list) or any(not _whole(i, 0, len(parts) - 1) for i in lit):
            raise TextureError(f"lit 是要变成重点色的笔画编号，“{char}”有 {len(parts)} 块，编号从 0 到 {len(parts) - 1}")
        high = s.number("scale", 1.5, 0.3, 4) * h
        wide = high * g.ratio(char)
        placed = g.place(parts, x + at[0] * w - wide / 2, y + at[1] * h - high / 2, high)
        for color, chosen in ((plain, [p for i, p in enumerate(placed) if i not in lit]), (s.accent, [placed[i] for i in lit])):
            for d in g.paths(g.crop(chosen, s.box)):
                s.fill(d, color)
        lines = s.raw.get("title") or []
        lines = [lines] if isinstance(lines, str) else lines
        if not isinstance(lines, list) or len(lines) > 4 or not all(isinstance(line, str) and line for line in lines):
            raise TextureError("title 要是一句话，或 1–4 行字")
        if not lines:
            return
        largest, smallest = s.number("size", 108, 40, 240), s.number("smallest", 56, 28, 240)
        room = g.Room(g.crop(placed, s.box), s.box, ink=where == "stroke")
        size = largest
        while size >= smallest:
            across, down = max(_wide(line, size) for line in lines) + size * 0.3, size * 1.2 * len(lines) + size * 0.1
            if across <= w and down <= h and (corner := room.seat(across, down)):
                break
            size -= 4
        else:
            most = room.largest()
            raise TextureError(f"“{char}”{'的空处' if where == 'blank' else '的笔画上'}放不下标题：最大一块是 {most[0]:.0f}×{most[1]:.0f}，标题在 {smallest:.0f}px 时要 {max(_wide(line, smallest) for line in lines) * 1.0 + smallest * 0.3:.0f}×{smallest * (1.2 * len(lines) + 0.1):.0f}。换一个笔画少的字、改 scale 或 at、多分一行，或缩短标题")
        ink = s.theme.text if where == "blank" else s.theme.bg
        for i, line in enumerate(lines):
            s.text(corner[0] + across / 2, corner[1] + size * (0.98 + 1.2 * i), line, size, ink, 900, "middle")
    except g.GlyphError as exc:
        raise TextureError(str(exc)) from exc


# ---------------------------------------------------------------- one thing, cut open (geometry in slice_shapes.py)


def _flesh(s: Sheet, color: str = "") -> tuple[tuple[str, str, str], str, str]:
    """Three tones of the body (dark, half, light), the ink for words on it and its shadow, taken from the style."""
    from chart_kit import _mix, contrast  # noqa: PLC0415

    t = s.theme
    family = (t.context_line, t.context, t.context_ramp[0])  # a style may bring its own three tones, dark to light
    own = not color and 3 <= contrast(family[0], t.bg) < contrast(family[1], t.bg) < contrast(family[2], t.bg)
    light = color or (family[2] if own else t.context)
    ink = max((t.text, t.bg, *t.context_ramp), key=lambda c: contrast(c, light))
    return family if own else (_mix(light, ink, 0.26), _mix(light, ink, 0.12), light), ink, t.rule


def _body(s: Sheet, box: tuple[float, float, float, float]) -> list[Point]:
    name, (x, y, w, h) = str(s.raw.get("body") or "pebble"), box
    if name not in slice_shapes.BODIES:
        raise TextureError(f"body 要是 {'、'.join(slice_shapes.BODIES)} 之一；别的物件用 slice_shapes.py 里的函数自己画")
    shape = slice_shapes.BODIES[name](x + w / 2, y + h / 2, w / 2, h / 2)
    left, right, top, bottom = min(p[0] for p in shape), max(p[0] for p in shape), min(p[1] for p in shape), max(p[1] for p in shape)
    return [(x + (a - left) / (right - left) * w, y + (b - top) / (bottom - top) * h) for a, b in shape]


def _settle(s: Sheet, room: list[Point], label: str, name: str, big: float, small: float, ink: str, least: float) -> None:
    """A number and its name, one above the other in the middle of a piece; the number shrinks until it fits."""
    cx, cy = slice_shapes.centre(room)
    size = big
    while True:
        tall = (size if label else 0) + (small * 1.45 if name else 0)
        top = cy - tall / 2
        spans = [slice_shapes.width_at(room, v, cx) for v in (top, cy, top + tall)]
        left, right = max(a for a, _ in spans), min(b for _, b in spans)
        if max(_wide(label, size), _wide(name, small)) + 28 <= right - left:
            break
        size -= 2
        if size < least or not label:
            raise TextureError(f"「{label or name}」放不进它那一块：缩短文字、加大 box，或把小的几块合并")
    middle = (left + right) / 2
    if label:
        s.text(middle, top + size * 0.86, label, size, ink, 900, "middle")
        s.parts[-1] = s.parts[-1].replace(quoteattr(s.theme.body_font), quoteattr(s.theme.number_font), 1)
    if name:
        s.text(middle, top + (size if label else 0) + small * 1.12, name, small, ink, 700, "middle")


def draw_core(s: Sheet) -> None:
    """One thing and what is inside it: the inside takes exactly ``share`` of the whole area."""
    x, y, w, h = s.box
    share, side = s.number("share", 0.5, 0.03, 0.8), str(s.raw.get("side") or "right")
    inner, rest = s.raw.get("inner") or {}, s.raw.get("rest") or {}
    if not isinstance(inner, dict) or not isinstance(rest, dict):
        raise TextureError("inner 和 rest 要写成 {name, label}")
    if side not in ("left", "right", "center"):
        raise TextureError("side 要是 left、right 或 center：里面那块靠哪一边")
    if side == "center" and rest:
        raise TextureError("里面那块在正中时，周围放不下 rest 的字：改 side，或把其余写进注脚")
    if w < 240 or h < 180:
        raise TextureError("box 太小：至少 240×180")
    drop = min(24.0, h * 0.04)
    body = _body(s, (x, y, w - drop / 2, h - drop))
    (dark, half, light), ink, shadow = _flesh(s)
    cx, cy = slice_shapes.centre(body)
    r = math.sqrt(share * area(body) / math.pi)
    lean = {"left": -1, "center": 0, "right": 1}[side]
    core: list[Point] = []
    round_, spare = slice_shapes.egg(0, 0, 1, 1, 0, 0), w * 0.46 * (1 - math.sqrt(share))
    for turn, shape in ((1, round_), (0.5, round_), (0, round_), (0.9, None), (0.5, None), (0, None)):  # a round one first, then the outline of the body itself
        about = (cx + lean * turn * (min(max(0.0, w * 0.44 - r), w * 0.2) if shape else spare), cy)
        try:
            core = slice_shapes.inside(body, slice_shapes.shift(shape, *about) if shape else slice_shapes.shift(body, about[0] - cx, 0), share, about)
            break
        except ValueError:
            continue
    if not core:
        raise TextureError(f"里面那块占 {share:.0%}，这个外形装不下：换 pebble 或 capsule，或改用 slices")
    deep = min(1.0, h / 640) * 0.42
    s.fill(polygon(slice_shapes.shift(body, drop / 2, drop)), shadow)
    for shape, color in zip(slice_shapes.tones(body, deep), (dark, half, light)):
        s.fill(polygon(shape), color)
    about = slice_shapes.centre(core)
    fall = min(1.0, r / 180)
    under = slice_shapes.common(slice_shapes.shift(core, 14 * fall, 26 * fall), body, (about[0] + 7 * fall, about[1] + 13 * fall))
    s.fill(polygon(under), dark)
    s.fill(polygon(core), s.accent)
    from chart_kit import _mix, contrast  # noqa: PLC0415

    s.fill(polygon(slice_shapes.glint(core, inset=0.86, thick=0.05)), _mix(s.accent, "#FFFFFF", 0.45))
    word = max((ink, s.theme.text, s.theme.bg), key=lambda c: contrast(c, s.accent))
    big, small = s.number("size", 130, 40, 260), s.number("name_size", 26, 20, 40)
    if inner:
        _settle(s, core, str(inner.get("label") or ""), str(inner.get("name") or ""), big, small, word, 34)
    if rest:
        edge = min(p[0] for p in core) if side == "right" else max(p[0] for p in core)
        left = slice_shapes.half(body, 0, edge - 24 if side == "right" else edge + 24, -1 if side == "right" else 1)
        if not left:
            raise TextureError("里面那块太大，旁边放不下 rest 的字：把其余写进注脚")
        _settle(s, left, str(rest.get("label") or ""), str(rest.get("name") or ""), min(50.0, big * 0.6), small, ink, 30)


def draw_slices(s: Sheet) -> None:
    """One thing cut into upright pieces that slide apart; the area of a piece is its value."""
    x, y, w, h = s.box
    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–6 段")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每段的 value 要是大于 0 的数字：这一段的面积就是它")
    if min(values) < 0.05 * sum(values):
        raise TextureError("有一段不到 5%，切出来放不下字：和相邻的合并，或改用条形图")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    gap, lift = s.number("gap", 14, 4, 60), s.number("lift", 26, 0, 90)
    big, small = s.number("size", 50, 28, 200), s.number("name_size", 26, 20, 40)
    wide, tall, drop = w - gap * (len(items) - 1), h - 2 * lift, min(18.0, h * 0.04)
    if wide < 300 or tall < 160:
        raise TextureError("box 太小：去掉缝和错开之后，至少 300×160")
    body = _body(s, (x, y + lift, wide - drop / 2, tall - drop))
    at = slice_shapes.cuts(body, values)
    layers = [slice_shapes.pieces(tone, at) for tone in slice_shapes.tones(body, min(1.0, h / 640) * 0.7)]
    plain, shadow = _flesh(s), s.theme.rule
    from chart_kit import _mix, contrast  # noqa: PLC0415

    for i, (item, name) in enumerate(zip(items, names)):
        dx, dy = i * gap, lift * (-1 if i % 2 == 0 else 1)
        (colors, ink, _), hot = plain, bool(focus) and name == focus
        if hot:
            ink = max((ink, s.theme.text, s.theme.bg), key=lambda c: contrast(c, s.accent))
            colors = (_mix(s.accent, ink, 0.24), _mix(s.accent, ink, 0.1), s.accent)
        face = slice_shapes.shift(layers[0][i], dx, dy)
        s.fill(polygon(slice_shapes.shift(face, drop / 2, drop)), shadow)
        for layer, color in zip(layers, colors):
            if layer[i]:
                s.fill(polygon(slice_shapes.shift(layer[i], dx, dy)), color)
        label = str(item["label"]) if item.get("label") is not None else f"{item['value']:g}"
        _settle(s, face, label, name, big * (1.5 if hot else 1), small, ink, 28)


# ---------------------------------------------------------------- one folded ribbon


def _ribbon_colors(s: Sheet) -> dict[str, tuple[str, str]]:
    """Front and back of the ribbon, and of the stretch in the accent. Every fold shows the other side."""
    from chart_kit import contrast  # noqa: PLC0415

    def turned(color: str, share: float) -> str:
        back = _blend(color, s.theme.text, share)
        return back if contrast(color, back) >= 1.2 else _blend(color, s.theme.bg, 0.4)

    return {"plain": (s.theme.context, turned(s.theme.context, 0.57)), "focus": (s.accent, turned(s.accent, 0.22))}


def _on_ribbon(s: Sheet, color: str) -> str:
    from chart_kit import contrast  # noqa: PLC0415

    return "#FFFFFF" if contrast("#FFFFFF", color) >= 4.5 else max((s.theme.text, s.theme.bg, "#FFFFFF"), key=lambda c: contrast(c, color))


def draw_ribbon_length(s: Sheet) -> None:
    """One ribbon from the first value to the last: the centre line of each stretch is as long as its value."""
    import ribbon_shapes  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 8 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–8 段")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每段的 value 要是大于 0 的数字")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    way = str(s.raw.get("way") or "fold")
    if way not in ("fold", "steps"):
        raise TextureError("way 要是 fold（来回折）或 steps（一级一级往前）")
    unit = str(s.raw.get("unit") or "")
    texts = [str(i["label"]) if "label" in i else f"{n} {v:g} {unit}".strip() if n else "" for i, n, v in zip(items, names, values)]
    size = s.number("size", 30, 20, 60)
    thick = s.number("thick", 0, 30, 400) if "thick" in s.raw else None
    scale = s.number("scale", 0, 1e-6, 1e6) if "scale" in s.raw else None
    try:
        _unit, _thick, laid = ribbon_shapes.lay(values, texts, s.box, size, lambda text, px: text_width(text, px, bold=True), thick, way == "steps", scale)
    except ribbon_shapes.RibbonError as error:
        raise TextureError(str(error)) from None
    colors = _ribbon_colors(s)
    for stretch in laid:
        marked = bool(focus) and names[stretch.item] == focus
        for piece in stretch.shapes:  # a marked stretch of one piece keeps the accent itself
            s.fill(polygon(piece.shape), colors["focus" if marked else "plain"][piece.side == "back" and not (marked and len(stretch.shapes) == 1)])
    for stretch in laid:
        if stretch.label:
            word = stretch.label
            color = _on_ribbon(s, colors["focus" if focus and names[stretch.item] == focus else "plain"][0]) if word.inside else s.theme.text
            s.text(word.x, word.y, word.text, size, color, 900, word.anchor)


def draw_ribbon_digits(s: Sheet) -> None:
    """A number of one to four digits, each folded out of ribbon. It is a picture: the number also has to stand on the page as words."""
    import ribbon_shapes  # noqa: PLC0415

    text = str(s.raw.get("text") or "")
    if not re.fullmatch(r"[0-9]{1,4}", text):
        raise TextureError("text 要是 1–4 位数字，单位和百分号用普通文字写在旁边")
    focus = s.raw.get("focus", 0)
    if isinstance(focus, bool) or not isinstance(focus, int) or not 0 <= focus <= len(text):
        raise TextureError(f"focus 是第几位数字用重点色，要是 0–{len(text)} 的整数，0 是都不用")
    x, y, w, h = s.box
    share = s.number("gap", 0.16, 0.05, 0.6)
    wide = min(w / (len(text) + share * (len(text) - 1)), h * 0.78)
    thick = s.number("thick", min(wide * 0.3, h * 0.2), 16, 260)
    left = x + (w - wide * (len(text) + share * (len(text) - 1))) / 2
    colors = _ribbon_colors(s)
    for i, char in enumerate(text):
        try:
            pieces = ribbon_shapes.digit(char, (left + i * wide * (1 + share), y, wide, h), thick)
        except ribbon_shapes.RibbonError as error:
            raise TextureError(str(error)) from None
        whole = i + 1 == focus and not any(p.side == "second" for p in pieces)  # without a strip of its own the whole digit takes the accent
        for piece in pieces:
            pair = colors["focus" if whole or (i + 1 == focus and piece.side == "second") else "plain"]
            s.fill(polygon(piece.shape), pair[piece.side == "back"])


# ---------------------------------------------------------------- one line, two sides


def _two_sides(s: Sheet) -> tuple[str, str]:
    """The dark side and the light side. A light side inside the page is paler than the page, or nobody sees where the whole ends."""
    x, y, w, h = s.box
    whole = x <= 0 and y <= 0 and w >= 1280 and h >= 720
    return s.theme.text, s.theme.bg if whole else s.surface or s.theme.bg


def _side_words(s: Sheet, room: tuple[float, float, float, float], raw: Any, color: str, which: str, big: float, small: float) -> None:
    from page_visuals import text_width  # noqa: PLC0415

    if raw is None:
        return
    if not isinstance(raw, dict):
        raise TextureError(f"{which} 要写成 {{name, label}}")
    label, name = str(raw.get("label") or ""), str(raw.get("name") or "")
    x, y, w, h = room
    tall = (big * 0.74 if label else 0) + (small * 1.5 if name else 0)
    wide = max(text_width(label, big, bold=True), text_width(name, small, bold=True))
    if wide > w - 48 or tall > h - 48:
        raise TextureError(f"{which} 那一侧放不下「{label or name}」：调小 size、把字写进注脚，或换一条交界线")
    cx, top = x + w / 2, y + (h - tall) / 2
    if label:
        s.text(cx, top + big * 0.74, label, big, color, 900, "middle")
    if name:
        s.text(cx, top + tall - small * 0.2, name, small, color, 700, "middle")


def draw_split(s: Sheet) -> None:
    """One area in two colours. The line between them is a picture, and the dark side covers exactly ``share``."""
    import figure_shapes  # noqa: PLC0415

    x, y, w, h = s.box
    if w < 320 or h < 200:
        raise TextureError("box 太小：至少 320×200")
    share, edge = s.number("share", 0.5, 0.0, 1.0), str(s.raw.get("edge") or "plain")
    try:
        cut_ = figure_shapes.divide(edge, s.box, share)
    except figure_shapes.FigureError as error:
        raise TextureError(str(error)) from None
    dark, light = _two_sides(s)
    s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), light)
    s.fill(polygon(cut_.dark), dark)
    if cut_.light:
        s.fill("".join(polygon(shape) for shape in cut_.light), light)
    big, small = s.number("size", 110, 28, 260), s.number("name_size", 28, 20, 48)
    _side_words(s, cut_.dark_room, s.raw.get("dark"), light, "dark", big, small)
    _side_words(s, cut_.light_room, s.raw.get("light"), dark, "light", big, small)


def draw_tide(s: Sheet) -> None:
    """How far the line has moved, period by period: every row is one whole, the dark part is its value."""
    import figure_shapes  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 2–6 期")
    total = s.number("total", 100, 1e-9, 1e12)
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v <= total for v in values):
        raise TextureError("每期的 value 要大于 0，且不超过 total")
    x, y, w, h = s.box
    tall, size = h / len(items), s.number("size", 44, 24, 96)
    if w < 480 or tall < size * 1.5:
        raise TextureError("box 太小：每期至少留出字号一倍半的高度，宽至少 480")
    try:
        rows = figure_shapes.tide([float(v) for v in values], total, s.box)
    except figure_shapes.FigureError as error:
        raise TextureError(str(error)) from None
    dark, light = _two_sides(s)
    s.fill(polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), light)
    s.fill("".join(polygon(row) for row in rows), dark)
    unit, rest = str(s.raw.get("unit") or ""), str(s.raw.get("rest") or "")
    for i, (item, value, row) in enumerate(zip(items, values, rows)):
        tip, base = max(p[0] for p in row), y + (i + 0.5) * tall + size * 0.36
        label = str(item["label"]) if item.get("label") is not None else f"{value:g}{unit}"
        words = f"{item.get('name') or ''}  {label}".strip()
        wide = text_width(words, size, bold=True)
        if wide <= tip - x - 64:
            s.text(x + 32, base, words, size, light, 900)
            free = tip + 28
        elif wide <= x + w - tip - 56:
            s.text(tip + 28, base, words, size, dark, 900)
            free = tip + 28 + wide + 40
        else:
            raise TextureError(f"第 {i + 1} 期的「{words}」两边都放不下：调小 size 或缩短名字")
        if i == 0 and rest and free + text_width(rest, 28, bold=True) <= x + w - 28:
            s.text(x + w - 28, base - size * 0.36 + 10, rest, 28, dark, 700, "end")


# ---------------------------------------------------------------- small things, long shadows


def _sun_text(s: Sheet, x: float, y: float, text: str, size: float, color: str, anchor: str = "start") -> None:
    """Big words take the display face of the style, which leans with the shadows; small ones stay upright and heavier."""
    big = size > 28
    s.parts.append(
        f'<text x="{_n(x)}" y="{_n(y)}" font-family={quoteattr(s.theme.number_font if big else s.theme.body_font)} font-size="{_n(size)}" '
        f'font-weight="{400 if big else 700}" fill="{color}" text-anchor="{anchor}">{escape(text)}</text>'
    )


def _sun_tones(s: Sheet) -> dict[str, str]:
    """The three flat tones of a small thing: its lit side, its far side and the lines on it."""
    light = s.surface or "#FFFFFF"
    line = _blend(s.theme.bg, s.theme.text, 0.35)
    return {"light": light, "side": _blend(light, line, 0.3), "line": line}


def _thing(s: Sheet, name: str, foot: Point, size: float) -> None:
    import shadow_shapes as sh  # noqa: PLC0415

    tones = _sun_tones(s)
    for tone, shape in sh.stand(name, foot, size):
        s.fill(sh.path(shape), tones[tone], ' fill-rule="evenodd"')


def _shade(s: Sheet, shape: list[list[Point]], color: str, mark: str = "") -> None:
    import shadow_shapes as sh  # noqa: PLC0415

    s.fill(sh.path(shape), color, ' fill-rule="evenodd"' + (f' data-sun="{mark}"' if mark else ""))


def _sun_items(s: Sheet, most: int) -> tuple[list[dict[str, Any]], list[float], str]:
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= most or not all(isinstance(i, dict) for i in items):
        raise TextureError(f"items 要有 1–{most} 项")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or v <= 0 for v in values):
        raise TextureError("每项的 value 要是大于 0 的数字")
    focus = str(s.raw.get("focus") or "")
    if focus and focus not in [str(i.get("name") or "") for i in items]:
        raise TextureError(f"focus「{focus}」不在 items 里")
    return items, values, focus


def draw_shadows(s: Sheet) -> None:
    """The same small thing several times; every shadow is as long as its value. A tower has one floor for ``each``."""
    import shadow_shapes as sh  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, values, focus = _sun_items(s, 6)
    form = str(s.raw.get("form") or "tower")
    if form not in ("tower", "post"):
        raise TextureError("form 要是 tower（一层是一个 each）或 post（一整条）")
    unit, size, each = str(s.raw.get("unit") or ""), s.number("size", 32, 20, 72), s.number("each", 1, 1e-6, 1e9)
    lean = s.number("lean", sh.LEAN, 0.2, 0.8)
    x, y, w, h = s.box
    name_size = min(size, 34)
    things = [str(i.get("thing") or s.raw.get("thing") or "coins") for i in items]
    for thing in things:
        if thing not in sh.THINGS:
            raise TextureError(f"没有叫「{thing}」的物件；可用：{'、'.join(sh.THINGS)}")
    # flat things, and all things under a tower, stand in front of the foot so that they never cover a floor
    front = [form == "tower" or sh.height_of(thing) < 0.45 * sh.width_of(thing) for thing in things]
    deep = form == "tower" and any(sh.height_of(thing) >= 0.45 * sh.width_of(thing) for thing in things)
    floor_y = y + h - name_size * 2.05 - (48 if deep else 28)
    top = y + size * 1.5
    longest, count = max(values), len(items)
    if form == "tower" and longest / each > 24:
        raise TextureError("楼层超过 24 层就数不清了；把 each 调大")
    scale = s.number("scale", (floor_y - top) / longest, 1e-6, 1e6)
    if longest * scale > floor_y - top + 0.5:
        raise TextureError("最长的影子放不进 box；把 scale 调小")
    if min(values) * scale < 14:
        raise TextureError("最短的影子不到 14px，会被物件挡住；去掉它，或换普通条形图")
    push = max(v * scale * lean for v in values)
    column = min((w - push) / (count - 0.38), 340.0) if count > 1 else min(w - push, 340.0)
    wide = s.number("wide", min(column * 0.62, 170), 24, 320)
    if column < wide + 12:
        raise TextureError("影子会挤在一起；减少几项，或把 box 放宽")
    inks = {True: s.accent, False: s.theme.bg}
    feet = [(x + wide / 2 + n * column, floor_y) for n in range(count)]
    for item, value, foot in zip(items, values, feet):
        length = value * scale
        lit = bool(focus) and item.get("name") == focus
        if form == "tower":
            body, *panes = sh.tower(value / each, wide, each * scale)
            if lit:  # the light in the windows is the one accent
                _shade(s, sh.cast([sh.post(length - 8, wide - 8)[0]], (foot[0] + 4 * lean, foot[1] - 4), 1, lean), inks[True])
            _shade(s, sh.cast([body, *panes], foot, 1, lean), s.theme.text, sh.ray(foot, length, lean))
        else:
            _shade(s, sh.cast(sh.post(length, wide), foot, 1, lean), inks[True] if lit else s.theme.text, sh.ray(foot, length, lean))
    for foot, thing, before in zip(feet, things, front):
        scale_thing = min(wide * 0.86 / sh.width_of(thing), 62 / sh.height_of(thing))
        _thing(s, thing, (foot[0], foot[1] + (sh.height_of(thing) * scale_thing - 5 if before else 4)), scale_thing)
    for item, value, foot in zip(items, values, feet):
        label = str(item["label"]) if "label" in item else f"{value:g} {unit}".strip()
        middle = foot[0] + value * scale * lean + 5
        if label:
            half = text_width(label, size) / 2
            _sun_text(s, min(max(middle, x + half), x + w - half), foot[1] - value * scale - size * 0.42, label, size, s.theme.text, anchor="middle")
        if item.get("name"):
            _sun_text(s, foot[0], y + h - 14, str(item["name"]), name_size, s.theme.text, anchor="middle")


def draw_gnomon(s: Sheet) -> None:
    """One small thing and one shadow right across the page: a ruler for time or for shares, cut into its stretches."""
    import shadow_shapes as sh  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, values, focus = _sun_items(s, 6)
    x, y, w, h = s.box
    thing = str(s.raw.get("thing") or "pencil")
    if thing not in sh.THINGS:
        raise TextureError(f"没有叫「{thing}」的物件；可用：{'、'.join(sh.THINGS)}")
    end = str(s.raw.get("end") or (thing if thing in sh.ENDS else "flat"))
    size, unit = s.number("size", 32, 20, 72), str(s.raw.get("unit") or "")
    thick = s.number("thick", min(150.0, h * 0.42), 40, 320)
    notes = any(str(i.get("note") or "") for i in items)
    low = size * 1.5 if notes else 0.0
    foot_y = y + h - low - thick / 2 - (size * 1.5)
    big = s.number("thing_size", min((foot_y + thick * 0.43 - y) / sh.height_of(thing), 230 / sh.height_of(thing), 1.5 * thick / sh.width_of(thing)), 0.2, 8)
    if foot_y + thick * 0.43 - big * sh.height_of(thing) < y - 0.5:
        raise TextureError("物件比 box 还高；把 thing_size 调小")
    left = x + sh.width_of(thing) * big
    total = s.number("total", sum(values), sum(values) * 0.999999, 1e12)
    scale = (x + w - left) / total
    try:
        shapes = sh.band((left, foot_y), values, scale, thick, end)
    except sh.ShadowError as error:
        raise TextureError(str(error)) from None
    # what lies behind the thing itself is not part of any value
    _shade(s, [[(left - big * sh.width_of(thing) * 0.5, foot_y - thick * 0.43), (left + 1, foot_y - thick * 0.43), (left + 1, foot_y + thick * 0.43), (left - big * sh.width_of(thing) * 0.5, foot_y + thick * 0.43)]], s.theme.text)
    at = left
    from chart_kit import contrast  # noqa: PLC0415

    paper = _sun_tones(s)["light"]
    for n, (item, value, shape) in enumerate(zip(items, values, shapes)):
        lit = bool(focus) and item.get("name") == focus
        ink = s.accent if lit else s.theme.text
        stop = at + value * scale
        _shade(s, shape, ink, sh.ray((left, foot_y), sum(values) * scale, sh.FLAT) if n + 1 == len(items) else "")
        name = str(item["label"]) if "label" in item else " ".join(t for t in (str(item.get("name") or ""), f"{value:g} {unit}".strip()) if t)
        room = value * scale - (1.0 * thick if n + 1 == len(items) and end == "pencil" else 0) - 24
        start = at + 18
        if name and text_width(name, size) <= room and size <= thick * 0.6:
            _sun_text(s, start, foot_y + size * 0.36, name, size, max((s.theme.text, paper), key=lambda c: contrast(c, ink)))
        elif name:
            _sun_text(s, min(at + 4, x + w - text_width(name, size) - 2), foot_y + thick / 2 + size * 1.2, name, size, s.theme.text)
        if item.get("note"):
            _sun_text(s, at + 4, foot_y + thick / 2 + size * (2.5 if not (name and text_width(name, size) <= room) else 1.2), str(item["note"]), max(24, size * 0.8), s.theme.text)
        at = stop
    if total > sum(values) * 1.000001:
        s.fill(f"M{_n(x + w - 5)} {_n(foot_y - thick / 2)}h5v{_n(thick)}h-5Z", s.theme.text)
        goal = str(s.raw.get("goal") or "")
        if goal:
            _sun_text(s, x + w, foot_y - thick / 2 - size * 0.5, goal, size, s.theme.text, anchor="end")
    _thing(s, thing, (x + sh.width_of(thing) * big / 2, foot_y + thick * 0.43), big)


def draw_shade(s: Sheet) -> None:
    """A small thing whose shadow is something else: what it will become, or what stands behind it. No value."""
    import shadow_shapes as sh  # noqa: PLC0415

    thing, other = str(s.raw.get("thing") or "seedling"), str(s.raw.get("shadow") or "tree")
    if thing not in sh.THINGS or other not in sh.SHADOWS:
        raise TextureError(f"thing 要是 {'、'.join(sh.THINGS)} 之一；shadow 要是 {'、'.join(sh.SHADOWS)} 之一")
    lean = s.number("lean", sh.LEAN, 0.2, 0.8)
    x, y, w, h = s.box
    shape = sh.outline(other)
    x0, y0, x1, y1 = sh.box_of(sh.cast(shape, (0, 0), 1, lean))
    small = s.number("small", 0.2, 0.08, 0.6)  # the thing's height as a part of the box
    size = min(w / (x1 - x0), (h - 8) / (y1 - y0))
    foot = (x + (w - (x1 - x0) * size) / 2 - x0 * size, y + h - 8 - y1 * size)
    _shade(s, sh.cast(shape, foot, size, lean), s.theme.text, sh.ray(foot, sh.box_of(shape)[3] * size, lean))
    _thing(s, thing, (foot[0], foot[1] + 4), small * h / max(sh.height_of(thing), 0.6 * sh.width_of(thing)))


# ---------------------------------------------------------------- words as big as their numbers


def _heavy_width(text: str) -> float:
    """Width at size 1 in the heaviest weight; its Latin letters run about a tenth wider than bold."""
    from page_visuals import text_width  # noqa: PLC0415

    return sum(text_width(c, 1, bold=True) * (1.1 if ord(c) < 0x2E80 else 1) for c in text)


def draw_size_words(s: Sheet) -> None:
    """2–6 words; the font size is the value. Live text only, nothing is drawn."""
    import size_shapes  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not all(isinstance(i, dict) and str(i.get("name") or "").strip() for i in items):
        raise TextureError("items 每项要有 name（要放大的词）和 value")
    names, values, focus = [str(i["name"]) for i in items], [i.get("value") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    unit, size = str(s.raw.get("unit") or ""), s.number("size", 36, 28, 72)
    try:
        size_shapes.check(values)
        notes = [str(i["label"]) if "label" in i else f"{v:g} {unit}".strip() for i, v in zip(items, values)]
        _scale, words = size_shapes.lay(
            values, names, notes, s.box, _heavy_width, way=str(s.raw.get("way") or "row"), note=size, gap=s.number("gap", 28, 0, 200),
            scale=s.number("scale", 0, 1e-6, 1e6) if "scale" in s.raw else None,
        )
    except size_shapes.SizeError as error:
        raise TextureError(str(error)) from None
    for placed in words:
        word = placed.word
        s.text(word.x, word.y, word.text, word.size, s.accent if focus and word.text == focus else s.theme.text, 900)
        if placed.note:
            s.text(placed.note.x, placed.note.y, placed.note.text, size, s.theme.text, 700)


def draw_word_wall(s: Sheet) -> None:
    """Rows of live text, each filling the same width, with an optional first word as tall as all of them."""
    import size_shapes  # noqa: PLC0415

    rows, lead, focus = s.raw.get("rows"), str(s.raw.get("lead") or ""), str(s.raw.get("focus") or "")
    if not isinstance(rows, list) or not all(isinstance(r, str) for r in rows):
        raise TextureError("rows 要是几行文字")
    if focus and focus not in (lead, *rows):
        raise TextureError(f"focus「{focus}」要正好是 lead 或某一行")
    try:
        words = size_shapes.wall(rows, s.box, _heavy_width, lead=lead, gap=s.number("gap", 16, 0, 80))
    except size_shapes.SizeError as error:
        raise TextureError(str(error)) from None
    for word in words:
        s.text(word.x, word.y, word.text, word.size, s.accent if focus and word.text == focus else s.theme.text, 900)


# ---------------------------------------------------------------- blocks on one large grid


def _grid_paper(s: Sheet) -> tuple[str, dict[str, str]]:
    """The page under the blocks (``on``) and the colours of the blocks: on a light page they are all in the dark ground colour."""
    from chart_kit import contrast  # noqa: PLC0415

    on = str(s.raw.get("on") or "dark")
    if on == "dark":
        missing = s.theme.rule if contrast(s.theme.rule, s.theme.context) >= 1.4 else _blend(s.theme.context, s.theme.bg, 0.6)
        return s.theme.bg, {"a": s.theme.context, "b": s.theme.text, "f": s.accent, "text": s.theme.text, "missing": missing}
    if on not in ("pink", "cream"):
        raise TextureError("on 是这一页的底色，要是 dark、pink 或 cream")
    paper = s.theme.context if on == "pink" else s.theme.text
    return paper, {"a": s.theme.bg, "b": s.theme.bg, "f": "", "text": s.theme.bg, "missing": s.theme.text if on == "pink" else s.theme.context}


def draw_tiles(s: Sheet) -> None:
    """Piles of cells, one cell for one share. The number of cells is the value: anything else is an error or stands in the legend."""
    import grid_shapes  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6 or not all(isinstance(i, dict) for i in items):
        raise TextureError("items 要有 1–6 堆")
    names, focus = [str(i.get("name") or "") for i in items], str(s.raw.get("focus") or "")
    if focus and focus not in names:
        raise TextureError(f"focus「{focus}」不在 items 里")
    per, about, unit = s.raw.get("per", 1), s.raw.get("about") is True, str(s.raw.get("unit") or "")
    _paper, colors = _grid_paper(s)
    if focus and not colors["f"]:
        raise TextureError("重点色不能直接放在粉底或奶白底上；这一页改用深底，或者去掉 focus")
    try:
        counts = [grid_shapes.cells_for(i.get("value"), per, about) for i in items]  # type: ignore[arg-type]
        wholes = [grid_shapes.cells_for(i["of"], per, about) if "of" in i else n for i, n in zip(items, counts)]
    except grid_shapes.GridError as error:
        raise TextureError(str(error)) from None
    if min(counts) < 1 or any(w < n for w, n in zip(wholes, counts)):
        raise TextureError("每堆至少一格，`of`（总数）不能比 value 小")
    size = s.number("size", 28, 20, 48)
    legend = f"一格 = {per:,g} {unit}".rstrip() + ("（四舍五入到整格）" if about else "") if s.raw.get("legend") is not False else ""
    if about and not legend:
        raise TextureError("用了 about 就要保留图例，写明四舍五入")
    x, y, w, h = s.box
    big = round(size * 1.8)
    head, below = big * 1.5, size * 1.8 + (size if legend else 0)
    room = h - head - below
    best = (0.0, 1)
    for wide in range(1, 21):  # the same width for every pile, so that the piles also compare by height
        rows = math.ceil(max(wholes) / wide)
        best = max(best, (min(room / rows, w / (wide * len(items) + 0.6 * (len(items) - 1)), 144.0), -wide))
    cell, wide = best[0], -best[1]
    if cell < 28:
        raise TextureError(f"格子只有 {max(cell, 0):.0f}px，太碎了；把 per 调大（现在一格 {per:g}），或者放大 box")
    labels = [str(i.get("label", f"{i['value']:,g}")) for i in items]
    pitch = cell * (wide + 0.6)
    if any(max(text_width(n, size, bold=True), text_width(v, big, bold=True)) > max(pitch if len(items) > 1 else w, cell * wide) - 12 for n, v in zip(names, labels)):
        raise TextureError("名字比一堆积木还宽；写短一点，或者把 size 调小")
    left = x + (w - pitch * len(items) + 0.6 * cell) / 2
    floor = y + h - below
    fills: dict[str, str] = {}
    for k, (name, value, count, whole) in enumerate(zip(names, labels, counts, wholes)):
        pile = grid_shapes.stack(whole, wide)
        top = floor - cell * math.ceil(whole / wide)
        for index, block in enumerate(pile):
            color = colors["missing"] if index >= count else colors["f" if focus and name == focus else "a"]
            fills[color] = fills.get(color, "") + grid_shapes.outline(block, left + k * pitch, top, cell, min(3.0, cell / 24))
        s.text(left + k * pitch, top - big * 0.4, value, big, colors["text"], 900)
        if name:
            s.text(left + k * pitch, floor + size * 1.4, name, size, colors["text"], 700)
    for color, d in fills.items():
        s.parts.insert(0, f'<path d="{d}" fill="{color}"/>')
    if legend:
        s.text(left, y + h - 4, legend, 20, colors["text"], 500)


def draw_assemble(s: Sheet) -> None:
    """A picture written cell by cell, or the same blocks taken apart. ``count`` has to be what is really there."""
    import grid_shapes  # noqa: PLC0415

    _paper, colors = _grid_paper(s)
    try:
        blocks = grid_shapes.read(s.raw.get("rows") or [], s.raw.get("marks"))
        if "count" in s.raw and s.raw["count"] != len(blocks):
            raise TextureError(f"画面里有 {len(blocks)} 块，count 写的是 {s.raw['count']}；画和数字要一致")
        if not colors["f"] and any(b.mark == "f" for b in blocks):
            raise TextureError("重点色不能直接放在粉底或奶白底上；这一页改用深底，或者把那一块改成 a")
        x, y, w, h = s.box
        cols, rows = grid_shapes.size(blocks)
        if s.raw.get("loose") is True:
            cols, rows = next(((c, r) for r in range(2, 40) for c in [max(2, round(r * w / h))] if (c * r + 1) // 2 >= len(blocks)), (cols, rows))
            blocks = grid_shapes.loosen(blocks, cols, rows)
        cell = min(w / cols, h / rows, 240.0)
        if cell < 28:
            raise TextureError(f"格子只有 {cell:.0f}px，太碎了；画面少用几格，或者放大 box")
        left, top = x + (w - cell * cols) / 2, y + (h - cell * rows) / 2
        for mark, d in grid_shapes.paths(blocks, left, top, cell, min(3.0, cell / 24)).items():
            s.fill(d, colors[mark])
        if s.raw.get("eye") is not None and s.raw.get("loose") is not True:
            spot = s.raw["eye"]
            home = next((b for b in blocks if isinstance(spot, list) and [b.col, b.row] == spot), None)
            if home is None:
                raise TextureError("eye 是眼睛所在的 [列, 行]，从 0 数起，那一格要有积木")
            dark, light = grid_shapes.eye(left + (home.col + 0.5) * cell, top + (home.row + 0.5) * cell, cell)
            block = colors[home.mark]
            s.fill(dark, s.theme.bg if block != s.theme.bg else s.theme.text)
            s.fill(light, block)
    except grid_shapes.GridError as error:
        raise TextureError(str(error)) from None


# ---------------------------------------------------------------- ground seen from the side


def _soil(s: Sheet, count: int) -> list[str]:
    """Colours from the light top layer to the dark bottom one."""
    ramp = s.theme.context_ramp
    steps = [ramp[1], s.theme.rule, ramp[0], ramp[2], _blend(ramp[2], s.theme.text, 0.5)]
    return {1: [steps[2]], 2: [steps[1], steps[3]], 3: [steps[1], steps[2], steps[3]]}.get(count, steps[:count])


def _soil_items(s: Sheet, most: int) -> tuple[list[dict[str, Any]], list[float], str]:
    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= most or not all(isinstance(i, dict) for i in items):
        raise TextureError(f"items 要有 1–{most} 项")
    values = [i.get("value") for i in items]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in values):
        raise TextureError("每一项的 value 要是大于 0 的数字")
    focus = str(s.raw.get("focus") or "")
    if focus and focus not in [str(i.get("name") or "") for i in items]:
        raise TextureError(f"focus「{focus}」不在 items 里")
    return items, [float(v) for v in values], focus  # type: ignore[arg-type]


def _soil_label(item: dict[str, Any], unit: str) -> str:
    return str(item["label"]) if "label" in item else f"{item['value']:,g} {unit}".strip()


def draw_layers(s: Sheet) -> None:
    """Layers of ground, the newest on top. The thickness, measured straight down, is the value; thin layers are named outside."""
    import layer_shapes as ls  # noqa: PLC0415
    from chart_kit import contrast  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, values, focus = _soil_items(s, 5)
    unit, size = str(s.raw.get("unit") or ""), s.number("size", 34, 24, 72)
    x, y, w, h = s.box
    drift = ls.SLOPE * w
    scale = s.number("scale", (h - drift) / sum(values), 1e-6, 1e6)
    if sum(values) * scale > h - drift + 0.5:
        raise TextureError("所有层加起来比 box 高；把 scale 调小")
    if min(values) * scale < 8:
        raise TextureError("最薄的一层不到 8px，看不出是一层；把它并进旁边那层，或换 shaft")
    names = [str(i.get("name") or "") for i in items]
    labels = [_soil_label(i, unit) for i in items]
    need = size * 1.35 + ls.SLOPE * w * 0.6
    outside = [v * scale < need for v in values]
    wide = w * 0.64 if any(outside) else w
    free = w - wide - 20
    last = -math.inf
    for (top, thick), name, label, out, color in zip(ls.stack(values, scale, y - ls.SLOPE * x), names, labels, outside, _soil(s, len(items))):
        value = thick / scale
        fill = s.accent if focus and name == focus else color
        s.fill(ls.path(ls.band(top, thick, x, x + wide)), fill, f' data-value="{value:g}" data-scale="{scale:g}"')
        ink = max((s.theme.text, s.surface), key=lambda c: contrast(c, fill))
        if out:
            line = ls.level(top + thick / 2, x + wide) + size * 0.35
            if line - last < size * 1.2:
                raise TextureError("相邻两层都太薄，名字会叠在一起；合并它们，或把 box 加高")
            if text_width(f"{label} {name}", size, bold=True) > free:
                raise TextureError(f"「{name}」写在外面放不下；写短一点，或把 size 调小")
            last = line
            s.text(x + wide + 20, line, f"{label} {name}".strip(), size, s.theme.text, 900)
        else:
            if text_width(name, size, bold=True) + text_width(label, size, bold=True) > wide - 96:
                raise TextureError(f"「{name}」比这一层还宽；写短一点，或把 size 调小")
            s.text(x + 28, ls.level(top + thick / 2, x + 28) + size * 0.4, label, size, ink, 900)
            s.text(x + wide - 28, ls.level(top + thick / 2, x + wide - 28) + size * 0.3, name, size, ink, 900, "end")


def draw_shaft(s: Sheet) -> None:
    """Wells dug from one ground line: the depth is the value, the ladder has one rung for ``each``, the bucket stands in the focus well."""
    import layer_shapes as ls  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, values, focus = _soil_items(s, 4)
    unit, size, each = str(s.raw.get("unit") or ""), s.number("size", 34, 24, 72), s.number("each", 1, 1e-6, 1e9)
    x, y, w, h = s.box
    ground = y + size * 1.5
    drift = ls.SLOPE * w
    room = h - size * 1.5 - drift - size * 1.9
    scale = s.number("scale", room / max(values), 1e-6, 1e6)
    if max(values) * scale > room + 0.5:
        raise TextureError("最深的井会伸出 box；把 scale 调小")
    if min(values) * scale < 12:
        raise TextureError("最浅的井不到 12px，看不出是井；去掉它，或换普通条形图")
    if any(abs(v / each - round(v / each)) > 1e-6 for v in values):
        raise TextureError(f"梯子一级是 {each:g}，有的数除不尽；换一个能除尽的 each")
    if each * scale < 9:
        raise TextureError(f"梯子一级只有 {each * scale:.0f}px，数不清；把 each 调大")
    column = w / len(items)
    wide = min(120.0, column * 0.5)
    left = ls.level(ground, 0) - ls.SLOPE * x
    s.fill(ls.path(ls.band(left, y + h - ground, x, x + w)[:2] + [(x + w, y + h), (x, y + h)]), s.theme.context)
    for n, (item, value) in enumerate(zip(items, values)):
        middle = x + column * (n + 0.5)
        a, b, deep = middle - wide / 2, middle + wide / 2, value * scale
        name, label = str(item.get("name") or ""), _soil_label(item, unit)
        if max(text_width(name, size, bold=True), text_width(label, size, bold=True)) > column - 16:
            raise TextureError(f"「{name}」比两口井的间距还宽；写短一点，或把 size 调小")
        s.fill(ls.path(ls.band(left, deep, a, b)), s.theme.text, f' data-value="{value:g}" data-scale="{scale:g}"')
        s.fill(ls.rungs(b - 42, ls.level(left, middle), each * scale, round(value / each), wide=30, bar=min(4.0, each * scale / 3)), s.surface)
        if focus and name == focus:
            foot, tall = ls.level(left, middle) + deep - 6, min(64.0, deep * 0.6)
            s.fill(ls.path([(a + 12, foot - tall), (b - 50, foot - tall), (b - 57, foot), (a + 19, foot)]), s.accent)
        s.text(middle, ls.level(left, middle) - size * 0.42, name, size, s.theme.text, 900, "middle")
        s.text(middle, ls.level(left, middle) + deep + size * 1.25, label, size, s.surface, 900, "middle")


# ---------------------------------------------------------------- hung from a beam


def _weights(items: Any, low: int, high: int, what: str) -> list[tuple[str, float]]:
    if not isinstance(items, list) or not low <= len(items) <= high:
        raise TextureError(f"{what} 要是 {low}–{high} 项，每项有 name 和大于 0 的 value")
    out = []
    for item in items:
        value = item.get("value") if isinstance(item, dict) else None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise TextureError(f"{what} 的每一项都要有大于 0 的 value；没有重量的东西挂不住")
        out.append((str(item.get("name") or ""), value))
    return out


def _weight_words(value: float, unit: str) -> str:
    words = _amount(value)
    return f"{words}{unit}" if unit in ("%", "°", "") else f"{words} {unit}"


def _hung(s: Sheet, x: float, y: float, r: float, name: str, words: str, size: float, hot: bool) -> bool:
    """A circle, with its words inside when they fit; tells whether they did."""
    from chart_kit import contrast  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    face = s.accent if hot else s.surface or s.theme.context
    s.parts.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="{_n(r)}" fill="{face}"/>')
    fits = [z for z in range(56, round(size) - 1, -2) if max(text_width(name, z, bold=True), text_width(words, z * 1.2, bold=True)) <= (1.64 if z == round(size) else 1.2) * r and r >= z * 1.7]
    if not fits:
        return False
    size = fits[0]
    ink = max((s.theme.text, s.surface or s.theme.bg), key=lambda c: contrast(c, face))
    s.text(x, y - size * 0.1, words, round(size * 1.2), ink, 900, "middle")
    s.text(x, y + size * 1.2, name, size, ink, 700, "middle")
    return True


def draw_mobile(s: Sheet) -> None:
    """Circles on one level beam: the area is the value and the beam is held at the centre of mass."""
    import hang_shapes as hs  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = _weights(s.raw.get("items"), 2, 5, "items")
    unit, size = str(s.raw.get("unit") or ""), s.number("size", 28, 28, 48)
    names = [name for name, _ in items]
    focus = s.raw.get("focus", max(items, key=lambda i: i[1])[0])
    if focus and focus not in names:
        raise TextureError(f"focus 要是 items 里的一个 name，或写空字符串；现在有 {'、'.join(names)}")
    x, y, w, h = s.box
    beam, heavy = y + 46, max(v for _, v in items)
    big = min(w / 2, (h - 46 - 34 - size * 1.7) / 2)
    while big >= 24:
        scale = big / math.sqrt(heavy)
        radii = [hs.radius(v, scale) for _, v in items]
        labels = [f"{name} {_weight_words(v, unit)}" for name, v in items]
        inside = [max(text_width(n, size, bold=True), text_width(_weight_words(v, unit), size * 1.2, bold=True)) <= 1.64 * r and r >= size * 1.7 for (n, v), r in zip(items, radii)]
        half = [r if fits else max(r, text_width(t, size, bold=True) * 0.56) for r, fits, t in zip(radii, inside, labels)]
        if 2 * sum(half) + 28 * (len(items) - 1) <= w:
            break
        big -= 4
    else:
        raise TextureError("mobile 放不下这几样东西；放宽 box，或少挂一样")
    air = (w - 2 * sum(half)) / (len(items) - 1)
    centres, left = [], x
    for k in half:
        centres.append(left + k)
        left += 2 * k + air
    at = hs.pivot([(cx, v) for cx, (_, v) in zip(centres, items)])
    line = [hs.rope(at, y + 4 if y > 4 else -8, beam, 7), hs.curve([(centres[0] - 22, beam), (centres[-1] + 22, beam)], 12)]
    tops = []
    for i, r in enumerate(radii):
        spare = h - 46 - 34 - size * 1.7 - 2 * r
        tops.append(beam + 34 + spare * (0 if r == max(radii) else 0.6 if i % 2 else 0.35))
        line.append(hs.rope(centres[i], beam, tops[i] + 4, 5))
    s.fill("".join(line), s.theme.text)
    s.parts.append(f'<circle cx="{_n(at)}" cy="{_n(beam)}" r="12" fill="{s.theme.text}"/>')
    for (name, value), cx, r, top, label in zip(items, centres, radii, tops, labels):
        if not _hung(s, cx, top + r, r, name, _weight_words(value, unit), size, name == focus):
            s.text(cx, top + 2 * r + size * 1.3, label, size, s.theme.text, 900 if name == focus else 700, "middle")


def draw_counterweight(s: Sheet) -> None:
    """Two sides of a beam held in the middle; it goes down on the heavier side, by the share of the difference."""
    import hang_shapes as hs  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    sides = s.raw.get("sides")
    if not isinstance(sides, list) or len(sides) != 2 or not all(isinstance(side, dict) for side in sides):
        raise TextureError("sides 要是左右两边，每边有 name 和 items")
    loads = [_weights(side.get("items"), 1, 4, "每一边的 items") for side in sides]
    unit, size, focus = str(s.raw.get("unit") or ""), s.number("size", 28, 28, 48), s.raw.get("focus", "")
    names = [name for side in loads for name, _ in side]
    if focus and focus not in names:
        raise TextureError(f"focus 要是 items 里的一个 name；现在有 {'、'.join(names)}")
    totals = [sum(v for _, v in side) for side in loads]
    x, y, w, h = s.box
    at, arm = (x + w / 2, y + 90), w * 0.23
    angle = hs.tilt([(-1, totals[0]), (1, totals[1])], 0)
    ends = [hs.along(at, -arm, angle), hs.along(at, arm, angle)]
    foot, gap = size * 2.6, 12
    scale = min(
        *((y + h - foot - end[1] - 30 - gap * (len(side) - 1)) / (2 * sum(math.sqrt(v) for _, v in side)) for end, side in zip(ends, loads)),
        (arm - 16) / max(math.sqrt(v) for side in loads for _, v in side),
    )
    if scale * math.sqrt(min(v for side in loads for _, v in side)) < 8:
        raise TextureError("counterweight 里最轻的一样小得看不清；加高 box，或把小的合并成一项")
    line, balls = [hs.rope(at[0], y + 4 if y > 4 else -8, at[1], 7), hs.curve([hs.along(at, -arm - 20, angle), hs.along(at, arm + 20, angle)], 13)], []
    for k, (end, side) in enumerate(zip(ends, loads)):
        top = end[1] + 30
        line.append(hs.rope(*end, top + 4, 5))
        for i, (name, value) in enumerate(side):
            r = hs.radius(value, scale)
            if i:
                line.append(hs.rope(end[0], top - gap - 2, top + 4, 5))
            balls.append((k, end[0], top + r, r, name, value))
            top += 2 * r + gap
    s.fill("".join(line), s.theme.text)
    s.parts.append(f'<circle cx="{_n(at[0])}" cy="{_n(at[1])}" r="13" fill="{s.theme.text}"/>')
    for k, cx, cy, r, name, value in balls:
        words = _weight_words(value, unit)
        if not _hung(s, cx, cy, r, name, words, size, name == focus):
            label = f"{name} {words}"
            edge = cx + (r + 16) * (1 if k else -1)
            if text_width(label, size, bold=True) * 1.1 > (x + w - edge if k else edge - x):
                raise TextureError(f"“{label}”写不进圆，旁边也放不下；放宽 box，或把名字写短")
            s.text(edge, cy + size * 0.36, label, size, s.theme.text, 700, "start" if k else "end")
    for k, side in enumerate(sides):
        s.text(ends[k][0], y + h - size * 0.5, f"{side.get('name') or ''} {_weight_words(totals[k], unit)}".strip(), round(size * 1.15), s.theme.text, 900, "middle")


# ---------------------------------------------------------------- cut across and pushed apart


SLIP_OBJECTS = ("clock", "parcel", "person", "truck", "shirt", "paper", "chair")


def _strip_label(item: Any, keys: tuple[str, ...], what: str) -> tuple[str, list[float]]:
    if not isinstance(item, dict) or any(isinstance(item.get(k), bool) or not isinstance(item.get(k), (int, float)) for k in keys):
        raise TextureError(f"{what} 的每一项要有 name 和数字 {'、'.join(keys)}")
    return str(item.get("name") or ""), [item[k] for k in keys]


def _slipped(s: Sheet, shapes: list, cuts: list[float], push: list[float], hot: int | None) -> None:
    """Paint in order, joining neighbours of one colour that do not cover each other."""
    import slip_shapes as ss  # noqa: PLC0415

    page = (s.box[0] + s.box[2], s.box[1] + s.box[3])
    runs: list[tuple[str, list]] = []
    light = s.surface or s.theme.bg
    for shape in shapes:
        for piece in ss.cut([shape], cuts, push, page=page):
            strip, role, points = piece
            color = light if role == "light" else s.theme.bg if role == "gap" else s.accent if strip == hot else s.theme.text
            left, top, right, bottom = ss.bounds([piece])
            home = None
            for run in reversed(runs):
                if run[0] == color:
                    home = run
                    break
                if any(b[0] < right and left < b[2] and b[1] < bottom and top < b[3] for b in (ss.bounds([p]) for p in run[1])):
                    break
            if home:
                home[1].append(piece)
            else:
                runs.append((color, [piece]))
    for color, pieces in runs:
        s.fill("".join(ss.outline([p], p[1]) for p in pieces), color)


def _slip_object(s: Sheet, tall: float, wide: float) -> tuple[list, float, float]:
    """The object as large as it fits, its width and its height."""
    import slip_shapes as ss  # noqa: PLC0415

    name = str(s.raw.get("object") or "parcel")
    if name not in SLIP_OBJECTS:
        raise TextureError(f"object 要是 {'、'.join(SLIP_OBJECTS)} 之一")
    shapes = ss.OBJECTS[name]()
    x0, y0, x1, y1 = ss.bounds(shapes)
    scale = min(tall / (min(y1, 720) - y0), max(wide, 1) / (x1 - x0))
    return ss.move(shapes, -x0 * scale, -y0 * scale, scale), (x1 - x0) * scale, scale * (min(y1, 720) - y0)


def _amount(value: float) -> str:
    return f"{value:,}" if isinstance(value, int) else f"{value:,.2f}".rstrip("0").rstrip(".")


def _slip_key(s: Sheet, step: float, unit: str) -> None:
    """How far one is, drawn at its true length."""
    from page_visuals import text_width  # noqa: PLC0415

    x, y, _, h = s.box
    one = next((k for k in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if k * step >= 12), 1000)
    words = str(s.raw.get("key") or "").replace("{}", f"{one:,}") or f"{one:,} {unit}推开".replace("  ", " ")
    s.text(x, y + h - 8, words, 22, s.theme.text, 500)
    left = x + text_width(words, 22) + 12
    s.fill(f"M{_n(left)} {_n(y + h - 20)}h{_n(one * step)}v8h{_n(-one * step)}Z", s.theme.text)


def draw_slip(s: Sheet) -> None:
    """One known thing, cut level; every strip is pushed as far as its value, the furthest one in the accent."""
    import slip_shapes as ss  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 条，从上到下，每条有 name 和 value")
    pairs = [_strip_label(item, ("value",), "items") for item in items]
    values, unit, size = [v[0] for _, v in pairs], str(s.raw.get("unit") or ""), s.number("size", 32, 28, 56)
    x, y, w, h = s.box
    labels = [f"{name} {_amount(v)} {unit}".strip() for (name, _), v in zip(pairs, values)]
    column = max(text_width(t, size, bold=True) for t in labels) + 36
    shapes, wide, tall = _slip_object(s, h - 44, (w - column) * 0.64)
    early, late = max(0.0, -min(values)), max(0.0, max(values))
    room = w - column - wide
    if room < 24 or tall / len(items) < size * 1.3:
        raise TextureError("画面放不下这件东西和推开的距离；放宽 box，或换一件窄一点的")
    try:
        step = ss.unit([early + late], room) if early + late else 0.0
        cuts = [y + tall * i / len(items) for i in range(len(items) + 1)]
        hot = max(range(len(values)), key=lambda i: abs(values[i])) if any(values) else None
        _slipped(s, ss.move(shapes, x + column + early * step, y), cuts, [v * step for v in values], hot)
    except ss.SlipError as error:
        raise TextureError(str(error)) from None
    for i, words in enumerate(labels):
        s.text(x, (cuts[i] + cuts[i + 1]) / 2 + size * 0.36, words, size, s.theme.text, 900 if i == hot else 700)
    if step:
        _slip_key(s, step, unit)


def draw_realign(s: Sheet) -> None:
    """The same thing twice, before and after, at one scale: what was pushed apart has come together."""
    import slip_shapes as ss  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, titles = s.raw.get("items"), s.raw.get("titles") or ["", ""]
    if not isinstance(items, list) or not 2 <= len(items) <= 6 or not isinstance(titles, list) or len(titles) != 2:
        raise TextureError("items 要是 2–6 条，每条有 name、before、after；titles 要是两个词")
    pairs = [_strip_label(item, ("before", "after"), "items") for item in items]
    if min(v for _, both in pairs for v in both) < 0:
        raise TextureError("realign 只画偏差多少，before 和 after 不能是负数")
    unit, size = str(s.raw.get("unit") or ""), s.number("size", 32, 28, 56)
    x, y, w, h = s.box
    column = max(text_width(f"{name} {_amount(v)} {unit}", size, bold=True) for name, both in pairs for v in both) + 28
    top = y + size * 1.7
    shapes, wide, tall = _slip_object(s, h - 44 - size * 1.7, (w - 2 * column) * 0.36)
    furthest = [max(both[k] for _, both in pairs) for k in (0, 1)]
    room = w - 2 * column - 2 * wide - 40
    if room < 24 or tall / len(items) < size * 1.3:
        raise TextureError("画面放不下两件东西；放宽 box，或换一件窄一点的")
    try:
        step = ss.unit([sum(furthest)], room) if sum(furthest) else 0.0
        cuts = [top + tall * i / len(items) for i in range(len(items) + 1)]
        for k, left in enumerate((x + column, x + w - wide - furthest[1] * step)):
            values = [both[k] for _, both in pairs]
            hot = max(range(len(values)), key=lambda i: values[i]) if k == 0 and any(values) else None
            _slipped(s, ss.move(shapes, left, top), cuts, [v * step for v in values], hot)
            s.text(left, y + size, str(titles[k]), size, s.theme.text, 900)
            for i, (name, _) in enumerate(pairs):
                s.text(left - 20, (cuts[i] + cuts[i + 1]) / 2 + size * 0.36, f"{name} {_amount(values[i])} {unit}".strip(), size, s.theme.text, 700, "end")
    except ss.SlipError as error:
        raise TextureError(str(error)) from None
    if step:
        _slip_key(s, step, unit)


# ---------------------------------------------------------------- one wide river


def _river_words(s: Sheet, fill: str) -> str:
    from chart_kit import contrast  # noqa: PLC0415

    return max((s.theme.bg, s.surface or s.theme.text, s.theme.text), key=lambda c: contrast(c, fill))


def _named(raw: Any, what: str) -> tuple[str, Any]:
    if not isinstance(raw, dict) or isinstance(raw.get("value"), bool) or not isinstance(raw.get("value"), (int, float)):
        raise TextureError(f"{what} 要写成 {{\"name\": …, \"value\": 数字}}")
    return str(raw.get("name") or ""), raw["value"]


def draw_stream(s: Sheet) -> None:
    """One river that winds through the box. Its width is the value; at every bend one item of ``lost`` runs straight out."""
    import stream_shapes as ss  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    lost = s.raw.get("lost")
    if not isinstance(lost, list):
        raise TextureError("lost 要是 1–5 项，每项有 name 和 value")
    leave = [_named(item, "lost 的每一项") for item in lost]
    rest_name, rest = _named(s.raw.get("rest"), "rest")
    _, total = _named({"value": s.raw.get("total")}, "total")
    unit, size = str(s.raw.get("unit") or ""), s.number("size", 32, 28, 72)
    x, y, w, h = s.box
    try:
        ss.check(total, [v for _, v in leave], rest)
        plan = lambda strip: ss.snake(total, [v for _, v in leave], s.box, s.number("bend", 24, 8, 120), strip)  # noqa: E731
        scale, parts, end = plan(0.0)
        words = lambda i: max(text_width(_amount(leave[i][1]) + unit, size, bold=True), text_width(leave[i][0], size, bold=True)) + 16  # noqa: E731
        if any(p.room[2] < words(p.item) or p.room[3] < size * 2.8 for p in parts if p.kind == "gone"):
            scale, parts, end = plan(size * 2.6)  # the shore needs room for words
    except ss.StreamError as error:
        raise TextureError(str(error)) from None
    s.fill("".join(p.d for p in parts if p.kind == "river"), s.theme.text, f' data-scale="{scale:.6g}"')
    s.fill("".join(p.d for p in parts if p.kind == "gone"), s.accent)
    on_river, on_gone = _river_words(s, s.theme.text), _river_words(s, s.accent)
    first = next(p for p in parts if p.kind == "river" and p.item == 0)
    head = [str(s.raw.get("name") or ""), f"{_amount(total)} {unit}".strip()]
    if max(text_width(t, size, bold=True) for t in head) > first.room[2] - 40:
        raise TextureError("源头的名字比河还宽；写短一点，或把 size 调小")
    for i, line in enumerate(t for t in head if t):
        s.text(first.room[0] + 24, first.room[1] + size * (1.6 + 1.3 * i), line, size, on_river, 900)
    for part in parts:
        if part.kind != "gone":
            continue
        name, value = leave[part.item]
        left, top, wide, tall = part.room
        low = top > y + h / 2
        inside = wide >= words(part.item) and tall >= size * 2.8
        base = y + h - size * 1.7 if low else y + size * 1.15
        for i, line in enumerate((f"{_amount(value)} {unit}".strip(), name)):
            if inside:
                s.text(left + wide / 2, base + i * size * 1.25, line, size, on_gone, 900, "middle")
            else:
                s.text(left + wide + 14, base + i * size * 1.25, line, size, s.theme.text, 900)
    left_bank, thick = end[1], rest * scale
    down = len(leave) % 2 == 1  # an odd number of bends leaves along the bottom, the words stand above it
    first_line = left_bank - size * 1.75 if down else left_bank + thick + size * 1.2
    for i, line in enumerate((f"{_amount(rest)} {unit}".strip(), rest_name)):
        s.text(x + w - 12, first_line + i * size * 1.25, line, size, s.theme.text, 900, "end")


def draw_confluence(s: Sheet) -> None:
    """Streams from the left turn down one after another and lie side by side; a ``focus`` stream takes the accent."""
    import stream_shapes as ss  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list):
        raise TextureError("items 要是 2–6 项，每项有 name 和 value")
    pairs = [_named(item, "items 的每一项") for item in items]
    unit, size, focus = str(s.raw.get("unit") or ""), s.number("size", 32, 28, 72), str(s.raw.get("focus") or "")
    if focus and focus not in [name for name, _ in pairs]:
        raise TextureError(f"focus「{focus}」不在 items 里")
    bend = s.number("bend", 24, 8, 120)
    shore = [2 * bend] * max(0, len(pairs) - 1)
    try:
        for _ in range(4):  # a narrow stream has its words on the shore below, which makes all of them a little narrower
            scale, parts = ss.join([v for _, v in pairs], s.box, bend, shore)
            wanted = [max(2 * bend, size * 1.5) if p.room[3] < size * 1.25 else 2 * bend for p in parts[:-1]]
            if wanted == shore:
                break
            shore = wanted
    except ss.StreamError as error:
        raise TextureError(str(error)) from None
    for kind in (False, True):
        shapes = "".join(p.d for p, (name, _) in zip(parts, pairs) if (bool(focus) and name == focus) == kind)
        if shapes:
            s.fill(shapes, s.accent if kind else s.theme.text, f' data-scale="{scale:.6g}"')
    for part, (name, value) in zip(parts, pairs):
        left, top, reach, wide = part.room
        words = f"{name} {_amount(value)} {unit}".strip()
        if text_width(words, size, bold=True) > reach - 64:
            raise TextureError(f"「{words}」比这股水还长；写短一点，或把 size 调小")
        inside = wide >= size * 1.25
        fill = s.accent if focus and name == focus else s.theme.text
        s.text(left + 56, top + wide / 2 + size * 0.36 if inside else top + wide + size * 1.1, words, size, _river_words(s, fill) if inside else s.theme.text, 900)


# ---------------------------------------------------------------- sheets of paper with light behind


def _paper_shadow(s: Sheet) -> str:
    name = str(s.raw.get("shadow") or "")
    if name and not re.fullmatch(r"[a-z][a-z0-9-]*", name):
        raise TextureError("shadow 要是页面里纸影的名字，例如 paper")
    return f' filter="url(#{name})"' if name else ""


def _mix(a: str, b: str, t: float) -> str:
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02X}" for i in (1, 3, 5))


def draw_doors(s: Sheet) -> None:
    """How many get further in: openings one inside the other, each as large as its number, light in the last."""
    import chart_kit  # noqa: PLC0415 - chart_kit draws bars with this module
    import paper_shapes as ps  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list):
        raise TextureError("items 要是 2–5 项，从外到里，每项有 name 和 value")
    pairs = [_strip_label(item, ("value",), "items") for item in items]
    names, values, unit = [n for n, _ in pairs], [v[0] for _, v in pairs], str(s.raw.get("unit") or "")
    x, y, w, h = s.box
    size, wide = s.number("size", 30, 24, 40), min(w, h * 1.1)
    try:
        doors = ps.nested(values, (x + (w - wide) / 2, y, wide, h))
        shapes = [ps.arch(*d) for d in doors]
    except ps.PaperError as error:
        raise TextureError(str(error)) from None
    surface, last, shadow = s.surface or s.theme.context, len(doors) - 1, _paper_shadow(s)
    cx, ground = doors[0][0], doors[0][1]
    steps = (surface, s.theme.rule, s.accent, _mix(s.accent, s.theme.text, 0.7))  # paper gets deeper with every door
    colors = [*({1: steps[2:3], 2: steps[1:3]}.get(last) or steps[:last]), ps.LIGHT]
    s.fill(shapes[-1], colors[-1])
    for i in range(last - 1, -1, -1):  # a ring of paper: its own opening outside, the next one cut out of it
        s.fill(shapes[i] + shapes[i + 1], colors[i], f' fill-rule="evenodd"{shadow}')
    for i in range(last):
        words, top, gap = f"{names[i]} {_amount(values[i])} {unit}".strip(), ground - doors[i][3], doors[i][3] - doors[i + 1][3]
        r, line = doors[i][2] / 2, top + gap * 0.56 + size * 0.36
        reach = r - (line - size * 0.86 - top)
        chord = 2 * math.sqrt(max(0.0, r * r - max(0.0, reach) ** 2))
        if gap < size * 1.35 or text_width(words, size, bold=True) > chord * 0.92:
            raise TextureError(f"“{names[i]}”这一道太窄，写不下字；放大 box、缩短名字，或改用条形图")
        s.text(cx, line, words, size, max((s.theme.text, s.theme.bg), key=lambda c: chart_kit.contrast(c, colors[i])), 700, "middle")
    big, inner = str(_amount(values[-1])), doors[-1]
    number = min(120.0, inner[2] * 0.62 / max(0.1, text_width(big, 1, bold=True)), inner[3] * 0.34)
    under = f"{names[-1]}"
    if number < 34 or text_width(under, size, bold=True) > inner[2] * 0.94:
        raise TextureError("最里面那道门太小，写不下数字；放大 box，或改用条形图")
    s.text(cx, ground - size * 2.25, big, number, s.theme.text, 900, "middle")
    s.text(cx, ground - size * 0.85, under, size, s.theme.text, 700, "middle")


def draw_litwindows(s: Sheet) -> None:
    """How many of the whole were kept: a house front with one window for each; the missed ones are dark and shut."""
    import paper_shapes as ps  # noqa: PLC0415

    count, dark = s.raw.get("count"), s.raw.get("dark", 0)
    where = s.raw.get("which")  # which windows are dark, counted from 1
    if isinstance(count, bool) or not isinstance(count, int) or isinstance(dark, bool) or not isinstance(dark, int) or not 0 <= dark <= count:
        raise TextureError("count 是一共几扇窗，dark 是暗着的几扇，都要是整数")
    if where is None:
        where = [int((i + 0.5) * count / dark) + 1 for i in range(dark)]
    if not isinstance(where, list) or len(set(where)) != dark or any(isinstance(i, bool) or not isinstance(i, int) or not 1 <= i <= count for i in where):
        raise TextureError("which 要写清暗着的是第几扇，个数和 dark 一样")
    x, y, w, h = s.box
    columns, roof, eave = int(s.number("columns", max(1, min(count, round(math.sqrt(count * 2.4)))), 1, 40)), h * 0.26, w * 0.07
    wall = (x + eave, y + roof - 8, w - 2 * eave, h - roof + 8)
    try:
        panes = ps.windows(count, columns, (wall[0] + 14, wall[1] + 22, wall[2] - 28, wall[3] - 40))
    except ps.PaperError as error:
        raise TextureError(str(error)) from None
    box = lambda a, b, c, d: ps.ring([(a, b), (a + c, b), (a + c, b + d), (a, b + d)])  # noqa: E731
    shut = set(where)
    lit = [p for i, p in enumerate(panes, 1) if i not in shut]
    s.fill(box(wall[0] + 6, wall[1] + 6, wall[2] - 12, wall[3] - 12), s.theme.text)
    if lit:
        s.fill("".join(box(a - 3, b - 3, c + 6, d + 6) for a, b, c, d in lit), ps.LIGHT)
    s.fill(ps.sheet(box(*wall), *(box(*p) for p in panes)), s.accent, f' fill-rule="evenodd"{_paper_shadow(s)}')
    if shut:  # a closed shutter: a bar across, so dark is not the only sign
        s.fill("".join(box(a, b + d * 0.44, c, d * 0.12) for i, (a, b, c, d) in enumerate(panes, 1) if i in shut), s.accent)
    s.fill(ps.ring([(x, y + roof), (x + w / 2, y), (x + w, y + roof)]), _mix(s.accent, s.theme.text, 0.6), _paper_shadow(s))


# ---------------------------------------------------------------- fine engraved lines


def _stroke(s: Sheet, d: str, color: str, width: float, extra: str = "") -> None:
    s.parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}"{extra}/>')


def draw_weave(s: Sheet) -> None:
    """A number that only grows: threads keep joining a band, so both its width and its density are the number."""
    import engrave_shapes as es  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 3 <= len(items) <= 24:
        raise TextureError("items 要是 3–24 项，按时间排，每项有 name 和 value")
    pairs = [_strip_label(item, ("value",), "items") for item in items]
    per, size, unit, last = s.number("per", 1, 0.001, 1e9), s.number("size", 32, 24, 48), str(s.raw.get("unit") or ""), len(pairs) - 1
    values, focus = [round(v[0] / per) for _, v in pairs], int(s.number("focus", 0, 0, 80))
    show = s.raw.get("show", sorted({0, last // 2, last}))
    if not isinstance(show, list) or not show or any(isinstance(i, bool) or not isinstance(i, int) or not 0 <= i <= last for i in show):
        raise TextureError("show 是要标出来的第几项，从 0 数起")
    x, y, w, h = s.box
    box = (x, y + size * 1.7, w, h - size * 3.6)
    if box[3] < 80:
        raise TextureError("box 太矮，织带至少要 80px 高，另外留出上下两行字")
    try:
        late, first = es.weave(values, box, focus)
    except es.EngraveError as error:
        raise TextureError(str(error)) from None
    _stroke(s, late, s.theme.text, 1.1)
    if first:
        _stroke(s, first, s.accent, 2.4)
    ends = -1e9
    for i in sorted(set(show)):
        left, top, bottom = es.weave_edge(values, box, i)
        words, name = f"{_amount(pairs[i][1][0])} {unit}".strip(), pairs[i][0]
        anchor = "start" if i == 0 else "end" if i == last else "middle"
        wide = max(text_width(words, size, bold=True), text_width(name, size * 0.8, bold=True))
        start = left - {"start": 0, "middle": wide / 2, "end": wide}[anchor]
        if start < ends + 12:
            raise TextureError(f"“{name}”和前一个标注挤在一起；show 少标几个")
        ends = start + wide
        if i:
            s.fill(es.ring([(left - 0.6, top - 8), (left + 0.6, top - 8), (left + 0.6, bottom + 8), (left - 0.6, bottom + 8)]), s.theme.text)
        s.text(left, top - size * 0.55, words, size, s.accent if i == 0 and focus else s.theme.text, 900, anchor)
        s.text(left, y + h - size * 0.3, name, size * 0.8, s.theme.text, 700, anchor)


def draw_stamps(s: Sheet) -> None:
    """How many of the whole came: one laced stamp for each, an open dashed ring for each that did not."""
    import engrave_shapes as es  # noqa: PLC0415

    count, missing, where = s.raw.get("count"), s.raw.get("missing", 0), s.raw.get("which")
    if isinstance(count, bool) or not isinstance(count, int) or not 2 <= count <= 120 or isinstance(missing, bool) or not isinstance(missing, int) or not 0 <= missing <= count:
        raise TextureError("count 是一共几个（2–120），missing 是缺了几个，都要是整数")
    if where is None:
        where = [int((i + 0.5) * count / missing) + 1 for i in range(missing)]
    if not isinstance(where, list) or len(set(where)) != missing or any(isinstance(i, bool) or not isinstance(i, int) or not 1 <= i <= count for i in where):
        raise TextureError("which 要写清缺的是第几个，个数和 missing 一样")
    x, y, w, h = s.box
    columns = int(s.number("columns", max(1, min(count, round(math.sqrt(count * w / h)))), 1, 40))
    rows = -(-count // columns)
    cell = min(w / columns, h / rows)
    r, left, top = cell * 0.38, x + (w - cell * columns) / 2, y + (h - cell * rows) / 2
    if r < 14:
        raise TextureError("每一枚太小，看不清花纹；放大 box，或改成一枚代表几个")
    lobes, strands, came, gone = 6 if r < 40 else 10, 4 if r < 40 else 8, "", ""
    for i in range(count):
        cx, cy = left + cell * (i % columns + 0.5), top + cell * (i // columns + 0.5)
        if i + 1 in where:
            gone += es.curve(lambda t, a=cx, b=cy: (a + r * 0.94 * math.cos(t), b + r * 0.94 * math.sin(t)), 0, 2 * math.pi, 8) + "Z"
        else:
            came += es.rosette(cx, cy, r * 0.62, r * 0.38, lobes, strands)
    if came:
        _stroke(s, came, s.theme.text, 1)
    if gone:
        _stroke(s, gone, s.accent, 2.4, ' stroke-dasharray="5 5"')


# ---------------------------------------------------------------- a star chart


def draw_galaxy(s: Sheet) -> None:
    """Things that arrive one after another: every star is one, every period owns the same width."""
    import sky_shapes as sk  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 24:
        raise TextureError("items 要是 2–24 项，按时间排，每项有 name 和 value")
    pairs = [_strip_label(item, ("value",), "items") for item in items]
    per, size, last = s.number("per", 1, 0.001, 1e9), s.number("size", 26, 24, 40), len(pairs) - 1
    counts = [round(v[0] / per) for _, v in pairs]
    show = s.raw.get("show", sorted({0, last // 2, last}))
    if not isinstance(show, list) or not show or any(isinstance(i, bool) or not isinstance(i, int) or not 0 <= i <= last for i in show):
        raise TextureError("show 是要写出名字的第几项，从 0 数起")
    x, y, w, h = s.box
    sky = (x, y, w, h - size * 2.4)
    if sky[3] < 180 or w < 400:
        raise TextureError("box 太小，星河至少要 400 宽、另留一行字后还有 180 高")
    total = sum(counts)
    try:
        points = sk.galaxy(counts, sky, int(s.number("seed", 4, 0, 9999)), 30 if total <= 120 else 22 if total <= 240 else 17)
    except sk.SkyError as error:
        raise TextureError(str(error)) from None
    dim, _ = sk.haze(sky, 500)
    s.fill(dim, s.theme.context, ' fill-opacity="0.6"')
    base, wide = y + h - size * 1.9, w / len(pairs)
    ticks = "".join(f"M{x + wide * i:.1f} {base:.1f}L{x + wide * i:.1f} {base + 10:.1f}" for i in range(len(pairs) + 1))
    _stroke(s, f"M{x:.1f} {base:.1f}L{x + w:.1f} {base:.1f}{ticks}", s.theme.rule, 1.2)
    sizes, first = (8.5, 10, 11, 13) if total <= 120 else (6, 7, 8.5) if total <= 240 else (5, 6, 7), str(s.raw.get("first") or "")
    s.fill("".join(sk.burst(a, b, s.rnd.choice(sizes)) for a, b in points[1 if first else 0:]), s.theme.text) if len(points) > bool(first) else None
    if first:
        a, b = points[0]
        s.fill(sk.burst(a, b, 18), s.accent)
        _stroke(s, sk.circle(a, b, 25), s.accent, 1.2)
        half = text_width(first, size, bold=True) / 2
        s.text(min(max(a, x + half), x + w - half), b - 25 - size * 0.55, first, size, s.accent, 700, "middle")
    ends = -1e9
    for i in sorted(set(show)):
        name, center = pairs[i][0], x + wide * (i + 0.5)
        half = text_width(name, size, bold=True) / 2
        center = min(max(center, x + half), x + w - half)
        if center - half < ends + 12:
            raise TextureError(f"“{name}”和前一个名字挤在一起；show 少写几个")
        ends = center + half
        s.text(center, y + h - size * 0.35, name, size, s.theme.text, 700, "middle")


def draw_constellation(s: Sheet) -> None:
    """Who is tied to whom: named stars where the author puts them, and only the lines that are true."""
    import sky_shapes as sk  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, links = s.raw.get("items"), s.raw.get("links")
    if not isinstance(items, list) or not 3 <= len(items) <= 16 or not all(isinstance(i, dict) and str(i.get("name") or "").strip() for i in items):
        raise TextureError("items 要是 3–16 项，每项有 name 和位置 at")
    names = [str(i["name"]).strip() for i in items]
    if len(set(names)) != len(names):
        raise TextureError("items 里有重名的星")
    if not isinstance(links, list) or not links or any(not isinstance(k, list) or len(k) != 2 or k[0] == k[1] or k[0] not in names or k[1] not in names for k in links):
        raise TextureError('links 是真有关系的两个名字，例如 [["老周", "小林"]]，名字要在 items 里')
    focus, size = s.raw.get("focus"), s.number("size", 26, 24, 40)
    if focus is not None and focus not in names:
        raise TextureError("focus 要是 items 里的一个名字")
    x, y, w, h = s.box
    degree = [sum(name in k for k in links) for name in names]
    if 0 in degree:
        raise TextureError(f"“{names[degree.index(0)]}”没有连着任何一颗星；去掉它，或写出它和谁有关系")
    points, reach = [], [30.0 if name == focus else 11.0 + 3 * min(d, 4) for name, d in zip(names, degree)]
    for item, name in zip(items, names):
        at = item.get("at")
        if not isinstance(at, list) or len(at) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in at):
            raise TextureError(f"“{name}”的 at 要是 [左右, 上下]，都在 0–1 之间")
        points.append((x + 46 + at[0] * (w - 92), y + 46 + at[1] * (h - 92 - size)))
    pairs = [(names.index(a), names.index(b)) for a, b in links]
    try:
        lines = sk.joined(points, pairs, [r * (1.3 if name == focus else 1) + 6 for r, name in zip(reach, names)])
    except sk.SkyError as error:
        raise TextureError(str(error)) from None
    boxes = []
    for (a, b), r, name in zip(points, reach, names):
        wide = text_width(name, size, bold=True)
        r *= 1.3 if name == focus else 1
        for left, top in ((a - wide / 2, b + r + 6), (a - wide / 2, b - r - 6 - size), (a + r + 8, b - size / 2), (a - r - 8 - wide, b - size / 2)):
            room = (left - 4, top - 2, left + wide + 4, top + size + 2)
            inside = x <= room[0] and room[2] <= x + w and y <= room[1] and room[3] <= y + h
            hit = any(room[0] < q[2] and q[0] < room[2] and room[1] < q[3] and q[1] < room[3] for q in boxes)
            star = any(room[0] < p[0] + t and p[0] - t < room[2] and room[1] < p[1] + t and p[1] - t < room[3] for p, t, n in zip(points, reach, names) if n != name)
            crossed = any(room[0] < u < room[2] and room[1] < v < room[3] for i, j in pairs for k in range(1, 40) for u, v in [(points[i][0] + (points[j][0] - points[i][0]) * k / 40, points[i][1] + (points[j][1] - points[i][1]) * k / 40)])
            if inside and not (hit or star or crossed):
                boxes.append(room)
                break
        else:
            raise TextureError(f"“{name}”旁边放不下名字；把它挪远一点，或放大 box")
    _stroke(s, lines, s.theme.text, 2)
    s.fill("".join(sk.burst(a, b, r) for (a, b), r, name in zip(points, reach, names) if name != focus), s.theme.text)
    for (a, b), r, name, room in zip(points, reach, names, boxes):
        if name == focus:
            s.fill(sk.burst(a, b, r), s.accent)
            _stroke(s, sk.circle(a, b, r * 1.3), s.accent, 1.2)
        s.text((room[0] + room[2]) / 2, room[1] + 2 + size * 0.88, name, size, s.accent if name == focus else s.theme.text, 700, "middle")


def draw_moons(s: Sheet) -> None:
    """A share, or a share that changes: the lit part of each moon covers exactly that percentage of it."""
    import sky_shapes as sk  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6:
        raise TextureError("items 要是 1–6 项，每项有 name 和 value（百分之几）")
    pairs, focus, size = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus"), s.number("size", 32, 24, 56)
    if any(not 1 <= v[0] <= 100 for _, v in pairs):
        raise TextureError("value 是亮着的百分之几，要在 1–100 之间")
    if focus is not None and focus not in [name for name, _ in pairs]:
        raise TextureError("focus 要是 items 里的一个名字")
    x, y, w, h = s.box
    wide, r = w / len(pairs), min(w / len(pairs) * 0.42, (h - size * 3.1) / 2) - 8
    if r < 34:
        raise TextureError("月亮太小，看不出亮了多少；放大 box 或减少项数")
    for i, (name, (value,)) in enumerate(pairs):
        cx, cy, color = x + wide * (i + 0.5), y + r + 8, s.accent if name == focus else s.theme.text
        words = f"{_amount(value)}%"
        if max(text_width(name, size * 0.8, bold=True), text_width(words, size, bold=True)) > wide - 12:
            raise TextureError(f"“{name}”太长，一格放不下")
        s.fill(sk.circle(cx, cy, r), s.surface or s.theme.context)
        s.fill(sk.moon(cx, cy, r, value / 100), color)
        if r >= 110:
            s.fill(sk.moon_marks(cx, cy, r, value / 100), s.theme.bg)
        _stroke(s, sk.circle(cx, cy, r + 7), color if name == focus else s.theme.rule, 1.2)
        s.text(cx, cy + r + 8 + size * 1.2, words, size, color, 900, "middle")
        s.text(cx, cy + r + 8 + size * 2.35, name, size * 0.8, s.theme.text, 700, "middle")


# ---------------------------------------------------------------- porcelain

_VASE = ((66, 58), (74, 56), (88, 48), (102, 46), (116, 58), (136, 92), (166, 140), (202, 167), (240, 177), (290, 173), (380, 148), (470, 119), (560, 99), (620, 95), (645, 99), (660, 105))


def _tones(s: Sheet) -> tuple[tuple[str, str, str], tuple[str, str, str]]:
    """The page's ink and its accent, each in three strengths."""
    import glaze_shapes as gz  # noqa: PLC0415

    def mix(color: str, share: float) -> str:
        pairs = ((int(color[i:i + 2], 16), int(gz.GLAZE[i:i + 2], 16)) for i in (1, 3, 5))
        return "#" + "".join(f"{round(a + (b - a) * share):02X}" for a, b in pairs)

    strong = lambda color: (color, mix(color, 0.34), mix(color, 0.70))  # noqa: E731
    return strong(s.theme.text), strong(s.accent)


def draw_vase(s: Sheet) -> None:
    """Parts that pile up on one thing: every band of pattern is as high as its value."""
    import glaze_shapes as gz  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 5:
        raise TextureError("items 要是 1–5 项，从瓶底往上排，每项有 name 和 value")
    pairs, focus, size, unit = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus"), s.number("size", 30, 24, 40), str(s.raw.get("unit") or "")
    if focus is not None and focus not in [name for name, _ in pairs]:
        raise TextureError("focus 要是 items 里的一个名字")
    x, y, w, h = s.box
    k = (h - 24) / 612
    labels = [f"{name}  {_amount(v[0])}{unit}" for name, v in pairs]
    side = max(text_width(text, size, bold=True) for text in labels) + 50
    if h < 300 or 360 * k + side > w:
        raise TextureError("box 放不下瓶子和名字：至少 300 高，宽度要留出名字")
    total = sum(v[0] for _, v in pairs)
    if min(v[0] for _, v in pairs) / total * 440 * k < 20:
        raise TextureError("最小的一圈太薄，画不出花纹；合并几项或放大 box")
    cx, top = x + 180 * k, y + 14 * k + 4 - 66 * k
    half = gz.profile([(top + a * k, b * k) for a, b in _VASE])
    ink, blue, red, length, base = gz.Ink(), *_tones(s), 471 * k, top + 620 * k
    gz.vessel(ink, cx, top + 66 * k, top + 660 * k, half)
    edges = [base]
    for i, (name, (value,)) in enumerate(pairs):
        high, tones = value / total * 440 * k, red if name == focus else blue
        at, room = gz.wrap(cx, half, edges[-1] - high / 2, length), high - 10 * k
        if i % 3 == 0 and high > 60 * k:
            gz.lotus(ink, at, length, room, 7, tones)
        elif i % 3 == 2:
            gz.waves(ink, at, length, room, max(12.0, 24 * k), tones)
        else:
            turns = 2 if room > 90 * k else 4 if room > 45 * k else 7
            gz.scroll(ink, at, length, max(20.0, room), turns, tones, start=length / turns / 4, line=max(1.2, 2.1 * k) if turns < 7 else 1.3)
        edges.append(edges[-1] - high)
    for i, edge in enumerate(edges):
        near = {name for name, _ in pairs[max(0, i - 1):i + 1]}
        ink.line(gz.wrap(cx, half, edge, length), [(length * j / 30, 0) for j in range(31)], max(1.2, 2.2 * k), (red if focus in near else blue)[0])
    gz.contour(ink, cx, top + 66 * k, top + 660 * k, half, blue, max(1.2, 2.2 * k))
    s.parts += ink.paths()
    right = cx + 180 * k + 30
    for i, text in enumerate(labels):
        middle, color = (edges[i] + edges[i + 1]) / 2, s.accent if pairs[i][0] == focus else s.theme.text
        if i and (edges[i - 1] + edges[i]) / 2 - middle < size * 1.15:
            raise TextureError(f"“{pairs[i][0]}”和下面那个名字挤在一起；放大 box 或合并几项")
        _stroke(s, f"M{cx + half(middle) + 10:.1f} {middle:.1f}L{right:.1f} {middle:.1f}", color, 1.4)
        s.text(right + 12, middle + size * 0.35, text, size, color, 700)


def draw_sea(s: Sheet) -> None:
    """How many there are: one wave is one, and the last ones may be marked."""
    import glaze_shapes as gz  # noqa: PLC0415

    count, last = s.raw.get("count"), s.raw.get("last", 0)
    if isinstance(count, bool) or not isinstance(count, int) or isinstance(last, bool) or not isinstance(last, int) or not 0 <= last <= count:
        raise TextureError("count 是一共几片（整数），last 是最后几片用重点色，不能比 count 多")
    try:
        points, r = gz.sea(count, s.box)
    except gz.GlazeError as error:
        raise TextureError(str(error)) from None
    if r < 11:
        raise TextureError("一片太小，看不清水纹；放大 box，或一片代表几个")
    ink, blue, red = gz.Ink(), *_tones(s)
    gz.draw_sea(ink, points, r, last, blue, red)
    s.parts += ink.paths()


def draw_bowl(s: Sheet) -> None:
    """Broken and mended: every staple is one repair."""
    import glaze_shapes as gz  # noqa: PLC0415

    staples = s.raw.get("staples", [])
    if not isinstance(staples, list) or len(staples) > 3 or any(isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 6 for n in staples):
        raise TextureError("staples 是每道裂缝上几枚钉，最多 3 道，每道 1–6 枚；没碎过就写 []")
    x, y, w, h = s.box
    k = min(w / 680, h / 432)
    if k < 0.4:
        raise TextureError("box 太小，碗至少要 272 宽、173 高")
    ink, blue, red = gz.Ink(), *_tones(s)
    gz.bowl(ink, x + w / 2, y + (h - 432 * k) / 2 + 52 * k, k, staples, blue, red[0], s.rnd)
    s.parts += ink.paths()


# ---------------------------------------------------------------- a house cut open


def _cut_house(s: Sheet, top: float) -> tuple[Any, tuple[float, float, float, float]]:
    """The empty shell on the page and the box that is left for its rooms; ``top`` is kept free for the chimney."""
    import house_shapes as hs  # noqa: PLC0415
    from chart_kit import contrast  # noqa: PLC0415

    x, y, w, h = s.box
    if w < 200 or h < 180:
        raise TextureError("box 太小，画不下一栋楼：至少 200 宽、180 高")
    wall = str(s.raw.get("wall") or ("cream" if contrast(s.theme.bg, hs.WALL) >= 3 else "ink"))
    if wall not in ("cream", "ink"):
        raise TextureError("wall 只有 cream（夜里）和 ink（白天）两种")
    inner = (x + 28, y + top, w - 56, h - top - 12)
    scene = hs.Scene()
    hs.shell(scene, inner, 12, hs.WALL if wall == "cream" else hs.INK, chimney=0.1 if top > 70 else -1)
    return scene, inner


def draw_rooms(s: Sheet) -> None:
    """Parts of one whole: every room is one part, as large as its value, with the thing itself inside."""
    import house_shapes as hs  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 8:
        raise TextureError("items 要是 2–8 项，从大到小排，每项有 name 和 value")
    pairs, focus, unit, size = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus"), str(s.raw.get("unit") or ""), s.number("size", 26, 24, 40)
    if focus is not None and focus not in [name for name, _ in pairs]:
        raise TextureError("focus 要是 items 里的一个名字")
    shape = s.raw.get("shape")
    if shape is not None and (not isinstance(shape, list) or any(isinstance(n, bool) or not isinstance(n, int) for n in shape)):
        raise TextureError("shape 是每层几间，例如 [1, 2, 2]")
    house, inner = _cut_house(s, 82)
    try:
        boxes = hs.plan([v[0] for _, v in pairs], inner, shape=shape)
        words, inside, marks, cool = [], hs.Scene(), [], 0
        for item, (name, (value,)), (x, y, w, h) in zip(items, pairs, boxes):
            text, pad = f"{_amount(value)}{unit}", min(24.0, max(12.0, w * 0.05))
            wide, tag, room, air = text_width(text, 1, bold=True), text_width(name, size, bold=True), w - 2 * pad, min(pad * 0.6, h * 0.08)
            top = min(120.0, max(size * 1.35, 0.32 * math.sqrt(w * h)))  # a larger room carries a larger number
            stacked = min(top, h * 0.52, h - 2 * air - 6 - size * 1.35, room / wide)
            single = min(top, h * 0.6, (room - tag - 14) / wide)  # low rooms: name next to the number
            low = stacked < size * 1.3 and single >= size
            lead = single if low else stacked
            if lead < size or tag > room:
                raise TextureError(f"“{name}”这间太小，写不下字；合并几项或放大 box")
            ground = hs.LIT if name == focus else hs.GROUNDS[cool % len(hs.GROUNDS)]
            cool += name != focus
            marks.append(f'<path data-value="{value}" d="{hs.path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])}" fill="{ground}"/>')
            base = y + h / 2 + lead * 0.36 if low else y + air + lead * 0.86
            words.append((x + pad, base, text, lead, 900))
            words.append((x + pad + lead * wide + 14, base, name, size, 700) if low else (x + pad + 1, base + size * 1.3, name, size, 700))
            taken, foot = (lead * wide + 14 + tag, base) if low else (max(lead * wide, tag), base + size * 1.3)
            scene = item.get("scene")
            if scene is None:
                continue
            if scene not in hs.SCENES:
                raise TextureError(f"没有“{scene}”这个场景；可选：{'、'.join(hs.SCENES)}")
            across, tall, _ = hs.SCENES[scene]
            k = max(min((room - taken - 14) / across, (h - 10) / tall), min(room / across, (y + h - foot - 12) / tall))
            if k >= 0.6:  # a scene smaller than this is a smudge; the room then only carries its number
                k = min(k, 1.7)
                hs.furnish(inside, scene, x + w - pad - across * k, y + h, k)
    except hs.HouseError as error:
        raise TextureError(str(error)) from None
    s.parts += [*house.paths(), *marks, *inside.paths()]
    for x, y, text, high, weight in words:
        s.text(x, y, text, high, hs.INK, weight)


def draw_households(s: Sheet) -> None:
    """How many of the whole: equal rooms, one for each, and the ones that count have their light on."""
    import house_shapes as hs  # noqa: PLC0415

    count, lit, which = s.raw.get("count"), s.raw.get("lit"), s.raw.get("which")
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, lit)) or not 0 <= lit <= count:
        raise TextureError("count 是一共几户，lit 是亮着的几户，都要是整数")
    if which is None:
        which = [int((i + 0.5) * count / lit) + 1 for i in range(lit)]
    if not isinstance(which, list) or len(set(which)) != lit or any(isinstance(i, bool) or not isinstance(i, int) or not 1 <= i <= count for i in which):
        raise TextureError("which 要写清亮着的是第几户，个数和 lit 一样")
    house, inner = _cut_house(s, 82)
    best = min(range(1, min(12, count) + 1), key=lambda c: abs(math.log(inner[2] / c / (inner[3] / math.ceil(count / c)) / 1.45)) + (-count % c) / c)
    columns = int(s.number("columns", best, 1, 12))
    try:
        rooms = hs.grid(count, inner, columns)
    except hs.HouseError as error:
        raise TextureError(str(error)) from None
    if min(rooms[0][2:]) < 24:
        raise TextureError("一户太小，看不清亮没亮；放大 box，或一格代表几户")
    marks, inside, on = [], hs.Scene(), sorted(which)
    for i, (x, y, w, h) in enumerate(rooms, 1):
        ground = hs.WARM[on.index(i) % len(hs.WARM)] if i in on else hs.DUSK
        marks.append(f'<path data-lit="{int(i in on)}" d="{hs.path([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])}" fill="{ground}"/>')
        hs.household(inside, (x, y, w, h), i in on, i - 1)
    s.parts += [*house.paths(), *marks, *inside.paths()]


# ---------------------------------------------------------------- mother-of-pearl


def draw_lid(s: Sheet) -> None:
    """Small whole numbers that make one total: one petal is one, and the group that matters is gold."""
    import nacre_shapes as na  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 6:
        raise TextureError("items 要是 1–6 组，每组有 name 和 value")
    pairs, focus, unit, size = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus"), str(s.raw.get("unit") or ""), s.number("size", 28, 24, 40)
    if focus is not None and focus not in [name for name, _ in pairs]:
        raise TextureError("focus 要是 items 里的一个名字")
    if any(not isinstance(v[0], int) or v[0] < 1 for _, v in pairs):
        raise TextureError("一瓣是一个，value 要是正整数")
    x, y, w, h = s.box
    labels = [f"{name} {_amount(v[0])} {unit}".strip() for name, v in pairs]
    side = max(text_width(text, size, bold=True) for text in labels) + 34
    r = min(h / 2 - 2, w / 2 - side)
    if r < 150:
        raise TextureError("box 放不下盒盖和两边的字；至少 300 高，左右各留出一组字的宽度")
    cx, cy, ink = x + w / 2, y + h / 2, na.Inlay(4)
    try:
        middles = na.medallion(ink, cx, cy, r, [(v[0], name == focus) for name, v in pairs])
    except na.NacreError as error:
        raise TextureError(str(error)) from None
    s.parts += ink.paths()
    taken: list[tuple[int, float]] = []
    for (name, _), text, a in zip(pairs, labels, middles):
        way, at = 1 if math.cos(a) >= -1e-6 else -1, min(y + h - 10, max(y + size, cy + (r + 14) * math.sin(a) + size * 0.35))
        while any(side_ == way and abs(other - at) < size * 1.3 for side_, other in taken):
            at += size * 1.3
        if at > y + h:
            raise TextureError("盒盖边上的名字挤在一起；合并几组")
        taken.append((way, at))
        edge = math.sqrt(max(0.0, (r + 14) ** 2 - (at - size * 0.35 - cy) ** 2))
        s.text(cx + way * (edge + 6), at, text, size, s.accent if name == focus else s.theme.text, 700, "start" if way > 0 else "end")


def draw_polish(s: Sheet) -> None:
    """How far something has come: the same butterfly, and that share of its 96 pieces shines."""
    import nacre_shapes as na  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        raise TextureError("items 要是 1–3 项，每项有 name 和 value（百分之几）")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 30, 24, 40)
    if any(not 0 <= v[0] <= 100 for _, v in pairs):
        raise TextureError("value 是磨出来百分之几，0 到 100")
    x, y, w, h = s.box
    room = w / len(pairs)
    k = min((room - 24) / 484, (h - size * 3.4) / 412)
    if k < 0.4:
        raise TextureError("box 太小，看不清一片片的贝；一只至少要 220 宽、270 高")
    ink = na.Inlay(3)
    for i, (_, (value,)) in enumerate(pairs):
        na.butterfly(ink, x + room * (i + 0.5), y + 218 * k, k, round(value / 100 * na.PIECES))
    s.parts += ink.paths()
    for i, (name, (value,)) in enumerate(pairs):
        cx, base, color = x + room * (i + 0.5), y + 412 * k + size * 2.0, s.accent if value == 100 else s.theme.text
        s.text(cx, base, f"{_amount(value)}%", size * 1.7, color, 900, "middle")
        s.text(cx, base + size * 1.3, name, size, color, 700, "middle")


def draw_tesserae(s: Sheet) -> None:
    """A large number, one by one: every piece of shell is one."""
    import nacre_shapes as na  # noqa: PLC0415

    count, last = s.raw.get("count"), s.raw.get("last", 0)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, last)):
        raise TextureError("count 是一共几片，last 是最后几片用金色，都要是整数")
    ink = na.Inlay(2)
    try:
        na.tesserae(ink, s.box, count, last)
    except na.NacreError as error:
        raise TextureError(str(error)) from None
    s.parts += ink.paths()


# ---------------------------------------------------------------- the sea


def draw_waves(s: Sheet) -> None:
    """A few numbers that hit one after another: every wave is as high as its value, on one scale from the water."""
    import surge_shapes as su  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 道浪，每道有 name 和 value")
    pairs, focus, unit, size = [_strip_label(item, ("value",), "items") for item in items], s.raw.get("focus"), str(s.raw.get("unit") or ""), s.number("size", 28, 24, 40)
    values = [v[0] for _, v in pairs]
    if min(values) <= 0:
        raise TextureError("浪高要大于 0")
    if focus is not None and focus not in [name for name, _ in pairs]:
        raise TextureError("focus 要是 items 里的一个名字")
    x, y, w, h = s.box
    strip = size * 2.8  # the water below, where the names are
    water = y + h - strip
    scale = min((h - strip - size * 2.0) / (max(values) * 1.12), (w - 24) / (1.42 * sum(values)))
    if min(values) * scale < 40:
        raise TextureError("最小的一道浪矮到看不清；把 box 放大，或者少放几道（最小的至少是最大的十分之一）")
    room = (w - 1.42 * scale * sum(values)) / len(values)
    feet, at = [], x
    for value in values:
        feet.append(at + room / 2 + 0.42 * scale * value)
        at += room + 1.42 * scale * value
    middles = [foot + 0.28 * scale * v for foot, v in zip(feet, values)]
    wide = [text_width(name, size, bold=True) for name, _ in pairs]
    if any(b - a < (p + q) / 2 + 12 for a, b, p, q in zip(middles, middles[1:], wide, wide[1:])) or middles[0] - wide[0] / 2 < x or middles[-1] + wide[-1] / 2 > x + w:
        raise TextureError("浪的名字挤在一起；把名字写短，或者把 box 放宽")
    sea = su.Scene()
    for i in sorted(range(len(values)), key=lambda i: -values[i]):  # the small ones in front
        high = values[i] * scale
        su.curl(sea, feet[i], water, high, floor=water + 24, seed=4 + i, claws=8 if high < 160 else 10)
    su.swell(sea, [(x - 20, water), (x + w * 0.3, water - 4), (x + w * 0.65, water + 3), (x + w + 20, water - 2)], y + h, (su.DEEP, su.BLUE, su.DEEP), 1.0, 2)
    su.trim(sea, x, x + w)
    s.parts += sea.paths()
    for (name, _), value, middle in zip(pairs, values, middles):
        top = water - value * scale - max(10.0, value * scale * 0.11) - size * 0.5
        s.text(middle, top, f"{_amount(value)} {unit}".strip(), size * 1.25, s.accent if name == focus else s.theme.text, 900, "middle")
        s.text(middle, y + h - size * 0.8, name, size, su.FOAM, 700, "middle")


def draw_draught(s: Sheet) -> None:
    """How heavy something weighs: the same boat, and the deeper it lies the more it carries."""
    import surge_shapes as su  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        raise TextureError("items 要是 1–3 条船，每条有 name、value（吃水多深）和 load（甲板上几箱）")
    pairs, unit, size = [_strip_label(item, ("value",), "items") for item in items], str(s.raw.get("unit") or ""), s.number("size", 28, 24, 40)
    values, loads = [v[0] for _, v in pairs], [item.get("load", 0) for item in items]
    if min(values) <= 0:
        raise TextureError("吃水要大于 0")
    if any(isinstance(n, bool) or not isinstance(n, int) for n in loads):
        raise TextureError("load 是甲板上几箱，要是整数")
    x, y, w, h = s.box
    room = w / len(items)
    k = min(room / 2.75, (h - size * 3.4) / 2.12)
    if k < 70:
        raise TextureError("box 太小；一条船至少要 200 宽、260 高")
    water, scale = y + 2.10 * k - min(values) / max(values) * 0.60 * k, 0.60 * k / max(values)
    sea, boats = su.Scene(), su.Scene()
    su.swell(sea, [(x - 20 + (w + 40) * i / 8, water) for i in range(9)], y + h, (su.BLUE, su.DEEP, su.BLUE, su.DEEP), 0.8, 5)
    lines = []
    try:
        for i, (value, load) in enumerate(zip(values, loads)):
            cx = x + room * (i + 0.46)
            bottom = su.afloat(boats, cx, water, value * scale, k, load=load)
            su.ripple(boats, cx - 1.1 * k, water, 2.1 * k)
            lines.append((cx + 1.2 * k, bottom))
    except su.SurgeError as error:
        raise TextureError(str(error)) from None
    for a, bottom in lines:
        boats.rect(a, water, 4, bottom - water, su.FOAM)
        boats.rect(a - 12, water - 2, 28, 4, su.FOAM)
        boats.rect(a - 12, bottom - 2, 28, 4, su.FOAM)
    su.trim(sea, x, x + w)
    su.trim(boats, x, x + w)
    s.parts += [*sea.paths(), *boats.paths()]
    for i, ((name, _), value) in enumerate(zip(pairs, values)):
        s.text(x + room * (i + 0.46), y + h - size * 0.7, f"{name} {_amount(value)} {unit}".strip(), size * 1.2, su.FOAM, 800, "middle")


def draw_adrift(s: Sheet) -> None:
    """What went overboard, one by one."""
    import surge_shapes as su  # noqa: PLC0415

    count = s.raw.get("count")
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 40:
        raise TextureError("count 是漂着几箱，要是 1–40 的整数；更多就写明一箱代表几个")
    x, y, w, h = s.box
    rows = max(1, min(count, round(math.sqrt(count * h / w * 1.5))))
    per = [count // rows + (r < count % rows) for r in range(rows)]
    step = h / (rows + 0.25)
    size = min(42.0, step * 0.40, w / max(per) * 0.30)
    if size < 13:
        raise TextureError("box 放不下这么多箱；放大一些，或者写明一箱代表几个")
    tones = ((su.LIGHT, su.MID, su.ICE), (su.MID, su.LIGHT, su.BLUE), (su.BLUE, su.MID, su.DEEP), (su.DEEP, su.BLUE, su.MID))
    sea = su.Scene()
    for r, many in enumerate(per):
        top = y + step * (r + 0.30)
        su.swell(sea, [(x - 20 + (w + 40) * i / 5, top + (7 if (i + r) % 2 else -5)) for i in range(6)], y + h, tones[min(3, r * 4 // max(rows, 4) if rows > 3 else r)], 0.6 + r, 2 if rows > 1 else 3)
        for i in range(many):
            a = x + w * (i + 0.5 + (0.16 if r % 2 else -0.16)) / many + s.rnd.uniform(-0.08, 0.08) * w / many
            su.crate(sea, min(x + w - size * 1.3, max(x + size * 1.3, a)), top + step * 0.46 + s.rnd.uniform(-0.05, 0.05) * step, size, s.rnd.uniform(-0.24, 0.24), i + r)
    su.trim(sea, x, x + w)
    s.parts += sea.paths()


# ---------------------------------------------------------------- marbled paper


def draw_bloom(s: Sheet) -> None:
    """What a whole is made of: one flower, and every colour covers exactly its share of it."""
    import marble_shapes as mb  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, legend = s.raw.get("items"), str(s.raw.get("legend") or "right")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 份，每份有 name 和 value")
    if legend not in ("right", "none"):
        raise TextureError("legend 要是 right 或 none")
    pairs, unit, size = [_strip_label(item, ("value",), "items") for item in items], str(s.raw.get("unit") or ""), s.number("size", 28, 24, 40)
    if any(v[0] <= 0 for _, v in pairs):
        raise TextureError("每一份都要大于 0")
    if min(v[0] for _, v in pairs) < sum(v[0] for _, v in pairs) * 0.03:
        raise TextureError("最小的一份不到百分之三，花里看不见；并到“其他”里")
    x, y, w, h = s.box
    words = [f"{name} {_amount(v[0])}{unit if unit == '%' else ' ' + unit if unit else ''}" for name, v in pairs]
    side = max(text_width(text, size, bold=True) for text in words) + size * 1.5 + 36 if legend == "right" else 0
    r = min((w - side) / 2, h / 2) / 1.17
    if r < 90 or size * 1.6 * len(pairs) > h:
        raise TextureError("box 放不下这朵花和旁边的字；至少 240 高，右边留出名字")
    colors = (mb.INK, mb.TEAL, mb.OCHRE, mb.RED, mb.SKY)
    s.parts += mb.stack(mb.flower(x + (w - side) / 2, y + h / 2, r, [(v[0], c) for (_, v), c in zip(pairs, colors)]))
    if legend == "right":
        top = y + h / 2 - size * 0.8 * (len(pairs) - 1)
        for i, (text, color) in enumerate(zip(words, colors)):
            base = top + size * 1.6 * i + size * 0.36
            s.fill(f"M{_n(x + w - side + 24)} {_n(base - size * 0.84)}h{_n(size)}v{_n(size)}h{_n(-size)}Z", color)
            s.text(x + w - side + 24 + size * 1.5, base, text, size, s.theme.text, 700)


def draw_combed(s: Sheet) -> None:
    """How far something has been put in order: the comb has gone that far across the same paper."""
    import marble_shapes as mb  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        raise TextureError("items 要是 1–3 张纸，每张有 name 和 value（梳到百分之几）")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    if any(not 0 <= v[0] <= 100 for _, v in pairs):
        raise TextureError("value 是梳到百分之几，0 到 100")
    x, y, w, h = s.box
    room = h / len(pairs)
    tall = room - size * 1.9
    if tall < 70 or w < 240:
        raise TextureError("box 太小；一张纸至少 240 宽，连字一共 130 高")
    if w > tall * 9:
        raise TextureError("纸太长太扁，花纹会碎；把 box 加高")
    papers, combs = [], mb.Scene()
    scale = min(0.6, max(0.34, tall / 420, math.sqrt(w * tall) / 1100))
    for i, (_, (value,)) in enumerate(pairs):
        top, edge = y + room * i, x + w * value / 100
        papers.append(mb.sheet((x, top, w, tall), "comb" if value else "stones", scale=scale, seed=9, rounds=3, until=None if value == 100 else edge))
        if 0 < value < 100:
            combs.rect(edge - 2, top, 4, tall, mb.LEATHER)
    s.parts += [*mb.stack(*papers), *combs.paths()]
    for i, (name, (value,)) in enumerate(pairs):
        base = y + room * i + tall + size * 1.25
        s.text(x, base, name, size, s.theme.text, 700)
        s.text(x + w, base, f"{_amount(value)}%", size * 1.25, s.accent if value == 100 else s.theme.text, 900, "end")


def draw_papers(s: Sheet) -> None:
    """A small number of finished things: one little paper is one, and no two are alike."""
    import marble_shapes as mb  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 40 or not 0 <= done <= count:
        raise TextureError("count 是一共几张（1–40），done 是做好几张，都要是整数")
    x, y, w, h = s.box
    gap = 16.0
    fits = [(min((w - gap * (c - 1)) / c, ((h - gap * (math.ceil(count / c) - 1)) / math.ceil(count / c)) / 1.24), c) for c in range(1, count + 1)]
    whole = [fit for fit in fits if count % fit[1] == 0 and fit[0] >= max(fits)[0] * 0.8]  # full rows, if they are not much smaller
    size, columns = max(whole or fits)
    if size < 44:
        raise TextureError("box 放不下这么多张；放大一些，或者写明一张代表几个")
    size, rows = min(size, 260.0), math.ceil(count / columns)
    tall = size * 1.24
    left, top = x + (w - columns * size - gap * (columns - 1)) / 2, y + (h - rows * tall - gap * (rows - 1)) / 2
    looks = (mb.COLORS, ((mb.INK, 3), (mb.CREAM, 3), (mb.SKY, 3), (mb.TEAL, 2)), ((mb.RED, 4), (mb.CREAM, 3), (mb.OCHRE, 3), (mb.INK, 1)), ((mb.TEAL, 4), (mb.CREAM, 3), (mb.OCHRE, 2), (mb.INK, 1)))
    kinds, papers, frames, blanks = ("feather", "comb", "swirl", "wave"), [], mb.Scene(), mb.Scene()
    for i in range(count):
        a, b = left + (size + gap) * (i % columns), top + (tall + gap) * (i // columns)
        if i < done:
            papers.append(mb.sheet((a, b, size, tall), kinds[i % 4], scale=max(0.26, size / 340), seed=30 + i, rounds=3, colors=looks[(i + i // 4) % 4], error=0.4))
        for q in ((a, b, size, 2), (a, b + tall - 2, size, 2), (a, b, 2, tall), (a + size - 2, b, 2, tall)):
            (frames if i < done else blanks).rect(*q, mb.INK if i < done else s.theme.muted)
    s.parts += [*mb.stack(*papers), *frames.paths(), *blanks.paths()]


# ---------------------------------------------------------------- joinery


def draw_beam(s: Sheet) -> None:
    """Stages that hand over to one another: one timber in pieces, each as long as its number."""
    import tenon_shapes as tn  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 段，每段有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values = [v[0] for _, v in pairs]
    if min(values) <= 0:
        raise TextureError("每一段都要大于 0")
    if min(values) < sum(values) * 0.07:
        raise TextureError("最短的一段不到百分之七，放不下接口；和旁边的合并")
    x, y, w, h = s.box
    big, m = size * 1.6, len(values)
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    below = big * 1.15 + size * 1.5
    thick = min((h - below) * 0.34, w * 0.085)
    (_, slope), (back, deep) = tn.FLAT
    depth = thick * 0.9
    gap = thick * 0.42
    long = (w - depth * -back) / tn.FLAT[0][0] - gap * (m - 1)
    k = long / sum(values)
    drop = (long + gap * (m - 1)) * slope
    if thick < 26 or drop + depth * deep + thick + below > h or long < 200:
        raise TextureError("box 放不下这根梁；宽至少 300，高大约是宽的四成")
    if any(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) > v * k + gap * 0.5 for word, (name, _), v in zip(words, pairs, values)):
        raise TextureError("有一段太短，写不下它的名字；缩短名字或者放宽 box")
    wood = tn.Timber(x + depth * -back, y + (h - drop - depth * deep - thick - below) / 2 + thick, 1.0, tn.FLAT)
    under = tn.chain(wood, [v * k for v in values], thick, depth, lap=min(min(values) * k * 0.6, thick * 0.6), gap=gap)
    s.parts += wood.paths()
    for (a, b), word, (name, _) in zip(under, words, pairs):
        s.text(a, b + big * 1.15, word, big, s.accent if name == s.raw.get("focus") else s.theme.text, 900, "middle")
        s.text(a, b + big * 1.15 + size * 1.3, name, size, s.theme.text, 700, "middle")


def draw_fit(s: Sheet) -> None:
    """How far two sides have come together: the tenon is in by that much."""
    import tenon_shapes as tn  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items = s.raw.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        raise TextureError("items 要是 1–3 处接口，每处有 name 和 value（插进去百分之几）")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    if any(not 0 <= v[0] <= 100 for _, v in pairs):
        raise TextureError("value 是插进去百分之几，0 到 100")
    x, y, w, h = s.box
    room, big = w / len(pairs), size * 1.8
    tall = h - big * 1.1 - size * 1.6
    unit = min(tall / 9.6, room / 9.4)
    if unit < 11 or any(text_width(name, size, bold=True) > room - 12 for name, _ in pairs):
        raise TextureError("box 太小；一处接口至少 130 宽、220 高，名字也要放得下")
    for i, (name, (value,)) in enumerate(pairs):
        left = x + room * i
        wood = tn.Timber(left + (room - 9.0 * unit) / 2 + 2.3 * unit, y + (tall - 9.4 * unit) / 2 + 6.4 * unit, unit)
        tn.joint(wood, value / 100, seed=4 + i)
        s.parts += wood.paths()
        s.text(left + room / 2, y + tall + big * 0.95, f"{_amount(value)}%", big, s.accent if value == 100 else s.theme.text, 900, "middle")
        s.text(left + room / 2, y + tall + big * 0.95 + size * 1.35, name, size, s.theme.text, 700, "middle")


def draw_pegs(s: Sheet) -> None:
    """Something to count one by one: a peg is one, an open hole is one still to do."""
    import tenon_shapes as tn  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 60 or not 0 <= done <= count:
        raise TextureError("count 是一共几处（1–60），done 是接好几处，都要是整数")
    x, y, w, h = s.box
    whole = [(c, count // c) for c in range(1, count + 1) if count % c == 0 and c >= count // c and c <= 3 * (count // c)]
    columns, rows = min(whole, key=lambda q: q[0] - q[1]) if whole else (math.ceil(math.sqrt(count * 1.6)), 0)
    rows = rows or math.ceil(count / columns)
    step, thick = 1.5, 0.8
    across, down = (columns + rows) * step * math.cos(math.pi / 6), (columns + rows) * step / 2 + thick + step * 0.42
    unit = min(w / across, h / down, 60.0)
    if unit * step < 24:
        raise TextureError("box 放不下这么多根销子；放大一些，或者写明一根代表几个")
    wood = tn.Timber(x + w / 2, y + (h - down * unit) / 2 + ((columns + rows) * step / 4 + step * 0.42) * unit, unit)
    tn.pegs(wood, columns, rows, done, count, step=step, thick=thick)
    s.parts += wood.paths()


# ---------------------------------------------------------------- shadow puppets


def draw_troupe(s: Sheet) -> None:
    """A few numbers as characters on one stage: how tall each stands is its number."""
    import puppet_shapes as pp  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 4:
        raise TextureError("items 要是 2–4 个角色，每个有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values = [v[0] for _, v in pairs]
    if min(values) <= 0 or min(values) < max(values) * 0.1:
        raise TextureError("每个数都要大于 0，最小的不低于最大的十分之一，否则小到看不清")
    order = sorted(range(len(values)), key=lambda i: values[i])
    usual = dict(zip(order, ("chick", "hen", "rooster", "general")[-len(order):] if len(order) == 4 else ("chick", "hen", "rooster")[-len(order):]))
    cast = [str(item.get("as") or usual[i]) for i, item in enumerate(items)]
    if any(name not in pp.CAST for name in cast):
        raise TextureError(f"as 要是 {'、'.join(pp.CAST)} 之一")
    x, y, w, h = s.box
    big = size * 1.3
    below, gap = big * 1.2 + size * 1.5, size * 0.9
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    written = [max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs)]
    room = lambda k: [max(pp.width(name, v * k), wide) for name, v, wide in zip(cast, values, written)]  # noqa: E731
    k = (h - below - 8) / max(values)
    for _ in range(60):
        if sum(room(k)) + gap * (len(values) + 1) <= w:
            break
        k *= 0.95
    if sum(room(k)) + gap * (len(values) + 1) > w or max(values) * k < 150:
        raise TextureError("box 放不下这些角色；宽至少 400、高至少 260，或者缩短名字")
    slots = room(k)
    spare = (w - sum(slots)) / (len(slots) + 1)
    floor = y + (h - below - 8 - max(values) * k) / 2 + max(values) * k
    stage, left = pp.Stage(), x
    stage.rect(x, floor, w, 8, pp.WOOD)
    for i, (name, v, slot) in enumerate(zip(cast, values, slots)):
        left += spare
        pp.place(stage, name, left + slot / 2, floor, v * k)
        s.text(left + slot / 2, floor + 8 + big * 1.1, words[i], big, s.accent if pairs[i][0] == s.raw.get("focus") else s.theme.text, 900, "middle")
        s.text(left + slot / 2, floor + 8 + big * 1.1 + size * 1.3, pairs[i][0], size, s.theme.text, 700, "middle")
        left += slot
    s.parts[:0] = stage.paths()


def draw_lanterns(s: Sheet) -> None:
    """Something to count one by one: a lit lantern is one done, a dark one is still to come."""
    import puppet_shapes as pp  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 40 or not 0 <= done <= count:
        raise TextureError("count 是一共几盏（1–40），done 是亮了几盏，都要是整数")
    x, y, w, h = s.box
    r, columns = pp.rows_of(count, w, h, 2.4, 3.7)
    r = min(r, 90.0)
    if r < 17:
        raise TextureError("box 放不下这么多灯笼；放大一些，或者写明一盏代表几个")
    rows = math.ceil(count / columns)
    top, stage = y + (h - rows * r * 3.7) / 2, pp.Stage()
    for i in range(rows):
        line, inside = top + i * r * 3.7, min(columns, count - i * columns)
        stage.rect(x + w / 2 - columns * r * 1.2, line, columns * r * 2.4, max(3.0, r * 0.12), pp.WOOD)
        for j in range(inside):
            pp.lantern(stage, x + w / 2 + (j + 0.5 - columns / 2) * r * 2.4, line + r * 1.55, r, lit=i * columns + j < done)
    s.parts += stage.paths()


def draw_audience(s: Sheet) -> None:
    """How many people that is: every head is one."""
    import puppet_shapes as pp  # noqa: PLC0415

    count = s.raw.get("count")
    if isinstance(count, bool) or not isinstance(count, int):
        raise TextureError("count 是几个人（1–1500），要是整数")
    stage = pp.Stage()
    try:
        pp.audience(stage, count, tuple(s.box), s.theme.text)
    except pp.PuppetError as error:
        raise TextureError(str(error)) from error
    s.parts += stage.paths()


# ---------------------------------------------------------------- sun prints


def draw_exposure(s: Sheet) -> None:
    """The longer something went on, the clearer it is: strips as wide as their number, bluer with every one."""
    import cyanotype_shapes as cy  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 格，每格有 value，name 可以不写")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values = [v[0] for _, v in pairs]
    if min(values) <= 0:
        raise TextureError("每一格都要大于 0")
    x, y, w, h = s.box
    named = any(name for name, _ in pairs)
    below = size * (2.9 if named else 1.5)
    if w < 400 or h - below < 120:
        raise TextureError("box 太小；宽至少 400，高至少 200")
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    if any(max(text_width(word, size, bold=True), text_width(name, size, bold=True)) > w * v / sum(values) for word, (name, _), v in zip(words, pairs, values)):
        raise TextureError("有一格太窄，写不下它的字；缩短名字，或者把太小的数合并")
    paper = cy.Print()
    strips = cy.exposure(paper, values, (x, y, w, h - below))
    s.parts += paper.paths()
    for (a, _, wide, _), word, (name, _) in zip(strips, words, pairs):
        s.text(a + wide / 2, y + h - below + size * 1.2, word, size, s.accent if name and name == s.raw.get("focus") else s.theme.text, 900, "middle")
        if name:
            s.text(a + wide / 2, y + h - below + size * 2.5, name, size, s.theme.text, 700, "middle")


def draw_fronds(s: Sheet) -> None:
    """A few numbers as things laid on one sheet: how high each is, is its number."""
    import cyanotype_shapes as cy  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit, focus = s.raw.get("items"), str(s.raw.get("unit") or ""), s.raw.get("focus")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 个，每个有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    kinds = [str(item.get("as") or s.raw.get("as") or "fern") for item in items]
    values = [v[0] for _, v in pairs]
    if any(kind not in cy.KINDS for kind in kinds):
        raise TextureError(f"as 要是 {'、'.join(cy.KINDS)} 之一")
    if min(values) <= 0 or min(values) < max(values) * 0.12:
        raise TextureError("每个数都要大于 0，最小的不低于最大的百分之十二，否则影子小到看不清")
    x, y, w, h = s.box
    big = size * 1.3
    below, room = big * 1.2 + size * 1.5, (w - 72) / len(items)
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    if any(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) > room - 8 for word, (name, _) in zip(words, pairs)):
        raise TextureError("名字太长或 box 太窄，字会叠在一起")
    k = min((h - below - 44) / max(values), *((room - 14) / cy.width(kind, v) for kind, v in zip(kinds, values)))
    if max(values) * k < 130 or w < 300:
        raise TextureError("box 太小；宽至少 300，高至少 260")
    paper, deep = cy.Print(), h - below - 6
    cy.coat(paper, (x, y, w, deep), seed=7, rag=12)
    floor = y + deep - (deep - max(values) * k) / 2
    with paper.apart():
        for i, (kind, v) in enumerate(zip(kinds, values)):
            cy.lay(paper, kind, x + 36 + room * (i + 0.5), floor, v * k, cy.WHITE if focus in (None, pairs[i][0]) else cy.LIGHT, fine=v * k > 200)
    s.parts += paper.paths()
    for i, (name, _) in enumerate(pairs):
        middle = x + 36 + room * (i + 0.5)
        s.text(middle, y + deep + big * 1.15, words[i], big, s.theme.text, 900, "middle")
        s.text(middle, y + deep + big * 1.15 + size * 1.3, name, size, s.theme.text, 700, "middle")


def draw_pressed(s: Sheet) -> None:
    """Something to count one by one: a white shadow is one, a faint one is still to come."""
    import cyanotype_shapes as cy  # noqa: PLC0415

    count, only = s.raw.get("count"), s.raw.get("as")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 60 or not 0 <= done <= count:
        raise TextureError("count 是一共几枚（1–60），done 是晒好几枚，都要是整数")
    if only is not None and only not in cy.KINDS:
        raise TextureError(f"as 要是 {'、'.join(cy.KINDS)} 之一")
    x, y, w, h = s.box
    if w < 160 or h < 120:
        raise TextureError("box 太小；宽至少 160，高至少 120")
    inside = (w - 64, h - 28)
    cell, columns = cy.rows_for(count, *inside, 1.25)
    if cell < 34:
        raise TextureError("box 放不下这么多枚；放大一些，或者写明一枚代表几个")
    cell, rows = min(cell, 260.0), math.ceil(count / columns)
    paper = cy.Print()
    cy.coat(paper, (x, y, w, h), seed=9, rag=12)
    kinds = [str(only)] if only else ["fern", "ginkgo", "sprig", "umbel", "feather"]
    with paper.apart():
        for i in range(count):
            column, row = i % columns, i // columns
            kind = kinds[(column * 2 + row) % len(kinds)]
            high = min(cell * 1.02, (cell - 8) / cy.width(kind, 1.0, fine=count <= 6))
            foot = y + h / 2 + (row - rows / 2 + 0.5) * cell * 1.25 + high / 2
            cy.lay(paper, kind, x + w / 2 + (column - columns / 2 + 0.5) * cell, foot, high, cy.WHITE if i < done else cy.MIDDLE, fine=count <= 6)
    s.parts += paper.paths()


# ---------------------------------------------------------------- painted ceilings


def draw_nest(s: Sheet) -> None:
    """From many to few: squares in one well, each covering as much as its number."""
    import caisson_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise TextureError("items 要是 2–6 层，每层有 name 和 value，从大到小")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values = [v[0] for _, v in pairs]
    x, y, w, h = s.box
    big, step = size * 1.5, min(h / len(pairs), size * 4.6)
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    wide = 60 + max(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs))
    side = min(h, w - wide - 36)
    if side < 200 or step < size * 3.1:
        raise TextureError("box 太小；藻井至少 200 见方，右边还要写得下每层的名字")
    paper = Print()
    try:
        cs.nested(paper, values, x + side / 2, y + h / 2, side / 2, bare=False)
    except cs.CaissonError as error:
        raise TextureError(str(error)) from error
    left, top = x + side + 36, y + (h - step * len(pairs)) / 2
    with paper.apart():  # the same field beside each name
        for i in range(len(pairs)):
            a, b, last = left, top + step * (i + 0.5) - 20, i == len(pairs) - 1
            paper.rect(a, b, 40, 40, cs.INK)
            paper.fill([(a + 3, b + 3), (a + 37, b + 3), (a + 37, b + 37), (a + 3, b + 37)], cs.CREAM if last else cs.FIELDS[i], 1)
            if last:
                cs.Well(paper, a + 20, b + 20).add(cs.RED, [cs._petal(0, 0, math.pi / 2 * k, 15, 8) for k in range(4)], rank=2)
    s.parts += paper.paths()
    for i, (word, (name, _)) in enumerate(zip(words, pairs)):
        middle = top + step * (i + 0.5)
        s.text(left + 60, middle + size * 0.10, word, big, s.accent if i == len(pairs) - 1 else s.theme.text, 900)
        s.text(left + 60, middle + size * 1.35, name, size, s.theme.text, 700)


def draw_coffers(s: Sheet) -> None:
    """Something to count one by one: a painted panel is one, a bare one is still to come, a dark one is lost."""
    import caisson_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print, rows_for  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 100 or not 0 <= done <= count:
        raise TextureError("count 是一共几格（1–100），done 是画好几格，都要是整数")
    cell, columns = rows_for(count, s.box[2], s.box[3])
    if cell < 26:
        raise TextureError("box 放不下这么多格；放大一些，或者写明一格代表几个")
    x, y, w, h = s.box
    big = min(cell, 200.0) / cell
    paper = Print()
    cs.coffers(paper, count, done, (x + w * (1 - big) / 2, y + h * (1 - big) / 2, w * big, h * big), columns, fallen=s.raw.get("fallen") is True)
    s.parts += paper.paths()


def draw_petals(s: Sheet) -> None:
    """One thing made of a few parts: one petal is one, and only those done have colour."""
    import caisson_shapes as cs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)):
        raise TextureError("count 是几片花瓣（3–24），done 是上了色的几片，都要是整数")
    x, y, w, h = s.box
    if min(w, h) < 180:
        raise TextureError("box 太小；宽和高都至少 180")
    paper = Print()
    try:
        cs.bloom(paper, count, done, x + w / 2, y + h / 2, min(w, h) / 2 - 2)
    except cs.CaissonError as error:
        raise TextureError(str(error)) from error
    s.parts += paper.paths()


# ---------------------------------------------------------------- openings in a garden wall


def draw_gates(s: Sheet) -> None:
    """A few numbers side by side: round gates in one wall, each opening as large as its number."""
    import garden_shapes as gs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 道门，每道有 name 和 value")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    values, focus = [v[0] for _, v in pairs], s.raw.get("focus")
    if focus is not None and (isinstance(focus, bool) or not isinstance(focus, int) or not 1 <= focus <= len(pairs)):
        raise TextureError("focus 是第几道门，从 1 数起")
    x, y, w, h = s.box
    big, foot = size * 1.6, y + h - size * 2.4
    words = [f"{_amount(v)}{' ' + unit if unit else ''}" for v in values]
    if foot - y - big * 1.5 < 90:
        raise TextureError("box 太矮；门上面还要写数，下面还要写名字")
    try:
        sizes = gs.radii(values, w, foot - y - big * 1.4, 24)
    except gs.GardenError as error:
        raise TextureError(str(error)) from error
    wide = [max(2 * r + 18 + 0.11 * r, text_width(word, big, bold=True), text_width(name, size, bold=True)) for r, word, (name, _) in zip(sizes, words, pairs)]
    if sum(wide) + 20 * (len(wide) - 1) > w:
        raise TextureError("名字或数太长，几道门挤在一起；写短一些，或者把 box 放宽")
    gap, left, paper = min(90.0, (w - sum(wide)) / (len(wide) - 1)), x, Print()
    left += (w - sum(wide) - gap * (len(wide) - 1)) / 2
    paper.rect(x, foot, w, 5, gs.SLATE)
    largest = max(range(len(sizes)), key=sizes.__getitem__)
    middles = []
    for i, (r, room) in enumerate(zip(sizes, wide)):
        middles.append(left + room / 2)
        gs.gate(paper, left + room / 2, foot, r, "pavilion" if i == largest else "grove", wall=s.theme.bg)
        left += room + gap
    gs.tidy(paper)
    s.parts += paper.paths()
    for i, (at, r, word, (name, _)) in enumerate(zip(middles, sizes, words, pairs), 1):
        s.text(at, foot - 2 * r - 9 - r * 0.055 - size * 0.4, word, big, s.accent if i == focus else s.theme.text, 900, "middle")
        s.text(at, foot + size * 1.95, name, size, s.theme.text, 700, "middle")


def draw_passage(s: Sheet) -> None:
    """Step by step inwards: doors of one size, drawn as small as they are far away."""
    import garden_shapes as gs  # noqa: PLC0415
    from cyanotype_shapes import Print  # noqa: PLC0415
    from page_visuals import text_width  # noqa: PLC0415

    items, unit = s.raw.get("items"), str(s.raw.get("unit") or "")
    if not isinstance(items, list) or not 2 <= len(items) <= 5:
        raise TextureError("items 要是 2–5 道门，每道有 name 和 value（离起点多远），从近到远")
    pairs, size = [_strip_label(item, ("value",), "items") for item in items], s.number("size", 28, 24, 40)
    words = [f"{_amount(v[0])}{' ' + unit if unit else ''}" for _, v in pairs]
    x, y, w, h = s.box
    big, step = size * 1.5, min(h / len(pairs), size * 4.6)
    wide = max(max(text_width(word, big, bold=True), text_width(name, size, bold=True)) for word, (name, _) in zip(words, pairs))
    r = min(h, w - wide - 72) / 2.2
    if r < 110 or step < size * 3.1:
        raise TextureError("box 太小；门至少 240 见方，右边还要写得下每一步的名字")
    paper = Print()
    try:
        doors = gs.passage(paper, [v[0] for _, v in pairs], x + r * 1.09, y + h / 2, r, visitor=False, plants=False, wall=s.theme.bg)
    except gs.GardenError as error:
        raise TextureError(str(error)) from error
    gs.tidy(paper)
    s.parts += paper.paths()
    left, top = x + 2.2 * r + 72, y + (h - step * len(pairs)) / 2
    for i, (word, (name, _), (_, a, b, door)) in enumerate(zip(words, pairs, doors)):
        middle, color = top + step * (i + 0.5), s.accent if i == len(pairs) - 1 else s.theme.text
        turn = max(-0.9, min(0.9, math.atan2(middle - b, left - a)))
        spot = (a + (door + 5) * math.cos(turn), b + (door + 5) * math.sin(turn))
        line = [spot, (left - 44, middle), (left - 12, middle)]
        s.fill("".join(polygon([(p[0], p[1] - 1), (q[0], q[1] - 1), (q[0], q[1] + 1), (p[0], p[1] + 1)]) for p, q in zip(line, line[1:])) + polygon([(spot[0] + 5 * math.cos(k), spot[1] + 5 * math.sin(k)) for k in (math.pi * j / 8 for j in range(16))]), color)
        s.text(left, middle + size * 0.10, word, big, color, 900)
        s.text(left, middle + size * 1.35, name, size, s.theme.text, 700)


def draw_windows(s: Sheet) -> None:
    """Something to count one by one: an open lattice window is one, a blind niche is still to come."""
    import garden_shapes as gs  # noqa: PLC0415
    from cyanotype_shapes import Print, rows_for  # noqa: PLC0415

    count = s.raw.get("count")
    done = s.raw.get("done", count)
    if any(isinstance(n, bool) or not isinstance(n, int) for n in (count, done)) or not 1 <= count <= 60 or not 0 <= done <= count:
        raise TextureError("count 是一共几扇（1–60），done 是开了几扇，都要是整数")
    cell, columns = rows_for(count, s.box[2], s.box[3])
    if cell < 44:
        raise TextureError("box 放不下这么多窗；放大一些，或者写明一扇代表几个")
    x, y, w, h = s.box
    big = min(cell, 180.0) / cell
    paper = Print()
    gs.windows(paper, count, done, (x + w * (1 - big) / 2, y + h * (1 - big) / 2, w * big, h * big), columns)
    s.parts += paper.paths()


MATERIALS: dict[str, Callable[[Sheet], None]] = {
    "halftone": draw_halftone, "brush": draw_brush, "wash": draw_wash, "carve": draw_carve,
    "scissor": draw_scissor, "ridges": draw_ridges, "calm": draw_calm, "core": draw_core, "slices": draw_slices, "isometric": draw_isometric, "dimension": draw_dimension, "rays": draw_rays, "seats": draw_seats, "heap": draw_heap, "gauge": draw_gauge, "peaks": draw_peaks, "river": draw_river, "track": draw_track, "merge": draw_merge, "bricks": draw_bricks, "level": draw_level, "panes": draw_panes, "window": draw_window, "panels": draw_panels, "burst": draw_burst, "patches": draw_patches, "darn": draw_darn, "leaves": draw_leaves, "plant": draw_plant, "glyph_count": draw_glyph_count, "glyph_giant": draw_glyph_giant, "drops": draw_drops, "seal": draw_seal, "overprint": draw_overprint,
    "gearing": draw_gearing, "drivetrain": draw_drivetrain, "handsweep": draw_handsweep,
    "tubes": draw_tubes, "nightline": draw_nightline, "signs": draw_signs,
    "trays": draw_trays, "baskets": draw_baskets, "mats": draw_mats,
    "flocks": draw_flocks, "skein": draw_skein, "perch": draw_perch,
    "vessels": draw_vessels, "daylight": draw_daylight, "shelf": draw_shelf,
    "lanes": draw_lanes, "depths": draw_depths, "floats": draw_floats,
    "summits": draw_summits, "ropeway": draw_ropeway, "pinewood": draw_pinewood,
    "wedges": draw_wedges, "sponge": draw_sponge, "candles": draw_candles,
    "burnt": draw_burnt, "matchbox": draw_matchbox, "kindle": draw_kindle,
    "paddies": draw_paddies, "stairfields": draw_stairfields, "cascade": draw_cascade,
    "openfans": draw_openfans, "pleats": draw_pleats, "foldscreen": draw_foldscreen,
    "divebells": draw_divebells, "shoal": draw_shoal, "sounding": draw_sounding,
    "bookspines": draw_bookspines, "bookpile": draw_bookpile, "bookrack": draw_bookrack,
    "brollies": draw_brollies, "canopyshares": draw_canopyshares, "raingauges": draw_raingauges,
    "boardsquares": draw_boardsquares, "boardlanes": draw_boardlanes, "chesslineup": draw_chesslineup,
    "stampsheet": draw_stampsheet, "stampstrips": draw_stampstrips, "postroute": draw_postroute,
    "kiteheights": draw_kiteheights, "kiteflock": draw_kiteflock, "kitetail": draw_kitetail,
    "vinylstacks": draw_vinylstacks, "vinylcrate": draw_vinylcrate, "vinylsongs": draw_vinylsongs,
    "flapstrips": draw_flapstrips, "flapwall": draw_flapwall, "flaptable": draw_flaptable,
    "tangramshare": draw_tangramshare, "tangrambars": draw_tangrambars, "tangramcount": draw_tangramcount,
    "harborstacks": draw_harborstacks, "harboryard": draw_harboryard, "harborroute": draw_harborroute,
    "lampstrings": draw_lampstrings, "lampwall": draw_lampwall, "lamprope": draw_lamprope,
    "flasklevels": draw_flasklevels, "flaskrack": draw_flaskrack, "flaskchain": draw_flaskchain,
    "steampiles": draw_steampiles, "steamspread": draw_steamspread, "steamcourse": draw_steamcourse,
    "herbjars": draw_herbjars, "drawerwall": draw_drawerwall, "herbpackets": draw_herbpackets,
    "pianostrings": draw_pianostrings, "pianokeys": draw_pianokeys, "melody": draw_melody,
    "honeyjars": draw_honeyjars, "combfill": draw_combfill, "beeline": draw_beeline,
    "wheelturns": draw_wheelturns, "gondolas": draw_gondolas, "ferrisrim": draw_ferrisrim,
    "capsulejar": draw_capsulejar, "capsuletubes": draw_capsuletubes, "capsuleslide": draw_capsuleslide,
    "dominolanes": draw_dominolanes, "dominorun": draw_dominorun, "knockon": draw_knockon,
    "ballroll": draw_ballroll, "tenrack": draw_tenrack, "cushionroute": draw_cushionroute,
    "beamreach": draw_beamreach, "beamsweep": draw_beamsweep, "lampstairs": draw_lampstairs,
    "zipbars": draw_zipbars, "ziprun": draw_ziprun, "zipsteps": draw_zipsteps,
    "pencilbars": draw_pencilbars, "pencilrun": draw_pencilrun, "pencilsteps": draw_pencilsteps,
    "platestack": draw_platestack, "beltseats": draw_beltseats, "beltsteps": draw_beltsteps,
    "sandtubes": draw_sandtubes, "sandglass": draw_sandglass, "sandsteps": draw_sandsteps,
    "targetstrips": draw_targetstrips, "targethits": draw_targethits, "targetsteps": draw_targetsteps,
    "balloonclimb": draw_balloonclimb, "ballast": draw_ballast, "balloonsteps": draw_balloonsteps,
    "blocktowers": draw_blocktowers, "blockcount": draw_blockcount, "blocksteps": draw_blocksteps,
    "dollrow": draw_dollrow, "dollcount": draw_dollcount, "dollsteps": draw_dollsteps,
    "scarfrow": draw_scarfrow, "stitchcount": draw_stitchcount, "knitsteps": draw_knitsteps,
    "carqueue": draw_carqueue, "lotcount": draw_lotcount, "lotsteps": draw_lotsteps,
    "lollyrow": draw_lollyrow, "lollycount": draw_lollycount, "lollysteps": draw_lollysteps,
    "tuberow": draw_tuberow, "tubecount": draw_tubecount, "tubesteps": draw_tubesteps,
    "beadrow": draw_beadrow, "beadcount": draw_beadcount, "beadsteps": draw_beadsteps,
    "pinrow": draw_pinrow, "pincount": draw_pincount, "pinsteps": draw_pinsteps,
    "towelrow": draw_towelrow, "sockcount": draw_sockcount, "drysteps": draw_drysteps,
    "caserow": draw_caserow, "rollcount": draw_rollcount, "packsteps": draw_packsteps,
    "eggrow": draw_eggrow, "broodcount": draw_broodcount, "hatchsteps": draw_hatchsteps,
    "shaftrow": draw_shaftrow, "buttoncount": draw_buttoncount, "ridesteps": draw_ridesteps,
    "piecerow": draw_piecerow, "piececount": draw_piececount, "piecesteps": draw_piecesteps,
    "cargorow": draw_cargorow, "wagoncount": draw_wagoncount, "couplesteps": draw_couplesteps,
    "boardrow": draw_boardrow, "pailcount": draw_pailcount, "mendsteps": draw_mendsteps,
    "keyrow": draw_keyrow, "keycount": draw_keycount, "locksteps": draw_locksteps,
    "postrow": draw_postrow, "bulbcount": draw_bulbcount, "lightsteps": draw_lightsteps,
    "neckrow": draw_neckrow, "birdcount": draw_birdcount, "tallsteps": draw_tallsteps,
    "ballrow": draw_ballrow, "snowmen": draw_snowmen, "rollsteps": draw_rollsteps,
    "coinrow": draw_coinrow, "coincount": draw_coincount, "fillsteps": draw_fillsteps,
    "lamprow": draw_lamprow, "lampcount": draw_lampcount, "gosteps": draw_gosteps,
    "armrow": draw_armrow, "pupcount": draw_pupcount, "holdsteps": draw_holdsteps,
    "barrow": draw_barrow, "clipcount": draw_clipcount, "pullsteps": draw_pullsteps,
    "climbrow": draw_climbrow, "snailcount": draw_snailcount, "crawlsteps": draw_crawlsteps,
    "groundrow": draw_groundrow, "chameleoncount": draw_chameleoncount, "groundsteps": draw_groundsteps,
    "antpiles": draw_antpiles, "antcount": draw_antcount, "antsteps": draw_antsteps,
    "owlposts": draw_owlposts, "owlcount": draw_owlcount, "moonsteps": draw_moonsteps,
    "coffeefunnel": draw_coffeefunnel, "beancount": draw_beancount, "poursteps": draw_poursteps,
    "leaprow": draw_leaprow, "kangaroocount": draw_kangaroocount, "hopsteps": draw_hopsteps,
    "cratepiles": draw_cratepiles, "parachutecount": draw_parachutecount, "landsteps": draw_landsteps,
    "tornstrips": draw_tornstrips, "tornscraps": draw_tornscraps, "tornlayers": draw_tornlayers,
    "opartbulges": draw_opartbulges, "opartdiscs": draw_opartdiscs, "opartswell": draw_opartswell,
    "heatspots": draw_heatspots, "heatcount": draw_heatcount, "heatsteps": draw_heatsteps,
    "dottrees": draw_dottrees, "dotflowers": draw_dotflowers, "dotsteps": draw_dotsteps,
    "scanbottles": draw_scanbottles, "scanthings": draw_scanthings, "scanbelt": draw_scanbelt,
    "receiptslips": draw_receiptslips, "receiptcount": draw_receiptcount, "receiptprint": draw_receiptprint,
    "lightdoors": draw_lightdoors, "lightpanes": draw_lightpanes, "lightopening": draw_lightopening,
    "cowedges": draw_cowedges, "cosplits": draw_cosplits, "codriving": draw_codriving,
    "memphistowers": draw_memphistowers, "memphistiles": draw_memphistiles, "memphisstack": draw_memphisstack,
    "linkclimbs": draw_linkclimbs, "linkstars": draw_linkstars, "linkboat": draw_linkboat,
    "mazetowers": draw_mazetowers, "mazeknots": draw_mazeknots, "mazewalk": draw_mazewalk,
    "foldstrips": draw_foldstrips, "foldplanes": draw_foldplanes, "foldsteps": draw_foldsteps,
    "impossiblepillars": draw_impossiblepillars, "impossiblecount": draw_impossiblecount, "impossiblestairs": draw_impossiblestairs,
    "kaleidoflowers": draw_kaleidoflowers, "kaleidocount": draw_kaleidocount, "kaleidoopen": draw_kaleidoopen,
    "popupstacks": draw_popupstacks, "popupcount": draw_popupcount, "popuploading": draw_popuploading,
    "headhorizons": draw_headhorizons, "headcount": draw_headcount, "headfilling": draw_headfilling,
    "clipsizes": draw_clipsizes, "cutoutcount": draw_cutoutcount, "clippasting": draw_clippasting,
    "explodedlayers": draw_explodedlayers, "burgercount": draw_burgercount, "burgerbuilding": draw_burgerbuilding,
    "blackoutbars": draw_blackoutbars, "blackoutpages": draw_blackoutpages, "blackoutdrafts": draw_blackoutdrafts,
    "cluestrips": draw_cluestrips, "cluepins": draw_cluepins, "cluetrail": draw_cluetrail,
    "tarotcards": draw_tarotcards, "tarotcount": draw_tarotcount, "tarotspread": draw_tarotspread,
    "scratchpiles": draw_scratchpiles, "scratchcount": draw_scratchcount, "scratchsteps": draw_scratchsteps,
    "pipetowers": draw_pipetowers, "dropcount": draw_dropcount, "pipesteps": draw_pipesteps,
    "greekcolumns": draw_greekcolumns, "runnercount": draw_runnercount, "torchrelay": draw_torchrelay,
    "facepaint": draw_facepaint, "facecount": draw_facecount, "facesteps": draw_facesteps,
    "treestumps": draw_treestumps, "treecount": draw_treecount, "treegrow": draw_treegrow,
    "coasterheights": draw_coasterheights, "coastercount": draw_coastercount, "coasterride": draw_coasterride,
    "butterflycases": draw_butterflycases, "butterflycount": draw_butterflycount, "butterflygrow": draw_butterflygrow,
    "rocketlaunch": draw_rocketlaunch, "rocketcount": draw_rocketcount, "rocketvoyage": draw_rocketvoyage,
    "discocolumns": draw_discocolumns, "discocount": draw_discocount, "discolamps": draw_discolamps,
    "zenstones": draw_zenstones, "zenpebbles": draw_zenpebbles, "zenpath": draw_zenpath,
    "radarheights": draw_radarheights, "radarcount": draw_radarcount, "radarsweep": draw_radarsweep,
    "chalkbars": draw_chalkbars, "chalkstars": draw_chalkstars, "chalkhouse": draw_chalkhouse,
    "notepiles": draw_notepiles, "notecount": draw_notecount, "notelanes": draw_notelanes,
    "bonelength": draw_bonelength, "shellcount": draw_shellcount, "bonerebuilt": draw_bonerebuilt,
    "tilewalls": draw_tilewalls, "tilecount": draw_tilecount, "tileturns": draw_tileturns,
    "ribbon_length": draw_ribbon_length, "ribbon_digits": draw_ribbon_digits,
    "split": draw_split, "tide": draw_tide,
    "shadows": draw_shadows, "gnomon": draw_gnomon, "shade": draw_shade,
    "size_words": draw_size_words, "word_wall": draw_word_wall,
    "tiles": draw_tiles, "assemble": draw_assemble,
    "layers": draw_layers, "shaft": draw_shaft,
    "mobile": draw_mobile, "counterweight": draw_counterweight,
    "offset": draw_slip, "realign": draw_realign, "doors": draw_doors, "litwindows": draw_litwindows, "weave": draw_weave, "stamps": draw_stamps,
    "galaxy": draw_galaxy, "constellation": draw_constellation, "moons": draw_moons,
    "vase": draw_vase, "sea": draw_sea, "bowl": draw_bowl,
    "rooms": draw_rooms, "households": draw_households,
    "lid": draw_lid, "polish": draw_polish, "tesserae": draw_tesserae,
    "waves": draw_waves, "draught": draw_draught, "adrift": draw_adrift,
    "beam": draw_beam, "fit": draw_fit, "pegs": draw_pegs,
    "nest": draw_nest, "coffers": draw_coffers, "petals": draw_petals,
    "gates": draw_gates, "passage": draw_passage, "windows": draw_windows,
    "exposure": draw_exposure, "fronds": draw_fronds, "pressed": draw_pressed,
    "troupe": draw_troupe, "lanterns": draw_lanterns, "audience": draw_audience,
    "bloom": draw_bloom, "combed": draw_combed, "papers": draw_papers,
    "stream": draw_stream, "confluence": draw_confluence,
}


# ---------------------------------------------------------------- render


def render(raw: dict[str, Any], style: dict[str, Any]) -> str:
    import chart_kit  # noqa: PLC0415 - chart_kit draws bars with this module

    material = str(raw.get("material") or "")
    if material not in MATERIALS:
        raise TextureError(f"unknown material {material!r}; use one of {', '.join(MATERIALS)}")
    name = str(raw.get("id") or "texture-diagram")
    if not re.fullmatch(r"[a-z][a-z0-9-]*-diagram", name):
        raise TextureError(f"id {name!r} must end in `-diagram`")
    box = raw.get("box")
    if not isinstance(box, list) or len(box) != 4 or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in box):
        raise TextureError("box 要是 [x, y, 宽, 高]")
    x, y, w, h = map(float, box)
    if x < 0 or y < 0 or x + w > W or y + h > H or w < 40 or h < 24:
        raise TextureError("box 要在 1280×720 的页面内，至少 40×24")
    sheet = Sheet(raw, (x, y, w, h), name, chart_kit.build_theme(style), random.Random(f"{material}:{raw.get('seed', 1)}"), str(style["palette"]["accent"]).upper(), str(style["palette"].get("surface") or ""))
    MATERIALS[material](sheet)
    bounds = " ".join(_n(v) for v in (x, y, w, h))
    svg = f'<g id="{name}" data-pptx-bounds="{bounds}">\n    ' + "\n    ".join(sheet.parts) + "\n  </g>"
    return chart_kit.legible(svg, style)


SPECIMENS: dict[str, tuple[str, dict[str, Any]]] = {
    "halftone": ("网点：深浅由点的大小决定", {"shape": "circle", "fade": "down", "cell": 13, "box": [440, 184, 400, 400]}),
    "brush": ("一笔浓墨接一笔淡墨，长度就是占比", {"share": 0.341, "box": [100, 340, 1080, 72]}),
    "wash": ("远山的底边化进纸里", {"box": [100, 220, 1080, 300]}),
    "carve": ("年轮由一刀一刀刻出来", {"pattern": "rings", "box": [430, 176, 420, 420]}),
    "scissor": ("一张纸，剪走三分之一", {"share": 0.34, "box": [360, 180, 560, 420]}),
    "isometric": ("在按下和发出之间，多一层停顿", {"focus": "停一下", "box": [300, 176, 680, 424], "layers": [
        {"name": "按下", "note": "动作发生"}, {"name": "停一下", "note": "看清后果"}, {"name": "发出", "note": "不可撤回"}]}),
    "dimension": ("三十年里，只要换四次座面", {"unit": "年", "mark": 30, "focus": "座面", "box": [100, 176, 1080, 420], "items": [
        {"name": "座面", "value": 6, "repeat": 5}, {"name": "靠背条", "value": 30}, {"name": "横档", "value": 32}, {"name": "后腿", "value": 40}]}),
    "drops": ("墨点越大，等得越久", {"box": [100, 176, 1080, 420], "items": [
        {"name": "砍竹", "value": 4, "label": "4 天"}, {"name": "沤竹", "value": 60, "label": "60 天", "dark": True},
        {"name": "蒸煮", "value": 9, "label": "9 天"}, {"name": "抄纸", "value": 16, "label": "16 天"}]}),
    "seal": ("一方印，只刻一个字", {"text": "等", "box": [592, 320, 96, 96]}),
    "overprint": ("两种墨叠在一起，才有第三种颜色", {"share": 0.34, "box": [200, 190, 880, 400]}),
    "gearing": ("五道工序，磨片最久", {'focus': 3, 'box': [60, 40, 1160, 640], 'items': [{'name': '验光', 'value': 24}, {'name': '选架', 'value': 18}, {'name': '磨片', 'value': 60}, {'name': '装架', 'value': 30}, {'name': '校准', 'value': 16}]}),
    "drivetrain": ("一张单，带动四十盘", {'focus': 3, 'unit': '圈', 'box': [60, 40, 1160, 640], 'items': [{'name': '一周一张单', 'value': 1}, {'name': '一天八盘', 'value': 5}, {'name': '一小时一盘', 'value': 40}]}),
    "handsweep": ("一副眼镜，时间花在哪", {'focus': 3, 'unit': '分', 'box': [60, 40, 1160, 640], 'items': [{'name': '验光', 'value': 24}, {'name': '选架', 'value': 18}, {'name': '磨片', 'value': 60}, {'name': '装架', 'value': 30}, {'name': '校准', 'value': 16}]}),
    "tubes": ("面档快坐满了", {'focus': 2, 'box': [80, 100, 1120, 520], 'items': [{'name': '粥档', 'value': 240, 'goal': 500}, {'name': '面档', 'value': 460, 'goal': 500}, {'name': '烤串', 'value': 340, 'goal': 500}, {'name': '糖水', 'value': 180, 'goal': 500}]}),
    "nightline": ("七个钟头里，三个在烤串", {'unit': '小时', 'focus': 3, 'box': [60, 120, 1160, 480], 'items': [{'name': '开灯', 'value': 1, 'shape': 'bulb'}, {'name': '先上粥', 'value': 1, 'shape': 'pot'}, {'name': '串最忙', 'value': 3, 'shape': 'skewers'}, {'name': '来碗面', 'value': 2, 'shape': 'bowl'}, {'name': '收摊', 'value': 1, 'shape': 'cat', 'off': True}]}),
    "signs": ("四十八块招牌，亮着三十六块", {'count': 48, 'done': 36, 'box': [200, 40, 880, 640]}),
    "trays": ("四条街来的人", {'focus': 1, 'box': [60, 60, 1160, 600], 'items': [{'name': '桥头街', 'value': 96}, {'name': '河东巷', 'value': 52}, {'name': '新小区', 'value': 34}, {'name': '镇外', 'value': 18}]}),
    "baskets": ("三段工期", {'focus': 2, 'unit': '天', 'box': [90, 40, 1100, 640], 'items': [{'name': '打桥墩', 'value': 6}, {'name': '铺桥面', 'value': 14}, {'name': '装栏杆', 'value': 4}]}),
    "mats": ("两年入社的户数", {'focus': 2, 'unit': '户', 'box': [100, 60, 1080, 600], 'items': [{'name': '去年', 'value': 12}, {'name': '今年', 'value': 31}]}),
    "flocks": ("四处过夜的椋鸟，六成在老砖窑", {'focus': 4, 'box': [60, 40, 1160, 640], 'items': [{'name': '老码头', 'value': 58}, {'name': '鱼塘', 'value': 96}, {'name': '西堤柳林', 'value': 214}, {'name': '老砖窑', 'value': 332}]}),
    "skein": ("出发十二只，路上又来了四只", {'count': 16, 'joined': 4, 'box': [240, 60, 800, 600]}),
    "perch": ("电线上停了四十八只", {'count': 48, 'marked': 1, 'box': [60, 100, 1160, 520]}),
    "vessels": ("四个季节，冬天追回来", {'focus': 4, 'box': [60, 40, 1160, 640], 'items': [{'name': '春', 'value': 240}, {'name': '夏', 'value': 60}, {'name': '秋', 'value': 180}, {'name': '冬', 'value': 320}]}),
    "daylight": ("影子走一格，坯转一次", {'box': [120, 30, 1040, 660], 'items': [{'name': '搬出来晒', 'value': 9}, {'name': '转一次', 'value': 11}, {'name': '再转一次', 'value': 13}, {'name': '收回屋里', 'value': 15}]}),
    "shelf": ("一窑三十六只，成了三十一只", {'count': 36, 'done': 31, 'box': [300, 30, 680, 660]}),
    "lanes": ("八周以后，阿敏到了对岸", {'focus': 2, 'total': 50, 'unit': '米', 'box': [60, 60, 1160, 600], 'items': [{'name': '小何', 'value': 23}, {'name': '阿敏', 'value': 50}, {'name': '陈伯', 'value': 12}, {'name': '老秦', 'value': 36}]}),
    "depths": ("四个池子，深水区才能跳", {'focus': 4, 'unit': '米', 'box': [80, 60, 1120, 600], 'items': [{'name': '儿童区', 'value': 0.6}, {'name': '浅水区', 'value': 1.2}, {'name': '训练区', 'value': 2}, {'name': '跳水区', 'value': 3.8}]}),
    "floats": ("二十四节课，来了二十一节", {'count': 24, 'done': 21, 'box': [160, 60, 960, 600]}),
    "summits": ("三年爬了四座", {'focus': 4, 'unit': '米', 'box': [60, 50, 1160, 620], 'items': [{'name': '云台山', 'value': 1200}, {'name': '雪宝岭', 'value': 2900}, {'name': '四眼峰', 'value': 4100}, {'name': '青岩峰', 'value': 5380}]}),
    "ropeway": ("四十家店，开了二十六家", {'total': 40, 'done': 26, 'unit': '家', 'box': [60, 50, 1160, 620], 'stops': [{'name': '春', 'value': 8}, {'name': '夏', 'value': 18}]}),
    "pinewood": ("六十个老客户，留下四十七个", {'count': 60, 'standing': 47, 'box': [80, 60, 1120, 600]}),
    "wedges": ("一百块钱，店员分到十五块", {'focus': 4, 'unit': '%', 'box': [60, 50, 1160, 620], 'items': [{'name': '原料', 'value': 35}, {'name': '人工', 'value': 30}, {'name': '房租水电', 'value': 20}, {'name': '分给店员', 'value': 15}]}),
    "sponge": ("六十六分钟，花在哪一层", {'focus': 1, 'unit': ' 分钟', 'box': [140, 40, 1000, 640], 'items': [{'name': '烤胚', 'value': 40}, {'name': '抹奶油', 'value': 15}, {'name': '淋酱', 'value': 11}]}),
    "candles": ("开店第十二年", {'count': 12, 'lit': 12, 'box': [240, 40, 800, 640]}),
    "burnt": ("四个点子各花了多少预算", {'focus': 2, 'unit': '%', 'box': [60, 90, 1160, 540], 'items': [{'name': '店招改版', 'value': 35}, {'name': '线上课', 'value': 80}, {'name': '夜市摊位', 'value': 55}, {'name': '会员日', 'value': 15}]}),
    "matchbox": ("试到第十七次才成", {'count': 20, 'used': 17, 'box': [240, 60, 800, 600]}),
    "kindle": ("一根点着一根", {'focus': 4, 'box': [60, 100, 1160, 520], 'steps': ['写下来', '算成本', '画样子', '试一天']}),
    "paddies": ("四十块田，种上了三十一块", {'count': 40, 'done': 31, 'box': [240, 50, 800, 620]}),
    "stairfields": ("一亩收多少斤", {'focus': 4, 'box': [60, 80, 1160, 580], 'items': [{'name': '第 10 年', 'value': 210}, {'name': '第 20 年', 'value': 270}, {'name': '第 30 年', 'value': 340}, {'name': '第 40 年', 'value': 420}]}),
    "cascade": ("一股水走到最后还剩两成", {'focus': 4, 'unit': '%', 'box': [100, 60, 1080, 600], 'items': [{'name': '山泉', 'value': 100}, {'name': '秧田', 'value': 76}, {'name': '大田', 'value': 48}, {'name': '鱼塘', 'value': 20}]}),
    "openfans": ("四年里卖掉的扇子", {'focus': 4, 'box': [60, 120, 1160, 480], 'items': [{'name': '2022', 'value': 1200}, {'name': '2023', 'value': 1900}, {'name': '2024', 'value': 2600}, {'name': '2025', 'value': 3400}]}),
    "pleats": ("三十六折，画好了二十八折", {'count': 36, 'done': 28, 'box': [180, 80, 920, 560]}),
    "foldscreen": ("四步，要紧的是第三步", {'focus': 3, 'box': [140, 100, 1000, 520], 'items': ['裁纸', '折纸', '穿骨', '上画']}),
    "divebells": ("每多问一轮，说真话的人", {'focus': 4, 'box': [60, 60, 1160, 600], 'items': [{'name': '第一轮', 'value': 4}, {'name': '第二轮', 'value': 11}, {'name': '第三轮', 'value': 19}, {'name': '第四轮', 'value': 27}]}),
    "shoal": ("一百个人里开口的四个", {'count': 100, 'lit': 4, 'box': [240, 60, 800, 600]}),
    "sounding": ("一个为什么，往下问四层", {'focus': 4, 'box': [240, 60, 800, 600], 'items': [{'name': '为什么买得少了', 'value': 10}, {'name': '为什么中午不来', 'value': 20}, {'name': '为什么要等', 'value': 30}, {'name': '只有一台机器', 'value': 40}]}),
    "bookspines": ("四个季度读完几本", {'focus': 4, 'box': [90, 60, 1100, 600], 'items': [{'name': '春天', 'value': 14}, {'name': '夏天', 'value': 19}, {'name': '秋天', 'value': 26}, {'name': '冬天', 'value': 33}]}),
    "bookpile": ("这一年都读了些什么", {'focus': 1, 'unit': '%', 'box': [260, 80, 760, 560], 'items': [{'name': '小说', 'value': 45}, {'name': '历史', 'value': 25}, {'name': '科普', 'value': 18}, {'name': '诗', 'value': 12}]}),
    "bookrack": ("一百零六本，读完九十二本", {'count': 106, 'done': 92, 'box': [240, 60, 800, 600]}),
    "brollies": ("一百个人里，六十四个是来躲雨的", {'count': 100, 'lit': 64, 'box': [240, 40, 800, 640]}),
    "canopyshares": ("雨天进店的人，为什么进来", {'focus': 1, 'unit': '%', 'box': [160, 60, 960, 600], 'items': [{'name': '躲雨', 'value': 45}, {'name': '取货', 'value': 25}, {'name': '等人', 'value': 18}, {'name': '专门来买', 'value': 12}]}),
    "raingauges": ("四个月各下了多少雨", {'focus': 3, 'box': [90, 60, 1100, 600], 'items': [{'name': '四月', 'value': 90}, {'name': '五月', 'value': 150}, {'name': '六月', 'value': 270}, {'name': '七月', 'value': 210}]}),
    "boardsquares": ("六十四个大客户，走了五个", {'count': 64, 'marked': 5, 'box': [320, 40, 640, 640]}),
    "boardlanes": ("四家对手各降了多少", {'focus': 4, 'unit': '%', 'box': [70, 60, 1140, 600], 'items': [{'name': '甲家', 'value': 8}, {'name': '乙家', 'value': 12}, {'name': '丙家', 'value': 19}, {'name': '丁家', 'value': 27}]}),
    "chesslineup": ("四步棋，各走一枚子", {'focus': 4, 'box': [80, 120, 1120, 480], 'items': [{'name': '守老客户', 'piece': 'rook'}, {'name': '换打法', 'piece': 'bishop'}, {'name': '进新城市', 'piece': 'knight'}, {'name': '收产品线', 'piece': 'king'}]}),
    "stampsheet": ("三十六件事，办完了十一件", {'count': 36, 'done': 11, 'box': [330, 40, 620, 640]}),
    "stampstrips": ("四年各开到几家店", {'focus': 4, 'box': [90, 60, 1100, 600], 'items': [{'name': '今年', 'value': 4}, {'name': '明年', 'value': 9}, {'name': '后年', 'value': 16}, {'name': '第三年', 'value': 24}]}),
    "postroute": ("一封信走过的四站", {'focus': 4, 'box': [80, 140, 1120, 420], 'items': ['写一页', '封起来', '寄存', '三年后拆']}),
    "kiteheights": ("四座城的收入各有多高", {'focus': 4, 'box': [90, 40, 1100, 640], 'items': [{'name': '第一座城', 'value': 120}, {'name': '第二座城', 'value': 210}, {'name': '第三座城', 'value': 340}, {'name': '第四座城', 'value': 520}]}),
    "kiteflock": ("四十个试点，飞起来三十一个", {'count': 40, 'lit': 31, 'box': [260, 40, 760, 640]}),
    "kitetail": ("做一只风筝要四步", {'focus': 4, 'box': [70, 140, 1140, 420], 'items': ['扎骨架', '糊白纸', '画花样', '顺风放']}),
    "vinylstacks": ("四年各卖出多少张", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '第一年', 'value': 600}, {'name': '第四年', 'value': 1500}, {'name': '第七年', 'value': 2600}, {'name': '第十年', 'value': 4200}]}),
    "vinylcrate": ("四十位会员，回来了三十一位", {'count': 40, 'lit': 31, 'box': [200, 40, 880, 640]}),
    "vinylsongs": ("一场演出分四段", {'box': [120, 80, 1040, 560], 'items': ['开场', '三支乐队', '换台', '返场']}),
    "flapstrips": ("四场各有多少人报名", {'focus': 4, 'box': [60, 80, 1160, 560], 'items': [{'name': '三月', 'value': 120}, {'name': '六月', 'value': 260}, {'name': '八月', 'value': 410}, {'name': '十月', 'value': 780}]}),
    "flapwall": ("九十天，过了五十二天", {'count': 90, 'lit': 52, 'box': [260, 40, 760, 640]}),
    "flaptable": ("发布前的四件事", {'focus': 1, 'box': [140, 120, 1000, 480], 'items': [{'time': '一月', 'name': '先立项目', 'state': '正点'}, {'time': '三月', 'name': '招齐六人', 'state': '候车'}, {'time': '六月', 'name': '试跑两城', 'state': '候车'}, {'time': '十二月', 'name': '全线开通', 'state': '待定'}]}),
    "tangramshare": ("人手分给了谁", {'focus': 1, 'box': [80, 60, 1100, 560], 'items': [{'name': '产品', 'value': 40}, {'name': '工程', 'value': 25}, {'name': '运营', 'value': 15}, {'name': '设计', 'value': 12}, {'name': '客服', 'value': 8}]}),
    "tangrambars": ("四季各拼成了几件事", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '春', 'value': 9}, {'name': '夏', 'value': 14}, {'name': '秋', 'value': 22}, {'name': '冬', 'value': 31}]}),
    "tangramcount": ("四十件事，三十一件一起做", {'count': 40, 'lit': 31, 'box': [200, 40, 880, 640]}),
    "harborstacks": ("四年各发了多少箱", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '第一年', 'value': 420}, {'name': '第二年', 'value': 980}, {'name': '第四年', 'value': 1900}, {'name': '第六年', 'value': 3600}]}),
    "harboryard": ("四十箱，到了三十七箱", {'count': 40, 'lit': 37, 'box': [200, 40, 880, 640]}),
    "harborroute": ("一箱货走到第三步", {'focus': 3, 'box': [60, 180, 1160, 360], 'items': ['装箱', '上船', '过海', '到港']}),
    "lampstrings": ("夜里开门的店，四年各几家", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '开街前', 'value': 9}, {'name': '第一年', 'value': 14}, {'name': '第二年', 'value': 23}, {'name': '第三年', 'value': 41}]}),
    "lampwall": ("四十八盏，亮着四十一盏", {'count': 48, 'lit': 41, 'box': [260, 40, 760, 640]}),
    "lamprope": ("一条街亮到第三步", {'focus': 3, 'box': [60, 150, 1160, 420], 'items': ['修屋顶', '接电线', '挂灯笼', '开门']}),
    "flasklevels": ("四次试验，香气各留几小时", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '第一次', 'value': 1}, {'name': '第三次', 'value': 2.5}, {'name': '第六次', 'value': 4}, {'name': '第九次', 'value': 8}]}),
    "flaskrack": ("六十支样品，成了九支", {'count': 60, 'lit': 9, 'box': [200, 40, 880, 640]}),
    "flaskchain": ("配方走到第三步", {'focus': 3, 'box': [60, 150, 1160, 420], 'items': ['称重', '混匀', '加热', '静置']}),
    "steampiles": ("四周各卖多少笼", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '第一周', 'value': 120}, {'name': '第四周', 'value': 260}, {'name': '第八周', 'value': 480}, {'name': '第十二周', 'value': 860}]}),
    "steamspread": ("三十六单，好了三十三笼", {'count': 36, 'lit': 33, 'box': [300, 40, 680, 640]}),
    "steamcourse": ("出餐走到第三步", {'focus': 3, 'box': [60, 150, 1160, 420], 'items': ['揉面', '包馅', '上笼', '端桌']}),
    "herbjars": ("一百条客诉各说什么", {'focus': 1, 'box': [110, 40, 1060, 640], 'items': [{'name': '等太久', 'value': 46}, {'name': '说不清', 'value': 28}, {'name': '发错货', 'value': 17}, {'name': '退款慢', 'value': 9}]}),
    "drawerwall": ("四十八步流程，卡在六处", {'count': 48, 'lit': 6, 'box': [220, 40, 840, 640]}),
    "herbpackets": ("整改走到第三步", {'focus': 3, 'box': [60, 180, 1160, 360], 'items': ['问清楚', '抓一味', '试两周', '再复查']}),
    "pianostrings": ("合得上的次数，越来越多", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '第一月', 'value': 12}, {'name': '第二月', 'value': 31}, {'name': '第三月', 'value': 58}, {'name': '第一百天', 'value': 86}]}),
    "pianokeys": ("二十八件活，返工三件", {'count': 28, 'lit': 3, 'box': [220, 40, 840, 640]}),
    "melody": ("磨合走到第三步", {'focus': 3, 'box': [60, 180, 1160, 360], 'items': ['听一听', '对个音', '慢慢练', '合起来']}),
    "honeyjars": ("一季比一季满", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '春天', 'value': 12}, {'name': '夏天', 'value': 35}, {'name': '秋天', 'value': 61}, {'name': '年底', 'value': 93}]}),
    "combfill": ("一百篇，还差七篇", {'count': 100, 'lit': 93, 'box': [180, 40, 920, 640]}),
    "beeline": ("飞到第三朵了", {'focus': 3, 'box': [60, 120, 1160, 460], 'items': ['去问人', '写下来', '试一遍', '放进库']}),
    "wheelturns": ("夏天的夜里，差一点坐满", {'focus': 3, 'unit': '%', 'box': [60, 60, 1160, 600], 'items': [{'name': '冬', 'value': 22}, {'name': '春', 'value': 46}, {'name': '夏', 'value': 91}, {'name': '秋', 'value': 63}]}),
    "gondolas": ("三十个舱，五个换轴", {'count': 30, 'lit': 5, 'box': [240, 30, 800, 660]}),
    "ferrisrim": ("一年转到夏天", {'focus': 3, 'box': [60, 160, 1160, 400], 'items': ['冬天检修', '春天试灯', '夏天加班', '秋天清点']}),
    "capsulejar": ("每一百颗，放五只兔子", {'focus': 4, 'unit': '颗', 'box': [90, 50, 1100, 600], 'items': [{'name': '小鸭', 'value': 45}, {'name': '小猪', 'value': 30}, {'name': '小鲸', 'value': 20}, {'name': '兔子', 'value': 5}]}),
    "capsuletubes": ("四箱抽下来，第四箱坏得最多", {'focus': 4, 'unit': '颗', 'box': [110, 40, 1060, 640], 'items': [{'name': '第一箱', 'value': 2}, {'name': '第二箱', 'value': 3}, {'name': '第三箱', 'value': 1}, {'name': '第四箱', 'value': 8}]}),
    "capsuleslide": ("抽检走到第二步", {'focus': 2, 'box': [60, 80, 1160, 560], 'items': ['随手抽', '当面拧', '分开数', '照实记']}),
    "dominolanes": ("停得越久，倒得越多", {'focus': 3, 'total': 5, 'box': [340, 180, 600, 360], 'items': [{'name': '一小时', 'value': 1}, {'name': '两小时', 'value': 2}, {'name': '四小时', 'value': 4}]}),
    "dominorun": ("三十六单，退了四单", {'count': 36, 'lit': 4, 'box': [220, 40, 840, 640]}),
    "knockon": ("倒到第三步，拦住了", {'focus': 3, 'box': [60, 160, 1160, 440], 'items': ['冷库停了', '奶油化了', '门店补货', '照常开门']}),
    "ballroll": ("试用的门店，一周比一周多", {'focus': 4, 'box': [90, 60, 1100, 600], 'items': [{'name': '第一周', 'value': 4}, {'name': '第三周', 'value': 12}, {'name': '第五周', 'value': 21}, {'name': '第七周', 'value': 34}]}),
    "tenrack": ("四十家门店，还剩六家", {'count': 40, 'lit': 6, 'box': [300, 30, 680, 660]}),
    "cushionroute": ("一杆球，走四步", {'focus': 4, 'box': [60, 150, 1160, 400], 'items': ['看清楚', '瞄一库', '打一杆', '留位置']}),
    "beamreach": ("出事之前，越来越早看见", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '一季度', 'value': 8}, {'name': '二季度', 'value': 19}, {'name': '三季度', 'value': 34}, {'name': '四季度', 'value': 52}]}),
    "beamsweep": ("二十五项服务，十八项夜里有人看", {'count': 25, 'lit': 18, 'box': [300, 20, 680, 680]}),
    "lampstairs": ("夜里一声响，走到第三步", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['看一眼', '叫到人', '守到修好', '记下来']}),
    "zipbars": ("每个月往上拉一截", {'focus': 4, 'box': [110, 40, 1060, 640], 'items': [{'name': '一月', 'value': 9}, {'name': '二月', 'value': 14}, {'name': '三月', 'value': 21}, {'name': '四月', 'value': 27}]}),
    "ziprun": ("三十项，对齐了二十一项", {'count': 30, 'lit': 21, 'box': [40, 200, 1200, 320]}),
    "zipsteps": ("拉到第三步了", {'focus': 3, 'box': [60, 150, 1160, 420], 'items': ['摆出来', '认第一条', '一周三条', '写进手册']}),
    "pencilbars": ("四笔钱各剩几成", {'focus': 4, 'unit': '%', 'box': [110, 40, 1060, 640], 'items': [{'name': '培训', 'value': 80}, {'name': '活动', 'value': 50}, {'name': '投放', 'value': 32}, {'name': '差旅', 'value': 20}]}),
    "pencilrun": ("十成，还剩五成", {'count': 10, 'lit': 5, 'box': [40, 200, 1200, 320]}),
    "pencilsteps": ("画到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['挑一支', '削尖', '画完', '收好']}),
    "platestack": ("四个季度各拿了几个", {'focus': 4, 'box': [70, 60, 1140, 600], 'items': [{'name': '三季度', 'value': 9}, {'name': '四季度', 'value': 8}, {'name': '一季度', 'value': 6}, {'name': '二季度', 'value': 5}]}),
    "beltseats": ("十二个位子，还有七碟", {'count': 12, 'lit': 7, 'box': [60, 140, 1160, 440]}),
    "beltsteps": ("走到第三步了", {'focus': 3, 'box': [60, 160, 1160, 420], 'items': ['摆上', '标好', '拿走', '叠起']}),
    "sandtubes": ("四件事各要几天", {'focus': 1, 'unit': '天', 'box': [70, 40, 1140, 620], 'items': [{'name': '联调', 'value': 20}, {'name': '测试', 'value': 15}, {'name': '培训', 'value': 10}, {'name': '上线', 'value': 5}]}),
    "sandglass": ("十周，还剩三周", {'count': 10, 'lit': 3, 'box': [340, 40, 600, 640]}),
    "sandsteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 460], 'items': ['砍掉', '联调', '测试', '上线']}),
    "targetstrips": ("四个大区，预测各偏多少", {'focus': 4, 'unit': '%', 'box': [70, 40, 1140, 620], 'items': [{'name': '华东', 'value': 3}, {'name': '华北', 'value': 5}, {'name': '华南', 'value': 9}, {'name': '西南', 'value': 12}]}),
    "targethits": ("十二次，中了九次", {'count': 12, 'lit': 9, 'box': [120, 50, 1040, 600]}),
    "targetsteps": ("做到第三轮了", {'focus': 3, 'box': [60, 140, 1160, 420], 'items': ['第一轮', '第二轮', '第三轮', '第四轮']}),
    "balloonclimb": ("四个部门各停了几件", {'focus': 1, 'unit': '件', 'box': [70, 40, 1140, 620], 'items': [{'name': '运营', 'value': 5}, {'name': '产品', 'value': 4}, {'name': '市场', 'value': 2}, {'name': '客服', 'value': 1}]}),
    "ballast": ("六件老事，停了三件", {'count': 6, 'lit': 3, 'box': [120, 40, 1040, 630]}),
    "balloonsteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['盘点', '停一件', '再停一件', '复盘']}),
    "blocktowers": ("哪个部门的手续最多", {'focus': 1, 'unit': '道', 'box': [70, 40, 1140, 620], 'items': [{'name': '法务', 'value': 11}, {'name': '采购', 'value': 9}, {'name': '财务', 'value': 7}, {'name': '行政', 'value': 5}]}),
    "blockcount": ("三十六道，抽掉四道", {'count': 36, 'lit': 32, 'box': [120, 30, 1040, 650]}),
    "blocksteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['盘点', '停一道', '再停一道', '复盘']}),
    "dollrow": ("退货的理由，尺码最大", {'focus': 1, 'unit': '单', 'box': [70, 40, 1140, 620], 'items': [{'name': '尺码不准', 'value': 120}, {'name': '和图不一样', 'value': 76}, {'name': '等太久', 'value': 52}, {'name': '包装破了', 'value': 30}]}),
    "dollcount": ("三十个为什么，十二个问到了底", {'count': 30, 'lit': 12, 'box': [140, 50, 1000, 620]}),
    "dollsteps": ("问到第三层了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['看外面', '问一层', '再问一层', '改里面']}),
    "scarfrow": ("返工最久的，是需求没说清", {'focus': 1, 'unit': '小时', 'box': [70, 40, 1140, 620], 'items': [{'name': '需求没说清', 'value': 18}, {'name': '设计改稿', 'value': 12}, {'name': '接口对不上', 'value': 8}, {'name': '文案漏写', 'value': 5}]}),
    "stitchcount": ("六十个问题，二十四个补好了", {'count': 60, 'lit': 24, 'box': [240, 30, 800, 660]}),
    "knitsteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['停下来', '找漏针', '往下拆', '挑上来']}),
    "carqueue": ("产品组一口气停了九辆", {'focus': 1, 'unit': '个', 'box': [70, 60, 1140, 600], 'items': [{'name': '产品组', 'value': 9}, {'name': '市场组', 'value': 6}, {'name': '运营组', 'value': 5}, {'name': '设计组', 'value': 3}]}),
    "lotcount": ("二十四个位，停了十八辆", {'count': 24, 'lit': 18, 'box': [140, 40, 1000, 640]}),
    "lotsteps": ("第三辆正开出来", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['数车位', '排先后', '开走一辆', '再看一遍']}),
    "lollyrow": ("新人券只剩四天", {'focus': 4, 'unit': '天', 'box': [70, 40, 1140, 620], 'items': [{'name': '会员券', 'value': 24}, {'name': '运费券', 'value': 15}, {'name': '满减券', 'value': 9}, {'name': '新人券', 'value': 4}]}),
    "lollycount": ("三十天，过了十天", {'count': 30, 'lit': 20, 'box': [140, 30, 1000, 660]}),
    "lollysteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['列出来', '挑一张', '先用掉', '再提醒']}),
    "tuberow": ("服务器最长", {'focus': 1, 'unit': '万', 'box': [70, 60, 1140, 600], 'items': [{'name': '服务器', 'value': 8}, {'name': '外包', 'value': 5}, {'name': '差旅', 'value': 4}, {'name': '办公', 'value': 2}]}),
    "tubecount": ("十项压了四项", {'count': 10, 'lit': 6, 'box': [140, 30, 1000, 660]}),
    "tubesteps": ("做到第三步了", {'focus': 3, 'box': [60, 110, 1160, 500], 'items': ['列出来', '排好序', '卷一格', '够了就停']}),
    "beadrow": ("电费省得最多", {'focus': 1, 'unit': '元', 'box': [70, 40, 1140, 620], 'items': [{'name': '电费', 'value': 4800}, {'name': '耗材', 'value': 3600}, {'name': '快递', 'value': 2700}, {'name': '加班餐', 'value': 1770}]}),
    "beadcount": ("三十天，22 天没超支", {'count': 30, 'lit': 22, 'box': [140, 30, 1000, 660]}),
    "beadsteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['记下来', '归个类', '加上去', '再对账']}),
    "pinrow": ("东区签得最多", {'focus': 1, 'unit': '家', 'box': [70, 40, 1140, 620], 'items': [{'name': '东区', 'value': 48}, {'name': '西区', 'value': 36}, {'name': '南区', 'value': 27}, {'name': '北区', 'value': 15}]}),
    "pincount": ("四十个客户，拜访完 31 个", {'count': 40, 'lit': 31, 'box': [140, 30, 1000, 660]}),
    "pinsteps": ("做到第三步了", {'focus': 3, 'box': [60, 120, 1160, 480], 'items': ['看一看', '瞄准了', '推出去', '再补一球']}),
    "towelrow": ("牛仔裤最难干", {'focus': 4, 'unit': '小时', 'box': [70, 40, 1140, 620], 'items': [{'name': '衬衫', 'value': 3}, {'name': '毛巾', 'value': 5}, {'name': '卫衣', 'value': 8}, {'name': '牛仔裤', 'value': 12}]}),
    "sockcount": ("二十只袜子，干了 12 只", {'count': 20, 'lit': 12, 'box': [140, 30, 1000, 660]}),
    "drysteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['洗干净', '抖开晾', '等它干', '收回来']}),
    "caserow": ("妈妈那只最重", {'focus': 1, 'unit': '公斤', 'box': [70, 40, 1140, 620], 'items': [{'name': '妈妈', 'value': 23}, {'name': '爸爸', 'value': 18}, {'name': '我', 'value': 12}, {'name': '妹妹', 'value': 7}]}),
    "rollcount": ("二十四格，装了 18 件", {'count': 24, 'lit': 18, 'box': [140, 30, 1000, 660]}),
    "packsteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['摊开', '挑一遍', '叠整齐', '合上']}),
    "eggrow": ("四月孵出来最多", {'focus': 1, 'unit': '只', 'box': [70, 40, 1140, 620], 'items': [{'name': '四月', 'value': 48}, {'name': '三月', 'value': 35}, {'name': '二月', 'value': 22}, {'name': '一月', 'value': 12}]}),
    "broodcount": ("二十四个蛋，出来 5 只", {'count': 24, 'lit': 5, 'box': [140, 30, 1000, 660]}),
    "hatchsteps": ("已经啄开口了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['挑好蛋', '焐暖和', '等日子', '自己出来']}),
    "shaftrow": ("早上等得最久", {'focus': 1, 'unit': '秒', 'box': [70, 40, 1140, 620], 'items': [{'name': '早上', 'value': 95}, {'name': '中午', 'value': 60}, {'name': '下午', 'value': 42}, {'name': '晚上', 'value': 25}]}),
    "buttoncount": ("二十四层，亮着 9 个", {'count': 24, 'lit': 9, 'box': [140, 30, 1000, 660]}),
    "ridesteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['按一下', '等一等', '走进去', '到了下']}),
    "piecerow": ("会场的事最多", {'focus': 1, 'unit': '项', 'box': [70, 40, 1140, 620], 'items': [{'name': '会场', 'value': 8}, {'name': '嘉宾', 'value': 6}, {'name': '物料', 'value': 4}, {'name': '宣传', 'value': 2}]}),
    "piececount": ("二十块，拼好 19 块", {'count': 20, 'lit': 19, 'box': [140, 30, 1000, 660]}),
    "piecesteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['拼四边', '分颜色', '对形状', '补空位']}),
    "cargorow": ("数据这一节最重", {'focus': 1, 'unit': '项', 'box': [70, 40, 1140, 620], 'items': [{'name': '数据', 'value': 9}, {'name': '支付', 'value': 6}, {'name': '登录', 'value': 4}, {'name': '推送', 'value': 2}]}),
    "wagoncount": ("四十节，装好 28 节", {'count': 40, 'lit': 28, 'box': [140, 30, 1000, 660]}),
    "couplesteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['排顺序', '接起来', '试一段', '就发车']}),
    "boardrow": ("交付最短", {'focus': 4, 'unit': '%', 'box': [70, 40, 1140, 620], 'items': [{'name': '设计', 'value': 92}, {'name': '开发', 'value': 85}, {'name': '测试', 'value': 78}, {'name': '交付', 'value': 46}]}),
    "pailcount": ("二十四只，满 17 只", {'count': 24, 'lit': 17, 'box': [140, 30, 1000, 660]}),
    "mendsteps": ("做到第三步了", {'focus': 3, 'box': [60, 100, 1160, 520], 'items': ['量一遍', '找短板', '补一块', '再装水']}),
    "keyrow": ("分批交付省得最多", {'focus': 4, 'unit': '天', 'box': [70, 40, 1140, 620], 'items': [{'name': '换供应商', 'value': 5}, {'name': '改流程', 'value': 7}, {'name': '加人手', 'value': 9}, {'name': '分批交付', 'value': 12}]}),
    "keycount": ("二十四把，能用 3 把", {'count': 24, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "locksteps": ("做到第三步了", {'focus': 3, 'box': [60, 60, 1160, 600], 'items': ['找办法', '一个个试', '开一把', '都配上']}),
    "postrow": ("总部接上的最多", {'focus': 1, 'unit': '组', 'box': [70, 40, 1140, 620], 'items': [{'name': '总部', 'value': 42}, {'name': '华东', 'value': 30}, {'name': '华南', 'value': 24}, {'name': '西部', 'value': 12}]}),
    "bulbcount": ("二十四盏，亮 18 盏", {'count': 24, 'lit': 18, 'box': [140, 30, 1000, 660]}),
    "lightsteps": ("做到第三步了", {'focus': 3, 'box': [60, 60, 1160, 600], 'items': ['量一量', '接起来', '试一盏', '全打开']}),
    "neckrow": ("城东长得最快", {'focus': 1, 'unit': '%', 'box': [70, 40, 1140, 620], 'items': [{'name': '城东', 'value': 42}, {'name': '城南', 'value': 30}, {'name': '城西', 'value': 24}, {'name': '城北', 'value': 18}]}),
    "birdcount": ("二十四只，蓝的 16 只", {'count': 24, 'lit': 16, 'box': [140, 30, 1000, 660]}),
    "tallsteps": ("做到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['量一量', '定个数', '长一截', '比一比']}),
    "ballrow": ("城东店滚得最大", {'focus': 1, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '城东店', 'value': 260}, {'name': '城南店', 'value': 180}, {'name': '城西店', 'value': 120}, {'name': '城北店', 'value': 80}]}),
    "snowmen": ("二十四个，围红围巾的 17 个", {'count': 24, 'lit': 17, 'box': [140, 30, 1000, 660]}),
    "rollsteps": ("滚到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['捏一个', '推一段', '滚一圈', '看一看']}),
    "coinrow": ("外卖省得最多", {'focus': 1, 'unit': ' 元', 'box': [70, 40, 1140, 620], 'items': [{'name': '外卖', 'value': 420}, {'name': '打车', 'value': 300}, {'name': '订阅', 'value': 240}, {'name': '咖啡', 'value': 180}]}),
    "coincount": ("二十四周，存了 16 周", {'count': 24, 'lit': 16, 'box': [140, 30, 1000, 660]}),
    "fillsteps": ("攒到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['定个数', '先存', '数一数', '再花']}),
    "lamprow": ("第四周放行最多", {'focus': 4, 'unit': ' 个', 'box': [70, 40, 1140, 620], 'items': [{'name': '第 1 周', 'value': 5}, {'name': '第 2 周', 'value': 6}, {'name': '第 3 周', 'value': 8}, {'name': '第 4 周', 'value': 12}]}),
    "lampcount": ("二十四盏，亮了 15 盏", {'count': 24, 'lit': 15, 'box': [140, 30, 1000, 660]}),
    "gosteps": ("走到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['看一看', '排个队', '放一个', '记一笔']}),
    "armrow": ("客服最忙", {'focus': 1, 'unit': ' 时', 'box': [70, 40, 1140, 620], 'items': [{'name': '客服', 'value': 42}, {'name': '运营', 'value': 36}, {'name': '设计', 'value': 28}, {'name': '财务', 'value': 18}]}),
    "pupcount": ("二十四件活，接住 19 件", {'count': 24, 'lit': 19, 'box': [140, 30, 1000, 660]}),
    "holdsteps": ("接到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['列出来', '分下去', '接一把', '放下来']}),
    "barrow": ("朋友介绍最管用", {'focus': 1, 'unit': ' 位', 'box': [70, 40, 1140, 620], 'items': [{'name': '朋友介绍', 'value': 12}, {'name': '社群', 'value': 8}, {'name': '到店', 'value': 6}, {'name': '海报', 'value': 4}]}),
    "clipcount": ("二十四位，留下 17 位", {'count': 24, 'lit': 17, 'box': [140, 30, 1000, 660]}),
    "pullsteps": ("做到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['找对人', '谢一声', '请他带', '好好留']}),
    "climbrow": ("四月爬得最高", {'focus': 4, 'unit': ' 公里', 'box': [70, 40, 1140, 620], 'items': [{'name': '一月', 'value': 2}, {'name': '二月', 'value': 3}, {'name': '三月', 'value': 3}, {'name': '四月', 'value': 5}]}),
    "snailcount": ("三十天，走了 26 天", {'count': 30, 'lit': 26, 'box': [140, 30, 1000, 660]}),
    "crawlsteps": ("爬到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['看终点', '分小段', '每天走', '到头歇']}),
    "groundrow": ("曼谷卖得最好", {'focus': 3, 'unit': ' 万', 'box': [70, 40, 1140, 620], 'items': [{'name': '上海', 'value': 36}, {'name': '成都', 'value': 28}, {'name': '曼谷', 'value': 44}, {'name': '东京', 'value': 20}]}),
    "chameleoncount": ("二十四家店，换了 18 家", {'count': 24, 'lit': 18, 'box': [140, 30, 1000, 660]}),
    "groundsteps": ("走到第三块了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['看', '问', '换', '守']}),
    "antpiles": ("第三天搬得最多", {'focus': 3, 'unit': ' 箱', 'box': [70, 40, 1140, 620], 'items': [{'name': '第一天', 'value': 260}, {'name': '第二天', 'value': 420}, {'name': '第三天', 'value': 520}]}),
    "antcount": ("四十趟，搬完 34 趟", {'count': 40, 'lit': 34, 'box': [140, 30, 1000, 660]}),
    "antsteps": ("搬到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['切', '分', '搬', '清']}),
    "owlposts": ("凌晨三点来电最多", {'focus': 3, 'unit': ' 通', 'box': [70, 40, 1140, 620], 'items': [{'name': '23 点', 'value': 6}, {'name': '1 点', 'value': 9}, {'name': '3 点', 'value': 14}, {'name': '5 点', 'value': 8}]}),
    "owlcount": ("二十六次，24 次到得及时", {'count': 26, 'lit': 24, 'box': [140, 30, 1000, 660]}),
    "moonsteps": ("夜班到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['听', '看', '叫', '记']}),
    "coffeefunnel": ("每滤一层，剩下不到一半", {'focus': 4, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '线索', 'value': 1000}, {'name': '聊过', 'value': 420}, {'name': '报价', 'value': 190}, {'name': '成交', 'value': 86}]}),
    "beancount": ("一百颗里留下 9 颗", {'count': 100, 'lit': 9, 'box': [140, 30, 1000, 660]}),
    "poursteps": ("倒到第三杯了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['磨', '闷', '倒', '等']}),
    "leaprow": ("四季度跳得最高", {'focus': 4, 'unit': ' 百万', 'box': [70, 40, 1140, 620], 'items': [{'name': '一季度', 'value': 1}, {'name': '二季度', 'value': 2}, {'name': '三季度', 'value': 3}, {'name': '四季度', 'value': 4}]}),
    "kangaroocount": ("二十四个城市，进了 20 个", {'count': 24, 'lit': 20, 'box': [140, 30, 1000, 660]}),
    "hopsteps": ("跳到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['蹲', '蹬', '跃', '落']}),
    "cratepiles": ("越到后面放得越多", {'focus': 4, 'unit': ' 成', 'box': [70, 40, 1140, 620], 'items': [{'name': '第一批', 'value': 1}, {'name': '第二批', 'value': 2}, {'name': '第三批', 'value': 3}, {'name': '第四批', 'value': 4}]}),
    "parachutecount": ("三十六次，35 次稳稳落地", {'count': 36, 'lit': 35, 'box': [140, 30, 1000, 660]}),
    "landsteps": ("落到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['查', '放', '看', '落']}),
    "tornstrips": ("会再买的有 58 人", {'focus': 3, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '说满意', 'value': 62}, {'name': '会推荐', 'value': 35}, {'name': '会再买', 'value': 58}, {'name': '真满意', 'value': 12}]}),
    "tornscraps": ("三十六份好评，真心写的 8 份", {'count': 36, 'lit': 8, 'box': [140, 30, 1000, 660]}),
    "tornlayers": ("撕到第三层了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['问', '听', '撕', '改']}),
    "opartbulges": ("十个新客，四个来自短视频", {'focus': 2, 'unit': '%', 'box': [70, 40, 1140, 620], 'items': [{'name': '老客推荐', 'value': 18}, {'name': '短视频', 'value': 40}, {'name': '线下活动', 'value': 25}, {'name': '公众号', 'value': 11}]}),
    "opartdiscs": ("三十六个产品，先看 7 个", {'count': 36, 'lit': 7, 'box': [140, 30, 1000, 660]}),
    "opartswell": ("盯到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['列', '比', '盯', '押']}),
    "heatspots": ("大家最想看的，是退货说明", {'focus': 3, 'unit': '%', 'box': [70, 40, 1140, 620], 'items': [{'name': '商品图', 'value': 17}, {'name': '标题', 'value': 9}, {'name': '退货说明', 'value': 38}, {'name': '客服', 'value': 6}]}),
    "heatcount": ("三天以后，还有 28 位在聊", {'count': 36, 'lit': 28, 'box': [140, 30, 1000, 660]}),
    "heatsteps": ("热到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['邀', '聊', '留', '约']}),
    "dottrees": ("老客介绍，长成最大的一棵", {'focus': 4, 'unit': '', 'box': [70, 40, 1140, 620], 'items': [{'name': '地推', 'value': 220}, {'name': '广告', 'value': 360}, {'name': '内容', 'value': 560}, {'name': '老客介绍', 'value': 1000}]}),
    "dotflowers": ("三十六位店长，31 位留满一年", {'count': 36, 'lit': 31, 'box': [140, 30, 1000, 660]}),
    "dotsteps": ("攒到第三步，看得出样子了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['点', '攒', '连', '看']}),
    "scanbottles": ("问题最多的是合同", {'focus': 2, 'unit': ' 项', 'box': [70, 40, 1140, 620], 'items': [{'name': '流程', 'value': 12}, {'name': '合同', 'value': 21}, {'name': '系统', 'value': 8}, {'name': '权限', 'value': 15}]}),
    "scanthings": ("三十五项里，32 项没问题", {'count': 35, 'lit': 32, 'box': [140, 30, 1000, 660]}),
    "scanbelt": ("第三只正在过机器", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['放', '过', '看', '开']}),
    "receiptslips": ("出差最费钱，花掉四成", {'focus': 1, 'unit': ' 万', 'box': [70, 40, 1140, 620], 'items': [{'name': '差旅', 'value': 48}, {'name': '云服务', 'value': 30}, {'name': '招聘', 'value': 20}, {'name': '培训', 'value': 12}]}),
    "receiptcount": ("一年五十二周，26 周在开会", {'count': 52, 'lit': 26, 'box': [140, 30, 1000, 660]}),
    "receiptprint": ("打到第三行了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['记', '加', '看', '删']}),
    "lightdoors": ("夏天来的人最多", {'focus': 2, 'unit': ' 万', 'box': [70, 40, 1140, 620], 'items': [{'name': '春天', 'value': 12}, {'name': '夏天', 'value': 26}, {'name': '秋天', 'value': 18}, {'name': '冬天', 'value': 9}]}),
    "lightpanes": ("三十天里，9 天亮着灯", {'count': 30, 'lit': 9, 'box': [140, 30, 1000, 660]}),
    "lightopening": ("开到第三步，窗全打开了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['关', '看', '开', '守']}),
    "cowedges": ("合同审批最拖", {'focus': 2, 'unit': ' 天', 'box': [70, 40, 1140, 620], 'items': [{'name': '招聘', 'value': 6}, {'name': '合同', 'value': 18}, {'name': '采购', 'value': 12}, {'name': '报销', 'value': 8}]}),
    "cosplits": ("二十七道关，劈开 9 道", {'count': 27, 'lit': 9, 'box': [140, 30, 1000, 660]}),
    "codriving": ("打到第三步，裂开了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['找', '问', '砍', '并']}),
    "memphistowers": ("好点子大多是聊出来的", {'focus': 2, 'unit': ' 个', 'box': [70, 40, 1140, 620], 'items': [{'name': '散步', 'value': 16}, {'name': '闲聊', 'value': 46}, {'name': '白板', 'value': 22}, {'name': '开会', 'value': 9}]}),
    "memphistiles": ("四十个点子，留下 5 个", {'count': 40, 'lit': 5, 'box': [140, 30, 1000, 660]}),
    "memphisstack": ("叠到第三块了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['攒', '挑', '搭', '试']}),
    "linkclimbs": ("小程序走得最远", {'focus': 2, 'unit': ' 步', 'box': [70, 40, 1140, 620], 'items': [{'name': '会员日', 'value': 13}, {'name': '小程序', 'value': 20}, {'name': '新仓库', 'value': 16}, {'name': '海外站', 'value': 10}]}),
    "linkstars": ("二十四个目标，连成了 14 颗", {'count': 24, 'lit': 14, 'box': [140, 30, 1000, 660]}),
    "linkboat": ("第三步，看出是条船了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['点', '连', '猜', '涂']}),
    "mazetowers": ("买样东西最绕", {'focus': 2, 'unit': ' 步', 'box': [70, 40, 1140, 620], 'items': [{'name': '合同', 'value': 48}, {'name': '采购', 'value': 64}, {'name': '招聘', 'value': 36}, {'name': '报销', 'value': 24}]}),
    "mazeknots": ("三十个新人，7 个自己走通", {'count': 30, 'lit': 7, 'box': [140, 30, 1000, 660]}),
    "mazewalk": ("第三步，走出来了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['画', '走', '拆', '看']}),
    "foldstrips": ("报销折得最多", {'focus': 2, 'unit': ' 步', 'box': [70, 40, 1140, 620], 'items': [{'name': '采购', 'value': 8}, {'name': '报销', 'value': 12}, {'name': '用章', 'value': 6}, {'name': '请假', 'value': 3}]}),
    "foldplanes": ("二十八张纸，飞起来 16 架", {'count': 28, 'lit': 16, 'box': [140, 30, 1000, 660]}),
    "foldsteps": ("第三步，成了一只鹤", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['压', '折', '飞', '教']}),
    "impossiblepillars": ("催得越急，返工越久", {'focus': 4, 'unit': ' 小时', 'box': [70, 40, 1140, 620], 'items': [{'name': '不催', 'value': 10}, {'name': '催一次', 'value': 14}, {'name': '催三次', 'value': 32}, {'name': '天天催', 'value': 48}]}),
    "impossiblecount": ("三十六个项目，29 个超了期", {'count': 36, 'lit': 29, 'box': [140, 30, 1000, 660]}),
    "impossiblestairs": ("走到第三级了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['列', '排', '放', '说']}),
    "kaleidoflowers": ("换个问法，答案多出二十种", {'focus': 4, 'unit': ' 种', 'box': [70, 40, 1140, 620], 'items': [{'name': '满意吗', 'value': 4}, {'name': '打几分', 'value': 6}, {'name': '哪里不好', 'value': 9}, {'name': '用给我看', 'value': 24}]}),
    "kaleidocount": ("三十位客户，24 位说了新东西", {'count': 30, 'lit': 24, 'box': [140, 30, 1000, 660]}),
    "kaleidoopen": ("开到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['记', '换', '试', '留']}),
    "popupstacks": ("一天被打断 41 次，群消息占一半", {'focus': 1, 'unit': ' 次', 'box': [70, 40, 1140, 620], 'items': [{'name': '群消息', 'value': 21}, {'name': '邮件', 'value': 8}, {'name': '弹窗', 'value': 6}, {'name': '电话', 'value': 4}]}),
    "popupcount": ("被打断一次，23 分钟才回来", {'count': 60, 'lit': 23, 'box': [140, 30, 1000, 660]}),
    "popuploading": ("走到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['数', '关', '静', '留']}),
    "headhorizons": ("离客户越近，去得越多", {'focus': 4, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '研发', 'value': 1}, {'name': '设计', 'value': 2}, {'name': '销售', 'value': 3}, {'name': '客服', 'value': 5}]}),
    "headcount": ("二十六个人里，只有 7 个去过", {'count': 26, 'lit': 7, 'box': [140, 30, 1000, 660]}),
    "headfilling": ("走到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['约', '看', '问', '写']}),
    "clipsizes": ("一百条差评，说得最多的是慢", {'focus': 1, 'unit': ' 条', 'box': [70, 40, 1140, 620], 'items': [{'name': '慢', 'value': 42}, {'name': '贵', 'value': 25}, {'name': '乱', 'value': 16}, {'name': '吵', 'value': 10}]}),
    "cutoutcount": ("六十句原话，37 句都在说等", {'count': 60, 'lit': 37, 'box': [140, 30, 1000, 660]}),
    "clippasting": ("贴到第三张了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['剪', '贴', '读', '改']}),
    "explodedlayers": ("一个汉堡里，房租最厚", {'focus': 1, 'unit': ' 元', 'box': [70, 40, 1140, 620], 'items': [{'name': '房租', 'value': 12}, {'name': '人工', 'value': 10}, {'name': '食材', 'value': 9}, {'name': '包装', 'value': 4}]}),
    "burgercount": ("每卖三十八个，只有 3 个是赚的", {'count': 38, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "burgerbuilding": ("叠到第三层了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['拆', '标', '比', '砍']}),
    "blackoutbars": ("四份材料里，方案写得最长", {'focus': 1, 'unit': ' 字', 'box': [70, 40, 1140, 620], 'items': [{'name': '方案', 'value': 3000}, {'name': '周报', 'value': 1200}, {'name': '纪要', 'value': 900}, {'name': '邮件', 'value': 600}]}),
    "blackoutpages": ("四十页的报告，看完的只有 3 页", {'count': 40, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "blackoutdrafts": ("改到第三遍了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['通读', '划掉', '留下', '念']}),
    "cluestrips": ("延误大多出在交接班", {'focus': 1, 'unit': ' 次', 'box': [70, 40, 1140, 620], 'items': [{'name': '交接班', 'value': 19}, {'name': '装车', 'value': 5}, {'name': '天气', 'value': 3}, {'name': '堵车', 'value': 2}]}),
    "cluepins": ("三十一次延误，19 次出在交接班", {'count': 31, 'lit': 19, 'box': [140, 30, 1000, 660]}),
    "cluetrail": ("查到第三步了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['摆', '标', '拉', '去']}),
    "tarotcards": ("四件事里，老客户最有把握", {'focus': 1, 'unit': ' 成', 'box': [70, 40, 1140, 620], 'items': [{'name': '老客户', 'value': 9}, {'name': '新店', 'value': 7}, {'name': '改版', 'value': 6}, {'name': '海外', 'value': 4}]}),
    "tarotcount": ("去年翻了十张，说中了 7 张", {'count': 10, 'lit': 7, 'box': [140, 30, 1000, 660]}),
    "tarotspread": ("翻到第三张了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['摊开', '估', '翻', '再洗']}),
    "scratchpiles": ("跟着干一天，问出来的最多", {'focus': 1, 'unit': ' 条', 'box': [70, 40, 1140, 620], 'items': [{'name': '跟着干', 'value': 34}, {'name': '见面聊', 'value': 19}, {'name': '打电话', 'value': 11}, {'name': '发问卷', 'value': 6}]}),
    "scratchcount": ("三十位受访者，只有 3 个说了实话", {'count': 30, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "scratchsteps": ("刮到第三层了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['问事', '问难处', '问办法', '去看看']}),
    "pipetowers": ("填资料这一步，漏得最多", {'focus': 1, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '填资料', 'value': 41}, {'name': '注册', 'value': 12}, {'name': '付款', 'value': 9}, {'name': '到店', 'value': 5}]}),
    "dropcount": ("一百个人里，41 个漏在填资料", {'count': 100, 'lit': 41, 'box': [140, 30, 1000, 660]}),
    "pipesteps": ("水到第三节了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['关阀', '听', '换', '开闸']}),
    "greekcolumns": ("十二家起跑，一年比一年少", {'focus': 1, 'unit': ' 家', 'box': [70, 40, 1140, 620], 'items': [{'name': '第一年', 'value': 12}, {'name': '第二年', 'value': 9}, {'name': '第三年', 'value': 5}, {'name': '第五年', 'value': 3}]}),
    "runnercount": ("开张十二家，跑满五年的 3 家", {'count': 12, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "torchrelay": ("火把到第三棒了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['定配速', '跑', '交棒', '再跑']}),
    "facepaint": ("四个岗位里，客服最满意", {'focus': 1, 'unit': ' 成', 'box': [70, 40, 1140, 620], 'items': [{'name': '客服', 'value': 9}, {'name': '产品', 'value': 7}, {'name': '财务', 'value': 6}, {'name': '仓库', 'value': 3}]}),
    "facecount": ("十二位主管，只有 4 位去过仓库", {'count': 12, 'lit': 4, 'box': [140, 30, 1000, 660]}),
    "facesteps": ("画到第三张了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['听完', '看眼神', '照着说', '换班']}),
    "treestumps": ("四家店里，城南店卖得最多", {'focus': 1, 'unit': ' 家', 'box': [70, 40, 1140, 620], 'items': [{'name': '城南店', 'value': 9}, {'name': '总店', 'value': 7}, {'name': '河边店', 'value': 6}, {'name': '新区店', 'value': 4}]}),
    "treecount": ("开了十二年，7 年是赚钱的", {'count': 12, 'lit': 7, 'box': [140, 30, 1000, 660]}),
    "treegrow": ("长到第三圈了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['扎根', '抽条', '分枝', '成材']}),
    "coasterheights": ("二季度跌下去，四季度冲到顶", {'focus': 4, 'unit': ' 万', 'box': [70, 40, 1140, 620], 'items': [{'name': '一季度', 'value': 5}, {'name': '二季度', 'value': 3}, {'name': '三季度', 'value': 6}, {'name': '四季度', 'value': 9}]}),
    "coastercount": ("十二节车，8 节坐满了", {'count': 12, 'lit': 8, 'box': [140, 30, 1000, 660]}),
    "coasterride": ("开到第三个坡顶了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['爬坡', '冲下去', '翻上来', '进站']}),
    "butterflycases": ("四种客户里，老客最多", {'focus': 1, 'unit': ' 位', 'box': [70, 40, 1140, 620], 'items': [{'name': '老客', 'value': 9}, {'name': '等打折', 'value': 7}, {'name': '路过', 'value': 5}, {'name': '带朋友', 'value': 3}]}),
    "butterflycount": ("二十位客户，6 位月月都来", {'count': 20, 'lit': 6, 'box': [140, 30, 1000, 660]}),
    "butterflygrow": ("已经结成蛹了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['看见', '喂养', '等一等', '飞起来']}),
    "rocketlaunch": ("四次发布，六月飞得最高", {'focus': 3, 'unit': ' 万', 'box': [70, 40, 1140, 620], 'items': [{'name': '一月', 'value': 4}, {'name': '三月', 'value': 5}, {'name': '六月', 'value': 9}, {'name': '九月', 'value': 6}]}),
    "rocketcount": ("试飞十次，3 次进了轨道", {'count': 10, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "rocketvoyage": ("飞到第三颗星了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['点火', '甩空壳', '变轨', '入轨']}),
    "discocolumns": ("四个部门里，销售来得最多", {'focus': 1, 'unit': ' 人', 'box': [70, 40, 1140, 620], 'items': [{'name': '销售', 'value': 9}, {'name': '产品', 'value': 7}, {'name': '客服', 'value': 6}, {'name': '仓库', 'value': 4}]}),
    "discocount": ("二十个奖，9 个给了新人", {'count': 20, 'lit': 9, 'box': [140, 30, 1000, 660]}),
    "discolamps": ("第三盏灯亮了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['开灯', '点名', '上台', '跳舞']}),
    "zenstones": ("最花时间的是想清楚", {'focus': 1, 'unit': ' 天', 'box': [70, 40, 1140, 620], 'items': [{'name': '想清楚', 'value': 9}, {'name': '砍掉', 'value': 7}, {'name': '安排', 'value': 6}, {'name': '开工', 'value': 4}]}),
    "zenpebbles": ("想做十二件，只留 3 件", {'count': 12, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "zenpath": ("三件事各有人管了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['数一遍', '搬走', '摆好', '别再添']}),
    "radarheights": ("四类风险里，仓库报得最多", {'focus': 1, 'unit': ' 起', 'box': [70, 40, 1140, 620], 'items': [{'name': '仓库', 'value': 9}, {'name': '系统', 'value': 7}, {'name': '客户', 'value': 6}, {'name': '人手', 'value': 4}]}),
    "radarcount": ("扫了十二件，3 件已经靠近", {'count': 12, 'lit': 3, 'box': [140, 30, 1000, 660]}),
    "radarsweep": ("第三步，先锁住最近的", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['开机', '扫一圈', '锁住', '转舵']}),
    "chalkbars": ("自己画过的，分数最高", {'focus': 1, 'unit': ' 分', 'box': [70, 40, 1140, 620], 'items': [{'name': '自己画', 'value': 9}, {'name': '看示范', 'value': 7}, {'name': '听一遍', 'value': 6}, {'name': '没听', 'value': 4}]}),
    "chalkstars": ("二十四题，17 题当场答对", {'count': 24, 'lit': 17, 'box': [140, 30, 1000, 660]}),
    "chalkhouse": ("第三步，粉笔交到他手里", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['先问', '边画边讲', '换他画', '讲回来']}),
    "notepiles": ("意见里说慢的最多", {'focus': 1, 'unit': ' 条', 'box': [70, 40, 1140, 620], 'items': [{'name': '太慢', 'value': 9}, {'name': '找不到', 'value': 7}, {'name': '太贵', 'value': 6}, {'name': '没人回', 'value': 4}]}),
    "notecount": ("到了三十人，27 人写了", {'count': 30, 'lit': 27, 'box': [140, 30, 1000, 660]}),
    "notelanes": ("第三步，每人挑两张", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['写', '贴', '挑', '认领']}),
    "bonelength": ("一大半时间在等审批", {'focus': 1, 'unit': ' 天', 'box': [70, 40, 1140, 620], 'items': [{'name': '等审批', 'value': 9}, {'name': '返工', 'value': 7}, {'name': '找资料', 'value': 6}, {'name': '在做', 'value': 4}]}),
    "shellcount": ("一共八十块，找到 62 块", {'count': 80, 'lit': 62, 'box': [140, 30, 1000, 660]}),
    "bonerebuilt": ("第三步，头接上了", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['摊开', '编号', '试着拼', '请人看']}),
    "tilewalls": ("五个组里，三组签得最多", {'focus': 1, 'unit': ' 单', 'box': [70, 40, 1140, 620], 'items': [{'name': '三组', 'value': 9}, {'name': '一组', 'value': 7}, {'name': '五组', 'value': 6}, {'name': '二组', 'value': 4}]}),
    "tilecount": ("一副十四张，齐了 11 张", {'count': 14, 'lit': 11, 'box': [140, 30, 1000, 660]}),
    "tileturns": ("第三步，只等这一张", {'focus': 3, 'box': [60, 40, 1160, 620], 'items': ['理牌', '看差谁', '等一张', '摊开']}),
    "heap": ("九十一个停在墙边，九个过去了", {"count": 91, "passed": 9, "box": [140, 150, 1000, 450]}),
    "gauge": ("十四天里，十一天在等", {"share": 0.786, "box": [240, 180, 800, 400]}),
    "peaks": ("十年里，水清的日子涨到七倍", {"focus": "2023", "box": [80, 160, 1120, 470], "items": [
        {"name": name if value in (41, 286) else "", "value": value, **({"label": str(value)} if value in (41, 286) else {})} for name, value in zip(map(str, range(2014, 2024)), (41, 58, 66, 97, 120, 158, 190, 214, 251, 286))]}),
    "river": ("水从浊到清，越走越宽", {"box": [0, 250, 1280, 220], "items": [{"value": 20, "color": "mud"}, {"value": 45, "color": "line"}, {"value": 90}]}),
    "track": ("五个窗口跑完，一共二十三天", {"unit": "天", "ticks": True, "box": [64, 260, 1152, 220], "items": [
        {"name": "工商", "value": 3}, {"name": "消防", "value": 5, "line": 2}, {"name": "卫生", "value": 4, "line": 3}, {"name": "街道", "value": 6, "line": 4}, {"name": "税务", "value": 5, "line": 5}]}),
    "merge": ("五条线并成一条", {"main": "工商", "stops": [0, 0.5, 1], "box": [64, 230, 1152, 280], "items": [
        {"name": "消防", "line": 2}, {"name": "卫生", "line": 3}, {"name": "工商"}, {"name": "街道", "line": 4}, {"name": "税务", "line": 5}]}),
    "bricks": ("一百个人，第三关只剩二十九个", {"columns": 10, "focus": "第三关", "hero": "第三关", "box": [130, 160, 1020, 470], "items": [
        {"name": name, "value": value, "label": str(value)} for name, value in zip(("第一关", "第二关", "第三关", "第四关"), (100, 91, 29, 24))]}),
    "level": ("坑有十格，最多跳八格", {"tile": 48, "depth": 4, "box": [80, 200, 1120, 420], "items": [
        {"land": 6, "hero": "walk"}, {"pit": 10, "jump": 8}, {"land": 7, "flag": True}]}),
    "panes": ("修窗的钱，住户自己凑了快一半", {"focus": "住户自己凑", "box": [64, 160, 1152, 470], "items": [
        {"name": "街道补贴", "value": 27, "pieces": 3}, {"name": "玻璃厂送", "value": 15, "pieces": 2}, {"name": "没着落", "value": 12, "todo": True}, {"name": "住户自己凑", "value": 46, "pieces": 4}]}),
    "window": ("二十四块玻璃，从碎到亮", {"light": True, "box": [64, 170, 1152, 420], "items": [
        {"panes": 5, "loose": True}, {"panes": 8, "lit": 5}, {"panes": 11, "lit": [{"color": 1, "count": 5}, {"color": 2, "count": 3}, {"color": 3, "count": 3}]}]}),
    "panels": ("四十秒里，十八秒在找是哪一杯", {"unit": "秒", "focus": "找是哪一杯", "box": [80, 150, 1120, 490], "items": [
        {"name": "点单", "value": 6, "scene": "person"}, {"name": "做咖啡", "value": 12, "scene": "clock", "dark": True}, {"name": "找是哪一杯", "value": 18, "scene": "cup", "count": 18}, {"name": "拿走", "value": 4, "scene": "grip", "cut": True}]}),
    "burst": ("伸手就是自己那杯", {"subject": "grip", "out": 0.14, "slant": 90, "box": [360, 150, 700, 490]}),
    "patches": ("一半的针脚，都在手肘", {"unit": "次", "focus": "手肘", "box": [80, 150, 1120, 490], "items": [
        {"name": "领口", "value": 8}, {"name": "下摆", "value": 20}, {"name": "袖口", "value": 28}, {"name": "手肘", "value": 64, "done": 52}]}),
    "darn": ("一个洞，补到了一半", {"share": 0.5, "strung": 0.7, "box": [80, 170, 1120, 430]}),
    "leaves": ("五十位新客人，四十二位还在", {"fruit": True, "box": [64, 160, 1152, 460], "items": [
        {"name": "1–3 年", "green": 3, "withered": 3}, {"name": "4–6 年", "green": 7, "withered": 2}, {"name": "7–9 年", "green": 12, "withered": 2}, {"name": "10–12 年", "green": 20, "withered": 1}]}),
    "plant": ("最长的那条枝，今年开始枯了", {"species": "coffee", "focus": "网店", "box": [64, 150, 1152, 490], "items": [
        {"name": "门市", "value": 46, "label": "46 万", "withered": True}, {"name": "网店", "value": 38, "label": "38 万", "fruit": 9}, {"name": "集市", "value": 21, "label": "21 万"}, {"name": "订阅", "value": 9, "label": "9 万"}]}),
    "glyph_count": ("第三年，六十四个人一起跑", {"char": "人", "value": 64, "shape": "64", "lit": 1, "unit": "个人", "box": [80, 150, 1120, 490]}),
    "glyph_giant": ("标题住在笔画的空处", {"char": "大", "scale": 1.7, "at": [0.5, 0.62], "title": ["先跑起来"], "box": [80, 150, 1120, 490]}),
    "core": ("每天的收入，四分之一靠一颗蛋", {"body": "puddle", "share": 0.27, "box": [170, 140, 940, 500], "inner": {"name": "加蛋的收入", "label": "27%"}, "rest": {"name": "其余收入", "label": "73%"}}),
    "slices": ("一颗蛋卖两块钱，留下六角", {"body": "egg", "focus": "留下", "box": [100, 150, 1080, 480], "items": [
        {"name": "进货", "value": 100, "label": "1 元"}, {"name": "煤气和摊位", "value": 40, "label": "4 角"}, {"name": "留下", "value": 60, "label": "6 角"}]}),
    "ribbon_length": ("一天折到最后，自己只剩两小时", {"unit": "小时", "focus": "自己", "box": [64, 150, 1152, 490], "items": [
        {"name": "睡觉", "value": 7}, {"name": "通勤", "value": 1}, {"name": "上班", "value": 9}, {"name": "通勤", "value": 1}, {"name": "看手机", "value": 4}, {"name": "自己", "value": 2}]}),
    "ribbon_digits": ("一天只有二十四小时", {"text": "24", "focus": 2, "box": [240, 160, 800, 460]}),
    "ridges": ("七个晚上，六晚醒在三点", {"focus": "周四", "box": [0, 150, 1280, 470], "reach": 120, "lines": 6, "size": 24,
        "ticks": [{"at": 0.3, "name": "3 点"}, {"at": 0.5, "name": "5 点"}, {"at": 0.7, "name": "7 点"}], "items": [
        {"name": name, "value": value, "at": at / 10} for name, value, at in zip(("周一", "周二", "周三", "周四", "周五", "周六", "周日"), (48, 52, 45, 60, 55, 20, 50), (3.0, 3.2, 2.9, 3.1, 3.0, 4.6, 3.1))]}),
    "calm": ("六周，一夜慢慢放平", {"unit": "分钟", "box": [0, 150, 1280, 470], "size": 72, "items": [
        {"name": "第 1 周", "value": 52}, {"name": "第 3 周", "value": 27}, {"name": "第 6 周", "value": 8}]}),
    "split": ("六成二的收入，天黑以后才来", {"edge": "cup", "share": 0.62, "box": [64, 150, 1152, 490], "dark": {"name": "晚上的酒", "label": "62%"}, "light": {"name": "白天的咖啡", "label": "38%"}}),
    "tide": ("线往右推了三次，纸单快没了", {"total": 100, "unit": "%", "rest": "还在用纸单", "box": [64, 150, 1152, 490], "items": [
        {"name": "三月", "value": 20}, {"name": "六月", "value": 55}, {"name": "九月", "value": 90}]}),
    "shadows": ("一样的硬币，放得越久影子越长", {"form": "tower", "each": 1, "thing": "coins", "focus": "8 年", "box": [100, 150, 1080, 490], "items": [
        {"name": "2 年", "value": 2, "label": "1.46 万"}, {"name": "4 年", "value": 4, "label": "2.92 万"}, {"name": "8 年", "value": 8, "label": "5.84 万"}]}),
    "gnomon": ("一支铅笔写到头，要十二周", {"thing": "pencil", "unit": "周", "focus": "成书", "box": [64, 170, 1152, 430], "items": [
        {"name": "提纲", "value": 2}, {"name": "初稿", "value": 4}, {"name": "成书", "value": 6}]}),
    "shade": ("今天一棵苗，十年一片荫", {"thing": "seedling", "shadow": "tree", "box": [64, 140, 1152, 500]}),
    "size_words": ("一半时间，被一个人用掉", {"unit": "分钟", "focus": "实习生", "way": "lead", "box": [64, 150, 1152, 500], "items": [
        {"name": "组长", "value": 30}, {"name": "产品", "value": 14, "label": "14"}, {"name": "设计", "value": 8, "label": "8"}, {"name": "实习生", "value": 4, "label": "4"}]}),
    "word_wall": ("几行字排成一面墙", {"lead": "你", "focus": "你", "box": [64, 160, 1152, 470], "rows": ["先说", "下次周会", "从最安静的人开始"]}),
    "tiles": ("入口挪走以后，来的人少了一半", {"unit": "人", "per": 200, "focus": "挪走以后", "box": [64, 160, 1152, 440], "items": [
        {"name": "挪走以前", "value": 11000}, {"name": "挪走以后", "value": 5400}]}),
    "layers": ("两小时的活，底下压着三层", {"unit": "小时", "focus": "找到当年写它的人", "box": [64, 160, 1152, 440], "items": [
        {"name": "改按钮", "value": 2}, {"name": "读懂旧代码", "value": 6}, {"name": "补上测试", "value": 10}, {"name": "找到当年写它的人", "value": 22}]}),
    "shaft": ("一张字条，省下二十小时", {"unit": "小时", "focus": "没留话", "box": [64, 150, 1152, 480], "items": [{"name": "留了话", "value": 2}, {"name": "没留话", "value": 22}]}),
    "mobile": ("四家客户挂在一根杆上，支点贴着最重的那家", {"unit": "%", "box": [56, 120, 1168, 560], "items": [
        {"name": "音乐学校", "value": 48}, {"name": "剧院", "value": 20}, {"name": "酒店", "value": 12}, {"name": "合唱团", "value": 6}]}),
    "counterweight": ("三家小的，还压不住一家大的", {"unit": "%", "focus": "音乐学校", "box": [56, 120, 1168, 570], "sides": [
        {"name": "一家大客户", "items": [{"name": "音乐学校", "value": 30}]},
        {"name": "三家小客户", "items": [{"name": "合唱团", "value": 9}, {"name": "咖啡馆", "value": 6}, {"name": "幼儿园", "value": 4}]}]}),
    "offset": ("一口钟，差了十一天", {"object": "clock", "unit": "天", "box": [56, 130, 1168, 560], "items": [
        {"name": "量尺", "value": 2}, {"name": "选料", "value": 4}, {"name": "排产", "value": 11}, {"name": "安装", "value": 5}]}),
    "realign": ("同一只箱子，推开和合上", {"object": "parcel", "unit": "单", "titles": ["改造前", "改造后"], "box": [56, 200, 1168, 420], "items": [
        {"name": "拣货", "before": 12, "after": 1}, {"name": "复核", "before": 5, "after": 0}, {"name": "装箱", "before": 3, "after": 0}]}),
    "stream": ("一百元报名费，十五元花在跑步上", {"total": 100, "name": "报名费", "unit": "元", "box": [40, 150, 1200, 550], "rest": {"name": "花在跑步上", "value": 15}, "lost": [
        {"name": "拉新广告", "value": 34}, {"name": "平台抽成", "value": 30}, {"name": "衣服奖牌", "value": 21}]}),
    "confluence": ("四股水，汇成一条河", {"unit": "万元", "focus": "堂食", "box": [0, 150, 1220, 560], "items": [
        {"name": "堂食", "value": 8120}, {"name": "外卖", "value": 6350}, {"name": "小程序自提", "value": 3410}, {"name": "企业团购", "value": 720}]}),
    "doors": ("每六个路过的人，一个留到熄灯", {"unit": "人", "box": [320, 130, 640, 560], "items": [
        {"name": "路过", "value": 240}, {"name": "推门进来", "value": 150}, {"name": "坐下翻书", "value": 96}, {"name": "读到熄灯", "value": 42}]}),
    "litwindows": ("五十二周，亮了四十九周", {"count": 52, "dark": 3, "which": [9, 22, 38], "columns": 13, "box": [330, 140, 620, 540]}),
    "weave": ("老客，是一根一根织进来的", {"unit": "位", "per": 10, "focus": 3, "show": [0, 3, 7, 11], "box": [96, 190, 1088, 430], "items": [
        {"name": f"第 {i} 年", "value": v} for i, v in enumerate((30, 50, 80, 120, 150, 190, 220, 260, 300, 340, 380, 410), 1)]}),
    "stamps": ("赊出去一百笔，还回来九十七笔", {"count": 100, "missing": 3, "which": [27, 58, 84], "columns": 20, "box": [90, 220, 1100, 320]}),
    "vase": ("一圈花纹是一代人", {"unit": " 年", "focus": "我", "box": [330, 60, 640, 600], "items": [{"name": "太奶奶", "value": 31}, {"name": "奶奶", "value": 38}, {"name": "妈妈", "value": 29}, {"name": "我", "value": 12}]}),
    "sea": ("一片水纹是一年", {"count": 110, "last": 12, "box": [290, 120, 700, 500]}),
    "bowl": ("碎过三次，还在用", {"staples": [4, 3, 4], "box": [290, 130, 700, 460]}),
    "rooms": ("一间房是一件事，面积就是占比", {"unit": "%", "focus": "空调", "box": [320, 24, 640, 660], "items": [
        {"name": n, "value": v, "scene": k} for n, v, k in (("空调", 42, "sofa"), ("热水", 23, "bath"), ("做饭", 17, "cook"), ("电视电脑", 10, "desk"), ("照明", 8, "cat"))]}),
    "households": ("十二户，亮着九户", {"count": 12, "lit": 9, "which": [1, 2, 4, 6, 7, 8, 9, 11, 12], "columns": 4, "box": [280, 90, 720, 540]}),
    "lid": ("四十天里，大半在等漆干", {"unit": "天", "focus": "动手", "box": [100, 60, 1080, 600], "items": [{"name": "等漆干", "value": 31}, {"name": "动手", "value": 9}]}),
    "polish": ("磨到哪里，亮到哪里", {"box": [100, 90, 1080, 560], "items": [{"name": "刚磨了一角", "value": 25}, {"name": "全磨完了", "value": 100}]}),
    "tesserae": ("一千二百人，一人一片", {"count": 1200, "last": 12, "box": [200, 90, 880, 560]}),
    "waves": ("一道比一道高，第三道最高", {"unit": "米", "focus": "第三道", "box": [0, 60, 1280, 660], "items": [{"name": "第一道", "value": 3}, {"name": "第二道", "value": 5}, {"name": "第三道", "value": 9}]}),
    "draught": ("货装得越满，船吃水越深", {"unit": "米", "box": [0, 60, 1280, 660], "items": [{"name": "空船", "value": 0.6, "load": 0}, {"name": "装满", "value": 1.8, "load": 15}]}),
    "adrift": ("掉进海里的十二箱", {"count": 12, "box": [0, 220, 1280, 500]}),
    "beam": ("三十天的梁，四段接成", {"unit": "天", "focus": "开发", "box": [100, 130, 1080, 480], "items": [{"name": "需求", "value": 4}, {"name": "设计", "value": 6}, {"name": "开发", "value": 14}, {"name": "测试", "value": 6}]}),
    "fit": ("三处接口，装到哪一步了", {"box": [80, 100, 1120, 520], "items": [{"name": "登录", "value": 100}, {"name": "支付", "value": 60}, {"name": "消息", "value": 0}]}),
    "pegs": ("三十六处接口，接好三十处", {"count": 36, "done": 30, "box": [160, 60, 960, 600]}),
    "nest": ("四十八件，收到三件", {"unit": "件", "box": [80, 40, 1120, 640], "items": [{"name": "提出来", "value": 48}, {"name": "有人做", "value": 24}, {"name": "做得完", "value": 12}, {"name": "真要紧", "value": 6}, {"name": "今年做", "value": 3}]}),
    "coffers": ("二十五周，做完十八周", {"count": 25, "done": 18, "box": [160, 40, 960, 640]}),
    "petals": ("十二个月，过了九个", {"count": 12, "done": 9, "box": [320, 40, 640, 640]}),
    "gates": ("四道门，一半人走东门", {"focus": 4, "box": [60, 40, 1160, 640], "items": [{"name": "北门", "value": 180}, {"name": "西门", "value": 380}, {"name": "南门", "value": 640}, {"name": "东门", "value": 1200}]}),
    "passage": ("过四道门，见到水", {"unit": "分", "box": [100, 40, 1080, 640], "items": [{"name": "进园", "value": 0}, {"name": "看石", "value": 2}, {"name": "听竹", "value": 4}, {"name": "见到水", "value": 7}]}),
    "windows": ("二十四扇窗，开了十七扇", {"count": 24, "done": 17, "box": [160, 40, 960, 640]}),
    "exposure": ("晒得越久，影子越清楚", {"unit": "分", "box": [60, 120, 1160, 480], "items": [{"value": 2}, {"value": 4}, {"value": 8}, {"value": 16}]}),
    "fronds": ("四个月，一个月比一个月高", {"unit": "厘米", "focus": "六月", "box": [100, 50, 1080, 620], "items": [{"name": "三月", "value": 12}, {"name": "四月", "value": 26}, {"name": "五月", "value": 41}, {"name": "六月", "value": 58}]}),
    "pressed": ("三十六枚，晒好了三十枚", {"count": 36, "done": 30, "box": [160, 50, 960, 620]}),
    "troupe": ("三年的观众，一年比一年多", {"unit": "人", "focus": "第三年", "box": [60, 80, 1160, 580], "items": [{"name": "第一年", "value": 1200}, {"name": "第二年", "value": 3400}, {"name": "第三年", "value": 8600}]}),
    "lanterns": ("十八场戏，演完十六场", {"count": 18, "done": 16, "box": [160, 50, 960, 620]}),
    "audience": ("三百二十个人坐在台下", {"count": 320, "box": [80, 200, 1120, 460]}),
    "bloom": ("一年的活，快一半是修旧书", {"unit": "%", "box": [160, 50, 960, 620], "items": [{"name": "修旧书", "value": 46}, {"name": "订家谱", "value": 27}, {"name": "做本子", "value": 18}, {"name": "裱字画", "value": 9}]}),
    "combed": ("梳到哪里，齐到哪里", {"box": [120, 70, 1040, 600], "items": [{"name": "三月", "value": 35}, {"name": "六月", "value": 80}]}),
    "papers": ("十二张里，做好九张", {"count": 12, "done": 9, "box": [160, 50, 960, 620]}),
    "galaxy": ("一颗星是一位经人介绍来的客人", {"unit": "位", "first": "第一位", "show": [0, 3, 7, 11], "box": [92, 170, 1096, 470], "items": [{"name": f"{i} 月", "value": v} for i, v in enumerate((1, 1, 2, 3, 4, 6, 7, 9, 12, 14, 17, 20), 1)]}),
    "constellation": ("谁介绍了谁，连起来看", {"focus": "老周", "box": [120, 160, 1040, 480], "links": [["老周", "小林"], ["老周", "阿青"], ["小林", "陈姐"], ["小林", "大刘"], ["阿青", "豆子"], ["阿青", "许老师"], ["许老师", "小满"]], "items": [
        {"name": "老周", "at": [0.46, 0.5]}, {"name": "小林", "at": [0.24, 0.28]}, {"name": "陈姐", "at": [0.02, 0.1]}, {"name": "大刘", "at": [0.06, 0.72]}, {"name": "阿青", "at": [0.7, 0.3]}, {"name": "豆子", "at": [0.86, 0.02]}, {"name": "许老师", "at": [0.8, 0.76]}, {"name": "小满", "at": [1, 0.52]}]}),
    "moons": ("住满的晚上越来越多", {"focus": "十月", "box": [120, 180, 1040, 420], "items": [{"name": "一月", "value": 12}, {"name": "四月", "value": 38}, {"name": "七月", "value": 71}, {"name": "十月", "value": 93}]}),
    "assemble": ("二十二块，拼成一只鸟", {"count": 22, "box": [140, 160, 1000, 450], "eye": [6, 1], "rows": ["·····◜◝·", "◣·◜◜·■■◤", "◥■■■■■··", "·◟■■■■◞·", "···◝·◝··"], "marks": ["·····bb·", "a·aa·bbf", "aaaaab··", "·aaaabb·", "···a·b··"]}),
    "seats": ("一千二百个座位，卖出一千零三十二张票", {"count": 1200, "lit": 1032, "box": [140, 170, 1000, 430]}),
    "rays": ("一百根线，亮起三十四根", {"count": 100, "lit": 34, "box": [240, 190, 800, 400]}),
}


def write_specimens(out: Path) -> list[Path]:
    import chart_kit  # noqa: PLC0415
    import style_registry  # noqa: PLC0415

    written = []
    for preset in style_registry.flagships():
        style = style_registry.read_preset(preset)
        folder = out / preset
        (folder / "svg_output").mkdir(parents=True, exist_ok=True)
        (folder / "style.json").write_text(json.dumps(style, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for number, (name, (headline, data)) in enumerate(SPECIMENS.items(), 1):
            page = chart_kit.sample_page(headline, render({"material": name, **data}, style), style, "虚构内容，仅用于展示画材")
            path = folder / "svg_output" / f"{number:02d}_{name}.svg"
            path.write_text(page, encoding="utf-8")
            written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    ren = commands.add_parser("render", help="Render one material as an SVG group")
    ren.add_argument("data", type=Path)
    ren.add_argument("--style", type=Path, required=True)
    ren.add_argument("--into", type=Path, help="Slide SVG: replace the group with the same id, or add it before the footer")
    spe = commands.add_parser("specimens", help="Write one page per material for each flagship style")
    spe.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "render":
            import chart_kit  # noqa: PLC0415

            raw = json.loads(args.data.read_text(encoding="utf-8"))
            group = render(raw, json.loads(args.style.read_text(encoding="utf-8")))
            if args.into:
                page = args.into.read_text(encoding="utf-8")
                args.into.write_text(chart_kit.insert_group(page, group, str(raw.get("id") or "texture-diagram")), encoding="utf-8")
                print(f"Material written into {args.into}")
            else:
                print(group)
        else:
            print(f"{len(write_specimens(args.out))} specimen pages written to {args.out}")
    except (ValueError, OSError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    import host

    host.use_utf8_stdio()
    raise SystemExit(main())
