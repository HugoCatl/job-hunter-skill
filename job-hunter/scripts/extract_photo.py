#!/usr/bin/env python3
"""Extract the profile photo from an existing CV PDF (job-hunter skill).

  extract_photo.py cv.pdf                  # writes photo.png next to the working dir
  extract_photo.py cv.pdf --out img/photo.png

Uses poppler's `pdfimages` and Pillow. Picks the most portrait-like, reasonably large image on
page 1, re-applies its soft mask (transparency) if it has one, and saves a PNG for build_cv.py
("photo": "photo.png" in profile.json). Check the result visually before using it.
"""
import argparse, pathlib, re, shutil, subprocess, sys, tempfile

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--out", default="photo.png")
    ap.add_argument("--page", type=int, default=1)
    a = ap.parse_args()
    if not shutil.which("pdfimages"):
        sys.exit("pdfimages not found (install poppler-utils)")
    try:
        from PIL import Image
    except ImportError:
        sys.exit("Pillow not found (pip install pillow)")

    lst = subprocess.run(["pdfimages", "-f", str(a.page), "-l", str(a.page), "-list", a.pdf],
                         capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    rows = []
    for line in lst:
        c = line.split()
        if len(c) < 5:
            continue
        rows.append({"num": int(c[1]), "type": c[2], "w": int(c[3]), "h": int(c[4])})
    if not rows:
        sys.exit("no images on that page")

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-f", str(a.page), "-l", str(a.page), "-png", a.pdf, f"{tmp}/img"], check=True)
        files = sorted(pathlib.Path(tmp).glob("img-*.png"))
        byn = {int(re.search(r"-(\d+)\.png$", f.name).group(1)): f for f in files}

        def score(r):
            area = r["w"] * r["h"]
            ratio = r["h"] / max(r["w"], 1)
            return area * (1.0 if 0.8 <= ratio <= 1.6 else 0.3)

        cands = [r for r in rows if r["type"] == "image" and r["w"] >= 80 and r["h"] >= 80]
        if not cands:
            sys.exit("no photo-sized image found")
        best = max(cands, key=score)
        img = Image.open(byn[best["num"]]).convert("RGB")
        nxt = next((r for r in rows if r["num"] == best["num"] + 1 and r["type"] == "smask"), None)
        if nxt and nxt["num"] in byn:
            mask = Image.open(byn[nxt["num"]]).convert("L").resize(img.size)
            img = img.convert("RGBA")
            img.putalpha(mask)
        out = pathlib.Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
        print(f"photo → {out} ({img.size[0]}×{img.size[1]}{', with transparency' if nxt else ''})")

if __name__ == "__main__":
    main()
