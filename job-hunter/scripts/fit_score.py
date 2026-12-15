#!/usr/bin/env python3
"""Fit score: how well does a job offer match the profile? (job-hunter skill)

  fit_score.py profile.json offer.txt            # offer text saved from the job page
  fit_score.py profile.json - < offer.txt        # or from stdin
  fit_score.py profile.json offer.txt --json     # machine-readable output
  fit_score.py profile.json offer.txt --lang en  # report language (es|en)

What it does
  1. Finds known technologies / skills in the offer (≈150 terms with aliases) and splits them
     into REQUIRED and NICE-TO-HAVE using the offer's own headings
     ("Requisitos", "Imprescindible", "Must have" vs "Valorable", "Se valorará", "Nice to have").
  2. Reads hard requirements: years of experience, university degree, English level, driving licence.
  3. Compares everything with profile.json (skills, project stacks, experience text, answers.years,
     answers.english_level, answers.university_degree, licence).
  4. Prints a 0-100 score, a verdict (✅ fits · ⚠️ stretch · ❌ discard) and:
       - matched terms,
       - "you have it but your CV doesn't show it" -> move it up in the tailored CV,
       - real gaps -> answer honestly; never add them to the CV.

It is a heuristic to rank offers and tailor the CV, not a decision. Always read the offer.
Exit code: 0 fits, 1 stretch, 2 discard.
"""
import argparse, json, pathlib, re, sys, unicodedata

