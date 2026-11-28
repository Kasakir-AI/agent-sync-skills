#!/usr/bin/env python3
"""Check every skill in skills/ against the Agent Skills format and this repo's rules.

- SKILL.md starts with YAML front matter holding `name` and `description`.
- `name` matches the folder: lowercase letters, digits and single hyphens, at most 64 characters.
- `description` says what the skill does and when to use it, in at most 1024 characters.
- Every relative link in a skill's Markdown points at a file inside that skill.
- catalog.json lists every skill here, and every entry it lists here exists.

Exits 1 and prints one line per problem when anything fails.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")


def front_matter(text: str) -> dict[str, str] | None:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    fields: dict[str, str] = {}
    key = None
    for line in match[1].splitlines():
        top = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if top:
            key, value = top[1], top[2].strip()
            fields[key] = value.strip("\"'") if value not in ("|", ">", "|-", ">-") else ""
        elif key and line.startswith((" ", "\t")) and key in ("description",):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def check_skill(folder: Path) -> list[str]:
    problems = []
    entry = folder / "SKILL.md"
    if not entry.is_file():
        return [f"{folder.name}: no SKILL.md"]
    fields = front_matter(entry.read_text())
    if fields is None:
        return [f"{folder.name}: SKILL.md has no front matter"]
    name, description = fields.get("name", ""), fields.get("description", "")
    if name != folder.name:
        problems.append(f"{folder.name}: name is {name!r}, not the folder name")
    if not NAME.match(folder.name) or len(folder.name) > 64:
        problems.append(f"{folder.name}: folder name must be lowercase words joined by single hyphens, 64 at most")
    if not description:
        problems.append(f"{folder.name}: no description")
    elif len(description) > 1024:
        problems.append(f"{folder.name}: description is {len(description)} characters (1024 at most)")
    for doc in folder.rglob("*.md"):
        prose = re.sub(r"(?ms)^(```|~~~).*?^\1", "", doc.read_text())     # examples in code blocks aren't links
        prose = re.sub(r"`[^`\n]*`", "", prose)
        for target in LINK.findall(prose):
            if "://" in target or target.startswith("mailto:"):
                continue
            path = (doc.parent / target).resolve()
            if not path.is_relative_to(folder.resolve()):
                problems.append(f"{folder.name}: {doc.relative_to(folder)} links outside the skill: {target}")
            elif not path.exists():
                problems.append(f"{folder.name}: {doc.relative_to(folder)} links to a missing file: {target}")
    return problems


def check_catalog(skills: set[str]) -> list[str]:
    path = ROOT / "catalog.json"
    if not path.exists():
        return []
    catalog = json.loads(path.read_text())
    listed = {entry["id"] for entry in catalog["skills"] if entry.get("repo") == catalog["home"]}
    return ([f"catalog.json: {name} is in skills/ but not in the catalog" for name in sorted(skills - listed)]
            + [f"catalog.json: {name} is listed but has no folder in skills/" for name in sorted(listed - skills)])


def main() -> int:
    folders = sorted(path for path in (ROOT / "skills").iterdir() if path.is_dir())
    problems = [problem for folder in folders for problem in check_skill(folder)]
    problems += check_catalog({folder.name for folder in folders})
    for problem in problems:
        print(problem)
    print(f"{len(folders)} skills checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
