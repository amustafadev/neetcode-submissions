"""Build the Anki deck and the study page from study/**/card.md.

Each card.md becomes one "Solve" note (problem on the front, everything else
on the back). Each look-alike bullet becomes one "Recognise" note (a disguised
problem on the front, the pattern and why on the back). Note IDs are stable,
so importing a rebuilt deck updates existing cards and keeps review history.

Outputs (not committed; rebuild any time):
  study/anki/neetcode-150.apkg   double-click to import into Anki
  study/preview.html             the study page: one card at a time, reveal, mark as known

The page's shell (header, side list, study flow) lives in study/preview/app.css
and app.js; the card styles below are shared by the page and the Anki deck.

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

# Card sections, in order, mapped to Anki field names.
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

# Card styles, shared by the Anki deck and the study page.
# FONTDIR is "" inside Anki (media files sit beside the card) and "fonts/" in the page.
CSS = """
@font-face { font-family: "Inter"; src: url("FONTDIR_inter.woff2") format("woff2"); font-weight: 100 900; }
.card {
  --surface: #ffffff; --text: #18212e; --muted: #657184; --border: #e1e5eb; --accent: #315bc7;
  --tint: #edf2ff; --warn: #a45b18; --warnbg: #fff8ed; --warnline: #ecd8c4;
  --d-bg: var(--surface); --d-ink: var(--text); --d-mute: var(--muted); --d-cell: #e8efff; --d-cellS: #7597eb;
  --d-off: #edf0f3; --d-offS: #d5dce4; --d-offT: #8591a0; --d-key: #fff0d9; --d-keyS: #bc782b;
  margin: 0; padding: 0; background: var(--surface); color: var(--text); text-align: left;
  font: 15px/1.7 Inter, system-ui, -apple-system, "Segoe UI", sans-serif;
}
.card.nightMode, .nightMode .card, .card.night_mode, .night_mode .card {
  --surface: #181d25; --text: #e8edf5; --muted: #a0adbf; --border: #303844; --accent: #9bb5ff;
  --tint: #222f4d; --warn: #efba75; --warnbg: #29241e; --warnline: #5a4934;
  --d-cell: #263955; --d-cellS: #7799ef; --d-off: #222831; --d-offS: #38404b; --d-offT: #8492a4;
  --d-key: #49341e; --d-keyS: #efba75;
}
.card * { box-sizing: border-box; min-width: 0; }
.band, .answer { background: var(--surface); color: var(--text); padding: 24px 24px 14px; }
.kicker { color: var(--accent); font-size: 11px; font-weight: 700; text-transform: uppercase;
          letter-spacing: .09em; margin: 0 0 12px; }
.band h1 { font: 650 clamp(25px, 3vw, 34px)/1.2 Inter, sans-serif; letter-spacing: -.055em; margin: 0; }
.body { padding: 8px 24px 24px; }
.problem p { font-size: 17px; line-height: 1.75; max-width: 75ch; margin: 0 0 10px; }
.ask { font: 500 13px/1.6 Inter, sans-serif; color: var(--muted); margin: 20px 0 0; padding-top: 16px;
       border-top: 1px solid var(--border); }
.body .ask { max-width: none; }
.ask::before { content: ""; display: inline-block; width: 7px; height: 7px; border-radius: 50%;
               background: var(--accent); margin-right: 10px; vertical-align: 1px; }
