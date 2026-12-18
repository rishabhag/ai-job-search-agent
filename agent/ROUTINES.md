# Routines (how the agent runs since 18 Dec 2026)

The first version ran as one long chat that kept growing. That got expensive and fragile: old instructions got buried, and the agent had to remember everything. So I rebuilt it around three scheduled routines, each starting a **fresh session** with no chat history.

The trick is that the memory lives in files, not in the chat:

| File | Role |
|---|---|
| `RULES.md` (private) | Every standing instruction I have given, with dates, in plain English. Newest rule wins. Read first on every run. |
| [`RUNBOOK.md`](RUNBOOK.md) | The how-to: sources, scoring, form filling, browser helpers, file formats. |
| Tracker, outreach log, replies log (private) | What has already been seen, applied to and sent, so nothing is repeated. |

Every run uses the same model at the same effort level, so behaviour stays predictable and cost stays flat.

## Routine A: Scan and apply (weekday mornings, Monday afternoon)

1. Read the rules, the runbook and the newest tracker rows.
2. Intake: leads from a second research agent, job-alert emails from the last 24 hours, one alumni job-post group, and one search pass across job boards and career pages.
3. Dedupe, score 0 to 100, log to the tracker.
4. Apply to every role scoring 40+ that it can finish alone. For any "Easy Apply" role, also apply on the company's own career page.
5. Leave only the steps that are mine (passwords, codes, CAPTCHAs, consent boxes) as open tabs, and close every other tab.
6. Post a 2 to 3 line summary only when something was applied or needs me.

## Routine B: Outreach (3 times on weekdays, once each weekend day)

1. Replies and recruiter mails that need a step come first.
2. Follow-ups after 3 days of silence, sent at a different time of day from the first message, and skipped if anyone at that company has already engaged.
3. New outreach: at least 10 people across 4+ companies. Alumni at the company first (a referral beats a cold application), then HR and talent acquisition, then the hiring team. A few messages go to companies with no posted role (the hidden job market).
4. Work emails come from an enrichment tool and only verified addresses are used. Nothing is guessed.
5. Every message carries the job link and the CV, and every send is logged.

## Routine C: Reply check (3 times on weekdays)

1. Check email, LinkedIn and chat apps for human replies since the last check.
2. On a reply, cancel any follow-ups queued for that company first, then answer.
3. Anything that commits me (interview times, salary, documents) and replies to people I know well go to me as drafts.
4. Post nothing if nothing is new.

## Division of labour

A second, cheaper AI agent does the frequent open-web job searching and hands leads over twice a day. This agent does applying, outreach and replies. Splitting the work this way cut usage while keeping volume up.
