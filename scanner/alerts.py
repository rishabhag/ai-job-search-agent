"""Parse LinkedIn job-alert emails (a JSON export of Gmail messages with a body_plain field) into jobs,
and flag the ones that pass the same title and location filters as feeds.py.
Usage: python3 alerts.py <emails.json> out.json"""
import json, re, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from feeds import TITLE_OK, TITLE_BAD, LOC_OK, LOC_BAD
d = json.load(open(sys.argv[1]))
msgs = d['results'] if isinstance(d, dict) else d
seen, out = set(), []
for m in msgs:
    body = (m.get('body_plain') or '').replace('\r', '')
    for block in re.split(r'\n-{20,}\n', body):
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        url = next((l for l in lines if 'linkedin.com/comm/jobs/view/' in l), '')
        jid = re.search(r'jobs/view/(\d+)', url)
        if not jid or jid.group(1) in seen:
            continue
        i = next(i for i, l in enumerate(lines) if 'jobs/view/' in l)
        head = [l for l in lines[:i] if not l.lower().startswith(('your job alert', 'view job', 'apply with', 'this company', 'fast growing', 'actively'))
                and not re.match(r'^\d+\+? (new jobs|connections?|alumni|school)', l) and 'new jobs match' not in l]
        if len(head) < 3:
            continue
        title, company, loc = head[0], head[1], head[2]
        seen.add(jid.group(1))
        j = {"company": company, "title": title, "location": loc, "url": f"https://www.linkedin.com/jobs/view/{jid.group(1)}/",
             "source": "LinkedIn alert", "posted": m.get('date', '')[:16]}
        ok = TITLE_OK.search(title) and not TITLE_BAD.search(title) and LOC_OK.search(loc) and not (LOC_BAD.search(loc) and not LOC_OK.search(loc))
        j["match"] = bool(ok)
        out.append(j)
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out), 'jobs parsed,', sum(j['match'] for j in out), 'match filters')
