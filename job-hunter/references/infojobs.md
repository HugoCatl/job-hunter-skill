# InfoJobs playbook (Spain)

Login: the user signs in (`/candidate/candidate-login/candidate-login.xhtml`). Reject cookies ("Rechazar y cerrar").
CV page: `/candidate/cv/view/index.xhtml`. Edit forms live at
`/candidate/cv/cv-edit/edit.xhtml?fragment=<fragment>&codiCv=<id>` (get `codiCv` from any "Añadir" link).

Most dropdowns are custom: open the field with a real click, then pick with JS:

```js
[...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim() === 'Empleado/a').click()
```

## First: audit the existing CV

Check and report: desired job ("Preferencias laborales" — often outdated, e.g. "Camarero/a"), driving licence, unrelated skills, old attached CV, English level, "¿Estás trabajando?".

## Experience — `fragment=experience`

1. **Company:** type the official name and pick the matching suggestion (InfoJobs often lists the legal or former name; check the company website if unsure). A generic name can silently link to another company and lock the *Sector* field with a wrong value (disabled input). If that happens, reload the form and retry.
2. **Job title:** type it and click on an empty area — do **not** pick a suggestion (some suggestions overwrite the sector).
3. Sector (optional): open, pick e.g. "Servicios y tecnología de la información".
4. Dates `MM` / `AAAA`, "Trabajo aquí actualmente" if current.
5. Nivel ("Empleado/a", "Becario/a - Prácticas"…), Categoría ("Informática y telecomunicaciones"), Subcategoría (multi-select, e.g. "Programación", "ERP, CRM, Business Intelligence", "Sistemas").
6. Technologies: type, then click the exact option; Enter is unreliable.
7. Description: `form_input` on the textarea + nudge keys (max 4,000).
8. Guardar → it lands on "Valorar experiencia" (optional, skip).

## Studies — `fragment=studies-data`

- Pick "Nivel de estudios" first; the form then shows "Especialidad" (official list) or "Nombre del título".
- Start date is **mandatory**; if the user only knows the end year, infer from the official duration and report it.
- FP specialisation courses missing from the list → "Otros cursos y formación no reglada" (it supports "Cursando actualmente").

## Skills — `fragment=skills` (one per form)

Type the name → click exact option if offered (free text also saves) → level option ("Bajo/Medio/Alto") → tick the experience(s) where it was used (checkbox `name` = experience id) → Guardar.
Loop per skill: `navigate` to the form → real click on the name field → `type` the name → paste `scripts/browser/infojobs_helpers.js` → `await IJ.skill('Python','Medio',['<expId>'])`. Get ids once with `IJ.experienceIds()`.

## Languages

Click the language chip under "Idiomas" → level (Nulo/Básico/Intermedio/Avanzado/Nativo) + comment like "Nivel B2".

## Job preferences — `fragment=job-preferences` (5-step wizard)

Roles (max 5, pick from suggestions) → modality + locations (provinces) → contracts → working hours → salary → Finalizar.

## Attached CV

Only one. "CV adjunto" → "Eliminar" → confirm → run `capture_file_input.js` (or find the `input[type=file]`) → `file_upload`. Skip the "Revisar sugerencias" popup.

## Searching

Fetch results inside the page (fast, no navigation):

```js
const h = await (await fetch('/jobsearch/search-results/list.xhtml?keyword=' + encodeURIComponent(kw) + '&provinceIds=49&sinceDate=_15_DAYS')).text();
```

Province ids are alphabetical (e.g. 46 Tenerife, 47 Teruel, 49 Valencia) — verify the page title. Offer links contain `/of-i<id>`. Fetch each offer and read the "Requisitos" block (studies, years, languages, "conocimientos necesarios que no tienes").

## Applying

1. Offer page → "Inscribirme en esta oferta" (click via `setTimeout`).
2. Company questionnaire: radios by label text; free-text answers in textareas using the native setter + `input` event (`scripts/browser/set_value.js`).
3. "CV adjunto": keep "Incluir CV adjunto".
4. Cover letter: "Crear una carta" → short letter (see `cv-writing.md`).
5. Notice "InfoJobs PrevIA": the company may use an AI screening interview; applying implies consent — mention it in the report.
6. "Confirma tu inscripción" → next page shows "Te has inscrito correctamente en la oferta '…'".
