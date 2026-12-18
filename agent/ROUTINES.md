# Routines (how the agent runs since 18 Dec 2026)

The first version ran as one long chat that kept growing. That got expensive and fragile: old instructions got buried, and the agent had to remember everything. So I rebuilt it around three scheduled routines, each starting a **fresh session** with no chat history.

The trick is that the memory lives in files, not in the chat:

| File | Role |
|---|---|
| [`RULES.md`](RULES.md) | The short core: every standing rule in about 6 KB. Read first on every run. |
| [`tasks/`](tasks/) | One file per job (scan, apply, outreach, replies). A run reads only its own. |
| [`templates.md`](templates.md) | Fill-in-the-blanks messages, so writing outreach costs almost nothing. |
| [`../skill/career-job-agent/SKILL.md`](../skill/career-job-agent/SKILL.md) | The same rules packaged as a Claude skill, which each run loads first. |
| Tracker, outreach log, replies log (private) | What has been seen, applied to and sent, read from the end only. |

**18 Dec 2026 rewrite.** The first rules file had grown to 22 KB and the runbook to 38 KB, and every run read both. I split them into a 6 KB core plus four task files, so a run now reads about a quarter of what it did. The full dated history moved to a private archive. The original runbook is kept in [`archive/RUNBOOK_v1.md`](archive/RUNBOOK_v1.md) for comparison.

Every run uses the same model at the same effort level, so behaviour stays predictable and cost stays flat.

## Before the agent wakes: the no-AI scan (weekdays 7:17 AM)

A GitHub Action in this repo pulls fresh roles from job boards with JobSpy, scores them with the rule-based `scanner/score.py`, drops anything already seen, and commits `data/new_leads.csv`. It costs no model usage at all. The agent's morning run starts from that file instead of searching the web itself.

## Routine A: Scan and apply (weekday mornings, Monday afternoon)

1. Read the rules, the runbook and the newest tracker rows.
2. Intake: `data/new_leads.csv` from the no-AI scan, job-alert emails, leads from a second research agent, and one alumni job-post group. It runs its own search pass only if those give fewer than 10 good roles.
3. Dedupe, score 0 to 100, log to the tracker.
4. Apply to every role scoring 40+ that it can finish alone. Every LinkedIn Easy Apply also gets an application on the company's own career portal and HR outreach at that company, because Easy Applies alone rarely get read.
5. Leave only the steps that are mine (passwords, codes, CAPTCHAs, consent boxes) as open tabs, and close every other tab.
6. Post a 2 to 3 line summary only when something was applied or needs me.

## Routine B: Outreach (3 times on weekdays, once each weekend day)

1. Replies and recruiter mails that need a step come first.
2. Follow-ups after 3 days of silence, sent at a different time of day from the first message, and skipped if anyone at that company has already engaged.
3. New outreach: at least 10 people across 4+ companies, in a fixed order at each company: alumni in HR or talent acquisition, then other HR and recruiters, then alumni in other functions, then the hiring manager. Alumni are asked for referrals. A few messages go to companies with no posted role (the hidden job market).
4. Work emails come from FullEnrich first, and only addresses it marks valid or deliverable are used. Nothing is guessed, and no phone numbers.
5. Every message carries the job link and the CV, and every send is logged.

## Routine C: Reply check (3 times on weekdays)

1. Check email, LinkedIn and chat apps for human replies since the last check.
2. On a reply, cancel any follow-ups queued for that company first, then answer.
3. Anything that commits me (interview times, salary, documents) and replies to people I know well go to me as drafts.
4. Post nothing if nothing is new.

## Division of labour

A second, cheaper AI agent does the frequent open-web job searching and hands leads over twice a day. This agent does applying, outreach and replies. Splitting the work this way cut usage while keeping volume up.
