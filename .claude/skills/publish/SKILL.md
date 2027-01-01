---
name: publish
description: Get exact, current instructions to publish this app (web, desktop, Android, iOS).
argument-hint: "<web | desktop | android | ios | not sure>"
disable-model-invocation: true
---

Produce a publishing plan for this project and target `$ARGUMENTS`.

1. Read `docs/PUBLISH.md` (only the target's section plus "Before any release"), PRD.md and the
   entry point. If the target is unclear, ask: who uses it, on which devices, paid or free.
2. Prices, fees and store rules change. Check every one the plan depends on against the official
   page linked in the guide, and give the date. Mark anything you could not check.
3. Write `docs/release.md`: numbered steps with exact commands and screens for this project,
   marked **you** (accounts, payments, identity, secrets) or **Claude** (builds, config, text),
   then costs, waiting times and a rollback step.
4. Do what is marked Claude only after the user agrees. Never buy, sign up, upload, deploy or
   enter credentials for the user.
