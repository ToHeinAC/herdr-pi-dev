---
name: factory
description: Build a PRD.md milestone by delegating tasks to cheap local workers, then review.
argument-hint: "<milestone, e.g. M1>"
disable-model-invocation: true
---

Build `$ARGUMENTS` from PRD.md. You design and check; workers type. Every line you read costs the
user tokens.

1. Read the milestone and only the files it touches. Split it into tasks of one to three files.
2. For each task write `.factory/tasks/<n>-<slug>.md`: goal, files to change, signatures,
   expected behavior with edge cases, the test that must pass. A small local model reads it, so
   leave no design decision open. At most 25 lines.
3. Write the acceptance test yourself when it encodes a criterion; it is the worker's contract.
4. Delegate, one task at a time:
   `~/.darkfactory/bin/factory work code .factory/tasks/<file> --verify "uv run pytest <test> -q"`
   Roles: `code`, `test`, `docs`. Use a 600000 ms Bash timeout.
5. `PASS`: check `git diff --stat`, and read a diff only where risk warrants it. `FAIL`: improve
   the task file and retry once, then use the `coder` agent. Never read the worker log in full.
6. Do tasks that need judgment (interfaces, security, concurrency, data loss) with the `coder`
   agent or yourself; do not send them to the local worker.
7. Run the full gate, then have the `reviewer` agent compare the changed files against the
   milestone. Fix what it finds and update the milestone status.
8. Report in five lines: tasks, who did each, escalations, gate result, what is unverified.

If `factory` is not installed, say so and stop; `docs/FACTORY.md` has the setup.
