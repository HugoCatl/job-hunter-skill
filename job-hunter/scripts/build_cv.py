#!/usr/bin/env python3
"""Build a one-page A4 CV (HTML + PDF) from a JSON profile.

Usage:
  python3 build_cv.py profile.json --style editorial --lang es --out out/
  python3 build_cv.py profile.json --style all --lang en --out out/ --name Alex_Garcia_CV_EN

Styles: classic | modern | editorial | all
PDF is rendered with headless Chrome/Chromium (links stay clickable).
Text values may contain <b>bold</b>; everything else is HTML-escaped.
"""
import argparse, base64, html, json, mimetypes, pathlib, re, shutil, subprocess, sys, unicodedata

LABELS = {
    "es": dict(about="Sobre mí", experience="Experiencia", projects="Proyectos", skills="Habilidades",
               education="Formación", languages="Idiomas", other="Otros", contact="Contacto",
               kicker="Currículum", licence="Permiso de conducir"),
    "en": dict(about="About", experience="Experience", projects="Projects", skills="Skills",
               education="Education", languages="Languages", other="Other", contact="Contact",
               kicker="Résumé", licence="Driving licence"),
}


# ---------------------------------------------------------------- helpers
def esc(s):
    """Escape HTML but keep <b>…</b>."""
    s = html.escape(str(s or ""))
    return s.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def pick(v, lang):
    """Allow either "text" or {"es": "...", "en": "..."}."""
    if isinstance(v, dict) and ("es" in v or "en" in v):
        return v.get(lang) or v.get("es") or v.get("en") or ""
    if isinstance(v, list):
        return [pick(x, lang) for x in v]
    return v


def photo_uri(path, base):
    if not path:
        return ""
    p = (base / path) if not pathlib.Path(path).is_absolute() else pathlib.Path(path)
    if not p.exists():
        print(f"warning: photo not found: {p}", file=sys.stderr)
        return ""
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def short_url(u):
    return re.sub(r"^https?://(www\.)?", "", u or "").rstrip("/")


def links(d):
    out = []
    c = d["contact"]
    if c.get("phone"):
        out.append(("", esc(c["phone"])))
    if c.get("email"):
        out.append((f"mailto:{c['email']}", esc(c["email"])))
    if c.get("location"):
        out.append(("", esc(c["location"])))
    for k in ("linkedin", "github", "website"):
        if c.get(k):
            out.append((c[k], esc(short_url(c[k]))))
    return out


def link_html(items, sep=""):
    parts = []
    for href, text in items:
        parts.append(f'<a href="{html.escape(href)}">{text}</a>' if href else f"<span>{text}</span>")
    return sep.join(parts)


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul>" if items else ""


def jobs_html(d, L):
    out = []
    for j in d.get("experience", []):
        title = f"{esc(j['title'])} · {esc(j['company'])}"
        sub = f'<div class="sub">{esc(j["sub"])}</div>' if j.get("sub") else ""
        out.append(f'<div class="item"><div class="ih"><b>{title}</b><span class="date">{esc(j.get("dates", ""))}</span></div>'
                   f'{sub}{ul(j.get("bullets", []))}</div>')
    return "".join(out)


def proj_html(d, L):
    out = []
    for p in d.get("projects", []):
        stack = f'<div class="stack">{esc(p["stack"])}</div>' if p.get("stack") else ""
        out.append(f'<div class="item"><div class="ih"><b>{esc(p["name"])}</b><span class="date">{esc(p.get("tag", ""))}</span></div>'
                   f'{stack}{ul(p.get("bullets", []))}</div>')
    return "".join(out)


def edu_html(d):
    return "".join(f'<div class="item"><div class="ih"><b>{esc(e["title"])}</b><span class="date">{esc(e.get("dates",""))}</span></div>'
                   f'<div class="sub">{esc(e.get("detail",""))}</div></div>' for e in d.get("education", []))


