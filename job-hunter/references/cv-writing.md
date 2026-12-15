# CV writing & tailoring

## General version

- One A4 page. Order: header (name, role line, contact with clickable links, badge for studies in progress) → About (3–4 lines) → Experience → Projects → Skills / Education / Languages in a side column.
- Experience bullets: start with a verb, put the most impressive item first, **bold** the 2–3 key achievements. Merge internship + job at the same company into one entry ("Started as … intern (Mar–May)").
- Projects in production with real users are gold: say who the client is (or "a public-sector client" if anonymised), what was delivered end-to-end, the stack, and that it is live.
- Never invent metrics. If the user has none, write "with real daily users" rather than a fake number, and ask them for a real figure.

## Tailoring per offer (change, never invent)

| Lever | Example |
|---|---|
| Role line | "Developer · Applied AI, Python & C#" for an AI role; "Developer · Automation, Python & AI" for internal tools |
| About | Mention the company's domain (industry, quality control, SaaS…) and why it motivates the user |
| Bullet order | Put the bullets that match the offer first |
| Project order | Lead with the project closest to the offer |
| Skills | Reorder groups; highlight (accent colour) the ones the offer asks for; remove unrelated rows if space is tight |
| Language | Offer in English → CV in English (`--lang en`) |

Keep a JSON per variant (`profile_ai.json`, `profile_fullstack.json`…) so they can be rebuilt.

## Application message (email / LinkedIn / cover letter)

Start from `scripts/app_message.py` (it only uses profile facts), then rewrite it in the user's voice.

5–7 lines, the user's tone, no clichés:

1. Who they are + core stack.
2. One or two concrete achievements.
3. Why this company (one line) — optional mention of a referral **only if true** (name only if the user agrees).
4. Availability + "Algunos de mis proyectos públicos están en github.com/…".
5. "Me gustaría tener una entrevista para que podamos conocernos mejor."
6. Name + phone.
