"""Render the bilingual public handbook from plain Markdown, without a server."""
import argparse
import base64
import json
from pathlib import Path
import re

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
LANG = {"en": "README.md", "zh": "README.zh-CN.md"}
EXAMPLES = ["gpu_check.py", "train_example.py"]
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def guide(text):
    intro, *sections = re.split(r"^## +", text, flags=re.M)
    intro = intro.split("\n\n", 2)[2].strip()
    pages = []
    for section in sections:
        heading, body = section.split("\n", 1)
        pages.append({"name": re.sub(r"^\d+\.\s*", "", heading), "body": MD.render(body)})
    return {"intro": intro, "sections": pages}


def read_guides(docs):
    entries = {}
    for folder in sorted(docs.iterdir()):
        if not folder.is_dir() or folder.name == "examples":
            continue
        sid = folder.name
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", sid):
            raise ValueError(f"Invalid short server name: {sid}")
        entry = {lang: guide((folder / f).read_text(encoding="utf-8")) for lang, f in LANG.items()}
        if not entry["en"]["sections"] or len(entry["en"]["sections"]) != len(entry["zh"]["sections"]):
            raise ValueError(f"{sid}: language sections do not match")
        entries[sid] = entry
    if not entries:
        raise ValueError("No guides found")
    return entries


def build():
    docs = ROOT / "docs"
    site = ROOT / "site"
    examples = {s: base64.b64encode((docs / "examples" / s).read_bytes()).decode() for s in EXAMPLES}
    catalog = {"guides": read_guides(docs), "examples": examples}
    page = (site / "index.html").read_text(encoding="utf-8")
    for name in ("guide.css", "guide.js"):
        page = page.replace("<!--" + name + "-->", (site / name).read_text(encoding="utf-8"))
    data = json.dumps(catalog, ensure_ascii=False).replace("<", r"\u003c")
    return page.replace("<!--catalog-->", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the site needs rebuilding")
    check = parser.parse_args().check
    expected = build().encode("utf-8")
    path = ROOT / "docs" / "index.html"
    if check:
        if path.read_bytes() != expected:
            raise SystemExit("Out of date: run python build.py")
        print("Site matches sources")
    else:
        path.write_bytes(expected)
        print("Built docs/index.html")
