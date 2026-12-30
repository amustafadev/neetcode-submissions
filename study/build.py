"""Build the Anki deck and the study page from study/**/card.md.

Each card.md becomes one "Solve" note (problem on the front, everything else
on the back). Each look-alike bullet becomes one "Recognise" note (a disguised
problem on the front, the problem it matches and why on the back). Note IDs are
stable, so importing a rebuilt deck updates existing cards and keeps review history.

Outputs (not committed; rebuild any time):
  study/anki/neetcode-150.apkg   double-click to import into Anki
  study/preview.html             the study page (Workbench design)

The page is an app: this script embeds the cards as data, and study/preview/app.js
renders every screen from it, styled by study/preview/app.css.

Usage: study/.venv/bin/python study/build.py
"""
import hashlib
import html
import json
import re
from pathlib import Path

import genanki
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

STUDY = Path(__file__).resolve().parent
FONTS = STUDY / "fonts"
APP = STUDY / "preview"
OUT_APKG = STUDY / "anki" / "neetcode-150.apkg"
OUT_PREVIEW = STUDY / "preview.html"

# Card sections, in order, mapped to field names.
SECTIONS = {
    "Problem": "Problem",
    "Generic phrasing": "Generic",
    "Why this pattern fits": "Fit",
    "Recognise it next time": "Recognise",
    "Solution in words": "Solution",
    "Code": "Code",
    "Traps": "Traps",
    "Complexity": "Complexity",
    "Performance": "Performance",
    "Look-alikes": "LookAlikes",
}

# Fonts, embedded in the deck and loaded by the page. FONTDIR is "" in Anki, "fonts/" in the page.
FONT_CSS = """
@font-face { font-family: "Instrument Serif"; src: url("FONTDIR_instrument-serif.woff2") format("woff2"); font-weight: 400; font-style: normal; }
@font-face { font-family: "Instrument Serif"; src: url("FONTDIR_instrument-serif-italic.woff2") format("woff2"); font-weight: 400; font-style: italic; }
@font-face { font-family: "Instrument Sans"; src: url("FONTDIR_instrument-sans.woff2") format("woff2"); font-weight: 400 700; }
@font-face { font-family: "JetBrains Mono"; src: url("FONTDIR_jetbrains-mono.woff2") format("woff2"); font-weight: 400 600; }
"""

# Syntax colours for highlighted code (Pygments classes, prefixed "tk-"). Shared by the deck and the page.
TOKEN_CSS = """
.tk-k, .tk-kn, .tk-kc, .tk-kd, .tk-ow { color: #a02d6e; }
.tk-nf, .tk-nc { color: #0e6b61; font-weight: 500; }
.tk-mi, .tk-mf { color: #9a5a0b; }
.tk-c1, .tk-c, .tk-cm { color: #8c8577; font-style: italic; }
.tk-s1, .tk-s2, .tk-s, .tk-sa { color: #2f6f2f; }
.tk-bp, .tk-nb { color: #3e5ba9; }
.tk-o { color: #6b7079; }
.night .tk-k, .night .tk-kn, .night .tk-kc, .night .tk-kd, .night .tk-ow,
.nightMode .tk-k, .nightMode .tk-kn, .nightMode .tk-kc, .nightMode .tk-ow { color: #e98fc0; }
.night .tk-nf, .night .tk-nc, .nightMode .tk-nf, .nightMode .tk-nc { color: #7fd1c4; }
.night .tk-mi, .night .tk-mf, .nightMode .tk-mi, .nightMode .tk-mf { color: #e0a95a; }
.night .tk-c1, .night .tk-c, .nightMode .tk-c1, .nightMode .tk-c { color: #8f8a7f; }
.night .tk-s1, .night .tk-s2, .night .tk-s, .nightMode .tk-s1, .nightMode .tk-s2 { color: #9fd49a; }
.night .tk-bp, .night .tk-nb, .nightMode .tk-bp, .nightMode .tk-nb { color: #9fb6ff; }
.night .tk-o, .nightMode .tk-o { color: #a7a296; }
"""

