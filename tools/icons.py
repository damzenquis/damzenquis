"""Draws the small animated pixel icons and box bars used in the profile README.

Same style as the bonsai and the Octocat: chunky pixels, near-black outline,
transparent background. Run:  python tools/icons.py   (needs Pillow)
Writes into assets/.
"""
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "assets"

COLOURS = {
    "k": (20, 16, 11),     # outline ink (same as the bonsai)
    "w": (250, 248, 240),  # white
    "r": (218, 54, 51),    # red
    "R": (255, 110, 100),  # red, flashing
    "b": (56, 139, 253),   # blue
    "p": (163, 113, 247),  # purple
    "y": (240, 200, 60),   # bulb, lit
    "Y": (255, 236, 140),  # bulb highlight / glow
    "d": (150, 130, 80),   # bulb, off
    "g": (120, 112, 100),  # bulb base
    "h": (232, 80, 110),   # heart
    "H": (255, 160, 175),  # heart highlight
    "c": (110, 62, 36),    # coffee
    "m": (236, 226, 206),  # mug
    "M": (196, 180, 156),  # mug shadow
    "s": (150, 150, 162),  # steam
}


def save_gif(name, frames, scale):
    """frames = [(rows, ms)], rows = list of strings, '.' = transparent."""
    keys = list(COLOURS)
    pal = [0, 0, 0] + [v for k in keys for v in COLOURS[k]]
    imgs, durs = [], []
    for rows, ms in frames:
        w, h = max(len(r) for r in rows), len(rows)
        im = Image.new("P", (w, h), 0)
        im.putpalette(pal)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    im.putpixel((x, y), keys.index(ch) + 1)
        imgs.append(im.resize((w * scale, h * scale), Image.NEAREST))
        durs.append(ms)
    imgs[0].save(OUT / name, save_all=True, append_images=imgs[1:], duration=durs,
                 loop=0, disposal=2, transparency=0, optimize=False)


def sub(rows, old, new):
    return [r.replace(old, new) for r in rows]


# ---- Beware: a stop sign whose "!" flashes ----
BEWARE = [
    "..kkkkkk..",
    ".krrrrrrk.",
    "krrrwwrrrk",
    "krrrwwrrrk",
    "krrrwwrrrk",
    "krrrwwrrrk",
    "krrrrrrrrk",
    "krrrwwrrrk",
    ".krrrrrrk.",
    "..kkkkkk..",
]

# ---- Disclaimer: an info sign whose dot hops ----
INFO_BODY = [
    "..kkkkkk..",
    ".kbbbbbbk.",
    "kbbbbbbbbk",
    "kbbbbbbbbk",
    "kbbwwwbbbk",
    "kbbbwwbbbk",
    "kbbbwwbbbk",
    "kbbwwwwbbk",
    ".kbbbbbbk.",
    "..kkkkkk..",
]


def info(dot_row):
    rows = list(INFO_BODY)
    rows[dot_row] = rows[dot_row][:4] + "ww" + rows[dot_row][6:]
    return rows


# ---- Important: a speech bubble with a "!" that bobs ----
BUBBLE = [
    ".kkkkkkkk.",
    "kppppppppk",
    "kpppwwpppk",
    "kpppwwpppk",
    "kpppwwpppk",
    "kppppppppk",
    "kpppwwpppk",
    ".kppkkkkk.",
    ".kpk......",
    ".kk.......",
]


def shift_up(rows, n):
    w = len(rows[0])
    return rows[n:] + ["." * w] * n


# ---- Tip: a light bulb that flickers ----
BULB_ON = [
    "Y........Y",
    "...kkkk...",
    "..kyYyyk..",
    ".kyYyyyyk.",
    ".kyYyyyyk.",
    ".kyyyyyyk.",
    "..kyyyyk..",
    "...kggk...",
    "...kggk...",
    "....kk....",
]
BULB_OFF = sub(sub(BULB_ON, "Y", "d"), "y", "d")
BULB_OFF[0] = ".........."

