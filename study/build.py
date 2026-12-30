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
FONTS = STUDY / "fonts"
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

# Palette: sky field, white, deep ink, orange only for the point that matters.
# FONTDIR is "" inside Anki (media files sit beside the card) and "fonts/" in the preview.
CSS = """
@font-face { font-family: "Outfit"; src: url("FONTDIR_outfit.woff2") format("woff2"); font-weight: 100 900; }
@font-face { font-family: "Inter"; src: url("FONTDIR_inter.woff2") format("woff2"); font-weight: 100 900; }
.card {
  --bg: #ffffff; --ink: #10223a; --soft: #4a5b6e; --sky: #4fb3e8; --skyInk: #10223a;
  --deep: #10223a; --deepInk: #ffffff; --deepSoft: #bfe3f7; --orange: #ff7a1a; --rule: #e3e8ee;
  --chip: #eef6fc;
  --d-bg: #ffffff; --d-ink: #10223a; --d-mute: #5b6b7d; --d-cell: #dcf0fb; --d-cellS: #4fb3e8;
  --d-off: #eef1f4; --d-offS: #c9d1da; --d-offT: #8a97a6; --d-key: #ffe4d1; --d-keyS: #ff7a1a;
  margin: 0; padding: 0; background: var(--bg); color: var(--ink); text-align: left;
  font: 17px/1.6 Inter, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
}
.card.nightMode, .nightMode .card, .card.night_mode, .night_mode .card {
  --bg: #0b1726; --ink: #e6eef6; --soft: #9fb0c2; --sky: #1d5f86; --skyInk: #f2f9fe;
  --deep: #13283f; --deepInk: #ffffff; --deepSoft: #9ccfee; --rule: #22344a; --chip: #132538;
  --d-bg: #0f1f32; --d-ink: #e6eef6; --d-mute: #93a4b6; --d-cell: #133149; --d-cellS: #4fb3e8;
  --d-off: #172331; --d-offS: #2c3b4c; --d-offT: #6a7c90; --d-key: #47260d; --d-keyS: #ff7a1a;
}
.card * { box-sizing: border-box; min-width: 0; }
.band { background: var(--sky); color: var(--skyInk); padding: 22px max(5vw, 18px) 26px; }
.band .kicker { margin: 0 0 6px; font-size: 14px; font-weight: 600; opacity: .8; }
h1, h2, h3 { font-family: Outfit, Inter, -apple-system, sans-serif; font-weight: 600; line-height: 1.08; }
h1 { font-size: clamp(30px, 7vw, 40px); margin: 0; }
.body { padding: 4px max(5vw, 18px) 28px; max-width: 760px; }
.problem p { font-size: 18px; }
.ask { margin-top: 18px; font-family: Outfit, Inter, sans-serif; font-size: 20px; font-weight: 600; color: var(--ink); }
.ask::before { content: ""; display: inline-block; width: 10px; height: 10px; border-radius: 50%;
               background: var(--orange); margin-right: 10px; vertical-align: 2px; }
.answer { background: var(--deep); color: var(--deepInk); padding: 24px max(5vw, 18px) 28px; }
.answer .kicker { margin: 0 0 6px; font-size: 14px; font-weight: 600; color: var(--deepSoft); }
.answer h2 { font-size: clamp(26px, 6vw, 34px); margin: 0 0 12px; }
.answer .generic { margin: 0; font-size: 19px; line-height: 1.5; color: var(--deepSoft); }
figure { margin: 0; padding: 22px max(5vw, 18px) 6px; max-width: 760px; }
figure svg { display: block; width: 100%; height: auto; }
figcaption { margin-top: 12px; font-size: 15px; line-height: 1.55; color: var(--soft); }
h3 { font-size: 21px; margin: 30px 0 8px; }
.body p { margin: 0 0 10px; }
.code { overflow-x: auto; border-radius: 12px; background: #0d1b2c; }
pre { margin: 0; padding: 14px 16px; font: 14px/1.5 Menlo, Consolas, monospace; color: #e6edf3; }
code { font-family: Menlo, Consolas, monospace; font-size: .86em; background: var(--chip);
       border-radius: 5px; padding: 1px 5px; overflow-wrap: anywhere; }
pre code { background: none; padding: 0; font-size: inherit; }
.traps ul { padding-left: 20px; margin: 0; }
.traps li { margin-bottom: 12px; }
.traps li::marker { color: var(--orange); font-size: 1.2em; }
.body ul, .body ol { padding-left: 22px; }
.table { overflow-x: auto; }
table { border-collapse: collapse; margin: 6px 0 14px; font-size: 15px; }
th, td { border-bottom: 1px solid var(--rule); padding: 8px 10px; vertical-align: top; text-align: left; }
th { font-weight: 600; }
.same { margin-top: 18px; padding-top: 14px; border-top: 1px solid var(--rule); color: var(--soft); }
.same b { color: var(--ink); }
"""

