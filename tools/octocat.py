"""Draws the animated pixel-art Octocat used in the profile README.

Same look as the git-bonsai tree: chunky pixels, a near-black outline and
three-tone shading, on a transparent background so it works in light and
dark mode. Run:  python tools/octocat.py   (needs Pillow)
Writes assets/octocat.gif and assets/octocat-sheet.png (a preview of every
frame).
"""
from pathlib import Path
from PIL import Image

SCALE = 5          # size of one art pixel, in screen pixels
W, H = 56, 42      # canvas, in art pixels
GROUND = 38        # row the feet stand on

PALETTE = [
    (0, 0, 0),        # 0 transparent
    (20, 16, 11),     # 1 outline / eyes (same ink as the bonsai)
    (66, 62, 74),     # 2 body
    (98, 92, 108),    # 3 body highlight
    (44, 40, 50),     # 4 body shadow
    (238, 200, 170),  # 5 face
    (208, 160, 130),  # 6 face shadow
    (250, 248, 240),  # 7 eye glint
    (228, 128, 128),  # 8 blush
    (120, 40, 48),    # 9 inside of mouth
    (232, 112, 122),  # 10 tongue
    (180, 96, 96),    # 11 nose
    (120, 112, 100),  # 12 ground shadow
]
T, INK, BODY, HI, LO, FACE, FACE_LO, GLINT, BLUSH, MOUTH, TONGUE, NOSE, SHADOW = range(13)


def ellipse(cx, cy, rx, ry):
    return {(x, y)
            for y in range(cy - ry, cy + ry + 1)
            for x in range(cx - rx, cx + rx + 1)
            if ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2 <= 1}


def triangle(a, b, c):
    def side(p, q, r):
        return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
    xs, ys = [p[0] for p in (a, b, c)], [p[1] for p in (a, b, c)]
    out = set()
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            d1, d2, d3 = side((x, y), a, b), side((x, y), b, c), side((x, y), c, a)
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                out.add((x, y))
    return out


def column(x, y0, y1):
    return {(x + i, y) for i in (0, 1) for y in range(y0, y1 + 1)}


# Four tentacles per pose; the sprite's feet end on row 27.
LEGS = {
    "a": column(7, 21, 24) | {(6, 25), (5, 25), (4, 24)}
         | column(10, 21, 26) | {(9, 27), (10, 27)}
         | column(15, 21, 26) | {(16, 27), (17, 27)}
         | column(18, 21, 24) | {(20, 25), (21, 25), (22, 24)},
    "b": column(7, 21, 25) | {(6, 26), (5, 26), (5, 25)}
         | column(10, 21, 26) | {(11, 27), (12, 27)}
         | column(15, 21, 26) | {(14, 27), (15, 27)}
         | column(18, 21, 25) | {(20, 26), (21, 26), (21, 25)},
    "crouch": column(6, 21, 22) | {(4, 23), (5, 23), (3, 22)}
              | column(10, 21, 23) | {(9, 24), (10, 24)}
              | column(15, 21, 23) | {(16, 24), (17, 24)}
              | column(19, 21, 22) | {(21, 23), (22, 23), (23, 22)},
    "air": column(8, 21, 26) | {(7, 27)}
           | column(11, 21, 27)
           | column(14, 21, 27)
           | column(17, 21, 26) | {(19, 27)},
}
FEET = {"a": 27, "b": 27, "crouch": 24, "air": 27}


def face(expr, hb):
    """Pixels drawn over the face for an expression. hb = head bob offset."""
    px = {}

    def put(pts, c):
        for x, y in pts:
            px[(x, y + hb)] = c

    def oval(cx):  # tall rounded eye, 3 wide and 5 tall
        return {(cx, 8), (cx, 12)} | {(cx + dx, y) for dx in (-1, 0, 1) for y in (9, 10, 11)}

    if expr in ("open", "look"):
        put(oval(9) | oval(17), INK)
        put({(8, 9), (16, 9)}, GLINT)
    if expr == "blink" or expr == "yawn1":
        put({(x, 11) for x in (8, 9, 10, 16, 17, 18)}, INK)
    if expr == "happy":
        put({(8, 11), (9, 10), (10, 11), (16, 11), (17, 10), (18, 11)}, INK)
        put({(6, 13), (7, 13), (19, 13), (20, 13)}, BLUSH)
    if expr == "yawn2":
        put({(8, 9), (9, 10), (10, 10), (8, 11), (18, 9), (17, 10), (16, 10), (18, 11)}, INK)
    # nose and mouth
    if expr in ("open", "blink", "look"):
        put({(13, 13)}, NOSE)
        put({(11, 14), (12, 15), (13, 14), (14, 15), (15, 14)}, INK)
    if expr == "happy":
        put({(13, 13)}, NOSE)
        put({(x, 14) for x in range(11, 16)} | {(11, 15), (15, 15)} | {(x, 16) for x in range(12, 15)}, INK)
        put({(12, 15), (14, 15)}, MOUTH)
        put({(13, 15)}, TONGUE)
    if expr == "yawn1":
        put({(13, 13)}, NOSE)
        put({(12, 14), (13, 14), (14, 14), (12, 15), (14, 15), (12, 16), (13, 16), (14, 16)}, INK)
        put({(13, 15)}, MOUTH)
    if expr == "yawn2":
        put({(x, 13) for x in range(11, 16)} | {(x, 17) for x in range(11, 16)}
            | {(11, y) for y in range(14, 17)} | {(15, y) for y in range(14, 17)}, INK)
        put({(x, y) for x in range(12, 15) for y in range(14, 16)}, MOUTH)
        put({(12, 16), (13, 16), (14, 16)}, TONGUE)
    return px


