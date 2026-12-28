# AI Job Search Agent

![I hired an AI agent to run my job search](docs/images/cover-ai-agent.png)

An AI agent, built and run with Claude, that treats a job search like a growth funnel. It finds fresh roles, reads the full job description, scores each one the way a recruiter would, applies, finds the right people at the company, and follows up. A phone app shows me what needs me and how the search is going. Anything that commits me waits for my review.

I'm a marketer who likes turning ideas into growth: product growth, revenue, retention and customer lifecycle. I'm not a software engineer. I designed this the way I'd design a campaign: define the target customer, score the leads, cut time to first touch, personalise the follow-up, and track conversion every day. Claude wrote and runs the code. I own the strategy, the rules and the guardrails.

**Visual case study:** [rishabhag.github.io/ai-job-search-agent](https://rishabhag.github.io/ai-job-search-agent/)

> This repository is the public showcase: how the agent and the app work, the main logic and the results. The working code, rules files and data are private. Happy to walk through it on request.

## What's new (December 2026)

- **A phone app** for the whole search, with a web version. [See it below](#the-app).
- **Recruiter-style scoring.** Roles used to be scored on the title. Now the full job description is read and compared with my CV.
- **Finding hidden job descriptions.** When a job site hides the description, the scan looks for the same role on the company's own careers site before scoring it.
- **A wider scan with no AI cost.** About 200 company careers sites, plus job boards, twice a day.
- **One list, updated every hour.** Every role, message, reply and interview lands in one tracker, which feeds the app.

## Results, first month (29 Nov to 28 Dec 2026)

| Stage | Count |
|---|---|
| Job links checked | 4,600+ |
| Roles shortlisted and logged | 990+ |
| Applications submitted | 430+ |
| People contacted (alumni, HR, hiring teams) | 650+ |
| People who wrote back | 100+ |
| Companies that moved to an interview or a call | 6 |

Accepted invites and automatic replies are not counted as writing back.

## The app

![Four screens of the app: Home, Jobs, People and Progress](docs/images/app-screens.png)

*Screens show invented sample data.*

The tracker sheet had everything in it, but I had to go looking. The app turns it around: it opens on the one thing that needs me next.

| Screen | What it answers |
|---|---|
| **Home** | What needs me first, what came in, and where each company stands |
| **To do** | Applications only I can finish, such as a sign-in or a declaration |
| **Jobs** | Best matches first, grouped by type of work, city and fit |
| **People** | Who replied, what they said, and a button straight into that chat |
| **Progress** | Applications, outreach and replies per day. Tap or slide on the chart to split it |

Each interview gets its own folder with the meeting link, prep notes, travel and the exact CV I sent.

### How it is built

```mermaid
flowchart LR
  T[(Job tracker)] -->|updated every hour| F[Private data file]
  F --> W[Web version]
  F --> P[Android app]
  P --> K[Locked: private code, then fingerprint or PIN]
  W --> Q[Ask Claude button]
  P --> Q
  Q -->|only when I tap Send| C[Claude]
```

- **One set of pages, two places.** Plain JavaScript with a small drawing library (lit-html), shown on the web and inside a light Android shell.
- **Made for slow phones.** A limit on how much each page draws, landscapes drawn once and reused as pictures, and very little animation.
- **Private by design.** Personal data inside the phone app is encrypted, and the app locks itself after two minutes away.
- **No surprise AI costs.** Opening or refreshing the app never calls the AI. Only the Send button does.
- **Shows only what really happened.** A stage is ticked when it has a date or a confirmation, never on a guess.
- **Tested on invented data**, including damaged files, very long names, large text and dark mode.

## How it works

```mermaid
flowchart LR
  A[Scan sources] --> B[Dedupe and screen]
  B --> C[Read the full description]
  C --> D[Score like a recruiter]
  D --> E[Apply on the company's site]
  E --> F[Find alumni, HR, hiring team]
  F --> G{{Guardrails check}}
  G --> H[Send messages]
  H --> I[Track replies]
  E --> J[(Job tracker)]
  I --> J
  J --> K[Phone app]
```

### Who does what

```mermaid
flowchart TB
  subgraph Scan[No-AI scan, twice a day]
    GA[GitHub Action: careers sites and job boards] --> KW[Keyword score from the description]
  end
  subgraph One[Agent 1: finding roles]
    S[Regular web search] --> SH[Shortlist]
  end
  T[(One lead list and tracker)]
  KW --> T
  SH --> T
  subgraph Two[Agent 2: applying and outreach]
    R[Read and score in full] --> AP[Apply]
    AP --> O[Alumni first, then HR, then hiring manager]
    O --> RE[Reply checks and follow-ups]
  end
  T --> R
  RE --> T
  T --> APP[Phone app]
  APP --> Me[Me: interviews, offers, anything that commits me]
```

1. **Scan.** A scheduled job with no AI reads about 200 company careers sites (Greenhouse, Lever, Workday, Ashby, SmartRecruiters, Keka and others) and several job boards. A second agent searches the open web, and job alert emails add more.
2. **Screen.** Drops anything already seen, off-profile roles, low pay bands and cities outside the target region.
3. **Read.** Gets the full description. If the job site hides it, looks for the same company, title and city on the company's careers site and other boards.
4. **Score.** Rates each role from 0 to 100 as a recruiter would. See the main logic below.
5. **Apply.** Strongest group first, newest first inside it. The company's own careers page is what counts, so every LinkedIn Easy Apply is followed up there too.
6. **Find people.** In a fixed order at each company: alumni in HR, other recruiters, alumni in other functions, then the hiring manager.
7. **Reach out.** Alumni for referrals first. Short, human notes that always include the job link and the CV.
8. **Track.** Replies are checked about every three hours, and the tracker is brought up to date every hour.

## Main logic: would a recruiter call me for this?

The first version scored job titles. It looked accurate and wasn't: a title can match perfectly while the actual job needs a different background. So the question changed from "does this title fit me?" to "would a recruiter who reads this description and my CV pick up the phone?"

**Step 1: a keyword pass, no AI.** It reads the description and looks for twelve kinds of evidence, such as retention, activation, pricing, loyalty, lifecycle campaigns and experiments. It costs nothing and gives the same answer every time. It was tuned on 82 roles that had been scored after a full read, then checked on 86 others. All 19 strong matches in that check stayed in the queue.

**Step 2: a full read.** The agent marks each role on five questions:

| Question | Weight |
|---|---|
| Have I done the daily work this description lists? | 40% |
| Is it the same kind of business and data? | 20% |
| Would a recruiter see that on my CV within ten seconds? | 20% |
| Is the level right? | 10% |
| Is there a reason to pick me over others? | 10% |

**Step 3: honest limits.** Some things cap the score however good the rest looks:

- A must-have industry background is missing
- One specialist tool is the whole job
- It is mainly cold selling, or clearly junior
- The full description could not be found

Years of experience only nudge the score. The kind of work matters more.

| Score | What it means |
|---|---|
| 75 and above | Likely call |
| 60 to 74 | Good with a referral |
| 45 to 59 | Long shot |
| Below 45 | Likely pass |

Roles scoring 40 or more go into the queue. Every score comes with a line on what fits and what is missing, so I can disagree with it.

## Guardrails (the part I care most about)

Applications are low risk and time sensitive, so the agent does them alone. Messages to people carry my reputation, so the rules for them are strict.

- Interview times, salary, documents and anything else that commits me come to me first.
- People I chat with regularly hear from me, not from the agent.
- Only verified email addresses are used, never guessed ones.
- It checks past conversations before writing to anyone, and doesn't chase if someone at that company has already engaged.
- One follow-up per person, at least three days later.
- No direct messages between 10 PM and 8 AM.
- Never enters passwords, solves CAPTCHAs or shares ID numbers.
- Never claims a tool or skill the CV doesn't show, never invents numbers, never says yes to relocation on my behalf.
- If a job site refuses automated reading, the scan leaves it alone.

## Designed to be cheap to run

- **Make the cheap parts dumb.** Scanning and first scoring run as a scheduled job with no AI. The AI budget goes to reading, applying and writing to people.
- **Memory in files, not chats.** Each run starts fresh and reads a short rules file plus the one task file it needs.
- **Scripts instead of reading.** Small scripts print a shortlist or check whether someone was already contacted.
- **One run at a time.** A run first checks that no other run of its kind is working, so nothing is sent or logged twice.
- **Split the work.** One agent finds roles, the other applies and does outreach.

## What I learned

- **Start from the funnel, not the tool.** Clear goals and metrics came before any automation.
- **Guardrails are features.** Deciding where a human approves is what makes it safe to let AI move fast everywhere else.
- **Score for the other side of the table.** Matching on my own terms gave me a long list. Thinking like the recruiter gave me a useful one.
- **Show the next action, not the data.** The app became useful when it opened on what needs me instead of on charts.
- **Iterate on live data.** Thresholds, contact order and message templates all changed because of what the numbers showed.

## Tools

Claude and Claude Code (the agents), GitHub Actions, public careers-site APIs, Python, JavaScript, lit-html, Java (Android), Playwright (testing), Google Sheets, Gmail, LinkedIn, WhatsApp, FullEnrich and Zapier.
