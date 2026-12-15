#!/usr/bin/env python3
"""Application tracker (CSV) for the job-hunter skill.

  tracker.py add --platform LinkedIn --company Acme --title "Junior Dev" [--location ...] [--cv file.pdf]
                 [--status applied] [--url ...] [--notes ...]
  tracker.py check --company Acme --title "Junior Dev"      # exit 1 if already applied
  tracker.py update --id 3 --status interview [--notes ...]
  tracker.py list [--status applied]
  tracker.py summary                                         # markdown table for the final report
  tracker.py followup [--days 10]                            # applications with no news after N days

The file defaults to ./applications.csv (override with --file or JOB_TRACKER_FILE).
Statuses: shortlisted, applied, discarded, interview, offer, rejected.
"""
import argparse, csv, datetime as dt, os, pathlib, sys, unicodedata

FIELDS = ["id", "date", "platform", "company", "title", "location", "cv", "status", "url", "notes"]


def norm(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())


def load(path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def find(rows, company, title):
    return [r for r in rows if norm(r["company"]) == norm(company) and norm(r["title"]) == norm(title)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=os.environ.get("JOB_TRACKER_FILE", "applications.csv"))
    sp = ap.add_subparsers(dest="cmd", required=True)

    a = sp.add_parser("add")
    for k in ("platform", "company", "title"):
        a.add_argument(f"--{k}", required=True)
    for k in ("location", "cv", "url", "notes"):
        a.add_argument(f"--{k}", default="")
    a.add_argument("--status", default="applied")
    a.add_argument("--force", action="store_true", help="add even if a duplicate exists")

    c = sp.add_parser("check")
    c.add_argument("--company", required=True)
    c.add_argument("--title", required=True)

    u = sp.add_parser("update")
    u.add_argument("--id", required=True)
    u.add_argument("--status")
    u.add_argument("--notes")

    l = sp.add_parser("list")
    l.add_argument("--status")

    sp.add_parser("summary")

    fu = sp.add_parser("followup")
    fu.add_argument("--days", type=int, default=10)
    args = ap.parse_args()

    path = pathlib.Path(args.file)
    rows = load(path)

    if args.cmd == "add":
        dup = find(rows, args.company, args.title)
        if dup and not args.force:
            print(f"duplicate: already logged as #{dup[0]['id']} ({dup[0]['status']}, {dup[0]['date']}). Use --force to add anyway.")
            sys.exit(1)
        new_id = str(max([int(r["id"]) for r in rows] or [0]) + 1)
        rows.append(dict(id=new_id, date=dt.date.today().isoformat(), platform=args.platform, company=args.company,
                         title=args.title, location=args.location, cv=args.cv, status=args.status,
                         url=args.url, notes=args.notes))
        save(path, rows)
        print(f"added #{new_id}: {args.company} — {args.title} [{args.status}]")

    elif args.cmd == "check":
        dup = find(rows, args.company, args.title)
        if dup:
            print(f"already logged: #{dup[0]['id']} {dup[0]['status']} on {dup[0]['date']} via {dup[0]['platform']}")
            sys.exit(1)
        print("not applied yet")

    elif args.cmd == "update":
        for r in rows:
            if r["id"] == args.id:
                if args.status:
                    r["status"] = args.status
                if args.notes is not None:
                    r["notes"] = args.notes
                save(path, rows)
                print(f"updated #{args.id}")
                break
        else:
            sys.exit(f"id {args.id} not found")

    elif args.cmd == "list":
        for r in rows:
            if not args.status or r["status"] == args.status:
                print(f"#{r['id']:>3} {r['date']} {r['platform']:<9} {r['status']:<11} {r['company']} — {r['title']} ({r['location']})")

    elif args.cmd == "followup":
        today = dt.date.today()
        due = [r for r in rows if r["status"] == "applied"
               and (today - dt.date.fromisoformat(r["date"])).days >= args.days]
        if not due:
            print(f"nothing to follow up (no 'applied' older than {args.days} days)")
        for r in due:
            age = (today - dt.date.fromisoformat(r["date"])).days
            print(f"#{r['id']:>3} {age:>3}d  {r['platform']:<9} {r['company']} — {r['title']}  {r['url']}")
        if due:
            print("\nDraft each message with: app_message.py profile.json --company X --role Y --followup")
            print("Then: tracker.py update --id N --notes 'follow-up sent DD/MM'  (or --status rejected)")

    elif args.cmd == "summary":
        applied = [r for r in rows if r["status"] != "discarded"]
        discarded = [r for r in rows if r["status"] == "discarded"]
        print(f"**{len(applied)} candidaturas / applications** · {len(discarded)} descartadas / discarded\n")
        if applied:
            print("| # | Plataforma | Empresa | Puesto | Lugar | CV | Estado | Notas |")
            print("|---|---|---|---|---|---|---|---|")
            for r in applied:
                print(f"| {r['id']} | {r['platform']} | {r['company']} | {r['title']} | {r['location']} | {r['cv']} | {r['status']} | {r['notes']} |")
        if discarded:
            print("\n**Descartadas / Discarded**")
            for r in discarded:
                print(f"- {r['company']} — {r['title']}: {r['notes']}")


if __name__ == "__main__":
    main()
