"""Draw the six Binary Search diagrams as SVG files.

Colours are CSS variables with fallbacks: on GitHub the fallbacks (light) show;
inside a card the card's stylesheet sets them, including for night mode.
Captions live in each card.md (the image's alt text), not in the SVG, so they
reflow on a phone.

Usage: python3 study/tools/binary_search_diagrams.py "study/05 Binary Search"
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

# name: (fallback colour). Night values are set in build.py's CSS.
PAL = {
    "bg": "#ffffff", "ink": "#18212e", "mute": "#657184",
    "cell": "#e8efff", "cellS": "#7597eb",
    "off": "#edf0f3", "offS": "#d5dce4", "offT": "#8591a0",
    "key": "#fff0d9", "keyS": "#bc782b",
}


def v(name):
    return f"var(--d-{name},{PAL[name]})"


def svg(w, h, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' "
            f"font-family=\"{FONT}\"><rect width='{w}' height='{h}' rx='14' style='fill:{v('bg')}'/>{body}</svg>\n")


KIND = {"cell": ("cell", "cellS", "ink"), "off": ("off", "offS", "offT"), "key": ("key", "keyS", "ink")}


def box(x, y, w, h, label, kind="cell", size=18, weight=600):
    f, s, t = KIND[kind]
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' style='fill:{v(f)};stroke:{v(s)};stroke-width:2'/>"
            f"<text x='{x + w / 2}' y='{y + h / 2 + size * 0.36}' text-anchor='middle' font-size='{size}' "
            f"font-weight='{weight}' style='fill:{v(t)}'>{label}</text>")


def txt(x, y, s, size=15, color="mute", anchor="middle", weight=500):
    return (f"<text x='{x}' y='{y}' text-anchor='{anchor}' font-size='{size}' font-weight='{weight}' "
            f"style='fill:{v(color)}'>{s}</text>")


def line(x1, y1, x2, y2, color="ink", width=2, dash=None):
    d = f";stroke-dasharray:{dash}" if dash else ""
    return f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' style='stroke:{v(color)};stroke-width:{width}{d}'/>"


def write(name, w, h, body):
    (OUT / name / "diagram.svg").write_text(svg(w, h, body))


# 1. Binary Search: one step looking for 9.
arr, W, x0 = [1, 3, 5, 7, 9, 11, 13], 64, 56
b = ""
for i, val in enumerate(arr):
    kind = "key" if i == 3 else ("off" if i < 3 else "cell")
    b += box(x0 + i * W, 28, W - 8, 56, val, kind, 20)
    b += txt(x0 + i * W + 28, 108, i, 14)
for i, name in [(0, "l"), (3, "m"), (6, "r")]:
    b += txt(x0 + i * W + 28, 136, name, 18, "keyS" if name == "m" else "ink", weight=700)
write("binary-search", 560, 156, b)

# 2. Search a 2D Matrix: the grid and the same values as one list.
M = [[1, 3, 5], [7, 9, 11], [13, 15, 17]]
b = ""
for r in range(3):
    for c in range(3):
        b += box(196 + c * 58, 20 + r * 52, 52, 46, M[r][c], "key" if (r, c) == (1, 1) else "cell", 18)
for r in range(3):
    b += txt(184, 49 + r * 52, f"row {r}", 14, anchor="end")
b += line(280, 182, 280, 206, "mute") + f"<path d='M273,200 L280,208 L287,200' style='fill:none;stroke:{v('mute')};stroke-width:2'/>"
for k, val in enumerate(sum(M, [])):
    b += box(28 + k * 57, 218, 51, 46, val, "key" if k == 4 else "cell", 18)
    b += txt(28 + k * 57 + 25.5, 286, k, 14, "keyS" if k == 4 else "mute", weight=700 if k == 4 else 500)
b += txt(280, 312, "position k in the list", 14)
write("search-2d-matrix", 560, 328, b)

# 3. Koko Eating Bananas: hours needed at every speed.
piles, h = [3, 6, 7, 11], 8
hours = lambda k: sum(-(-p // k) for p in piles)
b, W, x0 = "", 46, 26
for k in range(1, 12):
    kind = "key" if k == 4 else ("cell" if hours(k) <= h else "off")
    b += box(x0 + (k - 1) * W, 40, W - 6, 48, k, kind, 18)
    b += txt(x0 + (k - 1) * W + 20, 114, f"{hours(k)}h", 14, "keyS" if k == 4 else ("ink" if hours(k) <= h else "offT"),
             weight=700 if k == 4 else 500)
b += txt(x0 + 1.5 * W + 20, 26, "too slow", 15, "offT", weight=600)
b += txt(x0 + 7 * W + 20, 26, "fast enough", 15, "ink", weight=600)
b += line(x0 + 3 * W - 3, 34, x0 + 3 * W - 3, 124, "ink", 2, "4 4")
b += txt(x0 + 3 * W + 20, 148, "answer", 15, "keyS", weight=700)
write("eating-bananas", 560, 162, b)


def bars(a, kinds, x0=56, base=176, unit=15, W=68):
    s = ""
    for i, val in enumerate(a):
        hgt = 34 + val * unit
        s += box(x0 + i * W, base - hgt, W - 14, hgt, val, kinds[i], 18)
        s += txt(x0 + i * W + (W - 14) / 2, base + 22, i, 14)
    return s


R = [4, 5, 6, 7, 0, 1, 2]

# 4. Find Minimum: two rising runs, one drop.
b = bars(R, ["off"] * 4 + ["key", "cell", "cell"])
b += txt(56 + 3 * 68 + 27, 228, "m", 18, "ink", weight=700) + txt(56 + 6 * 68 + 27, 228, "r", 18, "ink", weight=700)
b += txt(56 + 4 * 68 + 27, 228, "min", 16, "keyS", weight=700)
write("find-minimum-in-rotated-sorted-array", 560, 244, b)

# 5. Search in Rotated Sorted Array: the last value splits the halves.
y2 = 176 - (34 + 2 * 15)
b = line(40, y2, 520, y2, "ink", 2, "6 5")
b += bars(R, ["off"] * 4 + ["cell", "key", "cell"])
b += txt(524, y2 - 8, "last value", 14, "ink", "end", 600)
b += txt(56 + 1.5 * 68 + 27, 228, "left half", 16, "offT", weight=700)
b += txt(56 + 5 * 68 + 27, 228, "right half", 16, "ink", weight=700)
write("find-target-in-rotated-sorted-array", 560, 244, b)

# 6. Time Based Key-Value Store: a key's history on a timeline.
b, x0, step = "", 40, 60
b += line(x0, 120, x0 + 8 * step, 120, "mute", 2)
for t in range(9):
    b += line(x0 + t * step, 114, x0 + t * step, 126, "mute", 2) + txt(x0 + t * step, 148, t, 14)
for t, val, kind in [(1, "bar", "cell"), (4, "baz", "key"), (7, "qux", "off")]:
    x = x0 + t * step
    b += line(x, 84, x, 120, KIND[kind][1], 2)
    b += box(x - 38, 30, 76, 54, val, kind, 18)
q = x0 + 5 * step
b += line(q, 20, q, 132, "keyS", 3, "5 4")
b += txt(q, 176, "get at time 5", 15, "keyS", weight=700)
write("time-based-key-value-store", 560, 192, b)
print("ok")
