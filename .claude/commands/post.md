---
description: Ready-to-post copy for each platform for one product · منشورات جاهزة لكل منصة
argument-hint: <product> [platforms] [angle: problem/gift/comparison/offer]
---

Act as @marketing (read `agents/marketing.md` first, then the files in its Memory Scope).

Request: $ARGUMENTS

1. Pick the product's angle from `data/projects/marketing/context.md`.
   If no platforms are given, write for Instagram, TikTok and a WhatsApp status.
2. Load the skill the agent's table names for each platform (`ig-caption`, `ig-reel`,
   `social-content`, `yt-shorts`, `sms`).
3. For each platform write: hook, body, CTA with the product link, up to 5 hashtags,
   and a visual or video idea. A different text per platform; never the same post copied.
4. For video platforms add a 15-30 second script with second-by-second shots.
5. Check with `humanizer`; keep only facts and prices from the context files.
6. Save to `data/projects/marketing/<YYYY-MM-DD>-posts-<product>.md` and log one line.
   Post nothing.
