"""Copy NeetCode submissions into study/, grouped by NeetCode 150 section.

Reads from "Data Structures & Algorithms/" (written by NeetCode's GitHub Sync)
and never writes there. Each problem's submissions land in
study/<section>/<problem>/submissions/. Problems missing from groups.json are
reported so they can be added to a section.

Usage: python study/sync.py
"""
import filecmp
import json
import shutil
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parent
REPO = STUDY.parent
SOURCE = REPO / "Data Structures & Algorithms"


def main() -> int:
    groups = json.loads((STUDY / "groups.json").read_text())
    section_of = {p: s for s, problems in groups.items() for p in problems}

    copied, unchanged, unmapped = [], 0, []
    for problem_dir in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
        section = section_of.get(problem_dir.name)
        if section is None:
            unmapped.append(problem_dir.name)
            continue
        target_dir = STUDY / section / problem_dir.name / "submissions"
        # Guard: only ever write inside study/ (an explicit check, not assert, so -O cannot skip it).
        if STUDY not in target_dir.resolve().parents:
            raise SystemExit(f"refusing to write outside study/: {target_dir}")
        target_dir.mkdir(parents=True, exist_ok=True)
        for src in sorted(problem_dir.iterdir()):
            if not src.is_file():
                continue
            dst = target_dir / src.name
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                unchanged += 1
                continue
            shutil.copy2(src, dst)
            copied.append(dst.relative_to(STUDY))

    # Copies whose original no longer exists (for example, removed on NeetCode). Reported, never deleted.
    orphans = [
        copy.relative_to(STUDY)
        for copy in sorted(STUDY.glob("[0-9]* */*/submissions/*"))
        if not (SOURCE / copy.parent.parent.name / copy.name).exists()
    ]

    for path in copied:
        print(f"copied   {path}")
    print(f"{len(copied)} copied, {unchanged} already up to date")
    for path in orphans:
        print(f"ORPHAN   {path}: its original is gone from the synced folder")
    for name in unmapped:
        print(f"UNMAPPED {name}: add it to a section in study/groups.json")
    return 1 if unmapped else 0


if __name__ == "__main__":
    sys.exit(main())