# canonical name -> regex aliases (matched on accent-stripped lowercase text, word-bounded)
CATALOG = {
    # languages
    "Python": [r"python"], "Java": [r"java(?!\s*script)"], "JavaScript": [r"javascript", r"(?<!\.)\bjs\b", r"ecmascript"],
    "TypeScript": [r"typescript", r"\bts\b"], "C#": [r"c#", r"c sharp", r"csharp"], "C++": [r"c\+\+", r"cpp"],
    "C": [r"\bc\b(?![#+])"], "Go": [r"golang", r"\bgo\b(?= |,|/|\))(?<!to go)"], "Rust": [r"rust"],
    "PHP": [r"php"], "Ruby": [r"ruby"], "Kotlin": [r"kotlin"], "Swift": [r"swift"], "Dart": [r"dart"],
    "Scala": [r"scala"], "R": [r"\br\b(?= |,|/)"], "SQL": [r"\bsql\b", r"t-sql", r"pl/sql"], "Bash": [r"bash", r"shell scripting"],
    "VB.NET": [r"vb\.net", r"visual basic"], "COBOL": [r"cobol"], "ABAP": [r"abap"],
    # web / frameworks
    "React": [r"react(?!\s*native)(\.js|js)?"], "React Native": [r"react native"], "Angular": [r"angular"],
    "Vue": [r"vue(\.js|js)?"], "Next.js": [r"next\.?js"], "Node.js": [r"node(\.js|js)?"], "Express": [r"express(\.js|js)?"],
    "NestJS": [r"nest\.?js"], "Django": [r"django"], "Flask": [r"flask"], "FastAPI": [r"fastapi"],
    "Spring": [r"spring( boot)?"], ".NET": [r"\.net( core)?", r"dotnet", r"asp\.net"], "Laravel": [r"laravel"],
    "Symfony": [r"symfony"], "Flutter": [r"flutter"], "HTML/CSS": [r"html5?", r"css3?", r"sass", r"scss"],
    "Tailwind": [r"tailwind"], "jQuery": [r"jquery"], "WordPress": [r"wordpress"], "GraphQL": [r"graphql"],
    "REST APIs": [r"api ?rest", r"rest ?api", r"restful", r"\bapis?\b"], "Microservices": [r"microservic", r"microservicios"],
    "PWA": [r"\bpwa\b", r"progressive web app"], "Stripe": [r"stripe"],
    # data / AI
    "LLMs": [r"\bllms?\b", r"large language model", r"modelos? de lenguaje", r"gpt", r"openai", r"claude", r"gemini", r"ia generativa", r"generative ai", r"genai"],
    "AI agents": [r"agentes? (de )?ia", r"ai agents?", r"agentic", r"agentes? inteligentes"],
    "RAG": [r"\brag\b", r"retrieval[- ]augmented"], "LangChain": [r"langchain", r"langgraph"], "LlamaIndex": [r"llama ?index"],
    "Prompt engineering": [r"prompt engineering", r"ingenieria de prompts?"], "MCP": [r"\bmcp\b", r"model context protocol"],
    "Machine learning": [r"machine learning", r"aprendizaje automatico", r"\bml\b"], "Deep learning": [r"deep learning", r"redes neuronales", r"neural network"],
    "Computer vision": [r"computer vision", r"vision artificial", r"vision por computador", r"opencv", r"machine vision"],
    "NLP": [r"\bnlp\b", r"procesamiento del lenguaje natural", r"natural language processing"],
    "PyTorch": [r"pytorch"], "TensorFlow": [r"tensorflow", r"keras"], "scikit-learn": [r"scikit", r"sklearn"],
    "Pandas": [r"pandas"], "NumPy": [r"numpy"], "Power BI": [r"power ?bi"], "Tableau": [r"tableau"], "Looker": [r"looker"],
    "Business Intelligence": [r"business intelligence", r"inteligencia de negocio", r"inteligencia empresarial", r"\bbi\b"],
    "ETL": [r"\betl\b", r"\belt\b", r"pipelines? de datos", r"data pipelines?"], "Spark": [r"spark", r"pyspark"],
    "Airflow": [r"airflow"], "dbt": [r"\bdbt\b"], "Databricks": [r"databricks"], "Snowflake": [r"snowflake"],
    "Excel": [r"excel"], "Vector DBs": [r"vector (db|database)", r"base de datos vectorial", r"pgvector", r"pinecone", r"qdrant", r"chroma"],
    # databases
    "PostgreSQL": [r"postgres(ql)?"], "MySQL": [r"mysql", r"mariadb"], "SQL Server": [r"sql server", r"mssql"],
    "Oracle": [r"oracle"], "MongoDB": [r"mongo(db)?"], "Redis": [r"redis"], "SQLite": [r"sqlite"], "Supabase": [r"supabase"],
    "Firebase": [r"firebase"], "Elasticsearch": [r"elastic ?search"],
    # cloud / devops
    "AWS": [r"\baws\b", r"amazon web services", r"lambda", r"\bs3\b", r"\bec2\b"], "Azure": [r"azure"],
    "GCP": [r"\bgcp\b", r"google cloud"], "Docker": [r"docker", r"contenedores"], "Kubernetes": [r"kubernetes", r"\bk8s\b"],
    "Terraform": [r"terraform"], "CI/CD": [r"ci/cd", r"\bci\b", r"integracion continua", r"github actions", r"gitlab ci", r"jenkins"],
    "Git": [r"\bgit\b", r"github", r"gitlab", r"bitbucket"], "Linux": [r"linux", r"ubuntu", r"debian"],
    "Windows Server": [r"windows server", r"active directory"], "Vercel": [r"vercel"], "Nginx": [r"nginx"],
    # testing / quality
    "Testing": [r"testing", r"tests? unitarios", r"unit tests?", r"\btdd\b", r"pytest", r"jest", r"junit", r"cypress", r"playwright", r"selenium"],
    "Clean code": [r"clean code", r"solid", r"patrones de diseno", r"design patterns"],
    # security
    "Cybersecurity": [r"ciberseguridad", r"cybersecurity", r"seguridad informatica", r"infosec"],
    "Pentesting": [r"pentest", r"penetration test", r"hacking etico", r"ethical hacking"], "SIEM": [r"\bsiem\b", r"splunk", r"wazuh", r"qradar"],
    "Networking": [r"redes", r"networking", r"tcp/ip", r"\bvpn\b", r"firewall"],
    # business software
    "ERP": [r"\berp\b", r"sap\b", r"dynamics", r"odoo", r"navision"], "CRM": [r"\bcrm\b", r"salesforce", r"hubspot"],
    "Automation": [r"automatizacion", r"automation", r"\brpa\b", r"n8n", r"zapier", r"make\.com", r"power automate", r"uipath"],
    "Mobile": [r"android", r"\bios\b", r"apps? moviles", r"mobile apps?"],
    # ways of working
    "Agile/Scrum": [r"agile", r"agil", r"scrum", r"kanban"], "Jira": [r"jira", r"confluence"],
    "IT support": [r"soporte (tecnico|it|informatico)", r"helpdesk", r"help desk", r"service desk", r"microinformatica"],
}