# Anki card styles, in the Workbench look.
ANKI_CSS = FONT_CSS.replace("FONTDIR", "") + TOKEN_CSS + """
.card {
  --paper: #f6f3ec; --surface: #fffdf9; --ink: #1b1f24; --ink2: #3d434b; --muted: #6b7079; --line: #e4ded2;
  --accent: #0e6b61; --accent-ink: #0a524a; --accent-tint: #e2efeb; --warn-line: #d9a35a; --warn-tint: #fbefdb; --chip: #efe9dc;
  --d-bg: transparent; --d-ink: var(--ink); --d-mute: var(--muted); --d-cell: #e2efeb; --d-cellS: #0e6b61;
  --d-off: #efebe2; --d-offS: #ddd5c5; --d-offT: #8c8577; --d-key: #fbefdb; --d-keyS: #b9741a;
  margin: 0; padding: 0; background: var(--paper); color: var(--ink); text-align: left;
  font: 16px/1.6 "Instrument Sans", system-ui, sans-serif;
}
.card.nightMode, .nightMode .card, .card.night_mode, .night_mode .card {
  --paper: #15181c; --surface: #1c2025; --ink: #ece8df; --ink2: #c9c4b8; --muted: #9a958a; --line: #2e3238;
  --accent: #5fb3a6; --accent-ink: #8fd3c7; --accent-tint: #183a35; --warn-line: #c58a3a; --warn-tint: #2e2516; --chip: #2a2e34;
  --d-cell: #183a35; --d-cellS: #5fb3a6; --d-off: #23272d; --d-offS: #3a3f46; --d-offT: #7f7a70; --d-key: #3a2a14; --d-keyS: #e0a95a;
}
.card * { box-sizing: border-box; }
.band, .answer, .body, figure { padding-left: 24px; padding-right: 24px; }
.band { padding-top: 24px; padding-bottom: 8px; }
.kicker { margin: 0 0 6px; font-size: 13px; font-weight: 600; color: var(--accent-ink); }
h1 { font: 400 36px/1.08 "Instrument Serif", Georgia, serif; margin: 0; }
.body { padding-top: 8px; padding-bottom: 24px; }
.problem p { font-size: 17px; line-height: 1.7; color: var(--ink2); margin: 0 0 10px; }
.ask { margin: 16px 0 0; font-weight: 600; color: var(--accent-ink); }
.answer { background: var(--surface); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); padding-top: 20px; padding-bottom: 18px; }
.answer h2 { font: 400 30px/1.1 "Instrument Serif", Georgia, serif; color: var(--accent-ink); margin: 0 0 6px; }
.answer .generic { margin: 0; color: var(--ink2); }
figure { margin: 18px 0 0; }
figure svg { display: block; width: 100%; max-width: 560px; height: auto; margin: 0 auto; }
figcaption { font-size: 14px; color: var(--muted); margin-top: 8px; }
.body h3 { font: 600 16px/1.3 "Instrument Sans", sans-serif; margin: 24px 0 6px; }
.body p { margin: 0 0 10px; color: var(--ink2); }
.code { border: 1px solid var(--line); border-radius: 10px; background: var(--surface); overflow-x: auto; }
pre { margin: 0; padding: 14px 16px; font: 13px/1.7 "JetBrains Mono", ui-monospace, monospace; }
.card * { font-variant-ligatures: none !important; font-feature-settings: "liga" 0, "calt" 0 !important; }
code { font: 500 .86em "JetBrains Mono", ui-monospace, monospace; background: var(--chip); padding: 1px 5px; border-radius: 5px; }
pre code { background: none; padding: 0; font-size: inherit; }
.traps ul { list-style: none; padding: 0; margin: 0; }
.traps li { padding: 12px 14px; border-left: 3px solid var(--warn-line); background: var(--warn-tint); border-radius: 0 8px 8px 0; margin-bottom: 8px; color: var(--ink2); }
.traps p { color: var(--ink2); }
.table { overflow-x: auto; }
table { border-collapse: collapse; font-size: 14px; }
th, td { border-bottom: 1px solid var(--line); padding: 8px 10px; text-align: left; vertical-align: top; }
"""

SOLVE_FRONT = """<div class="band"><p class="kicker">Problem</p><h1>{{Title}}</h1></div>
<div class="body"><div class="problem">{{Problem}}</div><p class="ask">What pattern solves this?</p></div>"""

