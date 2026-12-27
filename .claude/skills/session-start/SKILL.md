---
description: Start an Exploratores work session using the owner's seven-rule playbook. Run only when the owner types /session-start.
disable-model-invocation: true
---

# Session start

1. Run `git pull` if the working tree is clean, so work from other machines and cloud sessions is included. If it isn't clean, tell the owner first. Then read `CLAUDE.md`, `docs/owner-profile.md`, the latest entry in `docs/session-log.md` and the recent entries in `docs/decisions.md`. If a file doesn't exist yet, say so and continue.
2. Tell the owner where we left off in three short bullets: what was done last time, what's open, and the suggested next goal.
3. Ask for the session card if the owner hasn't given it. Offer a suggested goal from the open items.

   ```
   Goal: one outcome for this session
   Done when: a check that proves it worked
   Context: files or links to read first
   Constraints: time available, cost, what not to touch
   Mode: plan first, or just do it
   Teach: yes or no
   ```

4. If the mode is "plan first," or the task is more than a small fix, write a short numbered plan and wait for approval before changing any code.
5. Remind yourself of the rules for the rest of the session:
   - Stay on the one goal. Put new ideas in a "Parking lot" list instead of starting them.
   - Mark claims as verified (checked by code, a test or a cited source) or assumed.
   - When teaching is on, explain each new concept as it comes up. No quiz questions: the owner learns from the plain-English summary at session end.
   - Ask for exact error text or a screenshot when something fails.
   - Keep steps small so the owner can stop at any point.