# ---- Support: a beating heart ----
HEART_BIG = [
    "..........",
    ".kkk.kkk..",
    "khhhkhhhk.",
    "khHhhhhhk.",
    "khhhhhhhk.",
    ".khhhhhk..",
    "..khhhk...",
    "...khk....",
    "....k.....",
    "..........",
]
HEART_SMALL = [
    "..........",
    "..........",
    "..kk.kk...",
    ".khhkhhk..",
    ".khHhhhk..",
    "..khhhk...",
    "...khk....",
    "....k.....",
    "..........",
    "..........",
]

# ---- Coffee: a mug with rising steam ----
MUG = [
    ".kkkkkkk..",
    ".kccccckk.",
    ".kmmmmMk.k",
    ".kmmmmMk.k",
    ".kmmmmMkk.",
    "..kmmMk...",
    "...kkk....",
]
STEAM = [
    ["...s..s...", "..s..s....", "...s..s..."],
    ["..s..s....", "...s..s...", "..s..s...."],
    ["...s..s...", "..s..s....", ".........."],
    ["..........", "...s..s...", "..s..s...."],
]


# ---- Box bars: a coloured bar with a light pulse flowing down ----
BARS = {
    "beware": ((218, 54, 51), 0),
    "disclaimer": ((56, 139, 253), 6),
    "important": ((163, 113, 247), 12),
    "tip": ((46, 160, 67), 18),
    "support": ((210, 153, 34), 24),
}


def bar(name, rgb, phase, rows, scale=3):
    """Three art pixels wide: highlight, colour, shadow, with a glow stepping down.

    Written as an animated SVG, not a GIF: GitHub wraps GIFs in its own
    play/pause player, which breaks align="left" and lets text run over the bar.
    """
    hexc = lambda c: "#%02x%02x%02x" % c
    lit = tuple(min(255, c + 90) for c in rgb)
    hi = tuple(min(255, c + 40) for c in rgb)
    lo = tuple(int(c * .7) for c in rgb)
    steps = list(range(-4, rows + 4)) + [-4] * 18          # flow, then rest off-bar
    frame = 0.09
    dur = len(steps) * frame
    values = ";".join(str(v - 1) for v in steps)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{3 * scale}" height="{rows * scale}" '
           f'viewBox="0 0 3 {rows}" shape-rendering="crispEdges">'
           f'<rect x="0" y="0" width="1" height="{rows}" fill="{hexc(hi)}"/>'
           f'<rect x="1" y="0" width="1" height="{rows}" fill="{hexc(rgb)}"/>'
           f'<rect x="2" y="0" width="1" height="{rows}" fill="{hexc(lo)}"/>'
           f'<rect x="0" y="-5" width="2" height="3" fill="{hexc(lit)}">'
           f'<animate attributeName="y" values="{values}" dur="{dur:.2f}s" calcMode="discrete" '
           f'begin="-{phase * frame:.2f}s" repeatCount="indefinite"/></rect></svg>')
    (OUT / f"bar-{name}.svg").write_text(svg, encoding="utf-8")


# ---- Waving hand: drawn once, then rotated about the wrist ----
HAND = [
    ".....yy......",
    "..yy.yy.yy...",
    "..yy.yy.yy...",
    "..yy.yy.yy.yy",
    "..yy.yy.yy.yy",
    "..yy.yy.yy.yy",
    "y.yy.yy.yy.yy",
    "yy.y.yy.yy.yy",
    "yyyyyyyyyyyyy",
    ".yyyyyyyyyyyy",
    "..yyyyyyyyyyy",
    "..yyyyyyyyyyy",
    "...yyyyyyyyy.",
    "....yyyyyyy..",
    "....yyyyyyy..",
    "....yyyyyyy..",
]
HAND_COLOURS = [(20, 16, 11), (247, 201, 72), (255, 230, 150), (214, 156, 44)]


