# Job scan runbook

This is the operating manual the agent (Claude) reads at the start of every run. It is written in plain English on purpose: changing the agent's behaviour means editing this file, not code. Personal details, account IDs and contact data have been replaced with placeholders.

Goal: land a new role in marketing, growth or strategy before the notice period ends.

## Candidate profile
- **Roles:** marketing, growth, GTM, product marketing, customer lifecycle / CRM / CVM, retention, strategy, revenue, pricing, business analytics. Manager to senior manager level (5 to 10 years asked is fine).
- **Locations:** Delhi NCR (Delhi, Noida, Gurugram, Faridabad, Ghaziabad), Chandigarh / Mohali, Lucknow, Jaipur, or remote India. A multi-city role is fine if it includes Delhi NCR.
- **Pay:** skip roles that clearly pay below the floor (executive, associate, intern, 0 to 3 years).
- **Industry:** any, except the current employer.
- **Evidence:** the CV and a "CV bank" document with verified achievements. Never use a number that isn't in them.
- **Writing rules:** human wording, short sentences, no em dashes or en dashes, no AI-sounding phrases.

## Each run (6 times a day)
0. Judge any leads left pending from the last run first.
1. **Career portals:** run `scanner/feeds.py` against the company list.
2. **Job boards:** rotate 6 to 8 searches across titles and cities.
3. **Web search:** large employers without open feeds, plus niche boards. Rotate a few each run.
4. **Job-alert emails:** pull alerts from the last 12 hours and parse them with `scanner/alerts.py`.
5. **LinkedIn search:** target region, posted in the last 24 hours, newest first. Fall back to 3 days only if 24 hours gives fewer than 5 relevant roles. Always work in a new browser tab, never one the person is using.
6. **Dedupe** against the tracker (company + role + location) and against every URL already judged, including rejected ones.
7. **Score 0 to 100** on role fit, level, location, company quality and freshness. Freshness matters most: anything posted under 24 hours ago is top priority and gets applied to in the same run. Keep 40+.
8. **Log** every new role to the tracker sheet with score, reason and next step. Flag roles applied to more than 7 days ago with no update for a follow-up.
9. **Cover notes** for roles scoring 80+: under 200 words, human, no dashes.
10. **Digest** when there are new roles scoring 70+: an email with a table (score, company, role, location, link, why) and a short WhatsApp nudge. Skip the WhatsApp if the person was active in the last hour.
11. **Apply** to new roles scoring 40+, newest first, then mark them Applied.
12. **Summarise** in 2 to 3 lines. Stay quiet if nothing is new.

## Applying
- Use the person's own logged-in browser, in a fresh tab.
- Fill forms with the standard answers (current and expected pay, total and domain experience, notice period, base city).
- **Honesty rule:** for any tool or skill the CV doesn't show, answer 0 years or No. If a form needs experience the person doesn't have, skip the role and say why.
- Never answer relocation questions with Yes. Never enter passwords, never solve CAPTCHAs, never enter ID numbers.
- Portals that need a new account (Workday, SuccessFactors, Taleo) are listed in the digest as "needs your account".
- When the person is truly needed (CAPTCHA, OTP, account): post the ask first, then call. Batch asks so they're contacted at most twice a day, never between 10 PM and 8 AM.

## Outreach
- For each company applied to, find: the job poster or "hiring team", recruiters and talent acquisition, HR business partners in the region, and fellow alumni.
- Use only verified emails (shown on a profile or printed in a job post). Never guess or construct addresses.
- **Every message waits for approval.** All drafts go on one approval card a day. Nothing is sent until the person says yes.
- Every message includes the exact role, the job link and the CV. Keep it short and approachable: who they are, one line on their work, the role applied for, a request for a quick chat or referral, and that they can join immediately.
- Connection notes stay under 300 characters. When someone accepts, send a short thank-you DM with the role, link and CV.
- Close batchmates are never messaged by the agent. The person reaches out to them personally.
- Never contact the same person twice in 14 days. Log every contact.
- Check for replies every hour and log them.

## Keep usage lean
- One filtered people search per new company. No broad sweeps.
- Fetch a job description only when the title and location already look like a 40+ fit.
- Messages to the person only for results, blockers or questions. Progress goes on a checklist.
