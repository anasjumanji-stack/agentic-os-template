---
name: napkin
description: Keep a short, curated runbook of hard-won lessons for one code repo at .claude/napkin.md - read it before working in that repo and add a rule when a mistake, a user correction or a surprising tool behaviour is likely to recur. Use at the start of coding work inside a project folder (Claude Code, or any session with a repo checked out), when the user corrects the same thing twice, says "remember this for this repo", "don't do that again here", or asks what was learned in this project.
---

# Napkin (دفتر دروس المشروع)

A per-repo runbook that makes the next session in this repo faster and less
error-prone. Not a diary: a short list of rules, each with what to do
instead. It lives at `.claude/napkin.md` in the repo root.

## When it applies

- You are working in a repo or project folder you can write to. Plain chat
  with no repo: skip this skill.
- Personal preferences that hold everywhere (language, tone, format) belong
  in Claude's memory or the user's CLAUDE.md, not here. The napkin holds what
  is true about this repo and its tools.

## Session start

Read `.claude/napkin.md` before the first change and apply it silently; do
not announce that you read it. If it does not exist, create it only when
there is a first lesson worth writing, from this template:

```markdown
# Napkin: <repo name>

## Execution & validation
1. **[YYYY-MM-DD] Short rule**
   Do instead: the concrete, repeatable action.

## Shell & tooling

## Domain guardrails

## User directives (for this repo)
```

Adapt the categories to the repo (a Shopify theme might have "Theme &
Liquid", a trading bot "Broker & webhooks"); keep the shape.

## What earns a line

Add a rule while you work, as soon as you learn it, when it is likely to
come up again:

- A mistake that cost time (yours or a tool's) and how to avoid it.
- A correction the user made about how things are done here.
- A surprising behaviour of this repo, its build, its APIs or its tools.
- A tactic that worked where the obvious one failed.

Not worth a line: one-off events, timelines, long postmortems, anything
without a "Do instead", and anything already in the README or CLAUDE.md.

Each entry: a date, a short rule title, and a `Do instead:` line. Example:

```markdown
1. **[2026-12-08] `rg` fails on giant expanded path lists**
   Do instead: run `rg` on directory roots, or loop over files with `while IFS= read -r`.
```

## Curation (when you edit, not every read)

- Keep each category sorted by importance, most important first.
- Max 10 items per category; over that, drop the lowest.
- Merge duplicates, delete rules that are stale or no longer true.
- Fewer high-signal rules beat broad coverage.

## Safety

- Never write secrets: API keys, tokens, passwords, webhook URLs with keys,
  account numbers, customer names or contact details. Write where the secret
  lives ("key is in `.env` as `SHOPIFY_TOKEN`"), never the value.
- The napkin may be committed. Private repo: committing is fine and lets
  other agents benefit. Public repo: keep personal details out, or add
  `.claude/napkin.md` to `.gitignore`; ask the user once which they want.

## Telling the user

Reading is silent. When you add or remove a rule, say so in one short line
at the end of your reply ("Napkin: added a rule about X"), so the user can
veto it.

## Credit

Adapted from napkin by blader (MIT, see `LICENSE`). Changes: triggers on repo
work instead of every session, curation on edit, a secrets rule, a split
from Claude's memory, a visible one-line note when a rule is added.
