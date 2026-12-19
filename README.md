# AI Job Search Agent

An AI agent, built and run with Claude, that treats a job search like a growth funnel. It finds fresh roles, scores them, applies within hours of posting, finds the right recruiters and hiring managers, and follows up. Anything that commits me, and messages to people I know well, wait for my review.

I'm a marketing and growth professional (acquisition, retention and CLM in consumer telecom), not a software engineer. I designed this the way I'd design a campaign: define the target customer, score the leads, cut time to first touch, personalise follow-ups, and track conversion every day. Claude wrote and runs the code; I own the strategy, rules and guardrails.

**Case study page:** [rishabhag.github.io/ai-job-search-agent](https://rishabhag.github.io/ai-job-search-agent/) (a one-page visual walkthrough of the funnel, guardrails and three-week results; source in [`docs/index.html`](docs/index.html))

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

1. **Scan.** Public career-portal APIs of 30+ companies (Greenhouse, Lever, SmartRecruiters, Ashby), job boards (via a no-AI GitHub Action every weekday morning), LinkedIn, job-alert emails and an alumni job group. Newest postings first.
2. **Screen.** Drops anything already seen, junior titles, low pay bands, and cities outside the target region.
3. **Score.** A rule-based scorer (no AI) rates role fit, seniority, location, company quality and freshness. A role posted in the last 24 hours goes to the front of the queue, because early applications get read first.
4. **Apply.** Fills application forms with the CV and standard answers. Every LinkedIn Easy Apply is doubled up with an application on the company's own portal and a message to HR there.
5. **Research people.** In a fixed order at each company: alumni in HR, other recruiters, alumni in other functions, then the hiring manager. Work emails come from FullEnrich, verified only.
6. **Review.** In week one I approved every message. Once the tone was right, cold outreach went direct, and only messages that commit me or go to close contacts wait for me.
7. **Reach out.** Alumni first for referrals, then HR and the hiring team. Short, human notes that always include the job link and the CV.
8. **Track.** Every role and contact goes into a tracker. Replies are checked three times a day, and follow-ups go out after 3 quiet days.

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
| [`agent/ROUTINES.md`](agent/ROUTINES.md) | How the agent runs today: a no-AI scan, then three scheduled routines (scan and apply, outreach, reply check), each a fresh session that reads its memory from files. |
| [`agent/RULES.md`](agent/RULES.md) | The short core of the rules every run reads first: profile, score bar, schedule, hard limits, who to contact and token rules. |
| [`agent/tasks/`](agent/tasks/) | One file per job: scan, apply, outreach, replies. A run reads only its own. |
| [`agent/templates.md`](agent/templates.md) | Fill-in-the-blanks outreach messages for alumni, HR, hiring managers, hidden-market asks and follow-ups. |
| [`skill/career-job-agent/SKILL.md`](skill/career-job-agent/SKILL.md) | The rules packaged as a Claude skill that every scheduled run loads first. |
| [`.github/workflows/daily-scan.yml`](.github/workflows/daily-scan.yml) | The no-AI daily scan (see below). |
| [`scanner/score.py`](scanner/score.py) | Rule-based 0 to 100 job scorer. No AI, no network. |
| [`scanner/feeds.py`](scanner/feeds.py) | Pulls open roles from public ATS feeds and filters by title and location. |
| [`scanner/alerts.py`](scanner/alerts.py) | Parses LinkedIn job-alert emails into structured leads using the same filters. |
| [`scanner/companies.example.json`](scanner/companies.example.json) | Example list of companies and their ATS feed slugs. |
| [`browser/lever_fill.js`](browser/lever_fill.js) | Fills a Lever application form from a candidate profile and returns any required question it could not answer, instead of guessing. |
| [`agent/archive/RUNBOOK_v1.md`](agent/archive/RUNBOOK_v1.md) | The first runbook, from week one, kept for comparison. |

Personal data is not in this repo: no tracker, contact lists, CV, credentials or account IDs. Scripts that automate LinkedIn messaging are also left out on purpose.

## Daily no-AI scan (GitHub Actions)

`.github/workflows/daily-scan.yml` runs every weekday at 7:17 AM IST. It uses [JobSpy](https://github.com/speedyapply/JobSpy) to pull fresh roles from Indeed India, Naukri and Glassdoor, scores them with the rule-based `scanner/score.py` (no AI), drops anything in `data/seen.txt`, and commits `data/new_leads.csv`. The agent's morning run reads only that file instead of searching the web itself, which saves model usage. LinkedIn is covered by job-alert emails. Search terms and cities live in `jobspy_scan/config.json`.

A second step, `jobspy_scan/careers_scan.py`, does the "`site:myworkdayjobs.com` + past week" Google trick without Google. Google needs JavaScript and Bing and DuckDuckGo return junk to automated clients, so it reads the public job APIs of Workday, Greenhouse, Lever, Ashby, SmartRecruiters, Keka and Darwinbox boards for the companies listed in `jobspy_scan/careers.json`. It keeps roles posted in the last 7 days that match the target role families and North India cities, scores them with the same scorer, skips anything in `data/seen.txt`, and adds them to `data/new_leads.csv` (rows tagged "careers site"). If a role is already there from JobSpy it only fills in the direct careers link. It runs with `continue-on-error`, so it can never block the JobSpy leads. From GitHub's servers, Greenhouse, Lever, Ashby, SmartRecruiters and Keka work every time; Darwinbox (Cloudflare) and most Workday tenants on wd1/wd3/wd5 refuse cloud IPs, and the run log lists each refusal. Those boards still reach the agent through JobSpy's Indeed rows and its own browser-based portal checks. To cover a new company, add its ATS and board slug to `careers.json`.

Run it by hand from the Actions tab with "Run workflow".

## Changelog

- **18 Dec 2026.** Rules split into a 6 KB core ([`agent/RULES.md`](agent/RULES.md)) plus one file per task, packaged as a Claude skill, so each run reads about a quarter of what it used to. Added the no-AI daily scan and rule-based scorer. New rule: every Easy Apply also gets a career-portal application and HR outreach. Fixed contact order at each company (alumni in HR, other HR, other alumni, hiring manager), with verified work emails from FullEnrich.
- **18 Dec 2026.** Moved from one long chat to three scheduled routines that start fresh each run ([`agent/ROUTINES.md`](agent/ROUTINES.md)).
- **30 Nov 2026.** Score cutoff lowered from 60 to 40 after day one; cold outreach moved from approve-each-message to send-direct with guardrails.
- **29 Nov 2026.** First version: one runbook ([`agent/archive/RUNBOOK_v1.md`](agent/archive/RUNBOOK_v1.md)).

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
- **Make the cheap parts dumb.** Scanning and scoring don't need a model. Moving them to a scheduled GitHub Action and a rule-based scorer left the AI budget for applying and writing to people.
- **Iterate on live data.** I started with a score cutoff of 60, saw it filtered out roles I wanted, and moved it to 40 on day two.

## License

MIT
