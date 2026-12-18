#!/usr/bin/env python3
"""Daily no-AI job scan: JobSpy (Indeed India, Naukri, Glassdoor) -> score -> drop seen -> data/new_leads.csv.

LinkedIn is left to job-alert emails. Search terms and cities come from jobspy_scan/config.json.
"""
import csv, json, os, sys, time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scanner"))
from score import score_row  # noqa: E402
from jobspy import scrape_jobs  # noqa: E402

cfg = json.loads((ROOT / "jobspy_scan" / "config.json").read_text())
seen_path = ROOT / "data" / "seen.txt"
out_path = ROOT / "data" / "new_leads.csv"
seen = set(seen_path.read_text().split()) if seen_path.exists() else set()

rows, errors = [], []
for site in cfg["sites"]:
    for term in cfg["terms"]:
        for city in cfg["cities"]:
            try:
                df = scrape_jobs(site_name=[site], search_term=term, google_search_term=None,
                                 location=city, country_indeed="india", results_wanted=cfg["per_query"],
                                 hours_old=cfg["hours_old"], verbose=0)
            except Exception as e:  # one failing board must not stop the scan
                errors.append(f"{site}/{term}/{city}: {type(e).__name__}")
                continue
            for r in df.astype(object).fillna("").to_dict("records"):
                url = str(r.get("job_url") or "")
                if not url or url in seen:
                    continue
                seen.add(url)
                row = {"site": site, "title": r.get("title", ""), "company": r.get("company", ""),
                       "location": r.get("location", ""), "date_posted": str(r.get("date_posted", ""))[:10],
                       "min_amount": r.get("min_amount", ""), "max_amount": r.get("max_amount", ""),
                       "interval": r.get("interval", ""), "job_url": url,
                       "job_url_direct": r.get("job_url_direct", "")}
                row["score"], row["reason"] = score_row(row)
                if row["score"] >= cfg["min_score"]:
                    rows.append(row)
            time.sleep(cfg["pause_seconds"])

rows.sort(key=lambda r: -r["score"])
today = date.today().isoformat()
fields = ["found", "score", "title", "company", "location", "date_posted", "site", "job_url", "job_url_direct",
          "min_amount", "max_amount", "interval", "reason"]
with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        r["found"] = today
        w.writerow(r)
seen_path.write_text("\n".join(sorted(seen)) + "\n")
print(f"{today}: {len(rows)} new leads at {cfg['min_score']}+; {len(errors)} queries failed")
for e in errors[:20]:
    print("  failed:", e)
