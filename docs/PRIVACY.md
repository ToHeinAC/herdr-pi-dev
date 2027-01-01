# Private data: guarantees and limits

Rule: cloud agents must not read, write or delete private data. Instructions in a prompt cannot
guarantee that, so macOS enforces it (`sandbox-exec`, profiles in `scripts/factory.py`).

## Where data goes

```
~/DarkFactoryVault/inbox   you put private files here
~/DarkFactoryVault/outbox  the local analyst writes results
        │  factory release <file>   (you read it and type 'release')
        ▼
<repo>/inbox/              gitignored; cloud agents may read it
```

The vault is outside every repository. Add other private folders, one per line, to
`~/.darkfactory/private-paths` and restart the session.

## What is enforced

| Process | Cannot | Checked by |
|---|---|---|
| `factory cloud` and all its children, workers included | read, write or delete the vault and listed folders; read herdr's socket and files, the analyst's sessions, Ollama logs; write to places that run code later (`~/.pi`, shell rc files, git hooks, LaunchAgents, Homebrew); `open`, AppleScript, `launchctl`; rename a parent of any of these; connect to port 8765 | `factory doctor`, `tests/test_factory.py` |
| `factory private`, `factory run` | reach any network except Ollama on localhost; serve on any port but 8765; write outside the vault | same |

The analyst has no shell, extensions, MCP servers or context files, so text inside a private file
has little to act with. `--bash` adds a shell, still offline.

## What is not guaranteed

- **Only the factory commands are sandboxed.** Plain `claude`, an IDE, Claude desktop or any
  other tool has your full rights. A hook blocks prompts in plain Claude Code in this template,
  and deny rules cover its file tools; neither exists in other projects or tools.
- **Code written by a cloud agent runs with your rights when you run it.** To run it on private
  data use `factory run -- ...` (offline). Tests, `git commit` or `uv run` in a normal terminal
  are unsandboxed: review the diff first, or do them inside the Claude session.
- **A released file is public to the cloud.** Release aggregates and schemas, never rows. A local
  model can copy personal values into a "summary"; only your reading catches that.
- **Local is not automatically local.** Ollama can serve cloud models. Set `OLLAMA_NO_CLOUD=1`
  for the Ollama server (`launchctl setenv OLLAMA_NO_CLOUD 1`, then restart Ollama).
- **This is a deny list, not a separate machine.** `sandbox-exec` is deprecated by Apple (it
  still works on your macOS; `factory doctor` proves it after each update). A deny list can miss a
  route. For data where a leak would be serious (health, client data under contract), use a
  separate macOS user or machine for it.
- Do not paste private data into the architect pane, and do not give factory sessions browser,
  computer-use or IDE connections.
- Backups, Spotlight, iCloud sync and disk encryption are yours: keep the vault out of synced
  folders and turn on FileVault.

## Private data in the software you build

Build against synthetic fixtures. To tell Claude the shape of real data, have the analyst write a
schema (column names, types, counts) to `outbox/`, check it, and release it. A web app that shows
private data locally must listen on `127.0.0.1:8765`, for example
`factory run -- .venv/bin/streamlit run app.py --server.address=127.0.0.1 --server.port=8765`.
