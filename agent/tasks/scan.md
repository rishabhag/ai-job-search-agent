# Scan (finding and scoring jobs)

In order. Stop reading a source as soon as it gives nothing new.

1. Check the seen list and the last 200 tracker rows. Any URL or company + role already there is skipped without opening.
2. **`data/new_leads.csv` from this repo**, written by the no-AI GitHub Action at 7:17 AM. Its "found" column must be today's date; if not, the Action didn't run, so say so and fall back to step 6. It is already scored and deduped against the seen list (dedupe against the tracker still happens in step 1). It includes careers-site rows (Workday, Greenhouse, Lever, Ashby, SmartRecruiters, Keka, Darwinbox; reason ends "careers site"). Read only rows scoring 40+.
3. **Job-alert emails**, collected into a sheet by a Zapier zap (or, until then, one Gmail search that lists without opening, parsed by `scanner/alerts.py`).
4. **Leads from a second research agent**, handed over in a shared sheet.
5. **One alumni job-post group** on WhatsApp, last 24 hours only.
6. **One search pass of its own**, only if steps 2 to 5 gave fewer than 10 new 40+ roles. Uses LinkedIn's public guest job search through curl, which is cheap, rather than opening 30 pages in a browser. Keywords rotate.
7. Score with `scanner/score.py`, adjust by judgement, log to the tracker, and add every judged URL to the seen list.
8. Hand off to `apply.md`. Roles it can't finish (sign-ins, CAPTCHAs) are marked "Needs me" and queued for referral-first outreach.