def wave():
    size, ox, oy = 24, 5, 4            # canvas, hand offset
    pivot = (ox + 7.5, oy + 15.5)        # the wrist
    base = Image.new("L", (size, size), 0)
    for y, row in enumerate(HAND):
        for x, ch in enumerate(row):
            if ch != ".":
                base.putpixel((ox + x, oy + y), 1)
    pal = [0, 0, 0] + [v for c in HAND_COLOURS for v in c]
    frames = []
    for angle, ms in [(0, 140), (-14, 110), (-24, 160), (-14, 110), (0, 110), (10, 140), (0, 110),
                      (-14, 110), (-24, 160), (-14, 110), (0, 900)]:
        m = base.rotate(angle, resample=Image.NEAREST, center=pivot)
        on = {(x, y) for y in range(size) for x in range(size) if m.getpixel((x, y))}
        im = Image.new("P", (size, size), 0)
        im.putpalette(pal)
        for x, y in on:
            c = 3 if (x - 1, y - 1) not in on else 4 if (x + 1, y + 1) not in on else 2
            im.putpixel((x, y), c)
        for x, y in on:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in on and 0 <= n[0] < size and 0 <= n[1] < size:
                    im.putpixel(n, 1)
        frames.append((im.resize((size * 2, size * 2), Image.NEAREST), ms))
    frames[0][0].save(OUT / "wave.gif", save_all=True, append_images=[f for f, _ in frames[1:]],
                      duration=[ms for _, ms in frames], loop=0, disposal=2, transparency=0,
                      optimize=False)


# ---- Contact buttons: grey name on the left, brand-coloured pixel icon on the right ----
BUTTON_ICONS = {
    "linkedin": ("#0a66c2", {"w": "#ffffff"}, [
        "ww......",
        "ww......",
        "........",
        "ww.wwww.",
        "ww.wwwww",
        "ww.ww.ww",
        "ww.ww.ww",
        "ww.ww.ww",
    ]),
    "kofi": ("#29abe0", {"w": "#ffffff", "r": "#ff5e5b"}, [
        "........",
        "wwwwww..",
        "wrwrwww.",
        "wrrrww.w",
        "wwrwww.w",
        "wwwwwww.",
        ".wwww...",
        "........",
    ]),
    # Google "G", drawn in one colour at a time (see DRAW_ORDER)
    "gmail": ("#ffffff", {"r": "#ea4335", "y": "#fbbc05", "g": "#34a853", "b": "#4285f4"}, [
        "...rrrr...",
        ".rrrrrrrr.",
        "rrr....r..",
        "yy........",
        "yy...bbbbb",
        "yy...bbbbb",
        "yyy....bbb",
        ".ggg..bbb.",
        "..gggggbb.",
        "...gggg...",
    ]),
}

# All three button icons share one 4 s loop: they move for the first 0.8 s
# (eight 0.1 s steps), then all stand still for 3.2 s, then repeat.
LOOP = 4.0
STEP = 0.1


def key_times(n):
    """keyTimes for n values, one value per 0.1 s step from t = 0."""
    return ";".join(f"{i * STEP / LOOP:.3f}" for i in range(n))


def anim(tag, attr, values, **extra):
    more = "".join(f' {k}="{v}"' for k, v in extra.items())
    return (f'<{tag} attributeName="{attr}" values="{";".join(map(str, values))}" '
            f'keyTimes="{key_times(len(values))}" dur="{LOOP:g}s" calcMode="discrete" '
            f'repeatCount="indefinite"{more}/>')


