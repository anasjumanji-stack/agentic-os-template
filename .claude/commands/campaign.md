---
description: Full marketing campaign for one product, idea, ads, budget, KPIs · حملة تسويقية كاملة
argument-hint: <product or goal> [budget] [duration] [channels]
---

Act as @marketing (read `agents/marketing.md` first, then the files in its Memory Scope).

Request: $ARGUMENTS

1. Fill the campaign brief from `data/projects/marketing/context.md` and
   `data/projects/commerce.md`. List what is still missing (budget, duration, channels) and
   ask for it in one message before writing, unless it was given above.
2. Load `marketing-campaign`; load `ad-creative` for the ad and `offers` if an offer is involved.
3. Write the campaign in the agent's "Output for a campaign" format, in the language and
   dialect set in the context file.
4. Check the copy with `humanizer`. Remove any price, discount, delivery time or claim that is
   not in the context files.
5. Save to `data/projects/marketing/<YYYY-MM-DD>-<name>.md` and add one line to today's daily log.
6. Publish nothing and spend nothing. End with what the owner needs to do next.
