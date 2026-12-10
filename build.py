#!/usr/bin/env python3
"""Build questions.json from the plain-text content files in content/.

Content format (one file per section):

    @section sql | SQL Coding | Short description

    @topic Topic name            <- starts a topic group (order is preserved)

    === Question title | E       <- new question; level E / M / H
    --- q                        <- markdown-ish blocks follow
    ...
    --- schema
    --- hint
    --- answer
    --- concepts
    (behavioral files use: q, tip, bullets, full)

Output: docs/questions.json and docs/index.html (standalone page for GitHub Pages).
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
CONTENT = ROOT / "content"
DOCS = ROOT / "docs"
ORDER = ["sql", "python", "de", "ds", "mds", "behavioral"]


def parse(path):
    section = None
    topic = None
    items = []
    cur = None
    block = None
    buf = []

    def flush_block():
        nonlocal buf, block
        if cur is not None and block is not None:
            cur[block] = "\n".join(buf).strip("\n")
        buf = []

    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line.startswith("@section "):
            sid, name, desc = [p.strip() for p in line[9:].split("|")]
            section = {"id": sid, "name": name, "desc": desc}
            continue
        if line.startswith("=== "):
            flush_block()
            block = None
            title, _, level = line[4:].rpartition("|")
            if not title:
                title, level = level, "M"
            cur = {"title": title.strip(), "level": level.strip() or "M", "topic": topic}
            items.append(cur)
            continue
        if line.startswith("@topic "):
            flush_block()
            block = None
            cur = None
            topic = line[7:].strip()
            continue
        if line.startswith("--- ") and cur is not None:
            flush_block()
            block = line[4:].strip()
            continue
        if block is not None:
            buf.append(raw)
    flush_block()
    for it in items:
        if "build" in it:
            it["build"] = parse_build(it["build"], it["title"])
    for n, it in enumerate(items, 1):
        it["id"] = f"{section['id']}-{n}"
        it["n"] = n
    section["items"] = items
    topics = []
    for it in items:
        if it["topic"] not in topics:
            topics.append(it["topic"])
    section["topics"] = topics
    return section


def parse_build(text, title):
    """Build-mode steps.

    > code          fixed line(s), revealed automatically
    ? prompt        starts a pick step (prompt text shown above the choices)
    + code          the correct choice
    - code :: why   a distractor, with the reason it is wrong
    A literal \\n inside a choice splits it into several code lines.
    """
    steps = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        tag, rest = raw[:1], raw[2:] if len(raw) > 1 else ""
        rest = rest.replace("\\n", "\n")
        if tag == ">":
            if steps and steps[-1]["t"] == "fixed":
                steps[-1]["code"] += "\n" + rest
            else:
                steps.append({"t": "fixed", "code": rest})
        elif tag == "?":
            steps.append({"t": "pick", "prompt": rest.strip(), "opts": []})
        elif tag in "+-":
            if not steps or steps[-1]["t"] != "pick":
                steps.append({"t": "pick", "prompt": "", "opts": []})
            code, why = rest, ""
            if " :: " in rest:
                code, why = rest.rsplit(" :: ", 1)
            steps[-1]["opts"].append({"code": code.rstrip(), "ok": tag == "+", "why": why.strip()})
        else:
            raise SystemExit(f"bad build line in '{title}': {raw!r}")
    for s in steps:
        if s["t"] == "pick" and sum(o["ok"] for o in s["opts"]) != 1:
            raise SystemExit(f"step without exactly one correct option in '{title}': {s}")
    return steps


def main():
    sections = []
    for sid in ORDER:
        sections.append(parse(CONTENT / f"{sid}.txt"))
    DOCS.mkdir(exist_ok=True)
    data = {"sections": sections}
    (DOCS / "questions.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    body = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    page = (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n"
        "<meta name=\"apple-mobile-web-app-capable\" content=\"yes\">\n"
        "<meta name=\"apple-mobile-web-app-status-bar-style\" content=\"default\">\n"
        "<meta name=\"apple-mobile-web-app-title\" content=\"DS Prep\">\n"
        "<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}"
        "body{margin:0}[hidden]{display:none!important}</style>\n"
        "</head>\n<body>\n" + body + "\n</body>\n</html>\n"
    )
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    for s in sections:
        print(f"{s['id']:<11} {len(s['items']):>3} questions, {len(s['topics'])} topics")
    print("total", sum(len(s["items"]) for s in sections))


if __name__ == "__main__":
    main()