REQ_HEAD = r"(requisitos( minimos)?|imprescindible|requerid[oa]s?|requirements?|must[- ]have|what you need|what we.?re looking for|buscamos|que necesitas|necesitamos|you have|you bring|tu perfil|perfil)"
NICE_HEAD = r"(valorable|se valorara|deseable|nice[- ]to[- ]have|a plus|bonus|plus|preferred|would be great|sera un plus|ademas valoramos|extra points)"
STOP_HEAD = r"(ofrecemos|we offer|beneficios|benefits|que ofrecemos|condiciones|salario|funciones|responsabilidades|responsibilities|what you.?ll do|tareas)"

CEFR = ["A1", "A2", "B1", "B2", "C1", "C2"]
WORDS = {"basico": "A2", "basic": "A2", "intermedio": "B1", "intermediate": "B1", "medio": "B1",
         "medio-alto": "B2", "upper": "B2", "alto": "C1", "avanzado": "C1", "advanced": "C1", "fluido": "C1",
         "fluent": "C1", "bilingue": "C2", "nativo": "C2", "native": "C2", "proficient": "C1"}
NUM = {"un": 1, "uno": 1, "una": 1, "one": 1, "dos": 2, "two": 2, "tres": 3, "three": 3, "cuatro": 4, "four": 4,
       "cinco": 5, "five": 5, "seis": 6, "six": 6}

