#!/usr/bin/env python3
"""Application message drafter (job-hunter skill).

  app_message.py profile.json --company "Acme" --role "Junior AI Developer"
  app_message.py profile.json --company Acme --role "..." --lang en --channel email
  app_message.py profile.json --company Acme --role "..." --why "they build machine-vision systems" --referral
  app_message.py profile.json --company Acme --role "..." --followup          # follow-up after no answer

Channels: linkedin (default, 5-7 lines), email (subject + body), cover (InfoJobs/ATS cover-letter box).
--referral adds "I know someone who works there" WITHOUT a name (only use it if it's true).
--referral-name "Ana" names the person (only if the user and that person agree).

It only uses facts from profile.json: role line, the first two bullets of the latest job, the first
bullet of the first project, GitHub link, availability and phone. It is a DRAFT: Claude adapts the tone to the user
and to the offer, keeps it short, and never adds facts that aren't in the profile.
"""
import argparse, json, pathlib, re

def pick(v, lang):
    if isinstance(v, dict) and set(v) & {"es", "en"}:
        return v.get(lang) or v.get("es") or v.get("en") or ""
    return v or ""

def plain(s):
    return re.sub(r"<[^>]+>", "", str(s or "")).strip()

def lower_first(s):
    return s[:1].lower() + s[1:] if s and not s[:2].isupper() else s

T = {
    "es": {
        "hi": "Hola{who},",
        "intro": "Soy {first} ({role_l}) y he visto la oferta de {role} en {company}: encaja mucho con lo que hago.",
        "did": "En mi último puesto, en {co}: {a}{b}.",
        "proj": "También destacaría {p}.",
        "why": "Me atrae especialmente que {why}.",
        "ref": "Conozco a {who} que trabaja ahí, y me ha hablado muy bien del equipo.",
        "ref_anon": "una persona", "ref_name": "{name}",
        "gh": "Algunos de mis proyectos públicos están en {gh}.",
        "avail": "{avail}.",
        "ask": "Me gustaría tener una entrevista para que podamos conocernos mejor.",
        "bye": "Un saludo,",
        "subject": "Candidatura: {role} — {name}",
        "fu_subject": "Seguimiento de mi candidatura: {role}",
        "fu": "Hace unos días envié mi candidatura para el puesto de {role} en {company} y quería saber si hay novedades en el proceso. Sigo con mucho interés y con disponibilidad para hablar cuando os venga bien.",
        "and": " y ",
    },
    "en": {
        "hi": "Hi{who},",
        "intro": "I'm {first} ({role_l}) and I saw the {role} opening at {company}: it's a great match for what I do.",
        "did": "In my last role, at {co}: {a}{b}.",
        "proj": "I'd also highlight {p}.",
        "why": "What draws me to {company} is that {why}.",
        "ref": "I know {who} who works there and speaks very highly of the team.",
        "ref_anon": "someone", "ref_name": "{name}",
        "gh": "Some of my public projects are on {gh}.",
        "avail": "{avail}.",
        "ask": "I'd love to have an interview so we can get to know each other.",
        "bye": "Best regards,",
        "subject": "Application: {role} — {name}",
        "fu_subject": "Following up on my application: {role}",
        "fu": "A few days ago I applied for the {role} position at {company} and wanted to check whether there's any update on the process. I'm still very interested and happy to talk whenever suits you.",
        "and": " and ",
    },
}

def build(p, a):
    L = T[a.lang]
    name = p.get("name", "")
    first = name.split()[0] if name else ""
    c = p.get("contact", {})
    gh = c.get("github", "").replace("https://", "")
    phone = c.get("phone", "")
    sign = [L["bye"], name] + ([phone] if phone else [])
    who = f" {a.contact}" if a.contact else ""

    if a.followup:
        body = [L["hi"].format(who=who), "", L["fu"].format(role=a.role, company=a.company), "", *sign]
        subj = L["fu_subject"].format(role=a.role)
        return subj, "\n".join(body)

    role_l = plain(pick(p.get("role"), a.lang))
    lines = [L["intro"].format(first=first, role_l=role_l, role=a.role, company=a.company)]

    exp = (p.get("experience") or [{}])[0]
    hl = [plain(x).rstrip(".") for x in (pick(exp.get("bullets"), a.lang) or [])][:2]
    if hl:
        lines.append(L["did"].format(co=exp.get("company", ""), a=lower_first(hl[0]),
                                     b=(";" + " " + lower_first(hl[1])) if len(hl) > 1 else ""))
    proj = (p.get("projects") or [{}])[0]
    pb = [plain(x).rstrip(".") for x in (pick(proj.get("bullets"), a.lang) or [])][:1]
    if pb:
        pname = plain(pick(proj.get("name"), a.lang))
        lines.append(L["proj"].format(p=f"«{pname}»: {lower_first(pb[0])}"))
    if a.why:
        lines.append(L["why"].format(why=a.why.rstrip("."), company=a.company))
    if a.referral or a.referral_name:
        w = L["ref_name"].format(name=a.referral_name) if a.referral_name else L["ref_anon"]
        lines.append(L["ref"].format(who=w))
    if gh:
        lines.append(L["gh"].format(gh=gh))
    avail = pick((p.get("answers") or {}).get("availability"), a.lang)
    if avail:
        lines.append(L["avail"].format(avail=avail.rstrip(".")))
    lines.append(L["ask"])

    head = [] if a.channel == "cover" else [L["hi"].format(who=who), ""]
    body = head + [" ".join(lines[:3]), "", " ".join(lines[3:]), "", *sign]
    subj = L["subject"].format(role=a.role, name=name) if a.channel == "email" else ""
    return subj, "\n".join(body)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("--company", required=True)
    ap.add_argument("--role", required=True)
    ap.add_argument("--lang", default="es", choices=list(T))
    ap.add_argument("--channel", default="linkedin", choices=["linkedin", "email", "cover"])
    ap.add_argument("--contact", default="", help="recruiter's first name for the greeting")
    ap.add_argument("--why", default="", help="one real reason this company appeals to the user")
    ap.add_argument("--referral", action="store_true", help="mention an unnamed acquaintance at the company")
    ap.add_argument("--referral-name", default="")
    ap.add_argument("--followup", action="store_true")
    a = ap.parse_args()
    p = json.loads(pathlib.Path(a.profile).read_text(encoding="utf-8"))
    subj, body = build(p, a)
    if subj:
        print(("Asunto: " if a.lang == "es" else "Subject: ") + subj + "\n")
    print(body)

if __name__ == "__main__":
    main()
