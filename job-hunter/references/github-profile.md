# GitHub profile polish

Recruiters for developer roles open the GitHub link from the CV and look for ~30 seconds. Make those seconds count.
Everything is done in the user's own Chrome (they're already signed in). **Ask before any change that is public** (README, pins, repo descriptions) — show the plan first, apply after "sí".

## 1. Audit (read-only)

Use the public API from the GitHub tab (no token needed for public data):

```js
const u = 'USERNAME';
const repos = await (await fetch(`https://api.github.com/users/${u}/repos?per_page=100&sort=pushed`)).json();
repos.filter(r => !r.fork).map(r => ({name: r.name, desc: r.description, lang: r.language, stars: r.stargazers_count,
  pushed: r.pushed_at.slice(0,10), homepage: r.homepage, topics: r.topics, archived: r.archived})).slice(0, 30)
```

Then check, and report as a short list:
- Is there a **profile README** (repo named exactly like the user)? Is it current?
- Which repos are **pinned** (profile page "Pinned")? Do they show the best work for the target roles?
- Repos **without description**, without README, without a live demo link (`homepage`), without topics.
- Repos that hurt: empty, tutorial copies, secrets committed (`.env`, keys — tell the user to rotate them; don't open them), very old school exercises pinned.
- Profile fields: name, bio, location, website, "Available for hire"/status, avatar.

## 2. Pick the 4–6 repos to pin

Order by: in production / used by real people → relevant to target roles (AI, full stack…) → technically interesting → recent.
Repos tied to a client the user wants anonymous stay private or unpinned.

## 3. Profile README

```bash
python3 scripts/github_readme.py profile.json --lang es --repos repos.json --out README.md
```

- Language: the one of the target market (Spanish for Spain-only search; English if applying abroad or to English-speaking teams). Bilingual only if the user asks.
- Keep it short: who, what I'm doing now, stack, 4–6 featured projects, contact. No fake metrics, no stat widgets unless asked.
- Create it: if the `<user>/<user>` repo doesn't exist, github.com/new with that name, Public, "Add a README" → then edit README.md and paste. Commit message: "Update profile README".

## 4. Per-repo polish (for the pinned ones)

For each, propose and (after approval) apply:
- **Description** (one line, what it does + stack) and **website** (live demo) in the repo's ⚙️ "About" box.
- **Topics** (5–8: language, framework, domain, e.g. `react`, `supabase`, `pwa`, `personal-finance`).
- **README** if missing or thin: title + one-line pitch, screenshot/GIF, features (3–6 bullets), stack, how to run locally, live link, license. Write it from the code and the user's description — never claim features that aren't in the code.
- Optional: a screenshot in `docs/` referenced from the README.

## 5. Pins and profile fields

- Pins: profile page → "Customize your pins" → select the chosen repos (max 6) → Save.
- Profile: "Edit profile" → bio (≤160 chars, same headline as LinkedIn), location, website (LinkedIn or portfolio). Save.

## 6. Make sure the CV and profiles point here

The GitHub link on the CV, LinkedIn "Contact info" / Featured, and InfoJobs must be the same URL. If a project is featured on the CV, its repo should be one of the pins.

## Browser tips

- Edit files in the web editor: `https://github.com/<u>/<repo>/edit/main/README.md`. The editor is CodeMirror; set content with `form_input` on the textarea when available, or select-all and paste via `javascript_tool` dispatching an `input` event; then re-read the preview to check nothing was dropped.
- Uploading files: `https://github.com/<u>/<repo>/upload/main/<dir>` + `capture_file_input.js` + `file_upload`. Hidden files (`.gitignore`) can't be uploaded this way — create them with "Add file → Create new file".
