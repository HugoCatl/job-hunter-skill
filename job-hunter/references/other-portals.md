# Other portals

Same rules as always: the user signs in, cookies rejected, shortlist approved before applying, honest answers, verify the confirmation, log in the tracker.

| Portal | Good for | Notes |
|---|---|---|
| **Indeed** (es.indeed.com / indeed.com) | Volume, local SMEs | "Solicitud fácil" uses the Indeed resume; upload the tailored PDF when asked. Many offers redirect to company ATS. Cloudflare checks: if a human-check page appears, ask the user to solve it — never bypass it. |
| **Tecnoempleo** (tecnoempleo.com) | Tech jobs in Spain | Profile with skills + CV upload. Search by technology and province. |
| **Welcome to the Jungle** | Startups, English-speaking teams | One-click apply with profile; cover letter field often required. |
| **Glassdoor** | Salary research | Use for salary ranges when the user is unsure about their expectation. |
| **Company career sites / ATS** (Workday, Greenhouse, Lever, SmartRecruiters, Teamtailor) | Direct applications | Usually need an account per company → ask before creating one. Fill fields from `profile.json`; upload the tailored PDF via the file input. |
| **Public employment** (LABORA, SEPE, empleate.gob.es) | Public listings | Usually requires Cl@ve/certificate → the user does the login. |

## Generic ATS recipe

1. Read the whole form first (`get_page_text` / `read_page filter=interactive`).
2. List required fields you can't fill from the profile → ask the user in one question.
3. Upload CV (file input via `capture_file_input.js` if the input is created on click).
4. Fill text with `form_input`; selects with `form_input` value; radios by label.
5. Screenshot before submit; submit; read the confirmation; log it.