def sprite(expr="open", legs="a", hb=0):
    """Returns {(x, y): colour} for the octocat, feet on row FEET[legs]."""
    head = ellipse(13, 10, 11, 8) | triangle((3, 8), (4, 0), (10, 4)) | triangle((23, 8), (22, 0), (16, 4))
    head = {(x, y + hb) for x, y in head}
    body = head | ellipse(13, 19, 7, 3) | LEGS[legs]
    px = {}
    for x, y in body:
        if (x - 1, y - 1) not in body:
            px[(x, y)] = HI
        elif (x + 1, y + 1) not in body:
            px[(x, y)] = LO
        else:
            px[(x, y)] = BODY
    fc = {(x, y + hb) for x, y in ellipse(13, 12, 8, 5)}
    for x, y in fc:
        px[(x, y)] = FACE_LO if (x, y + 1) not in fc else FACE
    px.update(face(expr, hb))
    # outline: every empty pixel touching the sprite
    shape = set(px)
    for x, y in shape:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in shape:
                px.setdefault(n, INK)
    return px


def frame(x, lift=0, expr="open", legs="a", hb=0):
    """x = sprite left edge, lift = art pixels above the ground."""
    img = Image.new("P", (W, H), T)
    img.putpalette([c for rgb in PALETTE for c in rgb])
    oy = GROUND - FEET[legs] - lift
    half = max(3, 8 - lift // 2)
    for sx in range(x + 13 - half, x + 13 + half + 1):
        img.putpixel((sx, GROUND + 2), SHADOW)
    for (px, py), c in sprite(expr, legs, hb).items():
        if 0 <= x + px < W and 0 <= oy + py < H:
            img.putpixel((x + px, oy + py), c)
    return img


LEFT, MID, RIGHT = 3, 15, 27


def hop(x0, x1):
    """Crouch, arc through the air, land."""
    xs = [x0 + (x1 - x0) * t // 6 for t in range(7)]
    lifts = [3, 6, 8, 9, 8, 6, 3]
    out = [(x0, 0, "open", "crouch", 0, 140)]
    out += [(xs[i], lifts[i], "happy" if i == 3 else "open", "air", 0, 70) for i in range(7)]
    out += [(x1, 0, "open", "crouch", 0, 140), (x1, 0, "open", "a", 0, 160)]
    return out


def idle(x, n=2, expr="open"):
    out = []
    for i in range(n):
        out += [(x, 0, expr, "a", 0, 260), (x, 0, expr, "b", 1, 260)]
    return out


TIMELINE = (
    idle(MID, 2)
    + [(MID, 0, "blink", "a", 0, 110), (MID, 0, "open", "a", 0, 380),
       (MID, 0, "blink", "a", 0, 110), (MID, 0, "open", "b", 1, 300)]
    + idle(MID, 2, "happy")
    + hop(MID, LEFT)
    + idle(LEFT, 1)
    + [(LEFT, 0, "blink", "a", 0, 110)]
    + [(LEFT, 0, "yawn1", "a", 0, 220), (LEFT, 0, "yawn2", "a", -1, 1100),
       (LEFT, 0, "yawn1", "a", 0, 220), (LEFT, 0, "blink", "b", 1, 300),
       (LEFT, 0, "open", "a", 0, 360)]
    + hop(LEFT, RIGHT)
    + idle(RIGHT, 1, "happy")
    + [(RIGHT, 0, "blink", "a", 0, 110), (RIGHT, 0, "open", "b", 1, 260)]
    + hop(RIGHT, MID)
)


def main():
    root = Path(__file__).resolve().parent.parent
    out = root / "assets"
    out.mkdir(exist_ok=True)
    frames, durations = [], []
    for x, lift, expr, legs, hb, ms in TIMELINE:
        frames.append(frame(x, lift, expr, legs, hb).resize((W * SCALE, H * SCALE), Image.NEAREST))
        durations.append(ms)
    frames[0].save(out / "octocat.gif", save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, disposal=2, transparency=T, optimize=False)
    # preview sheet on a light and a dark strip
    cols = 8
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W * SCALE, rows * H * SCALE * 2), (255, 255, 255))
    for i, f in enumerate(frames):
        f.info["transparency"] = T
        rgba = f.convert("RGBA")
        cx, cy = (i % cols) * W * SCALE, (i // cols) * H * SCALE * 2
        sheet.paste((13, 17, 23), (cx, cy + H * SCALE, cx + W * SCALE, cy + 2 * H * SCALE))
        sheet.paste(rgba, (cx, cy), rgba)
        sheet.paste(rgba, (cx, cy + H * SCALE), rgba)
    sheet.save(out / "octocat-sheet.png")
    print(len(frames), "frames,", sum(durations), "ms")


if __name__ == "__main__":
    main()
