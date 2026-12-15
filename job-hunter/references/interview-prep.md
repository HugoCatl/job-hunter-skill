# Interview prep

Use when a company answers (call, email, InfoJobs/LinkedIn message) or the user says "tengo una entrevista".
Goal: one **interview dossier** the user can read in 10 minutes before the call, plus an optional mock interview.

Ask first (one AskUserQuestion call): company + role (or the offer link), date/time, format (phone screen / HR / technical / live coding / take-home / on-site), interviewer names if known.
Update the tracker: `python3 scripts/tracker.py update --id N --status interview --notes "HR call 18/12 10:00"`.

## 1. Research (WebSearch / WebFetch, ~6–10 calls)

| What | Where |
|---|---|
| What the company does, products, clients, size, offices | Company site (About, Products, Careers), LinkedIn company page |
| Recent news (funding, contracts, launches, layoffs) | News search with the company name + current year |
| Tech stack and how they work | Job offer, careers page, engineering blog, GitHub org, StackShare, other open offers from the same company |
| Interview process and typical questions | Glassdoor "Entrevistas", Indeed company reviews, Reddit/forums (treat as anecdotes) |
| Salary range for the role and city | The offer itself, Glassdoor, Manfred's salary reports, InfoJobs salary info |
| The interviewers | Their public LinkedIn profiles only if the user gave names: role and background, nothing personal |

Never invent facts about the company. If something isn't found, write "no encontrado".

## 2. Match the offer to the user's real story

- Run `python3 scripts/fit_score.py profile.json offer.txt` and use the result:
  - **Matches** → pick 3 "proof stories" from the profile (experience bullets, projects in production, open-source repos).
  - **Gaps** → prepare an honest answer for each: what's close ("no he usado Kafka, pero sí colas con Redis en…"), how they'd learn it, and a concrete plan (a course, a mini-project). Never suggest pretending.
- Write each proof story as **STAR** (Situación, Tarea, Acción, Resultado) in 4 short lines, using only facts from the profile. No invented metrics; if there are none, describe the outcome qualitatively ("en producción con usuarios reales").

## 3. Likely questions

Generate 12–18 questions in the offer's language, grouped:

- **Intro:** "Háblame de ti" → a 60-second pitch written from the profile (who / what I built / why this company).
- **Motivation:** why this company, why this role, why you left your last job (honest and positive; e.g. the contract ended).
- **Behavioural:** a problem you solved, a mistake, working with a client, learning something fast, teamwork / conflict.
- **Technical:** 6–10 questions from the offer's required stack at the user's level (junior: fundamentals and what they built, not trivia). Include short model answers the user can check.
- **Live coding / take-home** (if that format): 2–3 typical exercises for the stack, with tips (think aloud, tests first, ask about edge cases).
- **Their gaps:** one question per gap from fit_score, with the honest answer from step 2.

## 4. Questions for them (5–6)

About the team and onboarding, the stack and how they ship, what success looks like after 3–6 months, mentoring for juniors, the next steps in the process. No salary question in the first HR call unless they ask; have the number ready (`answers.salary_eur_gross_year`) and a range (−0/+10 %).

## 5. Logistics checklist

Time zone and exact time, link / address and how to get there, CV version that was sent (tracker → `cv` column), camera + mic test, GitHub repos open in tabs, glass of water, 2 minutes early.

## Output

Build the dossier as a doc (Docs artifact type if available, otherwise `entrevista_<empresa>.md`) with these sections:

1. Resumen en 5 líneas (empresa, puesto, formato, fecha, a quién ves)
2. La empresa (qué hace, noticias, stack)
3. Tu pitch de 60 segundos
4. Tus 3 historias (STAR)
5. Preguntas probables + respuestas guía
6. Tus huecos y cómo responder
7. Preguntas para ellos
8. Salario y logística

## Mock interview (optional)

Offer it after the dossier: "¿Hacemos un simulacro?". Then:
- Ask one question at a time, wait for the answer, give short feedback (what was good, what to tighten, a better first sentence), then the next question.
- Mix 2 motivation, 2 behavioural, 3–4 technical. Stop after ~8 questions or when the user says so.
- End with the 3 things to improve and save them at the end of the dossier.

## After the interview

Ask how it went, log notes in the tracker, and draft a short thank-you message (2–3 lines, same day) for the user to send themselves. Never send it on their behalf without explicit approval.
