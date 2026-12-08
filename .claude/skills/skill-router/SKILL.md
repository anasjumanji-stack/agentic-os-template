---
name: "skill-router"
description: "Use at the start of every task (store, coding, trading, design, video, exam, any request) to pick and load the right skills before acting, so no matching skill is skipped."
---

# Skill router (وكيل استدعاء المهارات)

Run this before doing the work on any request.

## Steps

1. Name the task in one line: what is the deliverable and which area (store, code, trading, design, video, exam, research...).
2. Scan the available skills list and pick every skill whose description matches. Prefer the user's own skills first, then plugin skills, then built-in ones.
3. Load each picked skill with the Skill tool, in this order: process skills first (planning, debugging, research), then domain skills, then output-format skills (docs, slides, xlsx, pdf).
4. Follow the loaded skills' instructions to do the task. Do not narrate the routing to the user; just do the work.
5. If no skill matches, do the task directly. If a missing skill would clearly help and recur, offer once to make one.

## Routing map (example, edit for your own work)

| Request about | Skills to look for |
|---|---|
| Online store, products, payments, store speed | store MCP tools, `frontend-repos`, SEO skills |
| Testing a business idea or a new product before stocking it, pricing, margins, break-even, launch plan, business plan | `founder` (pick the stage; set your currency) |
| Social media posts, Reels, TikTok, Instagram | social-media and design skills |
| React, TypeScript, website code, system design | `frontend-design`, `context7-docs`, planning/debugging skills |
| Writing or fixing code with the least code, code review, repo audit, deferred shortcuts | `ponytail` (review / audit / debt are inside it); `napkin` when working inside a repo |
| Installing Agent Skills / Context7 / Graphify / 21st MCP / Strix / claude-mem / Ponytail plugin | `dev-stack-setup` |
| Understanding a large codebase, big refactor | `dev-stack-setup` (Graphify section) |
| New React UI components / sections | `dev-stack-setup` (21st MCP section), `frontend-design` |
| Security check of your own app before launch | `dev-stack-setup` (Strix section) |
| Pine Script, TradingView | Pine Script / chart skills, TradingView MCP tools |
| Documents, sheets, slides, PDFs | `docx` / `xlsx` / `pptx` / `pdf` skills |
| API keys / secrets for bots and automations | a secrets-vault skill; never paste keys in chat |

## Rules

- Load a skill only if it fits; loading an unrelated skill wastes time.
- Max 3–4 skills per task; if more match, keep the most specific ones.
- Connected tools beat rebuilding by hand: check for an MCP tool before writing a script or using a browser.
- A skill's own instructions override this router for that task.
- Reply in the user's language, short and practical.