"""Generate the six Binary Search diagrams as standalone SVG files.

Usage: python3 study/tools/binary_search_diagrams.py "study/05 Binary Search"
"""
import sys
from pathlib import Path
OUT = Path(sys.argv[1])

FONT = "font-family='-apple-system,Segoe UI,Helvetica,Arial,sans-serif'"
C = dict(cell="#e8eefc", cellS="#4a6fd1", off="#f1f1f1", offS="#c9c9c9", offT="#a8a8a8",
         good="#d9f2df", goodS="#2e9e4f", bad="#fde3e1", badS="#d64541", ink="#1f2937", mute="#6b7280")

def svg(w, h, body):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' {FONT}>"
            f"<rect x='0' y='0' width='{w}' height='{h}' rx='10' fill='#ffffff'/>{body}</svg>\n")

def cell(x, y, v, fill, stroke, ink=C["ink"], w=44, h=36, bold=False):
    fw = "700" if bold else "500"
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='{fill}' stroke='{stroke}' stroke-width='1.5'/>"
            f"<text x='{x+w/2}' y='{y+h/2+5}' text-anchor='middle' font-size='15' font-weight='{fw}' fill='{ink}'>{v}</text>")

def text(x, y, s, size=13, fill=None, anchor="middle", weight="400"):
    return f"<text x='{x}' y='{y}' text-anchor='{anchor}' font-size='{size}' font-weight='{weight}' fill='{fill or C['ink']}'>{s}</text>"

def arrow_up(x, y, label, color):
    return (f"<line x1='{x}' y1='{y+22}' x2='{x}' y2='{y+4}' stroke='{color}' stroke-width='2'/>"
            f"<path d='M{x-5},{y+9} L{x},{y+2} L{x+5},{y+9}' fill='none' stroke='{color}' stroke-width='2'/>"
            + text(x, y + 38, label, 13, color, weight="600"))

# 1. binary-search: one step
b = text(320, 28, "Find 9. Middle is 7, and 7 &lt; 9, so everything left of the middle is too small.", 14, weight="600")
arr = [1, 3, 5, 7, 9, 11, 13]; x0 = 166
for i, v in enumerate(arr):
    if i <= 3: b += cell(x0 + i*44, 50, v, C["off"], C["offS"], C["offT"])
    else: b += cell(x0 + i*44, 50, v, C["cell"], C["cellS"])
for i in range(7): b += text(x0 + i*44 + 22, 104, i, 11, C["mute"])
b += arrow_up(x0 + 0*44 + 22, 108, "l", C["mute"]) + arrow_up(x0 + 3*44 + 22, 108, "m", C["badS"]) + arrow_up(x0 + 6*44 + 22, 108, "r", C["mute"])
b += text(320, 182, "Next range: l = m + 1. The checked middle leaves the range with its half.", 13, C["mute"])
(OUT / "binary-search/diagram.svg").write_text(svg(640, 200, b))

# 2. search-2d-matrix: matrix and flattened list
M = [[1, 3, 5], [7, 9, 11], [13, 15, 17]]
b = text(320, 26, "Read in rows, the matrix is one sorted list. Position k is row k // 3, column k % 3.", 14, weight="600")
for r in range(3):
    for c in range(3):
        hit = (r, c) == (1, 1)
        b += cell(40 + c*48, 46 + r*42, M[r][c], C["good"] if hit else C["cell"], C["goodS"] if hit else C["cellS"], bold=hit)
b += text(112, 188, "matrix (3 by 3)", 12, C["mute"])
b += f"<path d='M205,109 L235,109' stroke='{C['mute']}' stroke-width='2'/><path d='M229,103 L236,109 L229,115' fill='none' stroke='{C['mute']}' stroke-width='2'/>"
flat = sum(M, []); x0 = 248
for k, v in enumerate(flat):
    hit = k == 4
    b += cell(x0 + k*40, 90, v, C["good"] if hit else C["cell"], C["goodS"] if hit else C["cellS"], w=36, bold=hit)
    b += text(x0 + k*40 + 18, 144, k, 11, C["mute"])
b += text(x0 + 180, 172, "k = 4  →  row 4 // 3 = 1, column 4 % 3 = 1  →  value 9", 13, C["goodS"], weight="600")
(OUT / "search-2d-matrix/diagram.svg").write_text(svg(640, 205, b))

