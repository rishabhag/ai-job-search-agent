# AI Job Search Agent

An AI agent, built and run with Claude, that treats a job search like a growth funnel. It finds fresh roles, scores them, applies within hours of posting, finds the right recruiters and hiring managers, and follows up. Anything that commits me, and messages to people I know well, wait for my review.

I'm a marketing and growth professional (acquisition, retention and CLM in consumer telecom), not a software engineer. I designed this the way I'd design a campaign: define the target customer, score the leads, cut time to first touch, personalise follow-ups, and track conversion every day. Claude wrote and runs the code; I own the strategy, rules and guardrails.

**Case study page:** [rishabhag.github.io/ai-job-search-agent](https://rishabhag.github.io/ai-job-search-agent/) (a one-page visual walkthrough of the funnel, guardrails and first 48 hours of results; source in [`docs/index.html`](docs/index.html))

## Results, first three weeks (29 Nov to 18 Dec 2026)

| Stage | Count |
|---|---|
| Roles screened | 770+ |
| Shortlisted (scored and logged) | 252 |
| Applications submitted | 131 |
| People contacted (alumni, HR, hiring teams) | 329 |
| People who wrote back | 88 |
| Interview or assessment stages | 4 |

In the first 48 hours the numbers were 220+ screened, 25 applied, about 80 contacted and 10 replies.

## How it works

```mermaid
flowchart LR
  A[Scan sources] --> B[Dedupe and screen]
  B --> C[Score 0 to 100]
  C --> D[Apply with CV]
  D --> E[Find recruiters, hiring team, alumni]
  E --> F{{Guardrails check}}
  F --> G[Send invites and emails]
  G --> H[Track replies hourly]
  C --> I[Digest by email and WhatsApp]
  D --> J[(Tracker sheet)]
  H --> J
```

1. **Scan.** Public career-portal APIs of 30+ companies (Greenhouse, Lever, SmartRecruiters, Ashby), job boards, LinkedIn search and job-alert emails. Six runs a day, newest postings first.
2. **Screen.** Drops anything already seen, junior titles, low pay bands, and cities outside the target region.
3. **Score.** Role fit, seniority, location, company quality and freshness. A role posted in the last 24 hours goes to the front of the queue, because early applications get read first.
4. **Apply.** Fills application forms with the CV and standard answers, and writes a short cover note for top matches.
5. **Research people.** Recruiters, talent acquisition, the job poster and fellow alumni at each company.
6. **Review.** In week one I approved every message. Once the tone was right, cold outreach went direct, and only messages that commit me or go to close contacts wait for me.
7. **Reach out.** Alumni first for referrals, then HR and the hiring team. Short, human notes that always include the job link and the CV.
8. **Track.** Every role and contact goes into a tracker. Replies are checked hourly, and follow-up reminders go into the digest.

## Guardrails (the part I care most about)

Applications are low risk and time sensitive, so the agent does them alone. Messages to people carry my reputation, so the rules for them are strict.

- Interview times, salary, documents and replies to close contacts go to me as drafts first.
- Only verified email addresses are used, never guessed ones.
- No follow-up if anyone at that company has already engaged.
- Nothing goes out between 10 PM and 8 AM.
- Never enters passwords, solves CAPTCHAs, or shares ID numbers.
- Never claims a tool or skill the CV doesn't show. If a form asks for years of a tool I haven't used, the answer is 0.
- Never says yes to relocation on my behalf.
- Never invents numbers for the CV or cover notes.
- Writing must sound human: short sentences, no AI phrasing, no em dashes.
- Calls my phone only when it is truly blocked, at most twice a day and never late at night.
- Never contacts the same person twice in 14 days.

## What's in this repo

| Path | What it is |
|---|---|
| [`docs/index.html`](docs/index.html) | The case study page, served with GitHub Pages. |
| [`agent/ROUTINES.md`](agent/ROUTINES.md) | How the agent runs today: three scheduled routines (scan and apply, outreach, reply check), each a fresh session that reads its memory from files. |
| [`agent/RUNBOOK.md`](agent/RUNBOOK.md) | The operating manual the agent follows on every run. This is the real "program": plain-English rules for sourcing, scoring, applying, outreach and guardrails. |
| [`scanner/feeds.py`](scanner/feeds.py) | Pulls open roles from public ATS feeds and filters by title and location. |
| [`scanner/alerts.py`](scanner/alerts.py) | Parses LinkedIn job-alert emails into structured leads using the same filters. |
| [`scanner/companies.example.json`](scanner/companies.example.json) | Example list of companies and their ATS feed slugs. |
| [`browser/lever_fill.js`](browser/lever_fill.js) | Fills a Lever application form from a candidate profile and returns any required question it could not answer, instead of guessing. |

Personal data is not in this repo: no tracker, contact lists, CV, credentials or account IDs. Scripts that automate LinkedIn messaging are also left out on purpose.

## Run the scanner yourself

```bash
python3 scanner/feeds.py scanner/companies.example.json out.json
```

Needs only Python 3 and internet access. Edit the regex filters at the top of `feeds.py` for your own titles and cities.

## Tools

Claude and Claude Code (the agent), public ATS APIs, LinkedIn, Apollo, Gmail, Google Sheets, WhatsApp, Zapier, Python and JavaScript.

## What I learned

- **Start from the funnel, not the tool.** Clear goals and metrics came before any automation.
- **Guardrails are features.** Deciding where a human approves is what makes it safe to let AI move fast everywhere else.
- **Speed compounds.** Being first to apply and first to follow up mattered more than polishing each application.
- **Put memory in files, not chats.** A long-running chat buried old instructions. Fresh sessions that read one rules file are cheaper and more reliable.
- **Iterate on live data.** I started with a score cutoff of 60, saw it filtered out roles I wanted, and moved it to 40 on day two.

## License

MIT

## Daily no-AI scan (GitHub Actions)

`.github/workflows/daily-scan.yml` runs every weekday at 7:17 AM IST. It uses [JobSpy](https://github.com/speedyapply/JobSpy) to pull fresh roles from Indeed India, Naukri and Glassdoor, scores them with the rule-based `scanner/score.py` (no AI), drops anything in `data/seen.txt`, and commits `data/new_leads.csv`. The agent's morning run reads only that file instead of searching the web itself, which saves model usage. LinkedIn is covered by job-alert emails. Search terms and cities live in `jobspy_scan/config.json`. Run it by hand from the Actions tab with "Run workflow".