def skills_html(d):
    out = []
    for g in d.get("skills", []):
        tags = "".join(f'<span class="{"hl" if g.get("highlight") else ""}">{esc(x)}</span>' for x in g["items"])
        out.append(f'<div class="lbl">{esc(g["group"])}</div><div class="tags">{tags}</div>')
    return "".join(out)


def langs_html(d):
    return "".join(f"<p>{esc(x)}</p>" for x in d.get("languages", []))


BASE_CSS = """@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}a{color:inherit;text-decoration:none}
body{font-family:'Inter','Helvetica Neue',Arial,sans-serif;color:#1f2933;font-size:8.8pt;line-height:1.36;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ih{display:flex;justify-content:space-between;align-items:baseline;gap:3mm}
.tags{display:flex;flex-wrap:wrap;gap:1.2mm;margin-bottom:1mm}.tags span{border-radius:1mm;padding:.5mm 1.7mm;font-size:7.6pt}
ul{padding-left:3.8mm}li{margin-bottom:.6mm}
.photo img{width:100%;height:100%;object-fit:cover}"""


# ---------------------------------------------------------------- templates
def classic(d, L, photo):
    badge = f'<div class="badge">{esc(d["badge"])}</div>' if d.get("badge") else ""
    ph = f'<div class="photo"><img src="{photo}"></div>' if photo else ""
    contact = "".join(f"<p>{link_html([x])}</p>" for x in links(d))
    other = f'<h3>{L["licence"]}</h3><p>{esc(d["licence"])}</p>' if d.get("licence") else ""
    return f"""<!DOCTYPE html><html lang="{d['_lang']}"><head><meta charset="utf-8"><style>{BASE_CSS}
.page{{width:210mm;height:297mm;display:flex}}
aside{{width:66mm;background:#0f2a3d;color:#dbe6ee;padding:13mm 7mm 10mm 8mm}}
main{{flex:1;padding:11mm 11mm 7mm 10mm}}
.photo{{width:38mm;height:38mm;border-radius:50%;overflow:hidden;margin:0 auto 6mm;border:2.2mm solid #1d4b6b}}
aside h3{{font-size:8.2pt;letter-spacing:.14em;text-transform:uppercase;color:#5fd4c4;margin:5mm 0 2mm}}
aside p{{font-size:8.4pt;margin-bottom:1.1mm;word-break:break-word}}
.lbl{{color:#8fa9bb;font-size:7.2pt;text-transform:uppercase;letter-spacing:.06em;margin:1.6mm 0 .5mm}}
aside .tags span{{background:#17384f;color:#e8f0f5}}aside .tags span.hl{{background:#1f5c63}}
h1{{font-size:25pt;font-weight:800;letter-spacing:-.02em;color:#0f2a3d;line-height:1.05}}
.role{{font-size:10pt;color:#128a7d;font-weight:600;margin-top:1.5mm}}
.badge{{display:inline-block;margin-top:2.5mm;font-size:7.8pt;background:#e6f6f3;color:#0d6b61;padding:.7mm 2.2mm;border-radius:1mm;font-weight:600}}
h2{{font-size:9pt;letter-spacing:.14em;text-transform:uppercase;color:#0f2a3d;font-weight:800;margin:4.2mm 0 2mm;padding-bottom:1mm;border-bottom:.5mm solid #5fd4c4}}
.item{{margin-bottom:2.3mm}}.ih b{{font-size:9.5pt;color:#0f2a3d}}.date{{font-size:7.9pt;color:#128a7d;font-weight:600;white-space:nowrap}}
.sub{{font-size:8pt;color:#64748b;margin:.3mm 0 1.1mm}}.stack{{font-size:7.9pt;color:#128a7d;font-weight:600;margin:.3mm 0 1mm}}
li::marker{{color:#5fd4c4}}
</style></head><body><div class="page"><aside>{ph}
<h3>{L['contact']}</h3>{contact}<h3>{L['skills']}</h3>{skills_html(d)}
<h3>{L['languages']}</h3>{langs_html(d)}{other}</aside>
<main><h1>{esc(d['name'])}</h1><div class="role">{esc(d['role'])}</div>{badge}
<h2>{L['about']}</h2><p>{esc(d['about'])}</p><h2>{L['experience']}</h2>{jobs_html(d,L)}
<h2>{L['projects']}</h2>{proj_html(d,L)}<h2>{L['education']}</h2>{edu_html(d)}</main></div></body></html>"""


