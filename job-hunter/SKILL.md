---
name: job-hunter
description: End-to-end job search agent. Rebuilds the user's CV (3 designs + one tailored version per offer), updates LinkedIn and InfoJobs, researches openings, and applies from the user's own Chrome after they approve a shortlist. Use when the user asks to find a job, apply to jobs, update their CV/LinkedIn/InfoJobs, or "búscame trabajo".
---

# Job Hunter

Run a complete job search for the user: CV → profiles → research → shortlist → applications → report.
Everything happens in the user's own Chrome (Claude in Chrome), with their existing sign-ins.
**Always talk to the user in their language** (the scripts support `es` and `en` output).

Files in this skill:

| Path | What it is |
|---|---|
| `scripts/build_cv.py` | JSON → one-page A4 CV (HTML + PDF) in 3 designs: `classic`, `modern`, `editorial`. Spanish or English labels. Clickable links. |
| `scripts/tracker.py` | Application log (`applications.csv`): add, list, check duplicates, summary table. |
| `scripts/browser/capture_file_input.js` | Exposes a site's hidden file input as `cv-file-input` for `file_upload`, without opening the native picker. |
| `scripts/browser/set_value.js` | Fills long text into React/Vue fields without dropped letters. |
| `scripts/browser/extract_requirements.js` | Pulls years / degree / English / modality lines from any job page. |
| `scripts/browser/list_linkedin_cards.js` | Lists LinkedIn search results (title, company, place, flags). |
| `scripts/browser/linkedin_easy_apply_step.js` | Advances an Easy Apply dialog until questions or review. |
| `scripts/browser/infojobs_helpers.js` | `IJ.option / radio / text / press / skill / search / requirements` for InfoJobs. |
| `references/linkedin.md` | LinkedIn profile editing + Easy Apply playbook. |
| `references/infojobs.md` | InfoJobs CV editing + applications playbook (Spain). |
| `references/other-portals.md` | Indeed, Tecnoempleo, Welcome to the Jungle, company sites. |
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

Create a visible task list (TaskCreate) with one item per phase below and keep it updated.

### Phase 1 — Intake

Ask for / read:

- **Current CV** (PDF/DOCX). Extract text, and the photo with `pdfimages -png cv.pdf img` (rebuild transparency from the mask image if there is one).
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
2. If they want Word, use the `docx` skill (docx-js) with Windows-safe fonts (Calibri, Georgia) and convert to PDF with LibreOffice.
3. Write a short application message/email in the user's tone (see `references/cv-writing.md`), ending with a request for an interview.

### Phase 3 — Profiles

- **LinkedIn** → `references/linkedin.md` (experience highlights, skills, projects, About, top-5 skills, headline check).
- **InfoJobs** (Spain) → `references/infojobs.md` (experience, studies, skills, languages, job preferences, attached CV).
- Re-read every text you wrote: some typing methods drop letters. Fix typos before moving on.

### Phase 4 — Research & shortlist

- Search each platform with the user's roles + area + seniority filters (recipes in the reference files).
- For each candidate offer extract requirements (years, degree, English, stack) with `scripts/browser/extract_requirements.js`.
- Classify: ✅ fits · ⚠️ stretch (asks 1–2 more years, or a missing key tech) · ❌ discard (far above level, unpaid, wrong field, language they don't speak).
- Check the tracker to skip offers already applied to: `python3 scripts/tracker.py check --company X --title Y`.
- Present the shortlist (company, role, place/modality, why it fits, risks) with AskUserQuestion multi-select.

### Phase 5 — Tailor & apply

For each approved offer:

1. Tailor the CV JSON (headline, About, order of projects and skills, language of the offer) and build a neutral-named PDF:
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
- Offer the next step (message the recruiter of the best-fit offer, try more portals, set up a weekly scheduled task to repeat Phase 4–5).

## Browser tips (all platforms)

- Load all Chrome tools in one ToolSearch call; work in your own tab; close it at the end.
- Prefer `javascript_tool` + `find` refs over pixel clicks; take a screenshot when unsure.
- **Long text:** never use `type` for paragraphs. Use `form_input` (or `scripts/browser/set_value.js`) and then press `End`, `space`, `BackSpace` so React registers the change.
- **File uploads:** never click an upload button (opens a native dialog). Use `scripts/browser/capture_file_input.js`, then `file_upload` with a file inside the session's working folder.
- Avoid `await` sleeps that span a navigation; trigger the click with `setTimeout(() => btn.click(), 50)` and read the result in the next call.
- If the extension disconnects: tell the user to check the computer is awake, Chrome is open and the extension is signed in with the same account; then resume exactly where you stopped (the tracker tells you).
