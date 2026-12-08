---
name: "context7-docs"
description: "Use when writing or debugging code that depends on a library, framework or API whose current docs or version matter; pulls fresh docs via Context7 instead of memory."
---

# Context7 docs lookup

Goal: never write library code from memory when the version or API may have changed.

## When to use
- Any code using a third-party library, SDK, framework or API (Pine Script, Shopify, Next.js, Supabase, broker APIs, etc.).
- Error messages that mention deprecated/unknown functions or options.
- The user names a version (v5, v6, 2025-10...).

## Steps
1. Identify the exact library and version from the user's code, package.json, requirements.txt, or the `//@version=` line.
2. Call Context7 `resolve-library-id` with the library name. If several match, pick the official repo (highest trust / most snippets); say which one you picked.
3. Call `query-docs` with a narrow topic (the function, hook or error), not the whole library. Keep tokens small; ask a second narrow query instead of one huge one.
4. Write the code against what the docs returned. If docs and memory disagree, the docs win.
5. In the answer, add one line: which library/version the code targets.

## Pass the version
- If the project names a version (package.json, lockfile, `//@version=6`), pass it as `version` in `query-docs`, and pass `language` when known. Check which version Context7 actually served.
- Max 3 `query-docs` calls per question.

## If Context7 is not connected
- Say so in one line, then fall back to WebFetch of the official docs page. Do not guess APIs.
- To install it in Claude Code (inside the project folder), then restart Claude Code:
```bash
npx ctx7 setup --claude
# or: claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp --header "CONTEXT7_API_KEY: $CONTEXT7_API_KEY"
```
- Keep the API key in an env var; never paste it in chat. Full stack setup: `dev-stack-setup` skill.

## Rules
- Do not paste long doc sections to the user; use them to write correct code.
- Code must be runnable: imports, versions, and config included.
- If the library is not in Context7, say so and use the official docs site.