def modern(d, L, photo):
    badge = f'<div class="badge">● {esc(d["badge"])}</div>' if d.get("badge") else ""
    ph = f'<div class="photo"><img src="{photo}"></div>' if photo else ""
    contact = "".join(f"<span>{link_html([x])}</span>" for x in links(d))
    other = f'<h2>{L["other"]}</h2><p>{L["licence"]} {esc(d["licence"])}</p>' if d.get("licence") else ""
    return f"""<!DOCTYPE html><html lang="{d['_lang']}"><head><meta charset="utf-8"><style>{BASE_CSS}
body{{color:#1e1b2e}}.page{{width:210mm;height:297mm;position:relative;overflow:hidden}}
header{{background:linear-gradient(120deg,#2b1a6b 0%,#5b3df5 55%,#a855f7 100%);color:#fff;padding:11mm 13mm 9mm;display:flex;gap:8mm;align-items:center;position:relative}}
header:after{{content:"";position:absolute;right:-20mm;top:-25mm;width:80mm;height:80mm;border-radius:50%;background:rgba(255,255,255,.08)}}
.photo{{width:34mm;height:34mm;border-radius:50%;overflow:hidden;border:1.2mm solid rgba(255,255,255,.85);flex:none}}
h1{{font-size:27pt;font-weight:800;letter-spacing:-.02em;line-height:1}}.role{{font-size:10.5pt;opacity:.92;margin-top:2mm}}
.contact{{display:flex;flex-wrap:wrap;gap:1.2mm 3mm;margin-top:3.5mm;font-size:7.9pt;position:relative;z-index:1}}
.contact span{{background:rgba(255,255,255,.14);padding:.6mm 2.2mm;border-radius:5mm}}
.badge{{display:inline-block;margin-top:2.5mm;font-size:7.8pt;background:#fbbf24;color:#2b1a6b;padding:.6mm 2.4mm;border-radius:5mm;font-weight:700}}
.body{{display:flex;gap:8mm;padding:6mm 13mm 0}}.main{{flex:1}}.side{{width:55mm}}
h2{{font-size:10pt;font-weight:800;color:#2b1a6b;margin:3.5mm 0 2.2mm;display:flex;align-items:center;gap:2mm}}
h2:before{{content:"";width:5mm;height:1.3mm;border-radius:1mm;background:linear-gradient(90deg,#5b3df5,#a855f7)}}
.tl{{border-left:.4mm solid #e4dcff;padding-left:4mm;margin-left:1mm}}.item{{position:relative;margin-bottom:2.6mm}}
.tl .item:before{{content:"";position:absolute;left:-5.35mm;top:1mm;width:2.4mm;height:2.4mm;border-radius:50%;background:#fff;border:.6mm solid #5b3df5}}
.ih b{{font-size:9.5pt}}.date{{font-size:7.7pt;color:#5b3df5;font-weight:700;white-space:nowrap}}
.sub{{font-size:7.9pt;color:#6b6880;margin:.3mm 0 1mm}}.stack{{font-size:7.7pt;color:#7c3aed;font-weight:600;margin:.3mm 0 1mm}}
li::marker{{color:#a855f7}}
.side .lbl{{font-size:7.2pt;text-transform:uppercase;letter-spacing:.08em;color:#8b86a3;margin:1.8mm 0 .7mm;font-weight:600}}
.side .tags span{{background:#f1edff;color:#3b2a8f}}.side .tags span.hl{{background:linear-gradient(90deg,#5b3df5,#a855f7);color:#fff}}
.side p{{margin-bottom:.9mm}}.card{{background:#faf8ff;border:.3mm solid #ece6ff;border-radius:2mm;padding:3mm 3.5mm}}
.card .ih{{display:block}}.card .ih b{{font-size:8.6pt;display:block}}.card .date{{display:block;margin-top:.4mm}}.card .item{{margin-bottom:2mm}}
</style></head><body><div class="page">
<header>{ph}<div><h1>{esc(d['name'])}</h1><div class="role">{esc(d['role'])}</div>
<div class="contact">{contact}</div>{badge}</div></header>
<div class="body"><div class="main"><h2>{L['about']}</h2><p>{esc(d['about'])}</p>
<h2>{L['experience']}</h2><div class="tl">{jobs_html(d,L)}</div><h2>{L['projects']}</h2><div class="tl">{proj_html(d,L)}</div></div>
<div class="side"><h2>{L['skills']}</h2>{skills_html(d)}<h2>{L['education']}</h2><div class="card">{edu_html(d)}</div>
<h2>{L['languages']}</h2>{langs_html(d)}{other}</div></div></div></body></html>"""


