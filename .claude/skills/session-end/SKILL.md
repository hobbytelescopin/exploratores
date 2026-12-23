---
description: Close an Exploratores work session with the standard wrap-up. Run only when the owner types /session-end.
disable-model-invocation: true
---

# Session end

1. Run the test suite, if one exists, and report what passed and failed.
2. Give the owner a short summary:
   - The goal, and whether its "done when" was met.
   - What changed, file by file, in plain language.
   - What the owner learned, in two or three bullets.
   - What is verified and what is still assumed.
3. Add any decisions made this session to `docs/decisions.md`: date, decision, reason.
4. Append an entry to `docs/session-log.md` (create it if needed):

   ```
   ## YYYY-MM-DD
   Goal:
   Outcome:
   Summary:
   Changes:
   Open questions:
   Parking lot:
   Suggested next goal:
   ```

5. Write a plain-English summary of everything done this session, step by step: what we did, why, what we found, and what each new concept means. Write it for a smart engineer new to astronomy, with no jargon left undefined. Include it in the `docs/session-log.md` entry under "Summary:". No quiz questions.
6. Update `docs/build-log.md`, the informal story of how the project is built. Look back over the session and add only high-level material: big or architectural questions the owner asked, turning points, surprises, mistakes worth telling, and lessons about working with agents. A few lines is plenty; skip it if nothing qualifies.
7. Show the proposed commit message, and commit and push only after the owner approves.
