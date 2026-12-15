# LinkedIn playbook

## Profile

| Task | Where | How |
|---|---|---|
| Read the profile | `/in/me/` (scroll to load sections) | `get_page_text`. Lazy sections only render after scrolling. |
| Edit a position | `/in/me/details/experience/` → "Editar <puesto>" | Fill **Lo más destacado / Highlights** (max 2,000 chars) with `form_input` + nudge keys. End date via the month/year selects. Save. |
| Skills on a position | Same dialog → "Añadir aptitud" | Click the input, type 6–10 letters, click the exact dropdown option (`find` → ref, or coordinates). Max ~5 relevant per position. |
| Projects | Profile → "Añadir sección" → Proyectos, or `/in/<slug>/edit/forms/project/new/` | Name + description (`form_input`). Mention public repo URLs. Anonymise clients if asked. |
| About | Profile → pencil on "Acerca de" | **Read it first.** If it is good, don't rewrite it. The same dialog holds the **top 5 skills** ("Añadir aptitud", max 5). |
| Headline | "Editar presentación" | Only suggest changes; it is the user's voice. |

After saving, re-read the details page (`/details/experience/`, `/details/projects/`) and fix any dropped letters.

## Job search

AI search URL (works well in Spanish):

```
https://www.linkedin.com/jobs/search-results/?keywords=<free text incl. role, stack, city or "remoto">&f_TPR=r1209600&f_AL=true&f_E=1%2C2
```

- `f_TPR=r1209600` last 14 days (`r2592000` = 30 days) · `f_AL=true` Easy Apply only · `f_E=1,2` internship/entry.
- List cards: `scripts/browser/list_linkedin_cards.js`.
- Open a card by clicking it via JS (the URL gets `currentJobId=<id>`); job page: `/jobs/view/<id>/`.
- Requirements: `scripts/browser/extract_requirements.js` on the job page (looks after "Acerca del empleo" / "About the job").

## Easy Apply ("Solicitud sencilla")

1. On `/jobs/view/<id>/` run `window.__openUpload = true` and then `capture_file_input.js` (it patches file inputs and opens the dialog by clicking "Solicitud sencilla" → "Siguiente" → "Cargar currículum").
2. `find("cv-file-input")` → `file_upload` with the tailored PDF (neutral name). The new file is auto-selected. If the right CV is already in the list, click its button instead of uploading a duplicate.
3. Run `linkedin_easy_apply_step.js` repeatedly: it presses Siguiente/Revisar until it reaches questions (`QUESTIONS`) or the review page (`REVIEW`).
4. Questions:
   - Text inputs: click the ref, `type` short values (numbers are safe to type).
   - Yes/No radios come in pairs (first = Yes). Click by index via JS after reading the `aria-label`s.
   - Selects: `form_input` with the option value (`Professional`, `0–2 years`, `Immediately available`…).
   - Location typeahead: type the city, click the first suggestion.
   - Privacy consent checkboxes (e.g. SmartRecruiters forms): required to apply; tick them.
5. On review, read which CV is attached, then click "Enviar solicitud" and check `document.body.innerText.includes('Se ha enviado tu solicitud')`.
6. Dismiss the "message the recruiter" prompt with "Ahora no".

## Gotchas

- The work-experience page may show a "Mejorar con la IA" (Premium) button; ignore it.
- `type` of long strings can drop characters on LinkedIn — always verify.
- If a ref says "not found", the dialog re-rendered: call `find` again.
- External "Solicitar" (non Easy Apply) opens the company ATS; treat it like `other-portals.md`.
