"""Draws the animated pixel-art cat used in the profile README.

It is the black cat with the sprout from the profile picture, redrawn pixel by
pixel so it can blink, yawn and jump. Transparent background, so it works in
light and dark mode. Run:  python tools/cat.py   (needs Pillow)
Writes assets/cat.gif and assets/cat-sheet.png (a preview of every frame).
"""
from pathlib import Path
from PIL import Image

SCALE = 6          # size of one art pixel, in screen pixels
W, H = 76, 69      # canvas, in art pixels
GROUND = 65        # row the paws stand on
FLOOR = 52         # the sprite's own lowest row

PALETTE = [
    (0, 0, 0),        # transparent
    (6, 6, 14),       # outline
    (54, 46, 60),     # fur
    (238, 166, 88),   # lamp light on the edges
    (150, 98, 66),    # the same light, fading out
    (178, 226, 58),   # eyes and leaves
    (104, 172, 50),   # darker green
    (216, 246, 92),   # lightest green
    (244, 206, 164),  # whiskers
    (112, 30, 48),    # inside of the mouth
    (236, 116, 128),  # tongue
    (252, 248, 236),  # teeth
    (196, 104, 116),  # blush
    (120, 112, 100),  # ground shadow
]
T, INK, FUR, RIM, DIM, LIME, GREEN, PALE, WHISKER, MOUTH, TONGUE, TOOTH, BLUSH, SHADOW = range(14)


def rows(first, spans):
    """{(x, y)} for a list of (left, right) spans, one per row from `first`."""
    return {(x, first + i) for i, (a, b) in enumerate(spans) for x in range(a, b + 1)}


