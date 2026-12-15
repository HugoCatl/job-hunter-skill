# 🎯 Job Hunter — a Claude skill that runs your job search

**[Español](README.es.md)** · English

Give Claude your CV and it does the rest, **from your own Chrome**:

1. **Asks** what changed, your target roles, area, salary, English level and availability.
2. **Rebuilds your CV** in 3 designs (pick one) and makes **a tailored version for every offer** — Spanish or English.
3. **Fixes your profiles**: LinkedIn (experience, projects, top skills), InfoJobs (experience, studies, skills, preferences, attached CV), Spanish tech boards (Tecnoempleo, Manfred…) and **GitHub** (pins, profile README, repo descriptions).
4. **Researches openings**, gives each one a **fit score** against your profile and shows you a **shortlist** (✅ fits · ⚠️ stretch · ❌ discarded).
5. **Applies** to the ones you approve (LinkedIn Easy Apply, InfoJobs, other portals) and **logs every application**.
6. Hands you a **report**: what was sent, what was discarded and why, and what you should double-check.
7. **Prepares your interviews**: company research, your pitch, STAR stories from your real experience, likely questions, honest answers for your gaps, and a mock interview.

| Classic | Modern | Editorial |
|---|---|---|
| ![classic](docs/preview_classic.png) | ![modern](docs/preview_modern.png) | ![editorial](docs/preview_editorial.png) |

## Ground rules baked in

- **Never invents** experience, numbers or skills; screening questions are answered honestly.
- **You type passwords** and verification codes. It never logs in for you.
- **Nothing is sent before you approve the shortlist.**
- Cookies → always "Reject". No messages to recruiters unless you ask.
- Uploaded CVs get **neutral file names** (no company names leaking between applications).

## Install

**Claude app (claude.ai / desktop):** download the `job-hunter` folder as a zip (or a release `.skill` file) and add it in *Settings → Capabilities → Skills*. You also need **Claude in Chrome** for the browser parts.

**Claude Code:**

```bash
git clone https://github.com/HugoCatl/job-hunter-skill.git
cp -r job-hunter-skill/job-hunter ~/.claude/skills/
```

Then just say: *"Find me a job, here's my CV"* / *"Búscame trabajo, este es mi CV"*.

## What's inside

```
job-hunter/
├── SKILL.md                         # the workflow Claude follows
├── references/
│   ├── linkedin.md                  # profile editing + Easy Apply playbook
│   ├── infojobs.md                  # InfoJobs (Spain) playbook
│   ├── other-portals.md             # Tecnoempleo, Ticjob, Manfred, WTTJ, Indeed, ATS sites
│   ├── github-profile.md            # audit, pins, profile README, repo polish
│   ├── interview-prep.md            # research, STAR stories, questions, mock interview
│   └── cv-writing.md                # tailoring rules + application message
├── scripts/
│   ├── build_cv.py                  # JSON → one-page A4 CV (HTML + PDF), 3 styles, es/en
│   ├── fit_score.py                 # offer vs profile → 0-100 score, matches, gaps
│   ├── github_readme.py             # profile.json → GitHub profile README
│   ├── tracker.py                   # applications.csv: add / check duplicates / summary
│   └── browser/                     # JS snippets for Claude in Chrome
│       ├── capture_file_input.js    # upload a CV without the native file dialog
│       ├── set_value.js             # fill long text without dropped letters
│       ├── extract_requirements.js  # years / degree / English from any job page
│       ├── list_linkedin_cards.js
│       ├── linkedin_easy_apply_step.js
│       └── infojobs_helpers.js
└── templates/profile.example.json   # fictional example profile
```

### Build a CV by hand

```bash
python3 job-hunter/scripts/build_cv.py job-hunter/templates/profile.example.json --style all --lang en --out out/
```

Requires Python 3.8+ and Google Chrome/Chromium (for the PDF). Every text field accepts either a string or `{"es": "...", "en": "..."}`; use `<b>…</b>` for bold.

### Score an offer

```bash
python3 job-hunter/scripts/fit_score.py job-hunter/templates/profile.example.json offer.txt --lang en
```

```
Fit: 82/100 · ✅ Fits

Required:
  - You have: Git, LLMs, Python, SQL
Nice to have:
  - You have: AI agents, REST APIs, React
  - You have it but the CV doesn't show it → move it up in the tailored CV: Docker
  - You don't have it → answer honestly, don't add it to the CV: FastAPI, LangChain
Hard requirements:
  - Experience asked: 1 · you: 1
  - English: B2
```

### GitHub profile README

```bash
python3 job-hunter/scripts/github_readme.py job-hunter/templates/profile.example.json --lang en --out README.md
```

### Track applications

```bash
python3 job-hunter/scripts/tracker.py add --platform LinkedIn --company Acme --title "Junior Developer" --cv Alex_CV_EN.pdf
python3 job-hunter/scripts/tracker.py summary
```

## Disclaimer

Automating applications on third-party sites may be limited by their terms of use. The skill works at human pace, in your own logged-in browser, only on offers you approve — you stay responsible for what is sent. Portal UIs change often; the playbooks describe what worked in December 2026.

## License

MIT © Hugo Catalán
