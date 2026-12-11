# Data Interview Drills

Mobile-first (iPhone) practice app for data science interviews: 231 questions across
SQL coding, Python coding, data engineering, data science theory, the modern data stack & DevOps (tools, pipeline design, dbt, orchestration, CI/CD, Docker, Terraform), and behavioral model answers. Every page can be read aloud (headphones button), with auto-play through a section like an audiobook.

- **Build-it mode** (SQL/Python coding, plus a few DE questions): assemble the solution line by line by
  picking from 2–4 options; wrong picks explain why they are wrong.
- **Show/hide panels** for hint, concepts & syntax, and the answer at the bottom of each question.
- **Behavioral**: 2-minute timer, private notes, model answers as bullet points and as a full spoken version.
- Progress (done/starred) and notes are stored in the browser on your device.

## Layout

| Path | What |
|---|---|
| `content/*.txt` | Question bank in a plain-text format (see the docstring in `build.py`) |
| `app/index.html` | The app (HTML/CSS/JS, no build tooling) |
| `build.py` | Turns `content/` into `docs/questions.json` and a standalone `docs/index.html` |
| `docs/` | Built site, ready for GitHub Pages (Settings → Pages → `docs/` folder) |

## Edit questions

```bash
python3 build.py
```

```bash
cd docs && python3 -m http.server 8000
```
