"""Pull open roles from public career-portal feeds (Greenhouse, Lever, SmartRecruiters, Ashby)
and keep the ones that match the target titles and locations below.

Usage: python3 feeds.py companies.json out.json

Edit TITLE_OK / TITLE_BAD / LOC_OK / LOC_BAD and EXCLUDE_COMPANIES for your own search.
The agent runs this at the start of every scan, then dedupes, scores and applies.
"""
import json, re, sys, urllib.request

# Companies never to apply to (for example, your current employer).
EXCLUDE_COMPANIES = ("my current employer",)

TITLE_OK = re.compile(r"market|growth|gtm|go.to.market|lifecycle|retention|crm|strategy|revenue|monetis|monetiz|"
                      r"analytics|insight|brand|product market|category|business (lead|head|manager)|commercial|"
                      r"customer (success|experience|value)|pricing|chief of staff|subscription|postpaid|telecom", re.I)
TITLE_BAD = re.compile(r"intern\b|internship|engineer|developer|sde|designer|recruit|talent|account executive|"
                       r"sales (executive|representative)|associate\b|executive\b|analyst i\b|trainee|legal|finance manager|"
                       r"accountant|payroll|data engineer|scientist|qa\b|devops", re.I)
LOC_OK = re.compile(r"delhi|ncr|saket|okhla|gurgaon|gurugram|noida|faridabad|ghaziabad|chandigarh|mohali|panchkula|lucknow|jaipur|"
                    r"india.*remote|remote.*india|pan india|^india$", re.I)
LOC_BAD = re.compile(r"mumbai|pune|ahmedabad|gujarat|surat|vadodara|bangalore|bengaluru|hyderabad|chennai", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "job-scan/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def norm(company, title, loc, url, posted, src):
    return {"company": company, "title": title.strip(), "location": (loc or "").strip(),
            "url": url, "posted": posted or "", "source": src}


def greenhouse(slug, name):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
    return [norm(name, j["title"], j.get("location", {}).get("name"), j["absolute_url"],
                 (j.get("updated_at") or "")[:10], "Greenhouse") for j in d.get("jobs", [])]


def lever(slug, name):
    d = get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    out = []
    for j in d:
        c = j.get("categories", {})
        locs = c.get("allLocations") or [c.get("location", "")]
        out.append(norm(name, j["text"], ", ".join(l for l in locs if l), j["hostedUrl"], "", "Lever"))
    return out


def smartrecruiters(slug, name):
    out, offset = [], 0
    while offset < 1000:
        d = get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=100&offset={offset}&country=in")
        for j in d.get("content", []):
            l = j.get("location", {})
            loc = ", ".join(x for x in [l.get("city"), l.get("region"), l.get("country")] if x)
            if l.get("remote"): loc += " (remote)"
            out.append(norm(name, j["name"], loc, f"https://jobs.smartrecruiters.com/{slug}/{j['id']}",
                            (j.get("releasedDate") or "")[:10], "SmartRecruiters"))
        offset += 100
        if offset >= d.get("totalFound", 0):
            break
    return out


def ashby(slug, name):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")
    out = []
    for j in d.get("jobs", []):
        locs = [j.get("location", "")] + [s.get("location", "") for s in j.get("secondaryLocations", [])]
        out.append(norm(name, j["title"], ", ".join(l for l in locs if l), j["jobUrl"],
                        (j.get("publishedAt") or "")[:10], "Ashby"))
    return out


FETCH = {"greenhouse": greenhouse, "lever": lever, "smartrecruiters": smartrecruiters, "ashby": ashby}


def keep(j):
    if j["company"].lower().startswith(EXCLUDE_COMPANIES):
        return False
    if not TITLE_OK.search(j["title"]) or TITLE_BAD.search(j["title"]):
        return False
    loc = j["location"]
    if LOC_BAD.search(loc) and not LOC_OK.search(loc):
        return False
    return bool(LOC_OK.search(loc))


def main():
    companies = json.load(open(sys.argv[1]))
    found, errors = [], []
    for c in companies:
        try:
            found += [j for j in FETCH[c["ats"]](c["slug"], c["name"]) if keep(j)]
        except Exception as e:  # one broken feed must not stop the scan
            errors.append(f"{c['name']}: {e}")
    json.dump({"jobs": found, "errors": errors}, open(sys.argv[2], "w"), indent=1)
    print(f"{len(found)} matching roles from {len(companies)} portals; {len(errors)} feed errors")
    for e in errors:
        print("  error:", e)


if __name__ == "__main__":
    main()
