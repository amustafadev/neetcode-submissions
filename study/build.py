"""Build the Anki deck and an HTML preview from study/**/card.md.

Each card.md becomes one "Solve" note (problem on the front, everything else
on the back). Each look-alike bullet becomes one "Recognise" note (a disguised
problem on the front, the pattern and why on the back). Note IDs are stable,
so importing a rebuilt deck updates existing cards and keeps review history.

Outputs (not committed; rebuild any time):
  study/anki/neetcode-150.apkg   double-click to import into Anki
  study/preview.html             open in a browser to see every card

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

CSS = """
.card { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 17px;
        line-height: 1.5; color: #1f2937; background: #fafafa; text-align: left; }
.wrap { max-width: 720px; margin: 0 auto; padding: 8px 4px 24px; }
.meta { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: #6b7280; }
h1 { font-size: 24px; margin: 4px 0 12px; }
.problem { background: #fff; border: 1px solid #e5e7eb; border-radius: 10px; padding: 12px 16px; }
.prompt { margin-top: 14px; color: #4a6fd1; font-weight: 600; }
.pattern { display: inline-block; background: #e8eefc; color: #2b4fb0; border-radius: 999px;
           padding: 4px 14px; font-weight: 700; margin: 6px 0 10px; }
.block { margin: 14px 0; }
.label { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: #4a6fd1;
         font-weight: 700; margin-bottom: 4px; }
.generic { font-size: 19px; font-weight: 600; border-left: 4px solid #4a6fd1; padding-left: 12px; }
.diagram { margin: 14px 0; text-align: center; }
.diagram svg { max-width: 100%; height: auto; border: 1px solid #e5e7eb; border-radius: 10px; }
.traps li { margin-bottom: 8px; }
.traps { background: #fff8eb; border: 1px solid #f5d9a8; border-radius: 10px; padding: 8px 16px; }
pre { background: #f6f8fa; color: #1f2937; border: 1px solid #e5e7eb; border-radius: 8px;
      padding: 10px 12px; font-size: 13.5px; line-height: 1.45; overflow-x: auto; }
code { font-family: Menlo, Consolas, monospace; font-size: .88em; background: #eef1f5;
       border-radius: 4px; padding: 1px 4px; }
pre code { background: none; padding: 0; font-size: inherit; }
table { border-collapse: collapse; margin: 8px 0; font-size: 15px; }
th, td { border: 1px solid #e5e7eb; padding: 6px 10px; vertical-align: top; text-align: left; }
th { background: #f3f4f6; }
hr#answer { border: none; border-top: 2px dashed #d1d5db; margin: 18px 0; }
.nightMode.card, .nightMode .card { background: #1e1f22; color: #e5e7eb; }
.nightMode .problem { background: #2a2c31; border-color: #3a3d44; }
.nightMode .traps { background: #33291a; border-color: #6b5320; }
.nightMode .pattern { background: #26324f; color: #b9c8f5; }
.nightMode code { background: #2f3238; }
.nightMode pre code { background: none; }
"""

SOLVE_FRONT = """<div class="wrap">
<div class="meta">{{Section}} · {{Type}}</div>
<h1>{{Title}}</h1>
<div class="problem">{{Problem}}</div>
<div class="prompt">What is the pattern, and how do you solve it?</div>
</div>"""

SOLVE_BACK = """{{FrontSide}}
<div class="wrap"><hr id="answer">
<div class="pattern">{{Pattern}}</div>
<div class="block"><div class="label">Generic phrasing</div><div class="generic">{{Generic}}</div></div>
{{#Diagram}}<div class="diagram">{{Diagram}}</div>{{/Diagram}}
{{#Fit}}<div class="block"><div class="label">Why this pattern fits</div>{{Fit}}</div>{{/Fit}}
{{#Recognise}}<div class="block"><div class="label">Recognise it next time</div>{{Recognise}}</div>{{/Recognise}}
{{#Solution}}<div class="block"><div class="label">Solution in words</div>{{Solution}}</div>{{/Solution}}
{{#Code}}<div class="block"><div class="label">Code</div>{{Code}}</div>{{/Code}}
{{#Traps}}<div class="block"><div class="label">Traps</div><div class="traps">{{Traps}}</div></div>{{/Traps}}
{{#Complexity}}<div class="block"><div class="label">Complexity</div>{{Complexity}}</div>{{/Complexity}}
{{#Performance}}<div class="block"><div class="label">Performance</div>{{Performance}}</div>{{/Performance}}
</div>"""

RECOGNISE_FRONT = """<div class="wrap">
<div class="meta">Recognise the pattern</div>
<div class="problem">{{Story}}</div>
<div class="prompt">Which pattern is this, and which problem you have solved is it like?</div>
</div>"""

RECOGNISE_BACK = """{{FrontSide}}
<div class="wrap"><hr id="answer">
<div class="pattern">{{Pattern}}</div>
<div class="block"><div class="label">Why</div>{{Why}}</div>
<div class="block"><div class="label">Same as</div><b>{{Title}}</b> ({{Section}})</div>
<div class="block"><div class="label">Generic phrasing</div><div class="generic">{{Generic}}</div></div>
</div>"""

SOLVE_FIELDS = ["ID", "Title", "Section", "Type", "Pattern", "Problem", "Generic", "Diagram",
                "Fit", "Recognise", "Solution", "Code", "Traps", "Complexity", "Performance"]
RECOGNISE_FIELDS = ["ID", "Story", "Why", "Pattern", "Title", "Section", "Generic"]

SOLVE_MODEL = genanki.Model(
    1735600001, "NeetCode Solve",
    fields=[{"name": f} for f in SOLVE_FIELDS],
    templates=[{"name": "Solve", "qfmt": SOLVE_FRONT, "afmt": SOLVE_BACK}],
    css=CSS, sort_field_index=1)
RECOGNISE_MODEL = genanki.Model(
    1735600002, "NeetCode Recognise",
    fields=[{"name": f} for f in RECOGNISE_FIELDS],
    templates=[{"name": "Recognise", "qfmt": RECOGNISE_FRONT, "afmt": RECOGNISE_BACK}],
    css=CSS, sort_field_index=1)


class StableNote(genanki.Note):
    @property
    def guid(self):
        return genanki.guid_for(self.fields[0])


# ---------- a small Markdown subset: paragraphs, lists, tables, code, bold, inline code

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
    return highlight(src, PythonLexer(), HtmlFormatter(noclasses=True, nowrap=True, style="friendly"))


def md(text: str) -> str:
    lines, out, i = text.strip("\n").split("\n"), [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append(f"<pre><code>{code_block(chr(10).join(lines[i + 1:j]))}</code></pre>")
            i = j + 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><tr>{head}</tr>{body}</table>")
        elif re.match(r"^(- |\d+\. )", line):
            tag = "ul" if line.startswith("- ") else "ol"
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        elif line.strip():
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"^(- |\d+\. |```|\|)", lines[i]):
                para.append(lines[i])
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
        else:
            i += 1
    return "\n".join(out)


# ---------- parsing card.md

def parse_card(path: Path) -> dict:
    text = path.read_text()
    title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
    meta = dict(re.findall(r"^- \*\*(\w+):\*\* (.+)$", text.split("\n## ", 1)[0], re.M))
    sections = {}
    for chunk in re.split(r"^## ", text, flags=re.M)[1:]:
        name, _, body = chunk.partition("\n")
        sections[name.strip()] = body.strip()
    unknown = set(sections) - set(SECTIONS)
    assert not unknown, f"{path}: unknown sections {unknown}"
    svg_path = path.parent / "diagram.svg"
    card = {
        "ID": f"nc150-{path.parent.name}",
        "Title": title,
        "Section": meta["Section"],
        "Type": meta["Type"].split(" (")[0],
        "Pattern": meta["Pattern"],
        "Diagram": svg_path.read_text().strip() if svg_path.exists() else "",
        "Generic": inline(sections.get("Generic phrasing", "")),
    }
    for name, field in SECTIONS.items():
        if field not in ("Generic", "LookAlikes"):
            card[field] = md(sections.get(name, ""))
    card["looks"] = []
    for m in re.finditer(r"^- \*\*(.+?)\*\* (.+)$", sections.get("Look-alikes", ""), re.M):
        card["looks"].append({"Story": inline(m.group(1)), "Why": inline(m.group(2))})
    return card


# ---------- rendering Anki templates for the preview

def render(template: str, fields: dict) -> str:
    def section(m):
        return m.group(2) if fields.get(m.group(1)) else ""
    out = re.sub(r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}", section, template, flags=re.S)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fields.get(m.group(1), ""), out)


def deck_id(name: str) -> int:
    return 1_700_000_000 + int(hashlib.md5(name.encode()).hexdigest(), 16) % 100_000_000


def main():
    # NeetCode's order: sections as numbered, problems as listed in groups.json.
    groups = json.loads((STUDY / "groups.json").read_text())
    order = {p: (s, i) for s, problems in groups.items() for i, p in enumerate(problems)}
    paths = sorted(STUDY.glob("[0-9]* */*/card.md"), key=lambda p: order.get(p.parent.name, ("~", 0)))

    decks, preview = {}, []
    for path in paths:
        card = parse_card(path)
        deck_name = f"NeetCode 150::{card['Section']}"
        deck = decks.setdefault(deck_name, genanki.Deck(deck_id(deck_name), deck_name))
        tags = ["neetcode150", re.sub(r"\W+", "_", card["Section"]).strip("_")]
        deck.add_note(StableNote(model=SOLVE_MODEL, fields=[card[f] for f in SOLVE_FIELDS], tags=tags))
        front = render(SOLVE_FRONT, card)
        back = render(SOLVE_BACK, {**card, "FrontSide": ""})
        preview.append(f"<section class='pv'><div class='pvh'>Solve card: front</div><div class='card'>{front}</div>"
                       f"<div class='pvh'>Back</div><div class='card'>{back}</div></section>")
        for n, look in enumerate(card["looks"], 1):
            fields = {**look, "ID": f"{card['ID']}-look-{n}", "Pattern": card["Pattern"],
                      "Title": card["Title"], "Section": card["Section"], "Generic": card["Generic"]}
            deck.add_note(StableNote(model=RECOGNISE_MODEL, fields=[fields[f] for f in RECOGNISE_FIELDS],
                                     tags=tags + ["recognise"]))
            preview.append(f"<section class='pv'><div class='pvh'>Recognise card {n} for {html.escape(card['Title'])}</div>"
                           f"<div class='card'>{render(RECOGNISE_BACK, {**fields, 'FrontSide': render(RECOGNISE_FRONT, fields)})}</div></section>")

    OUT_APKG.parent.mkdir(exist_ok=True)
    genanki.Package(list(decks.values())).write_to_file(OUT_APKG)

    overviews = "".join(
        f"<section class='pv'><div class='pvh'>Section overview</div><div class='card'><div class='wrap'>{md(p.read_text().split(chr(10), 1)[1])}</div></div></section>"
        for p in sorted(STUDY.glob("[0-9]* */README.md")))
    OUT_PREVIEW.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>NeetCode study cards</title>"
        f"<style>{CSS} body{{margin:0;background:#eceef1}} .pv{{max-width:780px;margin:24px auto;}}"
        " .pv .card{background:#fafafa;border-radius:12px;padding:16px 20px;box-shadow:0 1px 3px #0002;margin-bottom:10px}"
        " .pvh{font:600 12px -apple-system,sans-serif;color:#6b7280;text-transform:uppercase;letter-spacing:.06em;margin:6px 4px}"
        f"</style></head><body>{overviews}{''.join(preview)}</body></html>")

    solve = sum(1 for d in decks.values() for n in d.notes if n.model is SOLVE_MODEL)
    recog = sum(1 for d in decks.values() for n in d.notes if n.model is RECOGNISE_MODEL)
    print(f"{solve} solve cards, {recog} recognise cards -> {OUT_APKG.relative_to(STUDY.parent)}")
    print(f"preview -> {OUT_PREVIEW.relative_to(STUDY.parent)}")


if __name__ == "__main__":
    main()
