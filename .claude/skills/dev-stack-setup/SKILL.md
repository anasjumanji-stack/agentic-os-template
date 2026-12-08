---
name: "dev-stack-setup"
description: "Use when setting up, checking or using the coding dev stack: Addy Osmani agent-skills, Context7, Graphify, 21st MCP UI components, or Strix security scans."
---

# Dev stack setup (حزمة أدوات البرمجة)

Five add-ons for Claude Code. Install once, then use the right one per task.
Reply to the user in Arabic, short. Commands stay in English inside code blocks.

## 0. Before installing
- Run commands in a terminal **inside the project folder** (cd first).
- Needs: Node 18+ (npx), Python 3.10+ (Graphify), Docker running (Strix).
- Keys (Context7, 21st, Strix LLM): put them in env vars or a `.env` that is in `.gitignore`. Never paste a key in chat or commit it. For bots/automations use `agent-vault-secrets`.
- After installing anything: fully quit Claude Code and reopen it, then run `claude mcp list` and `/plugin` to confirm.
- Commands change often. If one fails, check the tool's README (via Context7 or WebFetch) before retrying.

## 1. Agent Skills (Addy Osmani) — engineering workflow
What: ~25 skills + slash commands covering spec → plan → build → test → review → ship. Skills auto-trigger by task.

Install (inside Claude Code, not the shell):
```
/plugin marketplace add addyosmani/agent-skills
/plugin install agent-skills@addy-agent-skills
```
Alternative (shell, any agent): `npx skills add addyosmani/agent-skills` (`--list` to browse first, `--skill <name>` for one).
SSH error on install: `git config --global url."https://github.com/".insteadOf "git@github.com:"`

Use: `/spec` `/plan` `/build` `/test` `/review` `/code-simplify` `/ship` `/webperf`.
Overlap: superpowers plugin already does planning/TDD/debugging. Pick one workflow per project to avoid two sets of rules fighting.

## 2. Context7 — current library docs
Install (pick one):
```bash
npx ctx7 setup --claude          # easiest: OAuth, key, MCP + rule
# or remote MCP with key from env
claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp --header "CONTEXT7_API_KEY: $CONTEXT7_API_KEY"
```
Works without a key at low rate limits; free key raises them.
Use: follow the `context7-docs` skill (resolve-library-id → query-docs, one narrow topic per query).

## 3. Graphify — knowledge graph of the codebase
Install:
```bash
pip install graphifyy && graphify install   # PyPI name has double y
```
Then in Claude Code, inside the project: `/graphify .`
Make Claude always read the graph first (once per project):
```bash
graphify claude install    # adds CLAUDE.md rules + PreToolUse hook; undo: graphify claude uninstall
```
Output: `graphify-out/` (read `GRAPH_REPORT.md` first). Add `graphify-out/cache/` to `.gitignore`.
Rebuild after big changes. Worth it on large repos; skip on tiny ones.

## 4. 21st MCP (formerly Magic MCP) — UI components
What: search and install 12,000+ React/Tailwind components from 21st.dev.
Install (get a key at 21st.dev/mcp; old Magic keys no longer work):
```bash
npx @21st-dev/cli@latest init --client claude
```
Use: ask for a specific component ("pricing table, dark, 3 tiers"), then adapt it to the project's design tokens; don't drop components in unstyled.
Fit: React/Next.js projects. For a Shopify Liquid theme, use components as visual reference only and rebuild in Liquid/CSS.

## 5. Strix — AI pentest of YOUR app
Only test apps the user owns or has written permission to test. Ask before scanning any live URL.
Install + run:
```bash
curl -sSL https://strix.ai/install | bash      # or: pipx install strix-agent
export STRIX_LLM="<provider/model>"            # any LiteLLM model id
export LLM_API_KEY="..."                        # from env, never in chat
strix --target ./ --scan-mode quick             # local code first
strix --target https://staging.your-app.com     # staging, not production
```
Notes: first run pulls a Docker image; results in `strix_runs/<name>`; costs LLM tokens per scan (start with quick mode). It proposes fixes; review every patch before merging, never auto-merge.
CI: `strix -n -t ./ --scan-mode quick --scope-mode diff --diff-base origin/main` on pull requests.

## Which tool for which task
| Task | Tool |
|---|---|
| New feature end to end | Agent Skills `/spec` → `/plan` → `/build` |
| Code using a library/API | Context7 |
| "How is this project wired?", big refactor | Graphify |
| New UI section/page in React | 21st MCP |
| Before launch / after auth or payment changes | Strix (staging) |

## Verify checklist
1. `claude mcp list` shows context7 and 21st as connected.
2. `/plugin` shows agent-skills installed.
3. `graphify-out/GRAPH_REPORT.md` exists in the project.
4. `strix --help` runs and Docker is up.
Report to the user only what passed and what failed, with the fix for each failure.