def editorial(d, L, photo):
    ph = f'<div class="photo"><img src="{photo}"></div>' if photo else ""
    first, _, last = d["name"].rpartition(" ") if " " in d["name"] else (d["name"], "", "")
    name_html = f"{esc(first)}<br><em>{esc(last)}.</em>" if last else f"<em>{esc(first)}.</em>"
    badge = f'<div class="badge">{esc(d["badge"])}</div>' if d.get("badge") else ""
    bar = link_html(links(d))
    other = f'<p class="muted">{L["licence"]} {esc(d["licence"])}</p>' if d.get("licence") else ""
    year = esc(d.get("year", ""))
    return f"""<!DOCTYPE html><html lang="{d['_lang']}"><head><meta charset="utf-8"><style>{BASE_CSS}
body{{background:#fbf7f1;color:#22201c}}.page{{width:210mm;height:297mm;padding:10mm 13mm 6mm}}
.top{{display:flex;justify-content:space-between;align-items:flex-start;gap:8mm}}
.kicker{{font-size:8pt;letter-spacing:.25em;text-transform:uppercase;color:#e8553f;font-weight:700}}
h1{{font-family:Georgia,'DejaVu Serif',serif;font-size:32pt;font-weight:700;letter-spacing:-.02em;line-height:1;margin-top:2mm;color:#1b1916}}
h1 em{{font-style:normal;color:#e8553f}}.role{{font-size:10.5pt;margin-top:2.5mm;color:#4a453d}}
.badge{{display:inline-block;margin-top:2.5mm;font-size:7.8pt;padding:.5mm 2.2mm;color:#fff;background:#1b1916;border-radius:1mm}}
.photo{{width:36mm;height:36mm;border-radius:6mm;overflow:hidden;flex:none;transform:rotate(3deg);box-shadow:-2.5mm 2.5mm 0 #e8553f}}
.bar{{display:flex;flex-wrap:wrap;gap:2mm 5mm;margin:4mm 0 1mm;padding:2mm 0;border-top:.4mm solid #1b1916;border-bottom:.4mm solid #1b1916;font-size:8.1pt;font-weight:500}}
.bar a{{border-bottom:.3mm solid #e8553f}}
.grid{{display:grid;grid-template-columns:1fr 54mm;gap:9mm;margin-top:3mm}}
h2{{font-family:Georgia,'DejaVu Serif',serif;font-size:12.5pt;font-weight:700;margin:3mm 0 1.8mm;color:#1b1916}}h2 span{{color:#e8553f}}
.item{{margin-bottom:2.2mm}}.ih b{{font-size:9.5pt}}.date{{font-size:7.7pt;color:#e8553f;font-weight:700;white-space:nowrap}}
.sub{{font-size:7.9pt;color:#7a7266;margin:.3mm 0 1mm}}.stack{{font-size:7.7pt;color:#b8432f;font-weight:600;margin:.3mm 0 1mm}}
li::marker{{color:#e8553f}}.side{{border-left:.3mm solid #d9cfc1;padding-left:5mm}}
.side .lbl{{font-size:7.2pt;text-transform:uppercase;letter-spacing:.1em;color:#8a8174;margin:1.8mm 0 .7mm;font-weight:700}}
.side .tags span{{background:#fff;border:.3mm solid #d9cfc1;color:#3a352e}}.side .tags span.hl{{background:#e8553f;border-color:#e8553f;color:#fff}}
.side .item .ih{{display:block}}.side .ih b{{font-size:8.6pt;display:block}}.side .date{{display:block;margin-top:.3mm}}
.side p{{margin-bottom:.8mm}}.about{{font-size:9pt;line-height:1.4;color:#3a352e}}.muted{{margin-top:2mm;color:#7a7266}}
</style></head><body><div class="page">
<div class="top"><div><div class="kicker">{L['kicker']}{' · ' + year if year else ''}</div><h1>{name_html}</h1>
<div class="role">{esc(d['role'])}</div>{badge}</div>{ph}</div>
<div class="bar">{bar}</div>
<div class="grid"><div><h2>{L['about']}<span>.</span></h2><p class="about">{esc(d['about'])}</p>
<h2>{L['experience']}<span>.</span></h2>{jobs_html(d,L)}<h2>{L['projects']}<span>.</span></h2>{proj_html(d,L)}</div>
<div class="side"><h2>{L['skills']}<span>.</span></h2>{skills_html(d)}<h2>{L['education']}<span>.</span></h2>{edu_html(d)}
<h2>{L['languages']}<span>.</span></h2>{langs_html(d)}{other}</div></div></div></body></html>"""


