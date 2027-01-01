# The factory: roles, models, tokens

## Who does what

| Role | Runs on | Costs | Why |
|---|---|---|---|
| Architect | Claude Code, `opusplan`: Opus in plan mode, Sonnet otherwise | subscription | Design decides quality. |
| Coder, tester, docs | `factory work` → pi + `df-local` | free | Small, fully specified tasks with a test. |
| Escalation | `coder` agent (Sonnet) | subscription | After two local failures, or judgment needed. |
| Reviewer | `reviewer` agent (Opus), read-only | subscription | Independent check against PRD.md. |
| Private analyst | pi + `df-local`, offline | free | Cloud models must not see the data. |

"Dark" here means unattended between your decisions: you approve the spec, and you commit,
release data and publish. Those gates are deliberate.

## Token rules (in order of effect)

1. `/clear` between milestones. A long context is re-sent on every turn.
2. Delegate with `/factory`: Claude writes a 25-line task file and reads a few lines of result.
3. Stay on `opusplan`. Use `/model opus` for `/spec` or a hard bug, then switch back.
4. Use plan mode (`Shift+Tab`) for architecture; that is where Opus runs.
5. `/effort medium` for routine work, `high` for hard problems.
6. Do not delegate what is smaller than its task file: a one-line fix is cheaper done directly.
7. Check `/usage` and `/context all` when a session feels expensive.

The factory adds nothing to Claude's context until used: `/factory` and `/publish` are
user-invoked skills, and Claude does not load herdr's skill.

Claude asks once before it first runs `factory work`; choose "always allow" if you want
unattended milestones (the command and its workers stay inside the sandbox).

## Is the local coder good enough?

Measured on 2027-01-01 on an M3 with 24 GB: `gemma4:12b-mlx` fixed a one-function bug against its
test in 70 to 450 s (same steps, slower under memory pressure), and summed a two-line private
file correctly. That is all that was measured.
Expect failures on multi-file or vague tasks. If most `/factory` tasks escalate, local delegation
costs more than it saves (Claude writes the task file, then does the work): stop using it, or
point workers at a better model.

## Models

| Model | Size | On 24 GB |
|---|---|---|
| `gemma4:12b-mlx` (default) | 7.7 GB | Fits; about 12 GB once loaded. Close heavy apps when workers run. |
| `gemma4:e4b-mlx` | 9.5 GB | Fits; larger download, fewer parameters. |
| `muse-glimmer:30b` / `muse-glimmer-1.5:30b` | 17–19 GB | Not realistic next to your apps. Use with 48 GB+. |
| `mistral-5-nano` | 53 GB+ | Does not fit. |

- Other local base model: `factory install --base <ollama tag>`.
- Cloud worker (never used for private data): log pi in to a provider inside the worker profile,
  `PI_CODING_AGENT_DIR=~/.darkfactory/worker pi auth login <provider>`, then set
  `DF_WORKER_MODEL=<provider>/<model>` before `factory cockpit`.

## Herdr

- `factory cockpit` creates one workspace per repository. Close it when done.
- Herdr shows agent state from the screen. Because cloud agents cannot reach herdr's socket,
  Claude's session is not restored by herdr after a restart: use `claude --resume` via
  `factory cloud --resume`.
- Claude does not drive herdr. A socket client can open an unsandboxed pane and read every pane.

## Troubleshooting

| Symptom | Fix |
|---|---|
| "Blocked: this session can read your private vault" | Start with `factory cloud`, not `claude`. |
| `Operation not permitted` | The sandbox working. Do that step in a normal terminal. |
| `brew`, `uv tool install` or Claude self-update fail inside | Same: run them outside. |
| Login expired | `claude auth login` in a normal terminal. |
| Worker hangs or times out | `ollama ps`, free memory; smaller task; `--timeout 900` in a background command. |
| Changed `scripts/factory.py` | Review it, then rerun `factory.py install` outside the sandbox. |