def button(key, label):
    colour, cols, rows = BUTTON_ICONS[key]
    h = 28
    tw = round(len(label) * 7.6 + (len(label) - 1) * 1.2)
    lw = tw + 24
    off = (h - len(rows) * 2) // 2

    def rects(keep=lambda x, ch: True):
        return "".join(f'<rect x="{lw + off + x * 2}" y="{off + y * 2}" width="2" height="2" fill="{cols[ch]}"/>'
                       for y, row in enumerate(rows) for x, ch in enumerate(row)
                       if ch != "." and keep(x, ch))

    if key == "gmail":
        # The G draws itself in: red, yellow, green, blue, one every 0.2 s, done at 0.8 s.
        px = "".join(f'<g opacity="0">{rects(lambda x, c, ch=ch: c == ch)}'
                     + anim("animate", "opacity", [0] * (2 + 2 * i) + [1]) + "</g>"
                     for i, ch in enumerate("rygb"))
    elif key == "kofi":
        # The cup spins a full turn in 45-degree steps and lands back where it started.
        cx, cy = lw + h / 2, h / 2
        turn = [f"{a} {cx} {cy}" for a in range(0, 360, 45)] + [f"0 {cx} {cy}"]
        px = (f'<g>{rects()}' + anim("animateTransform", "transform", turn, type="rotate") + "</g>")
    elif key == "linkedin":
        # The "n" does a small hop to get ready, then a full jump; the "i" stays put.
        hop = [f"0 {dy}" for dy in (0, -2, 0, -4, -6, -6, -4, -2, 0)]
        px = (rects(lambda x, ch: x < 3) + f'<g>{rects(lambda x, ch: x >= 3)}'
              + anim("animateTransform", "transform", hop, type="translate") + "</g>")
    else:
        px = rects()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw + h}" height="{h}" role="img" '
           f'aria-label="{label}"><title>{label}</title>'
           f'<rect width="{lw}" height="{h}" fill="#555"/>'
           f'<rect x="{lw}" width="{h}" height="{h}" fill="{colour}"/>'
           + (f'<rect x="{lw}" y=".5" width="{h - .5}" height="{h - 1}" fill="none" stroke="#c8ccd1"/>'
              if colour == "#ffffff" else "")   # keep a white square visible on white pages
           + f''
           f'<g shape-rendering="crispEdges">{px}</g>'
           f'<text x="{lw / 2}" y="18" fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,'
           f'DejaVu Sans,sans-serif" font-size="10" font-weight="bold" letter-spacing="1.2" '
           f'textLength="{tw}">{label}</text></svg>')
    (OUT / f"btn-{key}.svg").write_text(svg, encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    s = 2
    save_gif("icon-beware.gif", [(BEWARE, 700), (sub(BEWARE, "w", "r"), 160), (BEWARE, 160),
                                 (sub(BEWARE, "w", "r"), 160), (sub(BEWARE, "r", "R"), 200)], s)
    save_gif("icon-disclaimer.gif", [(info(2), 900), (info(1), 120), (info(0 + 1), 80), (info(2), 120),
                                     (info(2), 500)], s)
    save_gif("icon-important.gif", [(BUBBLE, 600), (shift_up(BUBBLE, 1), 150), (BUBBLE, 150),
                                    (shift_up(BUBBLE, 1), 150), (BUBBLE, 900),
                                    (sub(BUBBLE, "w", "p"), 250)], s)
    save_gif("icon-tip.gif", [(BULB_ON, 1200), (BULB_OFF, 90), (BULB_ON, 90), (BULB_OFF, 120),
                              (BULB_ON, 900), (BULB_OFF, 600)], s)
    save_gif("icon-support.gif", [(HEART_BIG, 160), (HEART_SMALL, 140), (HEART_BIG, 160),
                                  (HEART_SMALL, 700)], s)
    save_gif("coffee.gif", [(st + MUG, 220) for st in STEAM], s)
    for name, (rgb, phase) in BARS.items():
        bar(name, rgb, phase, rows=24 if name == "important" else 22)  # Important wraps to 3 lines
    wave()
    for key, label in (("linkedin", "LINKEDIN"), ("kofi", "KO-FI"), ("gmail", "GMAIL")):
        button(key, label)
    print("icons written to", OUT)


if __name__ == "__main__":
    main()