# 3. eating-bananas: speeds split into too slow / fast enough
piles, h = [3, 6, 7, 11], 8
hours = lambda k: sum(-(-p // k) for p in piles)
b = text(320, 26, "piles = [3, 6, 7, 11], h = 8. Every speed from 1 to 11 is either too slow or fast enough.", 14, weight="600")
x0 = 72
for k in range(1, 12):
    ok = hours(k) <= h
    b += cell(x0 + (k-1)*46, 52, k, C["good"] if ok else C["bad"], C["goodS"] if ok else C["badS"], bold=(k == 4))
    b += text(x0 + (k-1)*46 + 22, 108, f"{hours(k)}h", 12, C["goodS"] if ok else C["badS"])
b += text(x0 - 14, 75, "k", 13, C["mute"], anchor="end") + text(x0 - 14, 108, "hours", 12, C["mute"], anchor="end")
b += f"<line x1='{x0+3*46-1}' y1='44' x2='{x0+3*46-1}' y2='118' stroke='{C['ink']}' stroke-width='2' stroke-dasharray='4 3'/>"
b += text(x0 + 1.5*46, 138, "too slow (more than 8 hours)", 12, C["badS"], weight="600")
b += text(x0 + 7*46, 138, "fast enough: every faster speed also works", 12, C["goodS"], weight="600")
b += arrow_up(x0 + 3*46 + 22, 146, "answer: the first speed that fits, k = 4", C["goodS"])
(OUT / "eating-bananas/diagram.svg").write_text(svg(640, 205, b))

# helper for rotated-array bar charts
def bars(a, x0, base, unit, colors, labels=None):
    s = ""
    for i, v in enumerate(a):
        hgt = 14 + (v + 1) * unit
        fill, stroke = colors[i]
        s += f"<rect x='{x0+i*56}' y='{base-hgt}' width='40' height='{hgt}' rx='5' fill='{fill}' stroke='{stroke}' stroke-width='1.5'/>"
        s += text(x0 + i*56 + 20, base - hgt / 2 + 5, v, 14, weight="700")
        s += text(x0 + i*56 + 20, base + 16, i, 11, C["mute"])
    return s

R = [4, 5, 6, 7, 0, 1, 2]
# 4. find-minimum
cols = [(C["off"], C["offS"])] * 4 + [(C["cell"], C["cellS"])] * 3
cols[4] = (C["good"], C["goodS"])
b = text(320, 26, "Two rising runs with one drop. The minimum is where the drop lands.", 14, weight="600")
b += bars(R, 132, 170, 11, cols)
b += f"<path d='M{132+3*56+44},{100} C{132+3*56+52},{120} {132+4*56-6},{140} {132+4*56-2},{150}' fill='none' stroke='{C['badS']}' stroke-width='2' stroke-dasharray='4 3'/>"
b += text(132 + 3*56 + 46, 92, "drop", 12, C["badS"], weight="600")
b += text(132 + 3*56 + 20, 210, "m: 7", 13, C["badS"], weight="600") + text(132 + 6*56 + 20, 210, "r: 2", 13, C["mute"], weight="600")
b += text(320, 236, "nums[m] = 7 &gt; nums[r] = 2, so the drop is right of m: l = m + 1. (Gray: ruled out.)", 13, C["mute"])
(OUT / "find-minimum-in-rotated-sorted-array/diagram.svg").write_text(svg(640, 254, b))

# 5. find-target
cols = [(C["cell"], C["cellS"])] * 4 + [(C["good"], C["goodS"])] * 3
b = text(320, 26, "Find 1. The last value (2) splits the halves: right half ≤ 2, left half &gt; 2.", 14, weight="600")
yline = 170 - (14 + 3 * 11)
b += f"<line x1='118' y1='{yline}' x2='{132+7*56}' y2='{yline}' stroke='{C['ink']}' stroke-width='1.5' stroke-dasharray='5 4'/>"
b += bars(R, 132, 170, 11, cols)
b += text(132 + 7*56 + 4, yline + 4, "nums[-1] = 2", 12, anchor="start")
b += text(132 + 1.5*56 + 20, 210, "left half: 0 to pivot - 1", 13, C["cellS"], weight="600")
b += text(132 + 5*56 + 20, 210, "right half: pivot to end", 13, C["goodS"], weight="600")
b += text(320, 236, "1 ≤ 2, so 1 can only be in the right half. Binary search there.", 13, C["mute"])
(OUT / "find-target-in-rotated-sorted-array/diagram.svg").write_text(svg(640, 254, b))

# 6. time-based: timeline
b = text(320, 26, "get(\"foo\", 5): the last entry at or before time 5.", 14, weight="600")
b += f"<line x1='60' y1='110' x2='590' y2='110' stroke='{C['mute']}' stroke-width='2'/>"
for t in range(0, 11):
    x = 60 + t * 50
    b += f"<line x1='{x}' y1='105' x2='{x}' y2='115' stroke='{C['mute']}' stroke-width='1.5'/>" + text(x, 132, t, 11, C["mute"])
entries = [(1, "bar", "ok"), (4, "baz", "ans"), (7, "qux", "no")]
for t, v, kind in entries:
    x = 60 + t * 50
    fill, stroke, ink = {"ok": (C["cell"], C["cellS"], C["ink"]), "ans": (C["good"], C["goodS"], C["ink"]), "no": (C["off"], C["offS"], C["offT"])}[kind]
    b += f"<line x1='{x}' y1='86' x2='{x}' y2='110' stroke='{stroke}' stroke-width='2'/>"
    b += cell(x - 40, 50, f"{t}: {v}", fill, stroke, ink, w=80, bold=(kind == "ans"))
qx = 60 + 5 * 50
b += f"<line x1='{qx}' y1='96' x2='{qx}' y2='150' stroke='{C['badS']}' stroke-width='2' stroke-dasharray='4 3'/>"
b += text(qx, 168, "asked-for time: 5", 13, C["badS"], weight="600")
b += text(320, 196, "Entries at or before 5: \"bar\", \"baz\". After 5: \"qux\". Answer: the last one before the line, \"baz\".", 13, C["mute"])
(OUT / "time-based-key-value-store/diagram.svg").write_text(svg(640, 214, b))
print("ok")