SOLVE_FRONT = """<div class="band"><p class="kicker">{{Section}} · {{Type}}</p><h1>{{Title}}</h1></div>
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

RECOGNISE_FRONT = """<div class="band"><p class="kicker">Spot the pattern</p><h1>Which problem is this, really?</h1></div>
<div class="body"><div class="problem"><p>{{Story}}</p></div><p class="ask">Name the pattern, and the problem you have solved that it matches.</p></div>"""

RECOGNISE_BACK = """{{FrontSide}}
<div class="answer"><p class="kicker">The pattern</p><h2>{{Pattern}}</h2><p class="generic">{{Generic}}</p></div>
<div class="body"><h3>Why</h3><p>{{Why}}</p>
<p class="same">Same as <b>{{Title}}</b>, in {{Section}}.</p></div>"""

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
            while i < len(lines) and lines[i].strip() and not re.match(r"^(- |\d+\. |```|\|)", lines[i]):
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


PREVIEW_CSS = """
body { margin: 0; background: #eaf3fa; color: #10223a; font: 16px/1.55 Inter, -apple-system, sans-serif; }
@media (prefers-color-scheme: dark) { body { background: #07111d; color: #e6eef6; } }
.top { background: #10223a; color: #fff; padding: 36px max(5vw, 16px) 32px; }
.top h1 { font: 600 clamp(32px, 6vw, 48px)/1.05 Outfit, Inter, sans-serif; margin: 0 0 10px; }
.top p { margin: 0; color: #bfe3f7; max-width: 70ch; }
.grid { max-width: 1240px; margin: 0 auto; padding: 28px max(4vw, 16px) 60px; }
.pair { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 380px), 1fr)); gap: 18px;
        align-items: start; margin-bottom: 44px; }
.side > .lab { font-weight: 600; font-size: 14px; margin: 0 0 8px 4px; opacity: .75; }
.side > .card { border-radius: 18px; overflow: hidden; box-shadow: 0 2px 18px rgba(16, 34, 58, .12); }
.overview { border-radius: 18px; overflow: hidden; box-shadow: 0 2px 18px rgba(16, 34, 58, .12); margin-bottom: 44px; }
.overview .body { max-width: 980px; }
.overview .body > p, .overview .body > ol { max-width: 70ch; }
"""


def main():
    groups = json.loads((STUDY / "groups.json").read_text())
    order = {p: (s, i) for s, problems in groups.items() for i, p in enumerate(problems)}
    paths = sorted(STUDY.glob("[0-9]* */*/card.md"), key=lambda p: order.get(p.parent.name, ("~", 0)))

    decks, preview = {}, []
    for path in paths:
        card = parse_card(path)
        deck_name = f"NeetCode 150::{card['Deck']}"
        deck = decks.setdefault(deck_name, genanki.Deck(deck_id(deck_name), deck_name))
        tags = ["neetcode150", re.sub(r"\W+", "_", card["Section"]).strip("_")]
        deck.add_note(StableNote(model=SOLVE_MODEL, fields=[card[f] for f in SOLVE_FIELDS], tags=tags))
        preview.append(
            "<div class='pair'>"
            f"<div class='side'><p class='lab'>Solve card, front</p><div class='card'>{render(SOLVE_FRONT, card)}</div></div>"
            f"<div class='side'><p class='lab'>Back</p><div class='card'>{render(SOLVE_BACK, {**card, 'FrontSide': ''})}</div></div>"
            "</div>")
        for n, look in enumerate(card["looks"], 1):
            fields = {**look, "ID": f"{card['ID']}-look-{n}", "Pattern": card["Pattern"],
                      "Title": card["Title"], "Section": card["Section"], "Generic": card["Generic"]}
            deck.add_note(StableNote(model=RECOGNISE_MODEL, fields=[fields[f] for f in RECOGNISE_FIELDS],
                                     tags=tags + ["recognise"]))
            preview.append(
                "<div class='pair'>"
                f"<div class='side'><p class='lab'>Spot-the-pattern card {n} for {html.escape(card['Title'])}, front</p>"
                f"<div class='card'>{render(RECOGNISE_FRONT, fields)}</div></div>"
                f"<div class='side'><p class='lab'>Back</p><div class='card'>{render(RECOGNISE_BACK, {**fields, 'FrontSide': ''})}</div></div>"
                "</div>")

    OUT_APKG.parent.mkdir(exist_ok=True)
    package = genanki.Package(list(decks.values()))
    package.media_files = [str(p) for p in sorted(FONTS.glob("_*.woff2"))]
    package.write_to_file(OUT_APKG)

    overviews = ""
    for p in sorted(STUDY.glob("[0-9]* */README.md")):
        title, _, body = p.read_text().partition("\n")
        overviews += (f"<div class='overview'><div class='card'><div class='band'><p class='kicker'>Section overview</p>"
                      f"<h1>{html.escape(title.lstrip('# '))}</h1></div><div class='body'>{md(body)}</div></div></div>")
    n_cards = sum(len(d.notes) for d in decks.values())
    OUT_PREVIEW.write_text(
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'><title>NeetCode study cards</title>"
        f"<style>{CSS.replace('FONTDIR', 'fonts/')}{PREVIEW_CSS}</style></head><body>"
        f"<div class='top'><h1>NeetCode study cards</h1><p>{n_cards} cards, shown as Anki will show them: "
        "the front, and the back you see after answering. Cards follow your system's light or dark setting, "
        "like Anki's night mode.</p></div>"
        f"<div class='grid'>{overviews}{''.join(preview)}</div>"
        "<script>{ if (matchMedia('(prefers-color-scheme: dark)').matches)"
        " for (const c of document.querySelectorAll('.card')) c.classList.add('nightMode'); }</script>"
        "</body></html>")

    solve = sum(1 for d in decks.values() for n in d.notes if n.model is SOLVE_MODEL)
    print(f"{solve} solve cards, {n_cards - solve} recognise cards -> {OUT_APKG.relative_to(STUDY.parent)}")
    print(f"preview -> {OUT_PREVIEW.relative_to(STUDY.parent)}")


if __name__ == "__main__":
    main()