T = {
    "es": {"score": "Encaje", "fits": "✅ Encaja", "stretch": "⚠️ Al límite", "discard": "❌ Descartar",
           "req": "Imprescindibles", "nice": "Valorables", "match": "Tienes", "hidden": "Lo tienes pero el CV no lo destaca → súbelo en el CV adaptado",
           "gap": "No lo tienes → responde con honestidad, no lo añadas al CV", "hard": "Requisitos duros",
           "years": "Experiencia pedida", "you": "tú", "degree": "Titulación universitaria", "english": "Inglés",
           "licence": "Carnet de conducir", "none": "—", "notes": "Avisos", "ok": "ok", "missing": "no consta en el perfil",
           "note": "Heurística para ordenar ofertas y adaptar el CV. Lee siempre la oferta."},
    "en": {"score": "Fit", "fits": "✅ Fits", "stretch": "⚠️ Stretch", "discard": "❌ Discard",
           "req": "Required", "nice": "Nice to have", "match": "You have", "hidden": "You have it but the CV doesn't show it → move it up in the tailored CV",
           "gap": "You don't have it → answer honestly, don't add it to the CV", "hard": "Hard requirements",
           "years": "Experience asked", "you": "you", "degree": "University degree", "english": "English",
           "licence": "Driving licence", "none": "—", "notes": "Warnings", "ok": "ok", "missing": "not in profile",
           "note": "A heuristic to rank offers and tailor the CV. Always read the offer."},
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def flatten(v):
    """All strings inside a JSON value (bilingual dicts included)."""
    if isinstance(v, str):
        return [re.sub(r"<[^>]+>", " ", v)]
    if isinstance(v, dict):
        return [s for x in v.values() for s in flatten(x)]
    if isinstance(v, list):
        return [s for x in v for s in flatten(x)]
    return [str(v)] if isinstance(v, (int, float)) and not isinstance(v, bool) else []


def compile_catalog():
    out = {}
    for name, aliases in CATALOG.items():
        pats = []
        for a in aliases:
            pre = "" if a.startswith((r"\b", "(")) or not a[0].isalnum() else r"(?<![a-z0-9])"
            post = "" if a.endswith((r"\b", ")")) or not a[-1].isalnum() else r"(?![a-z0-9])"
            pats.append(pre + a + post)
        out[name] = re.compile("|".join(pats))
    return out


RX = compile_catalog()


def terms_in(text):
    t = norm(text)
    return {name for name, rx in RX.items() if rx.search(t)}


def split_sections(offer):
    """Return (required_text, nice_text, all_text). Lines are assigned to the last heading seen."""
    req, nice, mode = [], [], None
    for line in offer.splitlines():
        n = norm(line).strip(" :-*•·#\t")
        if not n:
            continue
        heading = len(n) < 60
        if heading and re.search(NICE_HEAD, n):
            mode = "nice"
        elif heading and re.search(STOP_HEAD, n) and not re.search(REQ_HEAD, n):
            mode = None
        elif heading and re.search(REQ_HEAD, n) and not terms_in(n):
            mode = "req"
        elif re.search(NICE_HEAD, n):                      # inline: "... Valorable Docker y AWS."
            m = re.search(NICE_HEAD, n)
            head, tail = n[:m.start()], n[m.start():]
            end = re.search(r"[.;\n]", tail)
            nice.append(tail[:end.start()] if end else tail)
            rest = head + (tail[end.start():] if end else "")
            (req if mode != "nice" else nice).append(rest)
        elif mode == "req" or re.search(r"(imprescindible|required|must|obligatori|minimo)", n):
            req.append(n)
        elif mode == "nice":
            nice.append(n)
    return "\n".join(req), "\n".join(nice), offer


def hard_requirements(offer):
    t = norm(offer)
    out = {}
    yrs = []
    for m in re.finditer(r"(\d{1,2}|un|uno|una|one|dos|two|tres|three|cuatro|four|cinco|five|seis|six)\s*\+?\s*(?:-|a|to)?\s*\d{0,2}\s*\+?\s*(anos|ano|years?|yrs)", t):
        ctx = t[max(0, m.start() - 40): m.end() + 60]
        if re.search(r"(experiencia|experience|exp\.|trabajando|working|desarroll|programando)", ctx) and not re.search(r"(empresa con|fundad|founded|historia|trayectoria de la)", ctx):
            v = m.group(1)
            yrs.append(int(v) if v.isdigit() else NUM.get(v, 0))
    if yrs:
        out["years"] = min(y for y in yrs if y > 0) if any(y > 0 for y in yrs) else 0
    if re.search(r"(grado|licenciatura|ingenieria (informatica|de telecom|superior)|titulacion universitaria|degree in|bachelor|university degree|master)", t):
        ctx = re.search(r".{0,80}(grado|licenciatura|ingenieria|titulacion universitaria|degree|bachelor|master).{0,80}", t).group(0)
        out["degree"] = "nice" if re.search(r"(valorable|deseable|preferred|plus|o similar|or equivalent|fp|ciclo|cfgs|dam|daw|or similar|o equivalente)", ctx) else "required"
        out["degree_accepts_vet"] = bool(re.search(r"(fp|ciclo formativo|cfgs|\bdam\b|\bdaw\b|\basir\b|grado superior)", t))
    m = re.search(r"(ingles|english)[^.\n]{0,60}", t)
    if m:
        seg = m.group(0)
        lvl = re.search(r"\b([abc][12])\b", seg)
        level = lvl.group(1).upper() if lvl else next((WORDS[w] for w in sorted(WORDS, key=len, reverse=True) if w in seg), None)
        pre = t[max(0, m.start() - 40): m.start()]
        lvl2 = re.search(r"\b([abc][12])\b", pre)
        level = level or (lvl2.group(1).upper() if lvl2 else None)
        out["english"] = level or "B1"
        out["english_nice"] = bool(re.search(r"(valorable|deseable|plus|nice)", seg + pre))
    if re.search(r"(carne?t de conducir|permiso de conducir|driving licen[cs]e|vehiculo propio)", t):
        out["licence"] = True
    return out


def profile_terms(p):
    """(cv_terms, all_terms, years_by_term)"""
    skills_txt = " ".join(flatten(p.get("skills", [])))
    proj_stack = " ".join(flatten([x.get("stack", "") for x in p.get("projects", [])]))
    cv_txt = " ".join(flatten({k: p.get(k) for k in ("role", "about", "experience", "projects", "skills", "education", "badge")}))
    years = {}
    for k, v in (p.get("answers", {}).get("years") or {}).items():
        for name in terms_in(k) or {k}:
            years[name] = max(years.get(name, 0), v or 0)
    extra = " ".join(flatten(p.get("extra_skills", []))) + " " + " ".join(k for k, v in years.items() if v)
    cv_terms = terms_in(skills_txt + " " + proj_stack)
    all_terms = cv_terms | terms_in(cv_txt) | terms_in(extra) | {k for k, v in years.items() if v and k in CATALOG}
    return cv_terms, all_terms, years


def score(profile, offer):
    req_txt, nice_txt, all_txt = split_sections(offer)
    found = terms_in(all_txt)
    req = terms_in(req_txt)
    nice = terms_in(nice_txt) - req
    if not req and not nice:          # no headings: treat everything as required-ish
        req = found
    rest = found - req - nice         # mentioned elsewhere (description): weight as nice
    nice |= rest
    # "REST APIs" and "Git" are too generic to sink a score
    soft = {"REST APIs", "Git", "Excel", "Agile/Scrum", "Clean code", "Testing"}

    cv_terms, have, years = profile_terms(profile)
    ans = profile.get("answers", {})
    res = {"required": {}, "nice": {}}
    for bucket, terms in (("required", req), ("nice", nice)):
        for t in sorted(terms):
            res[bucket][t] = "match" if t in cv_terms else "hidden" if t in have else "gap"

    def pts(bucket, w):
        got = tot = 0
        for t, st in res[bucket].items():
            ww = w * (0.5 if t in soft else 1)
            tot += ww
            got += ww if st in ("match", "hidden") else 0
        return got, tot

    g1, t1 = pts("required", 3)
    g2, t2 = pts("nice", 1)
    base = 100 * (g1 + g2) / (t1 + t2) if (t1 + t2) else 60

    hard = hard_requirements(offer)
    notes, penalty, blocker = [], 0, False
    my_years = max([v for v in (ans.get("years") or {}).values() if isinstance(v, (int, float))] or [0])
    if "years" in hard:
        gap = hard["years"] - my_years
        hard["years_you"] = my_years
        if gap >= 3:
            penalty += 35; blocker = True
        elif gap == 2:
            penalty += 20; notes.append("years")
        elif gap == 1:
            penalty += 8
    if hard.get("degree") == "required" and not ans.get("university_degree"):
        if hard.get("degree_accepts_vet"):
            penalty += 3
        else:
            penalty += 15
            notes.append("degree")
    if "english" in hard:
        mine = str(ans.get("english_level", "")).upper()[:2]
        want = hard["english"]
        if mine in CEFR and want in CEFR and CEFR.index(mine) < CEFR.index(want) and not hard.get("english_nice"):
            d = CEFR.index(want) - CEFR.index(mine)
            penalty += 12 * d
            blocker = blocker or d >= 2
    if hard.get("licence") and not profile.get("licence"):
        penalty += 10
    req_gaps = [t for t, s in res["required"].items() if s == "gap" and t not in soft]
    if len(req_gaps) >= 3 and len(req_gaps) > len(res["required"]) / 2:
        blocker = True

    final = max(0, min(100, round(base - penalty)))
    verdict = "discard" if blocker or final < 40 else "fits" if final >= 65 and len(req_gaps) <= 1 and "years" not in notes else "stretch"
    return {"score": final, "verdict": verdict, "terms": res, "hard": hard, "required_gaps": req_gaps}


def report(r, lang):
    L = T[lang]
    out = [f"{L['score']}: {r['score']}/100 · {L[r['verdict']]}", ""]
    for bucket, title in (("required", L["req"]), ("nice", L["nice"])):
        terms = r["terms"][bucket]
        if not terms:
            continue
        out.append(f"{title}:")
        for st, label in (("match", L["match"]), ("hidden", L["hidden"]), ("gap", L["gap"])):
            items = [t for t, s in terms.items() if s == st]
            if items:
                out.append(f"  - {label}: {', '.join(items)}")
        out.append("")
    h = r["hard"]
    if h:
        out.append(f"{L['hard']}:")
        if "years" in h:
            out.append(f"  - {L['years']}: {h['years']} · {L['you']}: {h['years_you']}")
        if "degree" in h:
            out.append(f"  - {L['degree']}: {h['degree']}" + (" (FP/CFGS ok)" if h.get("degree_accepts_vet") else ""))
        if "english" in h:
            out.append(f"  - {L['english']}: {h['english']}" + (" (nice)" if h.get("english_nice") else ""))
        if h.get("licence"):
            out.append(f"  - {L['licence']}")
        out.append("")
    out.append(L["note"])
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("offer", help="text file with the offer, or - for stdin")
    ap.add_argument("--lang", default="es", choices=list(T))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    profile = json.loads(pathlib.Path(a.profile).read_text(encoding="utf-8"))
    offer = sys.stdin.read() if a.offer == "-" else pathlib.Path(a.offer).read_text(encoding="utf-8")
    r = score(profile, offer)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else report(r, a.lang))
    sys.exit({"fits": 0, "stretch": 1, "discard": 2}[r["verdict"]])


if __name__ == "__main__":
    main()