SOLVE_BACK = """{{FrontSide}}
<div class="answer"><h2>{{Pattern}}</h2><p class="generic">{{Generic}}</p></div>
{{#Diagram}}<figure>{{Diagram}}<figcaption>{{Caption}}</figcaption></figure>{{/Diagram}}
<div class="body">
{{#Fit}}<h3>Why it fits</h3>{{Fit}}{{/Fit}}
{{#Recognise}}<h3>Spot it next time</h3>{{Recognise}}{{/Recognise}}
{{#Solution}}<h3>Approach</h3>{{Solution}}{{/Solution}}
{{#Code}}<h3>Code</h3>{{Code}}{{/Code}}
{{#Traps}}<h3>Traps</h3><div class="traps">{{Traps}}</div>{{/Traps}}
{{#Complexity}}<h3>Complexity</h3>{{Complexity}}{{/Complexity}}
{{#Performance}}<h3>Performance</h3>{{Performance}}{{/Performance}}
</div>"""

RECOGNISE_FRONT = """<div class="band"><p class="kicker">Drill</p><h1>Which problem is this, really?</h1></div>
<div class="body"><div class="problem"><p>{{Story}}</p></div><p class="ask">Name the problem it matches, and its pattern.</p></div>"""

RECOGNISE_BACK = """{{FrontSide}}
<div class="answer"><p class="kicker">It is</p><h2>{{Title}}</h2>
<p class="generic"><b>{{Pattern}}.</b> {{Generic}}</p></div>
<div class="body"><h3>Why</h3><p>{{Why}}</p></div>"""

SOLVE_FIELDS = ["ID", "Title", "Section", "Type", "Pattern", "Problem", "Generic", "Diagram", "Caption",
                "Fit", "Recognise", "Solution", "Code", "Traps", "Complexity", "Performance"]
RECOGNISE_FIELDS = ["ID", "Story", "Why", "Pattern", "Title", "Section", "Generic"]

SOLVE_MODEL = genanki.Model(
    1735600001, "NeetCode Solve",
    fields=[{"name": f} for f in SOLVE_FIELDS],
    templates=[{"name": "Solve", "qfmt": SOLVE_FRONT, "afmt": SOLVE_BACK}],
    css=ANKI_CSS, sort_field_index=1)
RECOGNISE_MODEL = genanki.Model(
    1735600002, "NeetCode Recognise",
    fields=[{"name": f} for f in RECOGNISE_FIELDS],
    templates=[{"name": "Recognise", "qfmt": RECOGNISE_FRONT, "afmt": RECOGNISE_BACK}],
    css=ANKI_CSS, sort_field_index=1)


class StableNote(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for(self.fields[0])


# ---------- a small Markdown subset: headings, paragraphs, lists, tables, code, bold, inline code

def inline(s: str) -> str:
    codes = []

    def stash(m):
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, s)  # protect code spans first, so bold can wrap them
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def highlight_py(src: str) -> str:
    return highlight(src, PythonLexer(), HtmlFormatter(nowrap=True, classprefix="tk-")).rstrip("\n")


def code_block(src: str) -> str:
    return f"<div class='code'><pre><code>{highlight_py(src)}</code></pre></div>"


