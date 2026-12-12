# The 25, as installed and measured on 2026-12-09

Always-on = tokens added to every session while the plugin is on (`claude plugin details`); hook output is extra
(Ponytail ~0.7k, superpowers ~0.9k at session start). Nothing here is bundled: every plugin is fetched from its own
marketplace by the installer, so each keeps its own licence.

## The 5 from the video

| # | Plugin | Install id | Version | State | Always-on | What it holds | Licence |
|---|---|---|---|---|---|---|---|
| 1 | Ponytail | `ponytail@ponytail` (marketplace `DietrichGebert/ponytail`) | 5.3.3 | on | ~430 | 6 skills (mode, review, audit, debt, gain, help); hooks SessionStart / SubagentStart / UserPromptSubmit in Node (~30 ms per prompt, no network); optional webhook left empty | MIT |
| 2 | Unslop | `unslop@heydamir` (marketplace `heydamir/unslop`) | git 8091f22 | on | ~171 | 1 skill + Node scripts (page snapshot, before/after story video needing Playwright + ffmpeg); RTL and CJK notes | CC BY 4.0 |
| 3 | Elephant-Goldfish Model | `egm@egm` (marketplace `google/elephant-goldfish-model`) | 0.2.0 | on | ~735 | 8 skills (brainstorm, draft, review, review-loop, resolve, lite, drift-report, bootstrap) + 10 reviewer agents | Apache-2.0 |
| 4 | Agent Reach | CLI from `github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip` via `uv tool install`, then `agent-reach setup` | 1.6.1 | on | skill description only | CLI + skill linked into `~/.claude/skills/agent-reach`; default channels web, github, youtube, bilibili, v2ex (no login); 9 optional/experimental login channels not added | MIT |
| 5 | Claude Code Setup | `claude-code-setup@claude-plugins-official` | 1.0.1 | on | ~101 | 1 read-only skill: recommends hooks, skills, MCP servers, subagents, commands for a repo | Apache-2.0 |

## The 20 from the guide (all from `anthropics/claude-plugins-official`)

| # | Plugin | Version | State | Always-on | What it holds | Licence |
|---|---|---|---|---|---|---|
| 6 | superpowers | 7.0.2 | off | ~706 (+~0.9k at session start) | 15 skills (brainstorming, writing-plans, TDD, systematic-debugging, subagent-driven-development...) + SessionStart hook | MIT (obra/superpowers) |
| 7 | frontend-design | 1.1.1 | on | ~59 | 1 skill | Apache-2.0 |
| 8 | code-review | 1.0.1 | on | ~13 | `/code-review` | Apache-2.0 |
| 9 | feature-dev | 1.0.1 | on | ~194 | `/feature-dev` + explorer / architect / reviewer agents | Apache-2.0 |
| 10 | code-simplifier | 1.0.0 | on | ~47 | 1 agent | Apache-2.0 |
| 11 | security-guidance | 2.0.23 | off | ~0 | 4 hooks: pattern warnings on edits, LLM diff review at turn end, agentic review on commit/push; installs the Agent SDK into `~/.claude/security/` on first run; needs Python | Apache-2.0 |
| 12 | claude-security | 0.13.1 | off | ~1,525 | 6 skills + 17 agents + 5 hooks: scan, threat model, attack surface, patches | Anthropic licence (see its LICENSE) |
| 13 | pr-review-toolkit | 1.0.1 | on | ~1,600 | `/review-pr` + 6 agents | Apache-2.0 |
| 14 | commit-commands | 1.0.1 | on | ~71 | `/commit`, `/commit-push-pr`, `/clean_gone` | Apache-2.0 |
| 15 | hookify | 0.1.1 | off | ~218 | 5 skills + 1 agent + 4 Python hooks reading `.claude/hookify.*.local.md` rules | Apache-2.0 |
| 16 | claude-md-management | 1.0.0 | on | ~116 | claude-md-improver skill + `/revise-claude-md` | Apache-2.0 |
| 17 | skill-creator | git | on | ~87 | 1 skill with evals and description tuning | Apache-2.0 |
| 18 | context7 | git | off | MCP | remote MCP `mcp.context7.com`, no key | marketplace entry |
| 19 | playwright | git | off | MCP | `npx @playwright/mcp@latest` | marketplace entry |
| 20 | chrome-devtools-mcp | 1.11.0 | off | ~524 + MCP | 7 skills (LCP, a11y, memory leaks, cookies...) + Node MCP server | Apache-2.0 |
| 21 | github | git | off | MCP | remote MCP `api.githubcopilot.com/mcp`, needs `GITHUB_PERSONAL_ACCESS_TOKEN` | marketplace entry |
| 22 | figma | 2.2.211 | off | MCP + 17 skills | remote Figma MCP; Figma sign-in | see figma/mcp-server-guide |
| 23 | firecrawl | 2.0.0 | off | ~180 + MCP | 3 skills + MCP; needs Firecrawl account and key | MIT |
| 24 | serena | git | off | MCP | `uvx --from git+https://github.com/oraios/serena serena start-mcp-server` (language servers) | marketplace entry |
| 25 | session-report | git | on | ~46 | 1 skill: HTML report of tokens, cache, subagents, costly prompts from local transcripts | Apache-2.0 |

On total: about 3.7k tokens of descriptions plus ~0.7k of Ponytail session-start text, about 2% of a 200k context.
pr-review-toolkit (1.6k) and egm (0.7k) are the biggest; if context is tight, turn those two off between reviews.

## Sources
- Video: instagram.com/reel/DgYD5kDP1K3 (gennaroautomates, 30 Nov 2026): Ponytail, Agent Reach, Claude Code Setup
  named in the caption; Unslop and Elephant-Goldfish named in the guide's "5 from the video".
- Guide list (public copy with install lines): digitally-create.com/prompt-library/claude-code-plugins-25.
- Every install id was checked against `anthropics/claude-plugins-official` `.claude-plugin/marketplace.json`
  (commit c089d18) and the four third-party repos' own marketplace files.
