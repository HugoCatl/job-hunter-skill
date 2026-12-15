# Other portals

Same rules as always: the user signs in, cookies rejected, shortlist approved before applying, honest answers, verify the confirmation, log in the tracker. Run `scripts/fit_score.py` on every offer before adding it to the shortlist.

## Spanish tech portals (use these in Spain, in this order of usefulness for developers)

### Tecnoempleo — tecnoempleo.com
- Spain's main IT-only board; offers list technologies as tags, salary range often shown.
- **Profile:** "Mi CV" → personal data, experience, studies, **technologies with years** (fill from `answers.years`, never round up), languages, desired salary and province. Upload the tailored PDF.
- **Search:** keyword + province (e.g. `python` + Valencia) or "Teletrabajo"; filter by date. Read the tags + "Requisitos" block, save to a text file and score it.
- **Apply:** "Inscribirme" on the offer; some ask a short cover letter (use the application message from `cv-writing.md`) and filter questions. Confirmation appears on the page and in "Mis inscripciones".
- Tip: the profile's technology list is what recruiters filter by — keep it identical to the CV.

### Ticjob — ticjob.es
- IT/telecom board for Spain, many consultancies and integrators.
- Profile with skills + CV upload; apply with "Inscribirme". Same recipe as Tecnoempleo.

### Manfred — getmanfred.com
- Developer-run tech recruiter. Every offer shows **company and salary**; offers are matched to your profile instead of mass-applied.
- **Profile:** fill it carefully (experience, stack, salary expectation, remote preference, "what I'm looking for"). Manfred can import/export the profile as JSON (MAC format), which maps well to `profile.json`.
- **Apply:** show interest in an open offer from its page; a Manfred recruiter usually contacts the user. Don't message recruiters on the user's behalf.
- Mostly mid/senior roles; for juniors it's still worth having the profile visible. Its salary reports are a good source for the salary answer.

### Welcome to the Jungle — welcometothejungle.com/es
- Startups and scale-ups, often English-speaking teams; rich company pages (useful for interview prep).
- Profile + CV; "Solicitar" opens the company's form or a WTTJ form with a cover letter field (often required).

### Indeed — es.indeed.com
- Volume and local SMEs. "Solicitud fácil" uses the Indeed profile; upload the tailored PDF when asked.
- Many offers redirect to the company ATS (see recipe below).
- Cloudflare checks: if a human-check page appears, ask the user to solve it — never bypass it.

### Others worth a quick search
- **Glassdoor:** salary ranges and interview reviews (interview prep), not for applying.
- **Jooble / Jobatus / Talent.com:** aggregators → follow the link to the original offer and apply there.
- **Michael Page, Hays, Randstad Digital, Experis:** recruiters; applying registers the CV in their pool.
- **Company career sites / ATS** (Workday, Greenhouse, Lever, SmartRecruiters, Teamtailor, Personio): direct applications, usually an account per company → ask before creating one.
- **Public employment** (LABORA in Valencia, SEPE, empleate.gob.es): usually needs Cl@ve/certificate → the user does the login.

## Outside Spain / remote-first

- **LinkedIn** with "Remote" + EU location, **Wellfound** (startups), **We Work Remotely**, **Remote OK**, **EuroTechJobs**. Check the offer actually hires from Spain (time zone, contractor vs employee) before shortlisting.

## Generic ATS recipe

1. Read the whole form first (`get_page_text` / `read_page filter=interactive`).
2. List required fields you can't fill from the profile → ask the user in one question.
3. Upload CV (file input via `capture_file_input.js` if the input is created on click).
4. Fill text with `form_input`; selects with `form_input` value; radios by label.
5. Screenshot before submit; submit; read the confirmation; log it.

## Saving an offer for scoring

On any offer page, run `scripts/browser/extract_requirements.js` or `get_page_text`, write the text to `offers/<company>_<role>.txt`, then:

```bash
python3 scripts/fit_score.py profile.json offers/acme_junior-dev.txt
```
