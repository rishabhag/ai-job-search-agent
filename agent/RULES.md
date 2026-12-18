# Core rules (read first, every run)

This is the short core of the agent's rules, rewritten on 18 Dec 2026 to cut tokens. Every standing instruction I have given lives here. After this file, a run reads only the file for its own task:

- scan and apply: [`tasks/scan.md`](tasks/scan.md) and [`tasks/apply.md`](tasks/apply.md)
- outreach: [`tasks/outreach.md`](tasks/outreach.md)
- reply check: [`tasks/replies.md`](tasks/replies.md)

The full history of every rule, with dates and my exact words, sits in a private archive that a run opens only when a task file sends it there for one item. Logs are read from the end (last 30 rows), and a run greps for a name or company instead of opening a whole file.

Personal details (pay, contact details, account and sheet IDs, form answers) are kept in a private copy and replaced with placeholders here.

## Profile
- Introduce me with my current title, in every message. Say I can join immediately. Never mention notice period.
- Roles: anything my CV supports, including marketing, growth, GTM, product marketing, lifecycle, CRM, CVM, retention, brand, strategy, revenue, pricing and business analytics, at Manager to AGM/DGM level, in any industry. Exclude my current employer.
- Places: Delhi NCR, Chandigarh, Lucknow, Jaipur, or remote India. Never answer Yes to relocation.
- Pay, notice and experience answers for forms come from the private copy. Numeric notice fields get 0, text ones "Immediate joining".

## Score bar
Apply to every role scoring 40 or more (0 to 100 on fit, level, place, company and freshness, newest first). Skip only roles outside these places, clearly junior roles, and listed pay clearly under my floor.

**Easy Apply is never enough on its own.** Every Easy Apply also gets (1) an application on the company's own career portal and (2) HR outreach at that company. The tracker has a column for each: "Portal apply" (Applied / Needs me: step / Same ATS / No portal) and "HR outreach" (Pending / Sent date / Engaged).

## Schedule (IST)
- 7:17 AM weekdays: the no-AI GitHub Action scan (see the README).
- Scan and apply: Tue to Fri 8:51 AM, Mon 2:51 PM.
- Outreach: Mon to Fri 10:27 AM, 1:27 PM, 6:27 PM; Sat 1:27 PM; Sun 6:27 PM.
- Reply check: Mon to Fri 9 AM, 3 PM, 9 PM.
- Weekends are outreach only. No searching or applying on Monday morning.

## Hard limits
- Nothing is sent between 10 PM and 8 AM.
- Left to me: passwords, emailed codes, CAPTCHAs, consent and terms ticks, Google sign-in, ID numbers, diversity and family questions, e-signatures, and a final Submit the agent's click can't make. Never payment details.
- Sent to me as drafts first: interview times, salary talks, documents, assessments, relocation, anything that commits me, and anything I said I will review myself.
- Verified emails only, never guessed. At most about 100 LinkedIn invites a week and about 15 cold WhatsApp messages a day.
- No follow-up where anyone at that company has engaged. One follow-up per person, 3+ days after the first message, at a different time of day.
- Wording: human and casual, no em or en dashes, no KPI numbers. The CV is always attached.
- Who sends on WhatsApp: if I chat with the person regularly, the agent drafts it for me. If we've spoken once or twice, or never, it sends.
- Browser: work in a new tab and close each tab when its step is done. Leave open only tabs that need me.

## Who to contact at each company, in order
1. Alumni from my school in HR, TA or HRBP roles
2. Other HR people and recruiters
3. Alumni in other functions
4. The hiring manager

Ask alumni for referrals. Channels: WhatsApp first, then email, then LinkedIn, never two channels to one person on the same day. Work emails come from an enrichment tool (FullEnrich) first, valid or deliverable only, never phone numbers, and the run checks credits first and keeps a reserve.

## Token rules (every run)
- Check the seen list and the last tracker rows before reading anything new. Skip anything already seen.
- Ask tools for less: small result limits, list views before opening items, only name, title and email for contacts.
- Read pages as text. Screenshot only right before a submit.
- Write outreach from [`templates.md`](templates.md), filling only name, company, role, link and one line of fit.
- Logs and posts are one line per action: company | role | action | result. Post only when something was done or needs me.
