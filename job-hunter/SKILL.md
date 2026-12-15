---
name: job-hunter
description: End-to-end job search agent. Rebuilds the user's CV (3 designs + one tailored version per offer), polishes LinkedIn, InfoJobs and GitHub, scores offers against the profile, applies from the user's own Chrome after they approve a shortlist, and prepares interviews. Use when the user asks to find a job, apply to jobs, update their CV/LinkedIn/InfoJobs/GitHub, prepare an interview, or "búscame trabajo".
---

# Job Hunter

Run a complete job search for the user: CV → profiles → research & fit score → shortlist → applications → report → interviews.
Everything happens in the user's own Chrome (Claude in Chrome), with their existing sign-ins.
**Always talk to the user in their language** (the scripts support `es` and `en` output).

Files in this skill:

| Path | What it is |
|---|---|
| `scripts/build_cv.py` | JSON → one-page A4 CV (HTML + PDF) in 3 designs: `classic`, `modern`, `editorial`. Spanish or English labels. Clickable links. |
| `scripts/build_docx.py` | profile.json → Word CV (.docx, clickable links, photo) and optional PDF via LibreOffice. |
| `scripts/app_message.py` | Drafts the short application message (LinkedIn / email / cover letter) and follow-ups, from real profile facts only. |
| `scripts/extract_photo.py` | Pulls the profile photo (with transparency) out of the user's existing CV PDF. |
| `scripts/fit_score.py` | Offer text + profile → 0-100 fit score, verdict (✅/⚠️/❌), matched skills, skills to move up in the CV, honest gaps, hard requirements (years, degree, English, licence). |
| `scripts/github_readme.py` | profile.json → GitHub profile README (stack, featured repos, contact). |
| `scripts/tracker.py` | Application log (`applications.csv`): add, list, check duplicates, update, follow-ups due, summary table. |
| `scripts/browser/capture_file_input.js` | Exposes a site's hidden file input as `cv-file-input` for `file_upload`, without opening the native picker. |
| `scripts/browser/set_value.js` | Fills long text into React/Vue fields without dropped letters. |
| `scripts/browser/verify_text.js` | Re-reads the page after saving and reports any word that didn't land exactly ("Vercel" → "ercel"). |
| `scripts/browser/extract_requirements.js` | Pulls years / degree / English / modality lines from any job page. |
| `scripts/browser/list_linkedin_cards.js` | Lists LinkedIn search results (title, company, place, flags). |
| `scripts/browser/linkedin_easy_apply_step.js` | Advances an Easy Apply dialog until questions or review. |
| `scripts/browser/infojobs_helpers.js` | `IJ.option / radio / text / press / skill / search / requirements` for InfoJobs. |
| `references/linkedin.md` | LinkedIn profile editing + Easy Apply playbook. |
| `references/infojobs.md` | InfoJobs CV editing + applications playbook (Spain). |
| `references/other-portals.md` | Tecnoempleo, Ticjob, Manfred, Welcome to the Jungle, Indeed, recruiters, ATS, remote boards. |
| `references/github-profile.md` | GitHub audit, pins, profile README, repo descriptions/READMEs. |
| `references/interview-prep.md` | Company research, STAR stories, likely questions, honest gap answers, mock interview. |
| `references/cv-writing.md` | How to tailor a CV and write the short application message. |
| `templates/profile.example.json` | Example input for `build_cv.py` (fictional person). |

Read the matching reference file before working on each platform.

## Non-negotiable rules

