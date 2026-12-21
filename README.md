# AI Job Search Agent

An AI agent, built and run with Claude, that treats a job search like a growth funnel. It finds fresh roles, scores them, applies within hours of posting, finds the right recruiters, hiring managers and alumni, and follows up. Anything that commits me, and messages to people I know well, wait for my review.

I'm a marketing and growth professional (acquisition, retention and CLM in consumer telecom), not a software engineer. I designed this the way I'd design a campaign: define the target customer, score the leads, cut time to first touch, personalise follow-ups, and track conversion every day. Claude wrote and runs the code; I own the strategy, rules and guardrails.

**Visual case study:** [rishabhag.github.io/ai-job-search-agent](https://rishabhag.github.io/ai-job-search-agent/), a one-page walkthrough of the funnel, guardrails and results.

> This repository is the public showcase: how the agent works, its main logic and its results. The working code, rules files and data live in a private repository. Happy to walk through it on request.

## Results, first three weeks (29 Nov to 18 Dec 2026)

| Stage | Count |
|---|---|
| Roles screened | 770+ |
| Shortlisted (scored and logged) | 252 |
| Applications submitted | 131 |
| People contacted (alumni, HR, hiring teams) | 329 |
| People who wrote back | 88 |
| Interview or assessment stages | 4 |

## How it works

```mermaid
flowchart LR
  A[Scan sources] --> B[Dedupe and screen]
  B --> C[Score 0 to 100]
  C --> D[Apply with CV]
  D --> E[Find recruiters, hiring team, alumni]
  E --> F{{Guardrails check}}
  F --> G[Send invites and emails]
  G --> H[Track replies]
  C --> I[Daily digest]
  D --> J[(Tracker sheet)]
  H --> J
```

### Two agents, one funnel

```mermaid
flowchart TB
  subgraph Daily[Every weekday]
    GA[No-AI scan<br/>GitHub Action, job boards and career-site APIs] --> L[(Scored lead file)]
  end
  subgraph Duet[Agent 1: scanning and applying]
    S[Hourly search across boards and company portals] --> P[Score, dedupe, shortlist]
    P --> AP[Apply on portals]
    P --> H[Hand over roles that need my own login]
  end
  subgraph Career[Agent 2: outreach]
    O[Alumni first, then HR, then hiring manager] --> E[Verified work emails only]
    E --> M[Short personal notes with job link and CV]
    M --> R[Reply checks and follow-ups]
  end
  L --> P
  H --> Career
  AP --> T[(Job tracker)]
  R --> T
  T --> Me[Me: interviews, offers, anything that commits me]
```

1. **Scan.** Public career-portal APIs of 30+ companies (Greenhouse, Lever, SmartRecruiters, Ashby, Workday and others), job boards through a no-AI scheduled scan every weekday morning, LinkedIn job alerts and an alumni job group. Newest postings first.
2. **Screen.** Drops anything already seen, junior titles, low pay bands and cities outside the target region.
3. **Score.** A rule-based scorer (no AI) rates each role from 0 to 100. See the main logic below.
4. **Apply.** Fills application forms with the CV and standard answers. Every LinkedIn Easy Apply is doubled up with an application on the company's own portal and a note to HR there.
5. **Research people.** In a fixed order at each company: alumni in HR, other recruiters, alumni in other functions, then the hiring manager. Work emails must be verified.
6. **Reach out.** Alumni first for referrals, then HR and the hiring team. Short, human notes that always include the job link and the CV.
7. **Track.** Every role and contact goes into a tracker. Replies are checked several times a day, and follow-ups go out after 3 quiet days.

## Main logic: how a role is scored

The scorer is plain rules, no model, so it costs nothing to run and gives the same answer every time.

| Signal | Effect |
|---|---|
| Role fit | Strong match (growth, lifecycle, CRM, retention, product marketing, GTM, pricing, brand lead and similar) scores highest; a broader marketing or business title scores less; off-profile roles (field sales, engineering, recruiting and similar) score 0 |
| Seniority | Manager, lead, head and above add points; junior titles lose points |
| Location | Target cities and remote add points; cities outside the target region lose a lot |
| Freshness | Posted in the last 24 hours adds the most, because early applications get read first; older than a month loses points |
| Pay | A listed pay band below the target floor caps the score low |

Roles scoring 40 or more go into the queue, highest first. The cutoff started at 60 and moved to 40 on day two, after live data showed it was filtering out roles I wanted.

## Guardrails (the part I care most about)

Applications are low risk and time sensitive, so the agent does them alone. Messages to people carry my reputation, so the rules for them are strict.

- Interview times, salary, documents and replies to close contacts go to me as drafts first.
- Only verified email addresses are used, never guessed ones.
- No follow-up if anyone at that company has already engaged.
- Never contacts the same person twice in 14 days.
- Nothing goes out between 10 PM and 8 AM.
- Never enters passwords, solves CAPTCHAs or shares ID numbers.
- Never claims a tool or skill the CV doesn't show, never invents numbers, never says yes to relocation on my behalf.
- Writing must sound human: short sentences, no AI phrasing.

## Designed to be cheap to run

- **Make the cheap parts dumb.** Scanning and scoring run as a scheduled no-AI job; the model budget goes to applying and writing to people.
- **Memory in files, not chats.** Each run is a fresh session that reads a short rules file plus the one task file it needs, instead of a long chat that buries old instructions.
- **Scripts instead of reading.** Small scripts print a 30-line shortlist and check whether a person was already contacted, so a run reads about a thousand tokens instead of a whole lead file.
- **Batched writes.** Logs go to CSV during a run and to the tracker sheet in one write at the end.
- **Split the work.** One agent scans and applies, the other does outreach and replies, so neither repeats the other's reading.

## What I learned

- **Start from the funnel, not the tool.** Clear goals and metrics came before any automation.
- **Guardrails are features.** Deciding where a human approves is what makes it safe to let AI move fast everywhere else.
- **Speed compounds.** Being first to apply and first to follow up mattered more than polishing each application.
- **Iterate on live data.** Thresholds, contact order and message templates all changed in week one because of what the numbers showed.

## Tools

Claude and Claude Code (the agents), public ATS APIs, GitHub Actions, LinkedIn, FullEnrich, Gmail, Google Sheets, Zapier, Python and JavaScript.

