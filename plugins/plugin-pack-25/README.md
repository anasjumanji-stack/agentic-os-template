# plugin-pack-25

The 25 free Claude Code plugins from the "25 Claude Code plugins" reel, checked against their repos and installed in
one go. 13 plugins are turned on, 11 are installed but off until a job needs them (hooks that cost usage, heavy MCP
servers, an account key, or a workflow that clashes with one already in use), and Agent Reach is installed as a CLI with its no-login channels only.

| Part | File |
|---|---|
| Router skill: which plugin for which task, chains, on/off rules | `skills/plugin-pack-25/SKILL.md` |
| The 25 with versions, token cost, contents, licences | `skills/plugin-pack-25/references/catalog.md` |
| One list both installers read | `skills/plugin-pack-25/scripts/pack.json` |
| Windows installer / checker (double-click `install-windows.cmd`) | `skills/plugin-pack-25/scripts/install.ps1` |
| macOS / Linux / WSL installer / checker | `skills/plugin-pack-25/scripts/install.sh` |
| Test: clean install, idempotency, drift repair, hook smoke tests | `tests/test_pack.sh` |

## Install
```powershell
# Windows
powershell -ExecutionPolicy Bypass -File skills\plugin-pack-25\scripts\install.ps1 -InstallUv
powershell -ExecutionPolicy Bypass -File skills\plugin-pack-25\scripts\install.ps1 -Check
```
```sh
# macOS / Linux / WSL
bash skills/plugin-pack-25/scripts/install.sh
bash skills/plugin-pack-25/scripts/install.sh --check
```
The router skill itself comes with the plugin:
```
/plugin install plugin-pack-25 --marketplace anasjumanji-stack/agentic-os-template
```

## Tested (Linux workspace, Claude Code 2.1.339, 2026-12-09)
`tests/test_pack.sh` on an empty home: 4 marketplaces and 24 plugins installed in ~30 s, every plugin in its pack.json
state, `--check` exit 0; a plugin flipped by hand is reported (exit 1) and put back by a rerun; Ponytail's and
superpowers' session-start hooks run and inject their rules (~0.7k and ~0.9k tokens), Ponytail's per-prompt hook
takes ~30 ms; Agent Reach 1.6.1 installed from the GitHub release, `setup` added its five default channels and
linked its skill into `~/.claude/skills`. Live reads (web, YouTube) could not be tried there because the workspace's
network allowlist blocks those hosts; run `agent-reach doctor` on the target machine. `install.ps1` mirrors
`install.sh` line for line and needs a run on Windows.

Licences: `LICENSE` (own files, MIT) and `THIRD_PARTY.md`.
