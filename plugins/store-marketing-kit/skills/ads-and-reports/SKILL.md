---
name: ads-and-reports
description: Connect Claude to Meta's official Ads connector and to the store and social analytics, then pull campaign and sales numbers into a short report from any device, and suggest (never apply without a yes) ad changes. Use when the user asks how a campaign or the store is doing, wants a report for a client or himself, "اسحب أرقام الحملة", "ملخص الأداء", or wants Claude to act as a marketing employee in Meta Ads Manager.
---

# Ads and reports

Claude as the marketing employee who pulls the numbers, explains them in plain words and
prepares the next move, from the laptop or the phone.

Method source: the public Instagram reels by Nada Odeh (@nad.aodeh) on connecting Claude to
Meta Ads Manager and lesson 6 of her "Claude in Marketing" series (campaign summary for a
client from the phone). Rewritten and extended here; not affiliated with her.

## Connect

- **Meta Ads (official)**: Meta's ads MCP server, `https://mcp.facebook.com/ads`.
  claude.ai or the desktop app: Settings → Connectors → Add custom connector → paste the
  URL → sign in with Facebook. Claude Code:
  `claude mcp add --transport http meta-ads https://mcp.facebook.com/ads`.
  It is in open beta and not every ad account has it yet. Meta asks for authorization on any
  change to the account.
- **Store**: the commerce connector (Shopify) for sales, orders and sessions.
- **Social**: the Metricool connector (organic reach and best times) or another analytics connector.

## Report (any device)

1. Ask: which account or campaign, which period (default last 7 days vs the 7 before).
2. Pull only real figures: spend, impressions, clicks, CTR, cost per click, purchases or
   messages, cost per result, ROAS; store orders and revenue for the same dates; top post.
3. Write 5 lines: what happened, the best and worst ad or post, the likely reason (labelled
   as a guess), the one change to try, what to watch next week.
4. Client version: same numbers, no jargon, one chart or table, sent only after the owner reads it.
5. If a figure is missing say "غير متوفر"; never estimate it.

## Changes to ads

Claude may draft: new audiences, budget shifts, pausing an ad with cost per result above
target, new ad text. Every change to a live account (budget, status, audience, new ad)
waits for the owner's yes for that exact change; new campaigns are created paused.
Paid ads only when the owner asks for paid ads.
