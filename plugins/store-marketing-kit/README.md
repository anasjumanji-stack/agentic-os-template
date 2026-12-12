# store-marketing-kit

Five skills that turn Claude into a marketing employee for a small online store.

| Skill | What it does | Needs |
|---|---|---|
| `social-autopilot` | Writes a week of posts per network and queues them at the best times, as drafts for your approval | Metricool connector (free plan works) |
| `customer-reply-agent` | Answers DMs and WhatsApp in your voice from a knowledge base built from your store; tested before going live | ManyChat + Claude Console key, or a WhatsApp number on a messaging connector |
| `browser-email-campaign` | Drives Mailchimp or Shopify Email in your signed-in browser and stops at Send | Claude in Chrome or the desktop app's browser |
| `ads-and-reports` | Connects Meta's official Ads connector and your store; plain-language reports from any device; ad changes only with your yes | Meta ads MCP (`https://mcp.facebook.com/ads`), store connector |
| `creator-watch` | Checks tracked creator accounts for new posts and updates these skills through a pull request | A browser on your computer, a private repo |

## Credit

The methods behind `social-autopilot`, `customer-reply-agent`, `browser-email-campaign` and
`ads-and-reports` come from the public Instagram series "Claude in Marketing" by
Nada Odeh (@nad.aodeh). These skills are an independent rewrite from her public captions,
extended for e-commerce; they are not her guides and she is not affiliated with this repo.
Tool facts (Metricool MCP, ManyChat's Claude integration, Meta's ads MCP server) were checked
against each vendor's own pages in December 2026.

## Install

Claude Code: add this repo as a marketplace and enable `store-marketing-kit`, or copy
`skills/*` to `~/.claude/skills/`.

## Safety defaults

Nothing is posted, sent or changed in an ad account without the owner's yes for that batch.
No prices, dates or discounts are invented. Keys and passwords never go into chat or files.

MIT licence.

Install line: `/plugin install store-marketing-kit --marketplace anasjumanji-stack/agentic-os-template`
