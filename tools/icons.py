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
    print("icons written to", OUT)


if __name__ == "__main__":
    main()
