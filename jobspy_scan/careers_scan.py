#!/usr/bin/env python3
"""Careers-site scan, run after scan.py in the same daily Action. No AI.

The "site:myworkdayjobs.com ... past week" Google trick, done without Google: Google needs JavaScript and
Bing/DuckDuckGo serve junk or nothing to automated clients, so this reads the public job APIs of the boards
directly (Workday, Greenhouse, Lever, Ashby, SmartRecruiters, Keka, Darwinbox) for the companies in
jobspy_scan/careers.json. Keeps roles posted in the last `window_days`, matching the target role families
and North India locations, scores them with scanner/score.py, drops anything in data/seen.txt, and adds
them to data/new_leads.csv next to the JobSpy rows. Never removes or rewrites a JobSpy row.
"""
import csv, json, sys, time
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scanner"))
import feeds  # noqa: E402
from score import score_row  # noqa: E402

cfg = json.loads((ROOT / "jobspy_scan" / "careers.json").read_text())
seen_path = ROOT / "data" / "seen.txt"
out_path = ROOT / "data" / "new_leads.csv"
FIELDS = ["found", "score", "title", "company", "location", "date_posted", "site", "job_url", "job_url_direct",
          "min_amount", "max_amount", "interval", "reason"]
today = date.today()
window = cfg.get("window_days", 7)

seen = set(seen_path.read_text().split()) if seen_path.exists() else set()
existing = []
if out_path.exists():
    with open(out_path, newline="", encoding="utf-8") as f:
        existing = [r for r in csv.DictReader(f) if r.get("found") == today.isoformat()]  # only today's file counts


def key(company, title):
    return (company or "").strip().lower(), " ".join((title or "").lower().split())


by_key = {key(r["company"], r["title"]): r for r in existing}


def recent(posted):
    try:
        return (today - datetime.strptime(posted[:10], "%Y-%m-%d").date()).days <= window
    except ValueError:
        return True  # no date on the posting: keep it, the scorer gives it a neutral date score


added, merged, errors, per_ats = [], 0, [], {}
for c in cfg["companies"]:
    ats = c["ats"]
    try:
        if ats == "workday":
            jobs = feeds.workday(c["slug"], c["name"], max_age=window)
        else:
            jobs = feeds.FETCH[ats](c["slug"], c["name"])
    except Exception as e:  # one broken board must not stop the scan
        why = "blocked (sent a web page, not job data)" if isinstance(e, ValueError) else f"{type(e).__name__} {str(e)[:60]}"
        errors.append(f"{ats}/{c['name']}: {why}")
        print(f"  {ats}/{c['name']}: failed", flush=True)
        continue
    print(f"  {ats}/{c['name']}: {len(jobs)} roles read", flush=True)
    for j in jobs:
        if not feeds.keep(j) or not recent(j["posted"]) or j["url"] in seen:
            continue
        seen.add(j["url"])
        row = {"site": ats, "title": j["title"], "company": j["company"], "location": j["location"],
               "date_posted": j["posted"][:10], "job_url": j["url"], "job_url_direct": j["url"],
               "min_amount": "", "max_amount": "", "interval": ""}
        row["score"], row["reason"] = score_row(row)
        if row["score"] < cfg["min_score"]:
            continue
        k = key(row["company"], row["title"])
        if k in by_key:  # same role already found by JobSpy today: add the direct careers link, no duplicate row
            if not by_key[k].get("job_url_direct"):
                by_key[k]["job_url_direct"] = row["job_url"]
            merged += 1
            continue
        row["found"] = today.isoformat()
        row["reason"] += ", careers site"
        by_key[k] = row
        added.append(row)
        per_ats[ats] = per_ats.get(ats, 0) + 1
    time.sleep(cfg.get("pause_seconds", 1))

rows = existing + added
rows.sort(key=lambda r: -int(r["score"]))
tmp = out_path.with_suffix(".tmp")
with open(tmp, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
tmp.replace(out_path)
seen_path.write_text("\n".join(sorted(seen)) + "\n")
print(f"{today}: careers sites added {len(added)} new leads at {cfg['min_score']}+ "
      f"({', '.join(f'{k} {v}' for k, v in sorted(per_ats.items())) or 'none'}); "
      f"{merged} matched JobSpy rows; {len(errors)} of {len(cfg['companies'])} boards failed")
for e in errors:
    print("  failed:", e)
