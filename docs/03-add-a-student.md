# Add a student

1. `cp -r students/TEMPLATE students/<name>`
2. Fill `students/<name>/profile.md` — especially "Known failure modes"; these drive the Try-Next queue.
3. Seed `students/<name>/toolkit.md` — add a few starting tools at ⬜, then run `/try-next <name>` to build the queue.
4. Start a session: `./bin/start <name>`.

Note: `catalog.md` and `AGENTS.md` are shared across all students and never edited per student.
