# Study material

Interview prep built from the NeetCode submissions in this repo. Nothing in here changes `Data Structures & Algorithms/`, which NeetCode's GitHub Sync writes to: this folder only copies from it.

## Layout

- `NN Section/` follows the NeetCode 150 order, for example `05 Binary Search/`.
  - `README.md` explains the section's pattern.
  - `<problem>/submissions/` holds copies of every submission for that problem.
  - `<problem>/card.md` is the study card: the generic phrasing, why the pattern fits, how to recognise it, the solution, traps, complexity, performance and look-alike problems.
  - `<problem>/diagram.svg` is the card's picture.
- `groups.json` lists which problems belong to which section.
- `sync.py` copies new submissions into their sections.
- `build.py` turns every card into an Anki deck and a browser preview.

## Commands

Run these from the repo root.

1. Copy new submissions: `python3 study/sync.py`. A problem that is not in `groups.json` is listed as UNMAPPED; add it to a section.
2. One-time setup for building: `python3 -m venv study/.venv && study/.venv/bin/pip install -r study/requirements.txt`
3. Build the deck and preview: `study/.venv/bin/python study/build.py`
4. Import: double-click `study/anki/neetcode-150.apkg`. Open `study/preview.html` in a browser to study without Anki. Home shows progress and three paths: the pattern guide, problem practice and recognition drills. In a problem session the problem stays on the left and the answer opens on the right one layer at a time (Pattern, Approach, Code, Traps); Space reveals the next layer, 1 is Again (the card comes back later), 2 is Got it. Drills ask which problem a story really is (keys A to F). The left side also holds your approach notes and every past submission with its comments. The Library lists every card, with drills kept face down. The page is rendered by `study/preview/app.js` from data that `build.py` embeds.

5. Benchmark submissions: `python3 study/bench/bench.py` (or name problems, for example `python3 study/bench/bench.py eating-bananas`), then rebuild. Every submission runs on the same generated inputs at the problem's largest allowed size, 100 timed runs each (fewer for very slow ones), and its answers are checked against the first submission's. Results go to `study/bench/results.json` and show as a chart on each card's Submissions tab. A problem needs an input generator in `bench.py` before it can be benchmarked; NeetCode runs you recorded in your comments are read automatically.

Each card keeps a fixed ID, so importing a rebuilt deck updates the cards you already have and keeps your review history. Recognise cards are numbered by their position in the look-alike list, so add new look-alikes at the end: inserting one in the middle shifts the numbers and mixes up review history.

Diagrams are drawn by scripts in `tools/`, for example `python3 study/tools/binary_search_diagrams.py "study/05 Binary Search"`.

## Cards

- **Solve card:** the problem on the front. The back has the pattern, generic phrasing, diagram, solution, code, traps and complexity.
- **Recognise card:** one per look-alike, written in `card.md` as `- [Short name] **The disguised problem.** Why it is the same.` The short name labels the card in the study page's list. The front is a differently worded problem; the back names the pattern, says why, and points to the problem it matches.