TEMPLATES = {"classic": classic, "modern": modern, "editorial": editorial}


# ---------------------------------------------------------------- rendering
def find_chrome():
    for b in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(b)
        if p:
            return p
    for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe"):
        if pathlib.Path(p).exists():
            return p
    return None


def render_pdf(html_path, pdf_path):
    chrome = find_chrome()
    if not chrome:
        print("warning: Chrome/Chromium not found; only HTML written", file=sys.stderr)
        return None
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
                   capture_output=True, timeout=120)
    return pdf_path if pdf_path.exists() else None


def page_count(pdf):
    try:
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
        m = re.search(r"Pages:\s+(\d+)", out)
        return int(m.group(1)) if m else None
    except FileNotFoundError:
        return None


def localise(data, lang):
    d = {}
    for k, v in data.items():
        if k in ("experience", "projects", "education", "skills"):
            d[k] = [{kk: pick(vv, lang) for kk, vv in item.items()} for item in v]
        else:
            d[k] = pick(v, lang)
    d["_lang"] = lang
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("--style", default="editorial", choices=[*TEMPLATES, "all"])
    ap.add_argument("--lang", default="es", choices=list(LABELS))
    ap.add_argument("--out", default="out")
    ap.add_argument("--name", help="file name without extension (default: <Name>_CV_<style>)")
    a = ap.parse_args()

    prof_path = pathlib.Path(a.profile)
    raw = json.loads(prof_path.read_text(encoding="utf-8"))
    d = localise(raw, a.lang)
    L = LABELS[a.lang]
    photo = photo_uri(raw.get("photo"), prof_path.parent)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    ascii_name = unicodedata.normalize("NFKD", d["name"]).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9\- ]", "", ascii_name).strip().replace(" ", "_") + "_CV"

    styles = list(TEMPLATES) if a.style == "all" else [a.style]
    for st in styles:
        fname = (a.name if a.name and len(styles) == 1 else (f"{a.name}_{st}" if a.name else f"{base}_{st}"))
        h = out / f"{fname}.html"
        h.write_text(TEMPLATES[st](d, L, photo), encoding="utf-8")
        pdf = render_pdf(h, out / f"{fname}.pdf")
        n = page_count(pdf) if pdf else None
        warn = "  ⚠️ more than 1 page: shorten bullets or skills" if n and n > 1 else ""
        print(f"{st:10s} → {pdf or h}" + (f"  ({n} page{'s' if n != 1 else ''})" if n else "") + warn)


if __name__ == "__main__":
    main()
