---
name: career-job-agent
description: Job-search agent rules. Use in every scheduled run (scan and apply, outreach, reply check) before doing any work.
---

# Job-search agent

Every scheduled run is a fresh session with no chat history. This skill is the first thing it loads, so the rules travel with the agent instead of living in a long chat.

1. Read the core rules: `agent/RULES.md`.
2. Read only the file for this run's task:
   - scan and apply: `agent/tasks/scan.md`, then `agent/tasks/apply.md`
   - outreach: `agent/tasks/outreach.md`
   - reply check: `agent/tasks/replies.md`
3. Write any message from `agent/templates.md`.
4. Score roles with `scanner/score.py`.

If the bundled copies and the live project files differ, the live project files win.

The private version of this skill also carries my form answers, signature and sheet IDs. They are left out here.
