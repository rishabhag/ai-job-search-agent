#!/usr/bin/env python3
"""Rule-based job scorer (0-100). No AI, no network.

Usage: python3 score.py in.csv out.csv
Input CSV needs columns: title, company, location; optional: date_posted, min_amount, max_amount, interval, job_url.
Output adds: score, reason. Rows are sorted by score, highest first.
"""
import csv, re, sys
from datetime import date, datetime

ROLE_STRONG = ["growth", "lifecycle", "crm", "cvm", "retention", "product marketing", "go-to-market", "gtm",
               "revenue", "pricing", "brand manager", "brand lead", "marketing manager", "marketing lead",
               "head of marketing", "strategy", "business analytics", "customer value", "loyalty", "monetisation",
               "monetization", "category manager", "campaign manager", "chief of staff", "founder's office", "founders office"]
ROLE_OK = ["marketing", "brand", "business", "partnership", "insights", "analytics", "communications", "performance"]
SENIOR = ["manager", "lead", "head", "agm", "dgm", "senior", "sr", "principal", "director", "avp"]
JUNIOR = ["intern", "trainee", "executive", "associate", "assistant", "junior", "fresher", "coordinator", "analyst i"]
BAD_ROLE = ["sales executive", "sales manager", "sale manager", "technical sales", "inside sales", "center manager", "centre manager", "store manager", "recruiter", "hr manager", "telecaller", "field sales", "software engineer", "developer", "accountant", "nurse",
            "teacher", "driver", "data entry", "graphic designer", "video editor"]
GOOD_LOC = ["delhi", "new delhi", "noida", "gurugram", "gurgaon", "ghaziabad", "faridabad", "ncr", "chandigarh",
            "mohali", "lucknow", "jaipur", "remote", "india"]
BAD_LOC = ["mumbai", "navi mumbai", "pune", "ahmedabad", "gujarat", "surat", "vadodara", "bangalore", "bengaluru",
           "hyderabad", "chennai", "kolkata"]
EXCLUDE_CO = ["vodafone idea", "vodafone-idea"]


def has(text, words):
    return [w for w in words if re.search(r"\b" + re.escape(w) + r"\b", text)]


def score_row(r):
    t = (r.get("title") or "").lower()
    loc = (r.get("location") or "").lower()
    co = (r.get("company") or "").lower()
    why = []
    if any(x in co for x in EXCLUDE_CO):
        return 0, "excluded company"
    if has(t, BAD_ROLE):
        return 0, "off-profile role"
    s = 0
    strong = has(t, ROLE_STRONG)
    ok = has(t, ROLE_OK)
    if strong:
        s += 45; why.append("role:" + strong[0])
    elif ok:
        s += 28; why.append("role:" + ok[0])
    else:
        s += 5
    if has(t, JUNIOR) and not has(t, ["senior", "lead", "manager", "head"]):
        s -= 25; why.append("junior")
    elif has(t, SENIOR):
        s += 15; why.append("level ok")
    good = has(loc, GOOD_LOC)
    bad = has(loc, BAD_LOC)
    if good and not (bad and not has(loc, GOOD_LOC[:-2])):
        s += 20; why.append("place ok")
    elif bad:
        s -= 40; why.append("place out")
    else:
        s += 5
    d = (r.get("date_posted") or "").strip()[:10]
    try:
        age = (date.today() - datetime.strptime(d, "%Y-%m-%d").date()).days
        if age <= 1: s += 20; why.append("fresh")
        elif age <= 3: s += 14
        elif age <= 7: s += 8
        elif age > 30: s -= 10; why.append("old")
    except ValueError:
        s += 6
    try:
        # Use the top of the range; if a listing shows only the bottom, use that.
        mx = float(r.get("max_amount") or 0) or float(r.get("min_amount") or 0)
        interval = (r.get("interval") or "yearly").lower()
        per_year = {"month": 12, "week": 52, "day": 260, "hour": 2080}
        mx *= next((n for k, n in per_year.items() if interval.startswith(k)), 1)
        if 0 < mx < 2000000:
            return min(s, 20), ", ".join(why + ["pay under 20L"])
    except ValueError:
        pass
    return max(0, min(100, s)), ", ".join(why)


def main(inp, out):
    with open(inp, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["score"], r["reason"] = score_row(r)
    rows.sort(key=lambda r: -int(r["score"]))
    fields = list(rows[0].keys()) if rows else ["title", "company", "location", "score", "reason"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows scored, {sum(1 for r in rows if int(r['score']) >= 40)} at 40+")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
