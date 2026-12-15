#!/usr/bin/env python3
"""GitHub profile README generator (job-hunter skill).

  github_readme.py profile.json                       # prints README.md for the <user>/<user> repo
  github_readme.py profile.json --lang en --out README.md
  github_readme.py profile.json --repos repos.json    # featured repos (see below)

repos.json (optional) — the repos to feature, in order; fill it from the user's real repos:
  [{"name": "finanzas", "url": "https://github.com/u/finanzas", "desc": {"es": "...", "en": "..."},
    "stack": "React · Supabase", "demo": "https://..."}]
Without --repos, the profile's projects that have a "url" are used.

Only real data from profile.json is used. No stats widgets, visitor counters or third-party
images by default (they break, slow the page down and look noisy); add them only if asked.
"""
import argparse, json, pathlib, re

L = {
    "es": {"hi": "Hola, soy", "now": "Ahora mismo", "stack": "Stack", "featured": "Proyectos destacados",
           "contact": "Contacto", "open": "Abierto a oportunidades", "demo": "demo", "studying": "Estudiando"},
    "en": {"hi": "Hi, I'm", "now": "Right now", "stack": "Stack", "featured": "Featured projects",
           "contact": "Contact", "open": "Open to opportunities", "demo": "demo", "studying": "Studying"},
}


def pick(v, lang):
    if isinstance(v, dict) and set(v) & {"es", "en"}:
        return v.get(lang) or v.get("es") or v.get("en") or ""
    return v or ""


def md(s):
    """<b>x</b> -> **x**, drop other tags."""
    s = re.sub(r"</?b>", "**", str(s))
    return re.sub(r"<[^>]+>", "", s)


def first_name(name):
    return (name or "").split()[0] if name else ""


def build(p, lang, repos):
    t = L[lang]
    c = p.get("contact", {})
    out = [f"# {t['hi']} {first_name(p.get('name'))} 👋", ""]
    role = pick(p.get("role"), lang)
    if role:
        out += [f"**{md(role)}**" + (f" · {c['location']}" if c.get("location") else ""), ""]
    about = pick(p.get("about"), lang)
    if about:
        out += [md(about), ""]

    now = []
    badge = pick(p.get("badge"), lang)
    if badge:
        now.append(f"- 📚 {md(badge)}")
    exp = (p.get("experience") or [None])[0]
    if exp and exp.get("current"):   # only a job the user still has
        now.append(f"- 💼 {md(pick(exp.get('title'), lang))} — {exp.get('company', '')} ({md(pick(exp.get('dates'), lang))})")
    if p.get("open_to_work", True):
        now.append(f"- 🔎 {t['open']}")
    if now:
        out += [f"## {t['now']}", "", *now, ""]

    if p.get("skills"):
        out += [f"## {t['stack']}", ""]
        for g in p["skills"]:
            out.append(f"- **{md(pick(g.get('group'), lang))}:** {', '.join(g.get('items', []))}")
        out.append("")

    if not repos:
        repos = [{"name": pick(x.get("name"), lang), "url": x.get("url"), "desc": x.get("bullets"),
                  "stack": x.get("stack"), "demo": x.get("demo")} for x in p.get("projects", []) if x.get("url")]
    if repos:
        out += [f"## {t['featured']}", "", "| | |", "|---|---|"]
        for r in repos:
            desc = pick(r.get("desc"), lang)
            if isinstance(desc, list):
                desc = desc[0] if desc else ""
            name = f"[**{r['name']}**]({r['url']})" if r.get("url") else f"**{r['name']}**"
            extra = f" · [{t['demo']}]({r['demo']})" if r.get("demo") else ""
            stack = f"<br><sub>{r['stack']}</sub>" if r.get("stack") else ""
            out.append(f"| {name}{extra} | {md(desc)}{stack} |")
        out.append("")

    links = []
    if c.get("linkedin"):
        links.append(f"[LinkedIn]({c['linkedin']})")
    if c.get("website"):
        links.append(f"[Web]({c['website']})")
    if c.get("email"):
        links.append(f"[{c['email']}](mailto:{c['email']})")
    if links:
        out += [f"## {t['contact']}", "", " · ".join(links), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("--lang", default="es", choices=list(L))
    ap.add_argument("--repos")
    ap.add_argument("--out")
    a = ap.parse_args()
    p = json.loads(pathlib.Path(a.profile).read_text(encoding="utf-8"))
    repos = json.loads(pathlib.Path(a.repos).read_text(encoding="utf-8")) if a.repos else []
    text = build(p, a.lang, repos)
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
