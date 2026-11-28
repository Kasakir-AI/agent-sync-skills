#!/usr/bin/env python3
"""Rewrite the skill table in README.md from each skill's front matter. `--check` fails if the table is stale."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_skills import ROOT, front_matter  # noqa: E402

START, END = "<!-- skills:start -->", "<!-- skills:end -->"


def table() -> str:
    rows = ["| Skill | Use it for |", "|---|---|"]
    for folder in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        fields = front_matter((folder / "SKILL.md").read_text()) or {}
        summary = fields.get("description", "").split(". Use when")[0].rstrip(".")
        rows.append(f"| [{folder.name}](skills/{folder.name}/) | {summary} |")
    return "\n".join(rows)


def main() -> int:
    readme = ROOT / "README.md"
    text = readme.read_text()
    head, _, rest = text.partition(START)
    _, _, tail = rest.partition(END)
    new = f"{head}{START}\n{table()}\n{END}{tail}"
    if "--check" in sys.argv:
        if new != text:
            print("README.md skill table is out of date: run scripts/update_readme.py")
            return 1
        return 0
    readme.write_text(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