def md(text: str) -> str:
    lines, out, i = text.strip("\n").split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(code_block("\n".join(lines[i + 1:j])))
            i = j + 1
        elif line.startswith("## "):
            out.append(f"<h3>{inline(line[3:])}</h3>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<div class='table'><table><tr>{head}</tr>{body}</table></div>")
        elif re.match(r"^(- |\d+\. )", line):
            tag = "ul" if line.startswith("- ") else "ol"
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        elif line.strip():
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(- |\d+\. |```|\||## )", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
        else:
            i += 1
    return "\n".join(out)


# ---------- parsing card.md

def section_name(s: str) -> str:
    return re.sub(r"^\d+\s+", "", s)  # "05 Binary Search" -> "Binary Search"


def parse_card(path: Path) -> dict:
    text = path.read_text()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    head = text.split("\n## ", 1)[0]
    meta = dict(re.findall(r"^- \*\*(\w+):\*\* (.+)$", head, re.M))
    caption = re.search(r"^!\[(.*)\]\(diagram\.svg\)$", head, re.M)
    sections = {}
    for chunk in re.split(r"^## ", text, flags=re.M)[1:]:
        name, _, body = chunk.partition("\n")
        sections[name.strip()] = body.strip()
    unknown = set(sections) - set(SECTIONS)
    if unknown:
        raise SystemExit(f"{path}: unknown sections {unknown}")
    svg_path = path.parent / "diagram.svg"
    card = {
        "ID": f"nc150-{path.parent.name}",
        "Slug": path.parent.name,
        "Title": title,
        "Deck": meta["Section"],
        "Section": section_name(meta["Section"]),
        "Type": meta["Type"].split(" (")[0],
        "Pattern": meta["Pattern"],
        "Diagram": svg_path.read_text().strip() if svg_path.exists() else "",
        "Caption": inline(caption.group(1)) if caption else "",
        "Generic": inline(sections.get("Generic phrasing", "")),
    }
    for name, field in SECTIONS.items():
        if field not in ("Generic", "LookAlikes"):
            card[field] = md(sections.get(name, ""))
    # A Performance section that only says nothing was measured yet is noise on a study card.
    perf = sections.get("Performance", "")
    if "No NeetCode metrics recorded" in perf and "not run yet" in perf:
        card["Performance"] = ""
    # Look-alike bullets: "- [Short name] **The disguised problem.** Why it is the same."
    card["looks"] = []
    for m in re.finditer(r"^- \[(.+?)\] \*\*(.+?)\*\* (.+)$", sections.get("Look-alikes", ""), re.M):
        card["looks"].append({"Label": m.group(1), "Story": inline(m.group(2)), "Why": inline(m.group(3))})
    bullets = len(re.findall(r"^- ", sections.get("Look-alikes", ""), re.M))
    if bullets != len(card["looks"]):
        raise SystemExit(f"{path}: every look-alike needs the form '- [Short name] **Story.** Why.'")
    return card


BENCH = STUDY / "bench" / "results.json"
MS_RE = re.compile(r"(\d+(?:\.\d+)?)\s*ms\s*[(|]?\s*\|?\s*beats\s*(\d+(?:\.\d+)?)\s*%", re.I)
MB_RE = re.compile(r"(\d+(?:\.\d+)?)\s*MB\s*[(|]?\s*\|?\s*beats\s*(\d+(?:\.\d+)?)\s*%", re.I)

BOILERPLATE = re.compile(r"^\s*#\s*(Definition for|class (TreeNode|ListNode|Node)\b|def __init__|self\.\w+\s*=)")


def attempts(problem_dir: Path, bench: dict) -> list:
    """Every copied submission for a problem, oldest first, with its comments, the NeetCode runs
    recorded for it, and its local benchmark (if any).

    NeetCode shows a run's result only after it is submitted, so a run is recorded in the
    comments of the NEXT submission. A metrics line that is new in submission N therefore
    describes the submission before it; a line copied unchanged from the previous file is a
    carried-over comment and is ignored."""
    subs = problem_dir / "submissions"
    if not subs.exists():
        return []
    key = lambda p: (int(re.search(r"submission-(\d+)", p.name).group(1)), p.name)
    files = sorted(subs.glob("submission-*.py"), key=key)
    runs_of = {f.name: [] for f in files}
    prev_lines = set()
    for i, f in enumerate(files):
        lines = {l.strip() for l in f.read_text().splitlines() if l.strip().startswith("#")}
        if i:
            for line in sorted(lines - prev_lines):
                ms, mb = MS_RE.search(line), MB_RE.search(line)
                if ms or mb:
                    runs_of[files[i - 1].name].append({
                        "ms": float(ms.group(1)) if ms else None, "msBeats": float(ms.group(2)) if ms else None,
                        "mb": float(mb.group(1)) if mb else None, "mbBeats": float(mb.group(2)) if mb else None,
                        "from": f.name})
        prev_lines = lines
    out = []
    for f in files:
        src = f.read_text()
        # Comment text as written: keep inner indentation and blank comment lines, which give
        # longer notes their structure; drop leading/trailing blanks and repeated blank lines.
        notes = [re.sub(r"^\s*#\s?", "", l).rstrip() for l in src.splitlines()
                 if l.strip().startswith("#") and not BOILERPLATE.match(l)]
        notes = [l for i, l in enumerate(notes) if l or (i and notes[i - 1])]
        while notes and not notes[0]:
            notes.pop(0)
        while notes and not notes[-1]:
            notes.pop()
        n = int(re.search(r"submission-(\d+)", f.name).group(1))
        out.append({"name": f"Submission {n}", "byHand": "-self" in f.name, "file": f.name,
                    "notes": notes, "code": highlight_py(src.rstrip()),
                    "neetcode": runs_of[f.name], "bench": bench.get(f.name)})
    return out


def deck_id(name: str) -> int:
    return 1_700_000_000 + int(hashlib.md5(name.encode()).hexdigest(), 16) % 100_000_000


SHELL = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>NeetCode study</title>
<style>{font_css}{token_css}{app_css}</style></head><body>
<header class="top" id="top"></header>
<main id="app" tabindex="-1"></main>
<dialog id="jump" aria-label="Jump to a card"></dialog>
<script>window.DATA = {data};</script>
<script>{app_js}</script></body></html>"""


def main():
    groups = json.loads((STUDY / "groups.json").read_text())
    order = {p: (s, i) for s, problems in groups.items() for i, p in enumerate(problems)}
    paths = sorted(STUDY.glob("[0-9]* */*/card.md"), key=lambda p: order.get(p.parent.name, ("~", 0)))

    bench_all = json.loads(BENCH.read_text()) if BENCH.exists() else {"problems": {}}
    decks, sections = {}, {}
    for path in paths:
        card = parse_card(path)
        deck_name = f"NeetCode 150::{card['Deck']}"
        deck = decks.setdefault(deck_name, genanki.Deck(deck_id(deck_name), deck_name))
        tags = ["neetcode150", re.sub(r"\W+", "_", card["Section"]).strip("_")]
        deck.add_note(StableNote(model=SOLVE_MODEL, fields=[card[f] for f in SOLVE_FIELDS], tags=tags))
        looks = []
        for n, look in enumerate(card["looks"], 1):
            fields = {**look, "ID": f"{card['ID']}-look-{n}", "Pattern": card["Pattern"],
                      "Title": card["Title"], "Section": card["Section"], "Generic": card["Generic"]}
            deck.add_note(StableNote(model=RECOGNISE_MODEL, fields=[fields[f] for f in RECOGNISE_FIELDS],
                                     tags=tags + ["recognise"]))
            looks.append({"id": fields["ID"], "label": look["Label"], "story": look["Story"], "why": look["Why"]})

        sec = sections.setdefault(card["Section"], {"name": card["Section"], "dir": card["Deck"], "cards": []})
        sec["cards"].append({
            "id": card["ID"], "slug": card["Slug"], "title": card["Title"], "kind": card["Type"],
            "pattern": card["Pattern"], "generic": card["Generic"], "problem": card["Problem"],
            "diagram": card["Diagram"], "caption": card["Caption"], "fit": card["Fit"],
            "recognise": card["Recognise"], "solution": card["Solution"], "code": card["Code"],
            "traps": card["Traps"], "complexity": card["Complexity"], "performance": card["Performance"],
            "attempts": attempts(path.parent, bench_all["problems"].get(card["Slug"], {}).get("submissions", {})),
            "benchBatch": bench_all["problems"].get(card["Slug"], {}).get("batch"), "looks": looks,
        })

    for sec in sections.values():
        readme = STUDY / sec["dir"] / "README.md"
        if readme.exists():
            title, _, body = readme.read_text().partition("\n")
            first = re.sub(r"\s+", " ", body.strip().split("\n\n")[0])
            sec["overview"] = {"title": title.lstrip("# ").strip(), "html": md(body),
                               "summary": inline(first.split(". ")[0].rstrip(".") + ".")}

    OUT_APKG.parent.mkdir(exist_ok=True)
    package = genanki.Package(list(decks.values()))
    package.media_files = [str(p) for p in sorted(FONTS.glob("_*.woff2"))]
    package.write_to_file(OUT_APKG)

    meta = {k: bench_all.get(k) for k in ("machine", "method", "generated")}
    data = json.dumps({"sections": list(sections.values()), "bench": meta}, ensure_ascii=False).replace("</", "<\\/")
    OUT_PREVIEW.write_text(SHELL.format(
        font_css=FONT_CSS.replace("FONTDIR", "fonts/"), token_css=TOKEN_CSS,
        app_css=(APP / "app.css").read_text(), data=data, app_js=(APP / "app.js").read_text()))

    solve = sum(1 for d in decks.values() for n in d.notes if n.model is SOLVE_MODEL)
    total = sum(len(d.notes) for d in decks.values())
    print(f"{solve} solve cards, {total - solve} recognise cards -> {OUT_APKG.relative_to(STUDY.parent)}")
    print(f"study page -> {OUT_PREVIEW.relative_to(STUDY.parent)}")


if __name__ == "__main__":
    main()
