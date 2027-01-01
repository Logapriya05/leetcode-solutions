"""Moves each solution folder that LeetGit saves into its topic folder.

Topics come from topics.json. A problem that is not listed there goes into "other".
To move a problem to another topic, edit topics.json and move its folder by hand once.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = json.loads((ROOT / ".github" / "topics.json").read_text(encoding="utf-8"))
FOLDER_OF = {slug: folder for folder, slugs in TOPICS.items() for slug in slugs}
ROW = re.compile(r"^\| *\d+ *\| *(\d{4}-\d\d-\d\d \d\d:\d\d) *\|(.*)\|\s*$")


def merge_history(old: Path, new: Path) -> None:
    """Combines two history.md files, newest attempt first."""
    rows = {}
    for text in (old.read_text(encoding="utf-8"), new.read_text(encoding="utf-8")):
        for line in text.splitlines():
            if m := ROW.match(line):
                rows[m[1], m[2].strip()] = None
    ordered = sorted(rows, reverse=True)
    head = [line for line in new.read_text(encoding="utf-8").splitlines() if not ROW.match(line)]
    table = [f"| {len(ordered) - i} | {date} | {rest} |" for i, (date, rest) in enumerate(ordered)]
    old.write_text("\n".join(head).rstrip() + "\n" + "\n".join(table) + "\n", encoding="utf-8")


def free_name(path: Path) -> Path:
    n = 2
    candidate = path
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}-{n}{path.suffix}")
        n += 1
    return candidate


def move(source: Path, target: Path) -> None:
    for file in sorted(p for p in source.rglob("*") if p.is_file()):
        to = target / file.relative_to(source)
        to.parent.mkdir(parents=True, exist_ok=True)
        if not to.exists():
            shutil.move(file, to)
        elif to.read_bytes() == file.read_bytes():
            file.unlink()
        elif file.name == "history.md":
            merge_history(to, file)
            file.unlink()
        else:
            shutil.move(file, free_name(to))
    shutil.rmtree(source)


for folder in sorted(ROOT.iterdir()):
    match = re.fullmatch(r"\d+-([a-z0-9-]+)", folder.name)
    # Skip the topic folders themselves.
    if not match or not folder.is_dir() or folder.name in TOPICS:
        continue
    topic = FOLDER_OF.get(match[1], "other")
    move(folder, ROOT / topic / folder.name)
    print(f"{folder.name} -> {topic}")