.answer { background: var(--tint); border-bottom: 1px solid var(--border); padding-bottom: 22px; }
.answer h2 { font: 650 clamp(22px, 3vw, 30px)/1.25 Inter, sans-serif; letter-spacing: -.045em; margin: 0 0 10px; }
.answer .generic { color: var(--muted); font-size: 15px; margin: 0; }
figure { margin: 0; padding: 20px 24px 0; }
figure svg { display: block; width: 100%; max-width: 650px; height: auto; margin: auto; }
figcaption { font-size: 13px; margin-top: 12px; color: var(--muted); }
.body h3 { font: 650 17px/1.4 Inter, sans-serif; letter-spacing: -.02em; margin: 26px 0 10px; }
.body p { max-width: 85ch; margin: 0 0 10px; }
.code { border: 1px solid #303b4c; border-radius: 10px; background: #111923; overflow: hidden; }
pre { margin: 0; padding: 18px; overflow: auto; font: 13px/1.75 Menlo, Consolas, monospace; color: #e6edf3; }
code { font-family: Menlo, Consolas, monospace; font-size: .86em; background: var(--tint);
       border-radius: 5px; padding: 1px 5px; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; font-size: inherit; overflow-wrap: normal; }
.traps { padding: 16px 18px; background: var(--warnbg); border: 1px solid var(--warnline); border-radius: 10px; }
.traps ul { padding-left: 20px; margin: 0; }
.traps li { margin-bottom: 12px; }
.traps li:last-child { margin-bottom: 0; }
.traps li::marker { color: var(--warn); }
.body ul, .body ol { padding-left: 22px; }
.table { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13px; margin: 6px 0 14px; }
th, td { padding: 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }
th { background: var(--tint); font-weight: 600; }
.same { font-size: 13px; margin-top: 18px; padding-top: 14px; border-top: 1px solid var(--border); color: var(--muted); }
.same b { color: var(--text); }
@media (max-width: 650px) {
  .band, .answer { padding: 20px 18px 12px; }
  .answer { padding-bottom: 18px; }
  .body, figure { padding-left: 18px; padding-right: 18px; }
  .problem p { font-size: 16px; }
  figure { overflow-x: auto; }
  figure svg { min-width: 480px; }
}
"""

SOLVE_FRONT = """<div class="band"><p class="kicker">Problem</p><h1>{{Title}}</h1></div>
<div class="body"><div class="problem">{{Problem}}</div><p class="ask">Name the pattern, then solve it.</p></div>"""

SOLVE_BACK = """{{FrontSide}}
<div class="answer"><p class="kicker">The pattern</p><h2>{{Pattern}}</h2><p class="generic">{{Generic}}</p></div>
{{#Diagram}}<figure>{{Diagram}}<figcaption>{{Caption}}</figcaption></figure>{{/Diagram}}
<div class="body">
{{#Fit}}<h3>Why it fits</h3>{{Fit}}{{/Fit}}
{{#Recognise}}<h3>Spot it next time</h3>{{Recognise}}{{/Recognise}}
{{#Solution}}<h3>The solution</h3>{{Solution}}{{/Solution}}
{{#Code}}<h3>Code</h3>{{Code}}{{/Code}}
{{#Traps}}<h3>Traps</h3><div class="traps">{{Traps}}</div>{{/Traps}}
{{#Complexity}}<h3>Complexity</h3>{{Complexity}}{{/Complexity}}
{{#Performance}}<h3>Performance</h3>{{Performance}}{{/Performance}}
</div>"""

RECOGNISE_FRONT = """<div class="band"><p class="kicker">Drill</p><h1>Which problem is this, really?</h1></div>
<div class="body"><div class="problem"><p>{{Story}}</p></div><p class="ask">Name the problem you have solved that it matches, and its pattern.</p></div>"""

RECOGNISE_BACK = """{{FrontSide}}
<div class="answer"><p class="kicker">It is</p><h2 class="answer-title">{{Title}}</h2>
<p class="generic"><b>{{Pattern}}.</b> {{Generic}}</p></div>
<div class="body"><h3>Why</h3><p>{{Why}}</p></div>"""

SOLVE_FIELDS = ["ID", "Title", "Section", "Type", "Pattern", "Problem", "Generic", "Diagram", "Caption",
                "Fit", "Recognise", "Solution", "Code", "Traps", "Complexity", "Performance"]
RECOGNISE_FIELDS = ["ID", "Story", "Why", "Pattern", "Title", "Section", "Generic"]

ANKI_CSS = CSS.replace("FONTDIR", "")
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


def code_block(src: str) -> str:
    body = highlight(src, PythonLexer(), HtmlFormatter(noclasses=True, nowrap=True, style="github-dark"))
    return f"<div class='code'><pre><code>{body}</code></pre></div>"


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
    card["Slug"] = path.parent.name
    # Look-alike bullets: "- [Short name] **The disguised problem.** Why it is the same."
    card["looks"] = []
    for m in re.finditer(r"^- \[(.+?)\] \*\*(.+?)\*\* (.+)$", sections.get("Look-alikes", ""), re.M):
        card["looks"].append({"Label": m.group(1), "Story": inline(m.group(2)), "Why": inline(m.group(3))})
    bullets = len(re.findall(r"^- ", sections.get("Look-alikes", ""), re.M))
    if bullets != len(card["looks"]):
        raise SystemExit(f"{path}: every look-alike needs the form '- [Short name] **Story.** Why.'")
    return card


# ---------- rendering Anki templates for the page

def render(template: str, fields: dict) -> str:
    def section(m):
        return m.group(2) if fields.get(m.group(1)) else ""
    out = re.sub(r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}", section, template, flags=re.S)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fields.get(m.group(1), ""), out)


def deck_id(name: str) -> int:
    return 1_700_000_000 + int(hashlib.md5(name.encode()).hexdigest(), 16) % 100_000_000


def pair(kind: str, card_id: str, label: str, section: str, front: str, back: str,
         parent: str = "", slug: str = "", pattern: str = "") -> str:
    a = lambda s: html.escape(s, quote=True)
    return (f"<div class='pair' data-id='{a(card_id)}' data-type='{kind}' data-label='{a(label)}' "
            f"data-section='{a(section)}' data-parent='{a(parent)}' data-slug='{a(slug)}' data-pattern='{a(pattern)}'>"
            f"<div class='side'><p class='lab'>Question</p><div class='card'>{front}</div></div>"
            f"<div class='side'><p class='lab'>Answer</p><div class='card'>{back}</div></div></div>")


SHELL = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>NeetCode study deck</title>
<style>{card_css}
{app_css}</style></head><body>
<header class="top"><div class="brand"><div class="logo">&lt;/&gt;</div><div><h1>NeetCode study deck</h1><p>Data structures &amp; algorithms</p></div></div>
<div class="seg" role="group" aria-label="View"><button id="tab-study" aria-pressed="true">Study</button><button id="tab-library" aria-pressed="false">Library</button></div>
<button id="theme" class="ghost" aria-label="Switch between light and dark theme" title="Light or dark theme">◐<span class="wide"> Theme</span></button></header>
<div class="layout"><aside class="rail" id="rail"><h2 id="deck"></h2><p class="meta" id="meta"></p>
<div class="meter"><div id="bar"></div></div><p class="progress-text" id="progress"></p>
<nav class="nav" id="nav" aria-label="Cards"></nav>
<div class="rail-foot"><button id="reset" class="link">Reset progress</button>
<span class="info" title="Your marks are saved in this browser only. Anki schedules your spaced reviews.">Saved in this browser</span></div></aside>
<main class="main mode-study" id="main">
<div class="status" id="statusbar"><span id="status"></span><span class="counts" id="counts"></span>
<select id="filter" aria-label="Which cards to study"><option value="all">All cards</option><option value="solve">Problems</option><option value="spot">Drills</option></select></div>
<div class="lib-head" id="libhead"><h2>Library</h2><input id="search" type="search" placeholder="Search titles, patterns, traps" aria-label="Search cards"></div>
<div id="stage">{overviews}{pairs}<p class="empty" id="noresults" hidden>No cards match.</p></div>
<div class="summary" id="summary" hidden></div>
<div class="actions" id="actions"><button id="prev" class="ghost nav-arrow" aria-label="Previous card">←</button>
<div class="center"><button class="primary" id="reveal">Reveal answer<kbd>Space</kbd></button>
<button id="again" hidden>Again<kbd>1</kbd></button><button class="primary" id="known" hidden>Got it<kbd>2</kbd></button></div>
<button id="next" class="ghost nav-arrow" aria-label="Next card">→</button></div>
</main></div>
<script>{app_js}</script></body></html>"""


def main():
    groups = json.loads((STUDY / "groups.json").read_text())
    order = {p: (s, i) for s, problems in groups.items() for i, p in enumerate(problems)}
    paths = sorted(STUDY.glob("[0-9]* */*/card.md"), key=lambda p: order.get(p.parent.name, ("~", 0)))

    decks, pairs = {}, []
    for path in paths:
        card = parse_card(path)
        deck_name = f"NeetCode 150::{card['Deck']}"
        deck = decks.setdefault(deck_name, genanki.Deck(deck_id(deck_name), deck_name))
        tags = ["neetcode150", re.sub(r"\W+", "_", card["Section"]).strip("_")]
        deck.add_note(StableNote(model=SOLVE_MODEL, fields=[card[f] for f in SOLVE_FIELDS], tags=tags))
        pairs.append(pair("solve", card["ID"], card["Title"], card["Section"],
                          render(SOLVE_FRONT, card), render(SOLVE_BACK, {**card, "FrontSide": ""}),
                          slug=card["Slug"], pattern=card["Pattern"]))
        for n, look in enumerate(card["looks"], 1):
            fields = {**look, "ID": f"{card['ID']}-look-{n}", "Pattern": card["Pattern"],
                      "Title": card["Title"], "Section": card["Section"], "Generic": card["Generic"]}
            deck.add_note(StableNote(model=RECOGNISE_MODEL, fields=[fields[f] for f in RECOGNISE_FIELDS],
                                     tags=tags + ["recognise"]))
            pairs.append(pair("spot", fields["ID"], look["Label"], card["Section"],
                              render(RECOGNISE_FRONT, fields), render(RECOGNISE_BACK, {**fields, "FrontSide": ""}),
                              parent=card["ID"]))

    OUT_APKG.parent.mkdir(exist_ok=True)
    package = genanki.Package(list(decks.values()))
    package.media_files = [str(p) for p in sorted(FONTS.glob("_*.woff2"))]
    package.write_to_file(OUT_APKG)

    overviews = ""
    for p in sorted(STUDY.glob("[0-9]* */README.md")):
        title, _, body = p.read_text().partition("\n")
        sec = html.escape(section_name(p.parent.name), quote=True)
        overviews += (f"<div class='overview' data-section='{sec}' hidden><div class='card'><div class='band'>"
                      f"<p class='kicker'>Section overview</p><h1>{html.escape(title.lstrip('# '))}</h1></div>"
                      f"<div class='body'>{md(body)}</div></div></div>")
    OUT_PREVIEW.write_text(SHELL.format(
        card_css=CSS.replace("FONTDIR", "fonts/"), app_css=(APP / "app.css").read_text(),
        overviews=overviews, pairs="".join(pairs), app_js=(APP / "app.js").read_text()))

    solve = sum(1 for d in decks.values() for n in d.notes if n.model is SOLVE_MODEL)
    total = sum(len(d.notes) for d in decks.values())
    print(f"{solve} solve cards, {total - solve} recognise cards -> {OUT_APKG.relative_to(STUDY.parent)}")
    print(f"study page -> {OUT_PREVIEW.relative_to(STUDY.parent)}")


if __name__ == "__main__":
    main()
