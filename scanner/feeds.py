"""Pull open roles from public career-portal feeds (Greenhouse, Lever, SmartRecruiters, Ashby,
Workday, Keka, Darwinbox)
and keep the ones that match the target titles and locations below.

Usage: python3 feeds.py companies.json out.json

Edit TITLE_OK / TITLE_BAD / LOC_OK / LOC_BAD and EXCLUDE_COMPANIES for your own search.
The agent runs this at the start of every scan, then dedupes, scores and applies.
"""
import json, re, sys, time, urllib.error, urllib.request
from datetime import date, datetime, timedelta, timezone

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


def get(url, body=None, tries=3):
    """GET (or POST when body is given) JSON. Waits and retries on 429/503 rate limits."""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": "job-scan/1.0", "Accept": "application/json"}
    if data:
        headers["Content-Type"] = "application/json"
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == tries - 1:
                raise
            time.sleep(15 * 2 ** i)


def norm(company, title, loc, url, posted, src):
    return {"company": company, "title": title.strip(), "location": (loc or "").strip(),
            "url": url, "posted": posted or "", "source": src}


def greenhouse(slug, name):
    d = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")
    return [norm(name, j["title"], j.get("location", {}).get("name"), j["absolute_url"],
                 (j.get("first_published") or j.get("updated_at") or "")[:10], "Greenhouse") for j in d.get("jobs", [])]


def lever(slug, name):
    d = get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    out = []
    for j in d:
        c = j.get("categories", {})
        locs = c.get("allLocations") or [c.get("location", "")]
        posted = ""
        if j.get("createdAt"):
            posted = datetime.fromtimestamp(j["createdAt"] / 1000, timezone.utc).date().isoformat()
        out.append(norm(name, j["text"], ", ".join(l for l in locs if l), j["hostedUrl"], posted, "Lever"))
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


def _workday_age(text):
    """'Posted Today' / 'Posted Yesterday' / 'Posted 3 Days Ago' / 'Posted 30+ Days Ago' -> days."""
    t = (text or "").lower()
    if "today" in t:
        return 0
    if "yesterday" in t:
        return 1
    m = re.search(r"(\d+)\+?\s*day", t)
    return int(m.group(1)) if m else None


def _facet_values(facets):
    """Flatten Workday facets (some are nested, e.g. locationMainGroup -> locations) to (param, id, label, count)."""
    out = []
    for f in facets or []:
        for v in f.get("values", []):
            if v.get("values"):
                out += _facet_values([v])
            elif v.get("id"):
                out.append((f.get("facetParameter"), v["id"], v.get("descriptor") or "", v.get("count") or 0))
    return out


def workday(slug, name, max_age=None, max_pages=25):
    """slug = '<host>/<tenant>/<site>', e.g. 'mastercard.wd1/mastercard/CorporateCareers'.

    Workday rate-limits by IP, so this makes few calls: one to read the location filters, then the newest
    roles in the target cities (newest first), stopping once postings are older than max_age days.
    """
    host, tenant, site = slug.split("/")
    base = f"https://{host}.myworkdayjobs.com/wday/cxs/{tenant}/{site}"
    first = get(f"{base}/jobs", {"appliedFacets": {}, "limit": 20, "offset": 0, "searchText": ""})
    vals = _facet_values(first.get("facets"))
    cities = [v for v in vals if LOC_OK.search(v[2]) and not LOC_BAD.search(v[2])]
    if cities:  # filter to target-city locations, one facet parameter (the one with most matches)
        param = max({v[0] for v in cities}, key=lambda p: sum(v[3] for v in cities if v[0] == p))
        facets = {param: [v[1] for v in cities if v[0] == param]}
        city_names = ", ".join(sorted({v[2] for v in cities if v[0] == param}))[:200]
    else:  # no city filter on this board: fall back to the India country filter, or to everything
        india = [v for v in vals if re.fullmatch(r"india", v[2].strip(), re.I)]
        facets = {india[0][0]: [india[0][1]]} if india else {}
        city_names = ""
    out, page = [], 0
    while page < max_pages:
        time.sleep(2)
        d = get(f"{base}/jobs", {"appliedFacets": facets, "limit": 20, "offset": page * 20, "searchText": ""})
        posts = d.get("jobPostings", [])
        old = 0
        for j in posts:
            age = _workday_age(j.get("postedOn"))
            if max_age is not None and age is not None and age > max_age:
                old += 1
                continue
            path, title = j.get("externalPath", ""), j.get("title", "")
            loc = j.get("locationsText", "")
            if city_names and not LOC_OK.search(loc + " " + path):
                loc = f"{loc} (incl. {city_names})"  # "3 Locations": the city filter says one is a target city
            posted = (date.today() - timedelta(days=age)).isoformat() if age is not None else ""
            out.append(norm(name, title, loc, f"https://{host}.myworkdayjobs.com/{site}{path}", posted, "Workday"))
        if len(posts) < 20 or (posts and old == len(posts)):
            break
        page += 1
    return out


def keka(slug, name):
    d = get(f"https://{slug}.keka.com/careers/api/jobs/default/active")
    out = []
    for j in d or []:
        locs = j.get("jobLocations") or []
        loc = ", ".join(x for l in locs for x in [l.get("city") or l.get("name"), l.get("countryName")] if x)
        out.append(norm(name, j.get("title", ""), loc, f"https://{slug}.keka.com/careers/jobdetails/{j['id']}",
                        (j.get("publishedOn") or "")[:10], "Keka"))
    return out


def darwinbox(slug, name):
    """Darwinbox sits behind Cloudflare, which blocks some cloud IPs. Failures are reported, not fatal."""
    base = f"https://{slug}.darwinbox.in"
    out, page = [], 1
    while page < 15:
        d = get(f"{base}/ms/candidateapi/job/alljobs?companyId=main", {"page": page, "limit": 50})
        rows = d.get("data") or []
        for j in rows:
            loc = " ".join(str(x) for x in [j.get("officelocation_show_arr", ""), j.get("locations", ""),
                                            "remote" if j.get("is_remote") else ""] if x)
            ts = j.get("posted_on") or j.get("created_on")
            posted = datetime.fromtimestamp(int(ts), timezone.utc).date().isoformat() if ts else ""
            out.append(norm(name, j.get("title") or j.get("designation_display_name") or "", loc,
                            f"{base}/ms/candidatev2/main/careers/jobDetails/{j['id']}", posted, "Darwinbox"))
        if not rows or len(out) >= int(d.get("job_counts") or 0):
            break
        page += 1
    return out


FETCH = {"greenhouse": greenhouse, "lever": lever, "smartrecruiters": smartrecruiters, "ashby": ashby,
         "workday": workday, "keka": keka, "darwinbox": darwinbox}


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
