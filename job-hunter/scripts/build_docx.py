#!/usr/bin/env python3
"""Word (.docx) CV from profile.json (job-hunter skill) — for portals or recruiters that ask for Word.

  build_docx.py profile.json                       # out/<Name>_CV.docx (Spanish)
  build_docx.py profile.json --lang en --pdf       # also converts to PDF with LibreOffice
  build_docx.py profile.json --name Alex_CV_EN --out out/

Needs python-docx (pip install python-docx). --pdf needs LibreOffice (soffice) on PATH.
Same content rules as build_cv.py: bilingual fields {"es","en"}, <b>bold</b> allowed.
Fonts: Calibri body + Georgia headings (present on Windows/Office, safe for ATS parsers).
Links (LinkedIn, GitHub, web, email) are real clickable hyperlinks.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys, unicodedata

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    import docx.opc.constants as C
except ImportError:
    sys.exit("python-docx not found: pip install python-docx")

ACCENT = RGBColor(0xC2, 0x41, 0x0C)
GREY = RGBColor(0x55, 0x55, 0x55)
LABELS = {
    "es": {"about": "Sobre mí", "exp": "Experiencia", "proj": "Proyectos", "skills": "Habilidades",
           "edu": "Formación", "lang": "Idiomas", "lic": "Carné de conducir"},
    "en": {"about": "About me", "exp": "Experience", "proj": "Projects", "skills": "Skills",
           "edu": "Education", "lang": "Languages", "lic": "Driving licence"},
}


def pick(v, lang):
    if isinstance(v, dict) and set(v) & {"es", "en"}:
        return v.get(lang) or v.get("es") or v.get("en") or ""
    return v if v is not None else ""


def spacing(p, before=0, after=2, line=1.08):
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line


def rich(p, text, size=10, color=None, base_bold=False):
    """Add text with <b>…</b> support."""
    for i, part in enumerate(re.split(r"</?b>", str(text))):
        if not part:
            continue
        r = p.add_run(re.sub(r"<[^>]+>", "", part))
        r.bold = base_bold or (i % 2 == 1)
        r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    return p


def hyperlink(p, url, text, size=9.5):
    rid = p.part.relate_to(url, C.RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    for tag, val in (("w:color", "C2410C"), ("w:u", "single"), ("w:sz", str(int(size * 2)))):
        e = OxmlElement(tag)
        e.set(qn("w:val"), val)
        rpr.append(e)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    p._p.append(h)


def bottom_border(p):
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    e = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "C2410C")):
        e.set(qn(k), v)
    b.append(e)
    pPr.append(b)


def heading(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name, r.font.size, r.bold = "Georgia", Pt(12.5), True
    r.font.color.rgb = ACCENT
    spacing(p, before=8, after=3)
    p.paragraph_format.keep_with_next = True
    bottom_border(p)


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    rich(p, text, 10)
    spacing(p, after=1)


def entry(doc, title, right, sub, lang):
    p = doc.add_paragraph()
    p.paragraph_format.tab_stops.add_tab_stop(Cm(17.4), alignment=2)  # right
    rich(p, title, 10.5, base_bold=True)
    if right:
        r = p.add_run("\t" + right)
        r.font.size, r.font.color.rgb = Pt(9.5), GREY
    spacing(p, before=4, after=0)
    p.paragraph_format.keep_with_next = True
    if sub:
        q = doc.add_paragraph()
        rich(q, sub, 9.5, GREY)
        spacing(q, after=1)
        q.paragraph_format.keep_with_next = True


def ascii_name(s):
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"[^A-Za-z0-9_-]+", "_", "".join(c for c in s if not unicodedata.combining(c))).strip("_")


def build(d, lang, base):
    L = LABELS[lang]
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(1.8))
    sec.top_margin = sec.bottom_margin = Cm(1.5)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")

    # header: optional photo on the right via a 2-cell borderless table
    photo = d.get("photo")
    ph_path = (base / photo) if photo else None
    if ph_path and ph_path.exists():
        t = doc.add_table(rows=1, cols=2)
        t.autofit = False
        left, right = t.rows[0].cells
        left.width, right.width = Cm(14.3), Cm(3.1)
        right.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        right.paragraphs[0].add_run().add_picture(str(ph_path), width=Cm(2.9))
        holder = left
    else:
        holder = doc
    p = holder.paragraphs[0] if holder is not doc else doc.add_paragraph()
    r = p.add_run(d.get("name", ""))
    r.font.name, r.font.size, r.bold = "Georgia", Pt(24), True
    spacing(p, after=0)
    p2 = holder.add_paragraph()
    rich(p2, pick(d.get("role"), lang), 11.5, ACCENT, base_bold=True)
    spacing(p2, after=2)
    c = d.get("contact", {})
    p3 = holder.add_paragraph()
    plain = [x for x in (c.get("phone"), c.get("location")) if x]
    r = p3.add_run("  ·  ".join(plain) + ("  ·  " if plain else ""))
    r.font.size = Pt(9.5)
    links = []
    if c.get("email"):
        links.append(("mailto:" + c["email"], c["email"]))
    for k in ("linkedin", "github", "website"):
        if c.get(k):
            links.append((c[k], re.sub(r"^https?://(www\.)?", "", c[k]).rstrip("/")))
    for i, (u, txt) in enumerate(links):
        if i:
            r = p3.add_run("  ·  ")
            r.font.size = Pt(9.5)
        hyperlink(p3, u, txt)
    spacing(p3, after=2)
    badge = pick(d.get("badge"), lang)
    if badge:
        p4 = holder.add_paragraph()
        rich(p4, "▸ " + badge, 9.5, GREY)

    if d.get("about"):
        heading(doc, L["about"])
        q = doc.add_paragraph()
        rich(q, pick(d["about"], lang), 10)
        spacing(q, after=2)

    if d.get("experience"):
        heading(doc, L["exp"])
        for e in d["experience"]:
            entry(doc, f"{pick(e.get('title'), lang)} · {e.get('company', '')}", pick(e.get("dates"), lang), pick(e.get("sub"), lang), lang)
            for b in pick(e.get("bullets"), lang) or []:
                bullet(doc, b)

    if d.get("projects"):
        heading(doc, L["proj"])
        for pr in d["projects"]:
            tag = pick(pr.get("tag"), lang)
            entry(doc, pick(pr.get("name"), lang), tag, pr.get("stack", ""), lang)
            for b in pick(pr.get("bullets"), lang) or []:
                bullet(doc, b)

    if d.get("skills"):
        heading(doc, L["skills"])
        for g in d["skills"]:
            q = doc.add_paragraph()
            rich(q, f"<b>{pick(g.get('group'), lang)}:</b> " + ", ".join(g.get("items", [])), 10)
            spacing(q, after=1)

    if d.get("education"):
        heading(doc, L["edu"])
        for e in d["education"]:
            entry(doc, pick(e.get("title"), lang), pick(e.get("dates"), lang), pick(e.get("detail"), lang), lang)

    langs = pick(d.get("languages"), lang)
    if langs or d.get("licence"):
        heading(doc, L["lang"])
        q = doc.add_paragraph()
        txt = " · ".join(langs) if isinstance(langs, list) else str(langs)
        if d.get("licence"):
            txt += f"   |   {L['lic']}: {d['licence']}"
        rich(q, txt, 10)
    return doc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("profile")
    ap.add_argument("--lang", default="es", choices=list(LABELS))
    ap.add_argument("--out", default="out")
    ap.add_argument("--name")
    ap.add_argument("--pdf", action="store_true", help="also convert to PDF with LibreOffice")
    a = ap.parse_args()
    src = pathlib.Path(a.profile)
    d = json.loads(src.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = a.name or f"{ascii_name(d.get('name', 'CV'))}_CV"
    path = out / f"{name}.docx"
    build(d, a.lang, src.parent).save(path)
    print(f"docx → {path}")
    if a.pdf:
        exe = shutil.which("soffice") or shutil.which("libreoffice")
        if not exe:
            sys.exit("LibreOffice not found: open the .docx in Word and 'Save as PDF'")
        subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(out), str(path)],
                       check=True, capture_output=True)
        pdf = path.with_suffix(".pdf")
        pages = ""
        if shutil.which("pdfinfo"):
            m = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout)
            pages = f" ({m.group(1)} page{'s' if m and m.group(1) != '1' else ''})" if m else ""
        print(f"pdf  → {pdf}{pages}")


if __name__ == "__main__":
    main()