def box(x0, x1, y0, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def outlined(px):
    """Adds an ink pixel at every empty spot touching the part."""
    out = dict(px)
    for x, y in px:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            out.setdefault(n, INK)
    return out


def moved(px, dx, dy):
    return {(x + dx, y + dy): c for (x, y), c in px.items()}


# ---- head -------------------------------------------------------------------

LEFT_EDGE = [10, 10, 9, 9, 9, 8, 8, 8, 8, 8, 7, 7, 7, 6, 6, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 7, 8, 9, 11, 15, 19]
RIGHT_EDGE = [42, 42, 42, 42, 42, 41, 41, 41, 41, 41, 40, 40, 40, 39, 39, 39, 38, 38, 38, 37, 36, 35, 34, 32, 29]  # from row 10
SKULL = (
    rows(3, [(10, 12), (10, 13), (9, 14), (9, 15), (9, 15), (8, 16), (8, 16), (8, 17), (8, 17)])      # left ear
    | rows(9, [(38, 42), (35, 42), (33, 42)])                                                         # right ear
    | rows(12, [(LEFT_EDGE[y - 3], RIGHT_EDGE[y - 10]) for y in range(12, 35)])
)
EARS = (box(11, 12, 6, 8) | box(13, 14, 8, 11) | box(11, 14, 12, 12) | box(11, 12, 13, 13)
        | box(38, 40, 13, 14) | box(36, 39, 15, 15) | box(35, 38, 16, 17) | box(35, 37, 18, 18) | box(36, 37, 19, 19))
TOP_LIGHT = box(18, 24, 12, 12) | box(31, 32, 12, 12) | box(33, 34, 11, 11) | box(35, 37, 10, 10) | box(38, 42, 9, 9) | {(11, 3), (12, 3)}


def eyes(kind):
    px = {}

    def put(pts, c):
        px.update((p, c) for p in pts)

    if kind == "open":
        put(rows(20, [(10, 12), (9, 15), (9, 15), (9, 15), (9, 15), (9, 15), (10, 14)]), LIME)
        put(box(10, 12, 20, 20) | box(9, 12, 21, 21) | {(15, 21), (15, 22)}, GREEN)
        put(box(13, 15, 20, 20) | box(13, 14, 21, 24), INK)
        put(rows(23, [(25, 30), (24, 31), (24, 31), (24, 31), (24, 31), (25, 30)]), LIME)
        put(box(25, 30, 23, 23) | {(24, 24), (25, 24), (29, 24), (30, 24), (31, 24)}, GREEN)
        put(box(25, 30, 22, 22) | box(27, 28, 23, 26), INK)
    if kind == "half":
        put(box(9, 15, 24, 25) | box(10, 14, 26, 26) | box(24, 31, 26, 27) | box(25, 30, 28, 28), LIME)
        put(box(9, 15, 23, 23) | box(24, 31, 25, 25) | box(13, 14, 24, 24) | box(27, 28, 26, 26), INK)
    if kind == "shut":
        put({(9, 23), (15, 23)} | box(10, 14, 24, 24) | {(24, 25), (31, 25)} | box(25, 30, 26, 26), GREEN)
    if kind == "happy":
        put({(9, 25), (10, 24), (11, 23), (12, 22), (13, 23), (14, 24), (15, 25),
             (9, 24), (10, 23), (11, 22), (13, 22), (14, 23), (15, 24)}, LIME)
        put({(24, 27), (25, 26), (26, 25), (27, 24), (28, 24), (29, 25), (30, 26), (31, 27),
             (24, 26), (25, 25), (26, 24), (29, 24), (30, 25), (31, 26)}, LIME)
        put(box(8, 10, 27, 27) | box(30, 32, 29, 29), BLUSH)
    if kind == "squeeze":
        put(rows(20, [(9, 10), (10, 12), (12, 14), (10, 12), (9, 10)]), LIME)
        put(rows(22, [(30, 31), (28, 30), (26, 28), (28, 30), (30, 31)]), LIME)
    return px


def mouth(kind):
    px = {}

    def put(pts, c):
        px.update((p, c) for p in pts)

    if kind == "small":        # like the picture: only a nose
        put(box(18, 19, 28, 28), INK)
    if kind == "smile":
        put(box(18, 19, 27, 27) | {(15, 29), (22, 29)} | box(16, 21, 29, 32) - {(16, 32), (21, 32)}, INK)
        put(box(17, 20, 30, 30), MOUTH)
        put(box(17, 20, 31, 31), TONGUE)
    if kind == "yawn1":
        put(box(18, 19, 26, 26) | box(16, 21, 28, 32) - {(16, 28), (21, 28), (16, 32), (21, 32)}, INK)
        put(box(17, 20, 29, 31), MOUTH)
        put(box(17, 20, 31, 31), TONGUE)
    if kind == "yawn2":
        put(box(18, 19, 23, 23), INK)
        put(rows(24, [(16, 21), (15, 22), (14, 23), (14, 23), (14, 23), (14, 23), (14, 23), (15, 22), (16, 21)]), INK)
        put(rows(25, [(16, 21), (15, 22), (15, 22), (15, 22), (15, 22), (15, 22), (16, 21)]), MOUTH)
        put(rows(29, [(16, 21), (16, 21), (16, 21)]), TONGUE)
        put({(16, 25), (21, 25), (16, 26), (21, 26)}, TOOTH)
    return px


def head(eye, mouth_kind):
    px = {p: FUR for p in SKULL}
    for y in range(3, 25):                      # lamp light down the left side
        x = LEFT_EDGE[y - 3]
        px[(x, y)] = RIM if y < 22 else DIM
        if y in (3, 4, 5, 6, 7, 17, 18):
            px[(x + 1, y)] = RIM
    px.update({p: RIM for p in TOP_LIGHT})
    px.update({p: DIM for p in box(25, 30, 12, 12) | {(31, 13), (32, 13)}})
    px.update({p: INK for p in EARS})
    for p in box(1, 5, 25, 25) | {(4, 27), (5, 27), (6, 27), (3, 28), (2, 28), (1, 28)} \
            | box(32, 36, 29, 29) | {(31, 31), (32, 31), (33, 32), (34, 32)}:
        px[p] = WHISKER
    px[(37, 29)] = DIM
    px.update(eyes(eye))
    px.update(mouth(mouth_kind))
    return outlined(px)


def sprout(flap=0):
    """flap 1 = leaves lifted, -1 = leaves hanging, 0 = as in the picture."""
    left = {**{p: GREEN for p in rows(1, [(19, 24), (19, 25), (20, 26), (21, 26), (23, 26)])},
            **{p: PALE for p in box(19, 23, 1, 1) | {(24, 1), (24, 2), (25, 2), (25, 3), (26, 3)}},
            **{p: LIME for p in box(19, 21, 2, 2) | box(20, 22, 3, 3)}}
    right = {**{p: GREEN for p in rows(2, [(31, 36), (29, 36), (28, 35), (27, 33)])},
             **{p: PALE for p in box(31, 36, 2, 2) | box(29, 31, 3, 3) | {(28, 4), (29, 4)}},
             **{p: LIME for p in box(34, 36, 3, 3) | box(34, 35, 4, 4)}}
    px = {p: GREEN for p in box(26, 27, 5, 11)}
    if flap < 0:
        left = {**{p: GREEN for p in rows(2, [(22, 25), (20, 26), (19, 26), (18, 22), (18, 20)])},
                **{p: PALE for p in box(22, 25, 2, 2) | {(20, 3), (21, 3), (22, 3), (19, 4), (20, 4), (18, 5)}},
                **{p: LIME for p in {(21, 4), (19, 5), (20, 5), (18, 6), (19, 6)}}}
        right = {**{p: GREEN for p in rows(2, [(28, 32), (27, 34), (27, 35), (31, 36), (34, 36)])},
                 **{p: PALE for p in box(28, 32, 2, 2) | {(32, 3), (33, 3), (34, 3), (34, 4), (35, 4), (36, 5)}},
                 **{p: LIME for p in {(33, 4), (34, 5), (35, 5), (35, 6), (36, 6)}}}
        flap = 0
    for leaf in (left, right):
        for (x, y), c in leaf.items():
            far = abs(x - 26.5)
            px[(x, y - flap * (far > 3) - flap * (far > 6))] = c
    return outlined(px)


# ---- body and tail ----------------------------------------------------------

def body(pose):
    if pose == "air":
        px = {p: FUR for p in rows(34, [(12, 28)] * 3 + [(11, 29)] * 3 + [(10, 30)] * 6)
              | rows(46, [(9, 14)] * 4 + [(8, 13)] * 2) | rows(46, [(17, 22)] * 4 + [(17, 21)] * 2)
              | rows(46, [(25, 31)] * 3 + [(26, 32)] * 2)}
        px.update({p: RIM for p in box(10, 10, 41, 45) | box(9, 9, 46, 49) | box(8, 8, 50, 51)})
        px.update({p: INK for p in box(15, 16, 45, 46) | box(23, 24, 44, 46)})
        return outlined(px)
    px = {p: FUR for p in rows(34, [(12, 28)] * 3 + [(11, 28)] * 2 + [(10, 29), (10, 30), (10, 31), (10, 32), (10, 32)]
                               + [(10, 33)] * 6 + [(10, 32), (10, 32), (11, 31)])
          | rows(46, [(6, 8), (5, 8), (5, 8), (5, 8), (5, 8), (5, 8), (6, 8)])}
    px.update({p: RIM for p in box(10, 10, 39, 41) | {(11, 37), (11, 38), (6, 46), (7, 46), (8, 46), (5, 47), (6, 47)}})
    px.update({p: DIM for p in {(10, 42), (10, 43), (5, 48)}})
    px.update({p: INK for p in box(9, 9, 46, 52) | {(15, 44), (15, 45), (19, 44), (20, 44), (18, 45), (19, 45), (18, 46)}
               | box(15, 16, 46, 46) | box(15, 18, 47, 49) | box(15, 17, 50, 52)
               | box(25, 26, 50, 51) | box(24, 26, 52, 52)})
    return outlined(px)


def tail(kind):
    if kind == "a":        # curled up, as in the picture
        px = {p: FUR for p in rows(33, [(41, 45), (40, 46), (40, 47), (40, 47), (41, 47), (43, 47), (43, 47), (43, 47),
                                        (43, 47), (43, 47), (43, 47), (43, 47), (42, 47), (41, 46), (40, 46), (38, 45),
                                        (34, 44), (32, 43), (32, 42), (32, 40)])}
        light = box(41, 44, 33, 33) | {(40, 34), (41, 34), (40, 35)}
    elif kind == "b":      # tip swings in
        px = {p: FUR for p in rows(35, [(39, 43), (38, 45), (38, 46), (38, 47), (40, 47), (43, 47), (43, 47),
                                        (43, 47), (43, 47), (43, 47), (42, 47), (41, 46), (40, 46), (38, 45),
                                        (34, 44), (32, 43), (32, 42), (32, 40)])}
        light = box(39, 42, 35, 35) | {(38, 36), (39, 36), (38, 37)}
    elif kind == "up":     # held up while jumping
        px = {p: FUR for p in rows(27, [(43, 46), (42, 47), (42, 47), (43, 47), (43, 47), (43, 47), (43, 47), (42, 47),
                                        (42, 46), (41, 46), (40, 45), (38, 45), (35, 44), (30, 43), (30, 41), (30, 39)])}
        light = box(43, 45, 27, 27) | {(42, 28), (43, 28), (42, 29)}
    px.update({p: RIM for p in light})
    return outlined(px)


def sprite(eye="open", mouth_kind="small", pose="sit", tail_kind="a", bob=0, flap=0):
    """Tail behind body, body behind head, sprout on top."""
    px = tail(tail_kind)
    px.update(body(pose))
    # the sprout goes under the head's top edge, so the stem grows out of it
    px.update(moved(sprout(flap), 0, bob))
    px.update(moved(head(eye, mouth_kind), 0, bob))
    px.update(moved({p: GREEN for p in box(26, 27, 10, 12)}, 0, bob))
    return px


def frame(x, lift=0, **look):
    img = Image.new("P", (W, H), T)
    img.putpalette([c for rgb in PALETTE for c in rgb])
    trim = lift
    for sx in range(x + 7 + trim, x + 44 - trim):
        img.putpixel((sx, GROUND + 2), SHADOW)
    for (px, py), c in sprite(**look).items():
        X, Y = x + px, GROUND - FLOOR + py - lift
        assert 0 <= X < W and 0 <= Y < H, (X, Y, look)
        img.putpixel((X, Y), c)
    return img


# ---- the little story -------------------------------------------------------

LEFT, MID, RIGHT = 1, 13, 25


def hop(x0, x1):
    """Crouch, arc through the air, land."""
    lifts = [3, 7, 10, 11, 10, 7, 3]
    flaps = [-1, -1, -1, 0, 1, 1, 1]
    out = [(x0, 0, dict(bob=2, tail_kind="b"), 90), (x0, 0, dict(bob=5, tail_kind="b", flap=-1), 160)]
    for i in range(7):
        happy = 2 <= i <= 4
        out.append((x0 + round((x1 - x0) * (i + 1) / 8), lifts[i],
                    dict(eye="happy" if happy else "open", mouth_kind="smile" if happy else "small",
                         pose="air", tail_kind="up", flap=flaps[i]), 70))
    return out + [(x1, 0, dict(bob=5, flap=1), 130), (x1, 0, dict(bob=2, flap=-1), 90), (x1, 0, {}, 200)]


def idle(x, n=2, **look):
    out = []
    for _ in range(n):
        out += [(x, 0, dict(look), 320), (x, 0, dict(look, bob=1, tail_kind="b"), 320)]
    return out


def blink(x):
    return [(x, 0, dict(eye="half"), 60), (x, 0, dict(eye="shut"), 110), (x, 0, dict(eye="half"), 60)]


def yawn(x):
    return [(x, 0, dict(eye="half"), 260), (x, 0, dict(eye="shut", bob=1), 260),
            (x, 0, dict(eye="shut", mouth_kind="yawn1"), 180),
            (x, 0, dict(eye="squeeze", mouth_kind="yawn2", bob=-1, flap=1), 700),
            (x, 0, dict(eye="squeeze", mouth_kind="yawn2", bob=-1, tail_kind="b"), 600),
            (x, 0, dict(eye="shut", mouth_kind="yawn1", tail_kind="b"), 180),
            (x, 0, dict(eye="shut", bob=1), 320), (x, 0, dict(eye="half"), 140), (x, 0, {}, 400)]


TIMELINE = (
    idle(MID, 2) + blink(MID) + idle(MID, 1) + idle(MID, 1, eye="happy", mouth_kind="smile")
    + hop(MID, LEFT) + idle(LEFT, 1) + yawn(LEFT)
    + hop(LEFT, RIGHT) + idle(RIGHT, 1, eye="happy", mouth_kind="smile") + blink(RIGHT) + idle(RIGHT, 1)
    + hop(RIGHT, MID)
)


def main():
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    frames = [frame(x, lift, **look).resize((W * SCALE, H * SCALE), Image.NEAREST) for x, lift, look, _ in TIMELINE]
    durations = [ms for *_, ms in TIMELINE]
    frames[0].save(out / "cat.gif", save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, disposal=2, transparency=T, optimize=False)
    # preview sheet, alternating GitHub's dark and light backgrounds
    cols, step = 8, 3
    sheet = Image.new("RGB", (cols * W * step, (len(frames) + cols - 1) // cols * H * step))
    for i, f in enumerate(frames):
        f.info["transparency"] = T
        rgba = f.convert("RGBA").resize((W * step, H * step), Image.NEAREST)
        at = (i % cols * W * step, i // cols * H * step)
        sheet.paste((13, 17, 23) if (i // cols) % 2 == 0 else (255, 255, 255), (*at, at[0] + W * step, at[1] + H * step))
        sheet.paste(rgba, at, rgba)
    sheet.save(out / "cat-sheet.png")
    print(len(frames), "frames,", sum(durations), "ms")


if __name__ == "__main__":
    main()
