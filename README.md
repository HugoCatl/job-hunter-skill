<div align="center">

<img src="docs/banner.png" alt="Job Hunter — a Claude skill that runs your job search" width="100%">

# Job Hunter

**A Claude skill that runs your whole job search — CV, profiles, offers, applications and interviews — from your own Chrome.**

[![License: MIT](https://img.shields.io/badge/license-MIT-c2410c.svg)](LICENSE)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-d97757.svg)](https://docs.claude.com)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](#requirements)
[![Languages](https://img.shields.io/badge/CV-ES%20%7C%20EN-555.svg)](#cv-designs)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-22c55e.svg)](#contributing)

**English** · [Español](README.es.md)

[Quick start](#quick-start) · [How it works](#how-it-works) · [What you get](#what-you-get) · [Scripts](#the-scripts) · [FAQ](#faq)

</div>

---

## Why

Looking for a job is the same 40 minutes, over and over: rewrite the CV for this offer, fix the profile, read requirements, fill the same form, paste the same answers, forget where you applied.

**Job Hunter turns that into one conversation.** You say *"find me a job, here's my CV"*. Claude asks you a few questions once, rebuilds your CV, fixes your LinkedIn / InfoJobs / GitHub, scores every offer against your real profile, and applies **only to the ones you approve** — in your own browser, with your own sessions. When a company answers, it preps you for the interview.

It was built during a real job search in Spain, and every rule in it comes from something that actually went wrong.

## Quick start

**1. Install the skill**

| Where | How |
|---|---|
| **Claude app** (claude.ai / desktop) | Download [`job-hunter.skill`](job-hunter.skill) and add it in *Settings → Capabilities → Skills*. |
| **Claude Code** | `git clone https://github.com/HugoCatl/job-hunter-skill && cp -r job-hunter-skill/job-hunter ~/.claude/skills/` |

**2. Connect Claude in Chrome** and keep Chrome open, signed in to LinkedIn / InfoJobs / GitHub. *(Without it you still get CVs, fit scores, messages and interview prep.)*

**3. Say it:**

> *"Find me a job, here's my CV"* · *"Búscame trabajo, este es mi CV"*

Only want one piece? Ask for it directly:

> *"Do I fit this offer?"* · *"Fix my GitHub"* · *"Make my CV in English"* · *"Prep my interview with Acme on Thursday"*

## How it works

```mermaid
flowchart LR
    A["📄 Your CV<br/>+ 4 questions"] --> B["🎨 CV<br/>3 designs · ES/EN · Word"]
    B --> C["🔧 Profiles<br/>LinkedIn · InfoJobs<br/>Tecnoempleo · GitHub"]
    C --> D["🔎 Research<br/>+ fit score"]
    D --> E{"✅ You approve<br/>the shortlist"}
    E --> F["📨 Apply<br/>tailored CV per offer"]
    F --> G["📊 Report<br/>+ tracker"]
    G --> H["🎤 Interview prep<br/>+ mock interview"]
    G -.-> I["🔁 Follow-ups &<br/>scheduled searches"]
```

| # | Phase | What happens |
|---|---|---|
| 1 | **Intake** | Reads your CV (and pulls your photo out of it), asks what changed, target roles, area, salary, English, availability — once. Saves it all to `profile.json`. |
| 2 | **CV** | 3 one-page designs to choose from, Spanish or English, clickable links, plus a Word version if a portal asks for it. Drafts your short application message. |
| 3 | **Profiles** | Updates LinkedIn (experience, projects, top skills), InfoJobs (experience, studies, skills, preferences, attached CV), Spanish tech boards and GitHub (pins, profile README, repo descriptions). Re-reads every saved text letter by letter. |
| 4 | **Research** | Searches LinkedIn, InfoJobs, Tecnoempleo, Manfred, Welcome to the Jungle, Indeed… and gives each offer a **fit score**. Skips what you already applied to. |
| 5 | **Shortlist** | Shows you the offers with score, why they fit and the risks. **Nothing is sent until you tick them.** |
| 6 | **Apply** | A tailored CV per offer (neutral file name), honest answers to screening questions, confirmation checked, everything logged. |
| 7 | **Report** | What was sent, what was discarded and why, and what *you* should double-check. |
| 8 | **Interviews** | Company research, your 60-second pitch, 3 STAR stories from your real experience, likely questions, honest answers for your gaps, questions to ask them — and a mock interview. |
| 9 | **Keep it running** | Follow-ups for offers with no news, and an optional scheduled search twice a week. |

## What you get

### CV designs

| Classic | Modern | Editorial |
|---|---|---|
| ![classic](docs/preview_classic.png) | ![modern](docs/preview_modern.png) | ![editorial](docs/preview_editorial.png) |

One A4 page, photo optional, links clickable in the PDF. Every text field can be bilingual (`{"es": …, "en": …}`), so one profile gives you both languages. Need Word? `build_docx.py` makes a `.docx` (and the PDF).

### Fit score for every offer

```text
$ python3 scripts/fit_score.py profile.json offers/acme_junior-ai.txt --lang en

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

~150 technologies with aliases (Spanish and English), required vs. nice-to-have taken from the offer's own headings, plus years, degree, English level and driving licence. Exit code `0/1/2` = fits / stretch / discard.

### A message that sounds like a person

```text
$ python3 scripts/app_message.py profile.json --company "Acme Vision" \
    --role "Junior AI Developer" --lang en --why "you apply AI to industrial quality control"

Hi,

I'm Alex (Software Developer · Applied AI, Python & React) and I saw the Junior AI Developer
opening at Acme Vision: it's a great match for what I do. In my last role, at Example Ltd: built
an internal AI platform for data analysis from scratch; integrated LLMs into company services. …

What draws me to Acme Vision is that you apply AI to industrial quality control. Some of my public
projects are on github.com/alex. Immediately available. I'd love to have an interview so we can
get to know each other.
```

A draft built only from your profile facts. Claude then rewrites it in your voice. `--followup` writes the "any news?" message ten days later.

### A tracker you can trust

```text
$ python3 scripts/tracker.py summary
**8 applications** · 3 discarded

| # | Platform | Company | Role             | Place    | CV                  | Status    |
|---|----------|---------|------------------|----------|---------------------|-----------|
| 1 | LinkedIn | Acme    | Junior AI Dev    | Valencia | Alex_CV_IA.pdf      | interview |
| 2 | InfoJobs | Globex  | Full Stack Jr    | Remote   | Alex_CV_FullStack…  | applied   |
…
$ python3 scripts/tracker.py followup --days 10
```

Duplicate detection (no applying twice), statuses from `shortlisted` to `offer`, and a follow-up list.

## Ground rules (non-negotiable)

| | |
|---|---|
| 🧾 **Never invents** | No fake experience, metrics, degrees or skills. Screening questions get honest answers ("0 years", "No"). Gaps go in the interview prep, never in the CV. |
| 🔑 **You type passwords** | Claude never logs in for you, never submits a saved password, never creates accounts without asking. |
| ✅ **You approve first** | No application is sent before you tick the shortlist. Public changes (GitHub, posts) are shown before they're made. |
| 🍪 **Privacy by default** | Cookies → "Reject". No messages to recruiters unless you ask. Anonymises clients you want hidden. |
| 🏷️ **Neutral file names** | Portals keep every CV you upload: files are named `Name_CV_IA.pdf`, never after another company. |
| 🔍 **Verifies everything** | Re-reads what it typed (typing can drop letters) and checks the confirmation of every application. |

## Supported platforms

| Platform | Profile | Search | Apply | Notes |
|---|:-:|:-:|:-:|---|
| **LinkedIn** | ✅ | ✅ | ✅ Easy Apply | Experience, projects, skills, About, top-5 skills |
| **InfoJobs** (Spain) | ✅ | ✅ | ✅ | Experience, studies, skills, preferences, attached CV |
| **Tecnoempleo** (Spain) | ✅ | ✅ | ✅ | Technologies with years, as recruiters filter them |
| **Ticjob** (Spain) | ✅ | ✅ | ✅ | |
| **Manfred** (Spain) | ✅ | ✅ | interest | Every offer shows company + salary |
| **Welcome to the Jungle** | ✅ | ✅ | ✅ | Startups, English-speaking teams |
| **Indeed** | — | ✅ | ✅ | Often redirects to company ATS |
| **Company ATS** (Workday, Greenhouse, Lever…) | — | — | ✅ | Asks before creating an account |
| **GitHub** | ✅ | — | — | Pins, profile README, repo descriptions |

## The scripts

Everything Claude runs is plain, readable code — you can use it by hand too.

| Script | What it does |
|---|---|
| [`build_cv.py`](job-hunter/scripts/build_cv.py) | `profile.json` → one-page CV (HTML + PDF) in `classic` / `modern` / `editorial`, `--lang es\|en` |
| [`build_docx.py`](job-hunter/scripts/build_docx.py) | `profile.json` → Word CV with real hyperlinks and photo, `--pdf` via LibreOffice |
| [`fit_score.py`](job-hunter/scripts/fit_score.py) | Offer text + profile → score, verdict, matches, hidden strengths, gaps, hard requirements |
| [`app_message.py`](job-hunter/scripts/app_message.py) | Application message for LinkedIn / email / cover letter, and `--followup` |
| [`tracker.py`](job-hunter/scripts/tracker.py) | `applications.csv`: `add`, `check`, `update`, `list`, `followup`, `summary` |
| [`github_readme.py`](job-hunter/scripts/github_readme.py) | `profile.json` → your GitHub profile README |
| [`extract_photo.py`](job-hunter/scripts/extract_photo.py) | Pulls the photo (with transparency) out of your old CV PDF |
| [`browser/*.js`](job-hunter/scripts/browser) | Snippets for Claude in Chrome: upload a file without the native dialog, fill long text without dropped letters, verify saved text, read requirements, drive LinkedIn Easy Apply, InfoJobs helpers |

<details>
<summary><b>Repository layout</b></summary>

```
job-hunter/
├── SKILL.md                         # the workflow Claude follows (8 phases + rules)
├── references/
│   ├── linkedin.md                  # profile editing + Easy Apply playbook
│   ├── infojobs.md                  # InfoJobs (Spain) playbook
│   ├── other-portals.md             # Tecnoempleo, Ticjob, Manfred, WTTJ, Indeed, ATS, remote boards
│   ├── github-profile.md            # audit, pins, profile README, repo polish
│   ├── interview-prep.md            # research, STAR stories, questions, mock interview
│   └── cv-writing.md                # tailoring rules + application message
├── scripts/
│   ├── build_cv.py  build_docx.py  fit_score.py  app_message.py
│   ├── tracker.py   github_readme.py  extract_photo.py
│   └── browser/                     # capture_file_input · set_value · verify_text ·
│                                    # extract_requirements · list_linkedin_cards ·
│                                    # linkedin_easy_apply_step · infojobs_helpers
└── templates/profile.example.json   # fictional example profile (start here)
```

</details>

## Requirements

| Needed for | Requirement |
|---|---|
| Everything | Claude with Skills enabled (app or Claude Code) |
| Web parts (profiles, applying) | **Claude in Chrome** connected, Chrome open and signed in |
| PDF CVs | Python 3.8+ and Google Chrome / Chromium |
| Word CVs | `pip install python-docx` (+ LibreOffice for `--pdf`) |
| Photo extraction | `poppler-utils` (`pdfimages`) and Pillow |

## FAQ

<details>
<summary><b>Will it apply to random jobs on its own?</b></summary>

No. It researches and scores, then shows you a shortlist and waits. Only the offers you tick are applied to, and each one is logged. Scheduled searches also stop at the shortlist.
</details>

<details>
<summary><b>Does it lie on my CV to pass filters?</b></summary>

No — that's the first rule. The fit score separates *"you have it but your CV doesn't show it"* (moved up in the tailored CV) from *"you don't have it"* (answered honestly, prepared for the interview, never added).
</details>

<details>
<summary><b>Does Claude see my passwords?</b></summary>

No. It works in your already-signed-in Chrome. If a site asks you to log in, it stops and asks you to do it.
</details>

<details>
<summary><b>I'm not in Spain / not a developer.</b></summary>

The workflow, CV builder, tracker, messages and interview prep are generic. The portal playbooks are strongest for Spain and tech roles; the generic ATS recipe covers most company career sites. PRs with playbooks for other countries are very welcome.
</details>

<details>
<summary><b>Is automating applications allowed?</b></summary>

Portals' terms may limit automation. The skill works at human pace, in your own logged-in browser, only on offers you approve — you remain responsible for what is sent.
</details>

## Roadmap

- [ ] Playbooks for more countries (UK, Germany, LatAm portals)
- [ ] Import a profile from LinkedIn's data export
- [ ] More CV designs
- [ ] Calibrate `fit_score.py` on a larger set of real offers

## Contributing

Issues and PRs are welcome — especially portal playbooks (UIs change often) and new CV designs. Keep the ground rules: nothing invented, the user approves, the user types passwords.

## License

[MIT](LICENSE) © Hugo Catalán · Portal playbooks describe what worked in December 2026.