1. **Only real information.** Never invent experience, numbers, degrees, dates, user counts or skills. If something is missing, ask once or leave it out. Answer screening questions honestly (e.g. `0` years for a framework never used, "No" to a university degree they don't have). If a form forces a value you had to infer (e.g. a mandatory start date), tell the user in the final report.
2. **Passwords and verification codes are typed by the user.** If a site needs a login, leave the page open and ask them to sign in. Never submit a password, even one Chrome autofilled. Never create an account without the user saying so; if they do, they still type the password.
3. **Cookie banners:** always pick "Reject" / the most restrictive option.
4. **No application is sent before the user approves the shortlist.** Present it with AskUserQuestion (multi-select). After approval, apply only to those.
5. **Ask once, reuse everywhere:** salary expectation, English level, availability, years per technology. Store them in the profile JSON under `answers`.
6. **Don't message recruiters, don't mark jobs as "favorite"** (limited monthly quota), and don't follow companies unless asked.
7. **Flag sensitive sectors** (gambling, defence, etc.) and offers clearly above the user's level before applying.
8. **Anonymise when asked.** If the user wants a client hidden, hide it everywhere (CV, LinkedIn, InfoJobs).
9. **Neutral file names.** Upload CVs as `Name_CV_<Focus>.pdf` (e.g. `_IA`, `_EN`, `_FullStack`), never with another company's name: portals keep every uploaded file and show the list to the user.
10. Before deleting anything in a profile (old CV attachment, unrelated skills), say what and why; deleting an outdated CV attachment to replace it is fine when the user asked to update their profile.

## Workflow

Create a visible task list (TaskCreate) with one item per phase below and keep it updated. If the user only wants one part (e.g. "prepárame la entrevista con X", "arréglame el GitHub", "¿encajo en esta oferta?"), jump straight to that phase and still follow the rules.

### Phase 1 — Intake

Ask for / read:

- **Current CV** (PDF/DOCX). Extract the text, and the photo with `python3 scripts/extract_photo.py cv.pdf --out photo.png` (look at it before using it).
- **What changed:** current or finished job (end date), new achievements, studies in progress.
- **Real links:** LinkedIn custom URL, GitHub, portfolio. If they paste a placeholder like `/in/Name`, point it out.
- **Preferences** (one AskUserQuestion call, up to 4 questions): area + remote/hybrid, target roles (3–5), minimum salary, English level. Then availability, driving licence, sectors to avoid.
- **Hidden gems:** read their LinkedIn posts and GitHub READMEs (WebFetch). Personal projects in production are often the strongest material and are missing from the CV.

Write everything into `profile.json` (same shape as `templates/profile.example.json`).

### Phase 2 — CV

1. Build a general CV in the 3 designs and send all of them (SendUserFile); let the user pick one:
   ```bash
   python3 scripts/build_cv.py profile.json --style all --lang es --out out/
   ```
2. If they want Word (some portals and recruiters ask for it): `python3 scripts/build_docx.py profile.json --pdf --out out/`. Check the PDF is still one page.
3. Draft the short application message, then rewrite it in the user's tone (see `references/cv-writing.md`):
   ```bash
   python3 scripts/app_message.py profile.json --company Acme --role "Junior AI Developer" --why "<one real reason>" [--referral] [--lang en] [--channel email|cover]
   ```
   `--referral` mentions an acquaintance at the company **without a name**; only if it's true. Ask before naming anyone.

### Phase 3 — Profiles

- **LinkedIn** → `references/linkedin.md` (experience highlights, skills, projects, About, top-5 skills, headline check).
- **InfoJobs** (Spain) → `references/infojobs.md` (experience, studies, skills, languages, job preferences, attached CV).
- **Tecnoempleo / Manfred / others** (Spain, tech) → `references/other-portals.md`: create or update the profile only if the user wants to be on that portal (ask once, list the candidates).
- **GitHub** → `references/github-profile.md`: audit, then propose pins + profile README (`scripts/github_readme.py`) + descriptions for the pinned repos. Public changes only after the user approves the plan.
- After every save, verify what landed: set `window.__expect = [...texts you wrote]` and run `scripts/browser/verify_text.js`. Fix every reported word before moving on (some typing methods drop letters).

### Phase 4 — Research & shortlist

- Search each platform with the user's roles + area + seniority filters (recipes in the reference files).
- Search the Spanish tech boards too (Tecnoempleo, Ticjob, Manfred, Welcome to the Jungle, Indeed) — see `references/other-portals.md`.
- For each candidate offer save the text (`get_page_text` or `scripts/browser/extract_requirements.js`) to `offers/<company>_<role>.txt` and score it:
  ```bash
  python3 scripts/fit_score.py profile.json offers/acme_junior-dev.txt   # exit 0 fits · 1 stretch · 2 discard
  ```
- Classify with the score as a starting point, then read the offer: ✅ fits · ⚠️ stretch (asks 1–2 more years, or a missing key tech) · ❌ discard (far above level, unpaid, wrong field, language they don't speak). The score is a heuristic; override it when the offer says otherwise and say why.
- Check the tracker to skip offers already applied to: `python3 scripts/tracker.py check --company X --title Y`.
- Present the shortlist (company, role, place/modality, score, why it fits, risks) with AskUserQuestion multi-select.

### Phase 5 — Tailor & apply

For each approved offer:

1. Tailor the CV JSON (headline, About, order of projects and skills, language of the offer). Use the fit score's **"you have it but the CV doesn't show it"** list: move those skills/projects up. Never add the **gaps**. Build a neutral-named PDF:
   ```bash
   python3 scripts/build_cv.py profile_ai.json --style editorial --lang en --out out/ --name "Alex_Garcia_CV_EN"
   ```
2. Apply following the platform reference. Answer questions from `profile.json → answers`. If a new question appears, ask the user once and save the answer.
3. Verify the confirmation text ("Se ha enviado tu solicitud", "Te has inscrito correctamente", "Application submitted").
4. Log it: `python3 scripts/tracker.py add --platform LinkedIn --company X --title Y --location Z --cv Alex_Garcia_CV_EN.pdf --status applied --notes "stretch: asks 2y"`.

### Phase 6 — Report

Finish with:

- `python3 scripts/tracker.py summary` (markdown table: platform, company, role, modality, CV sent).
- What you discarded and why.
- What the user must check: inferred values, honest "0/No" answers that may hurt, profile issues (wrong desired job, old skills, wrong licence…).
- Platforms still pending a login.
- Offer the next step (prepare an interview, try more portals, polish GitHub if not done, keep it running — Phase 8).

### Phase 7 — Interviews (when a company answers)

Follow `references/interview-prep.md`: ask format/date, research the company, run `fit_score.py` on the offer, build the dossier (pitch, 3 STAR stories from real facts, likely questions with guide answers, honest answers for each gap, questions for them, salary and logistics) as a doc, offer a mock interview, and update the tracker (`--status interview`). After the interview, draft a short thank-you message for the user to send.

## Browser tips (all platforms)

- Load all Chrome tools in one ToolSearch call; work in your own tab; close it at the end.
- Prefer `javascript_tool` + `find` refs over pixel clicks; take a screenshot when unsure.
- **Long text:** never use `type` for paragraphs. Use `form_input` (or `scripts/browser/set_value.js`) and then press `End`, `space`, `BackSpace` so React registers the change.
- **File uploads:** never click an upload button (opens a native dialog). Use `scripts/browser/capture_file_input.js`, then `file_upload` with a file inside the session's working folder.
- Avoid `await` sleeps that span a navigation; trigger the click with `setTimeout(() => btn.click(), 50)` and read the result in the next call.
- If the extension disconnects: tell the user to check the computer is awake, Chrome is open and the extension is signed in with the same account; then resume exactly where you stopped (the tracker tells you).

### Phase 8 — Keep it running (optional)

Offer once, at the end of the first run:

- **Follow-ups:** `python3 scripts/tracker.py followup --days 10` lists applications with no news. For each, draft `app_message.py … --followup` and show it; the user sends it (or approves sending it, one by one). Then `tracker.py update --id N --notes "follow-up DD/MM"`.
- **Recurring search:** if the session has scheduling tools, offer a scheduled task (e.g. Monday and Thursday morning) whose prompt is: *"Use the job-hunter skill with my saved profile.json and applications.csv: search new offers from the last 4 days on LinkedIn, InfoJobs and Tecnoempleo for <roles> in <area>, skip ones already in the tracker, score them, and send me the shortlist. Do not apply to anything until I approve."* Applying always waits for the user's approval in chat.
- Keep `profile.json`, `applications.csv` and `offers/` in one folder the user owns, so every run starts from the same data.

