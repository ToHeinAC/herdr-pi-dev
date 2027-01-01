# herdr-pi-dev

A GitHub template for a small "dark software factory" on one Mac: Claude Code (Opus) designs and
reviews, cheap or local workers in [pi](https://pi.dev) type, [herdr](https://herdr.dev) is the
cockpit, and private data is analysed only by a local model that cloud agents cannot reach.
Built on [claude-dev-schema](https://github.com/ToHeinAC/claude-dev-schema): same spec-first loop,
same quality gate.

## Setup

Needs macOS, [uv](https://docs.astral.sh/uv/), git, Claude Code, pi, herdr and
[Ollama](https://ollama.com).

```bash
ollama pull gemma4:12b-mlx                      # the local model
uv sync && uv run pre-commit install
python3 scripts/factory.py install              # ~/.darkfactory and ~/DarkFactoryVault
factory doctor                                  # every line must say ok
```

Then, inside `herdr`, in your project: `factory cockpit`.

```
┌───────────────────────────┬──────────────────────┐
│ architect ☁               │ private 🔒           │
│ Claude Code, sandboxed:   │ pi + local model,    │
│ no vault, no herdr        │ offline, in the vault│
│                           ├──────────────────────┤
│                           │ workers (live log)   │
└───────────────────────────┴──────────────────────┘
```

## Daily use

| You want | Type |
|---|---|
| Plan a product | `/model opus`, `/spec <idea>`, then `/model opusplan` |
| Build a milestone | `/clear`, `/factory M1` |
| Commit | `/commit-git` |
| Publish it | `/publish web` (or `desktop`, `android`, `ios`) |
| Analyse private files | put them in `~/DarkFactoryVault/inbox/`, ask the private pane |
| Give Claude a safe result | `factory release <file>` (you read it, then confirm) |
| Run your app on private data | `factory run -- <command>` |

## Docs

- [docs/FACTORY.md](docs/FACTORY.md): roles, models, token rules, troubleshooting.
- [docs/PRIVACY.md](docs/PRIVACY.md): what the boundary guarantees **and what it does not**. Read
  it before you put real data in the vault.
- [docs/PUBLISH.md](docs/PUBLISH.md): web (Hostinger), desktop, Android, iOS, legal duties.
- [docs/PLAYBOOK.md](docs/PLAYBOOK.md), [docs/HOWTO.md](docs/HOWTO.md),
  [docs/architecture.md](docs/architecture.md): the base template's workflow, gate and skills.

## Credits and license

Apache-2.0, see [LICENSE](LICENSE). Third-party material:
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
