---
name: social-autopilot
description: Plan, write and schedule a store's social posts on Facebook, Instagram, YouTube Shorts and TikTok from one chat through the Metricool connector, at each network's best time, each post linking to a product. Use when the user says schedule, queue or publish posts, "post daily", "انشرلي", "جدول المنشورات", wants posts on the Facebook page, Instagram or YouTube, or asks for a week of content that goes out by itself.
---

# Social autopilot

One chat turns a product list into a week of posts that sit in the social scheduler,
timed to each network's best hour, waiting for the owner's approval.

Method source: lesson 4 of the public Instagram series "Claude in Marketing" by Nada Odeh
(@nad.aodeh), where Claude connected to the free Metricool tool scheduled a reel with one
sentence. Rewritten and extended here for an online store; not affiliated with her.

## What it needs

1. **Metricool account** (free plan works: up to 20 scheduled posts, 3 months of data).
   Connect the networks inside Metricool: Facebook page, Instagram (business or creator),
   YouTube channel, TikTok.
2. **Metricool connector in Claude**: Settings → Connectors → Metricool Social Media
   Management (from the directory), or a custom connector with `https://ai.metricool.com/mcp`.
   In Claude Code: `claude mcp add --transport http metricool https://ai.metricool.com/mcp`.
3. **Store data**: a commerce connector (Shopify) or the business context file, so every
   price and link comes from the store, never from memory.

Check first: call the Metricool brand-settings tool. If the tools are missing, say which
connector to switch on and stop; do not fall back to typing passwords anywhere.
Without Metricool, a browser on the owner's own computer can post to a page he is signed
in to, one post at a time, each with his yes.

## Steps

1. **Brief.** Fill this from the context file; ask only for what is missing:
   product(s), goal (visits, messages, orders), audience, channels, tone and language,
   days to cover, hashtags rule.
2. **Pull facts.** For each product: title, current price, product URL, one real benefit
   from its description, one image or video. Skip archived and draft products.
3. **Best times.** Ask Metricool for the best time to post on each network for each day.
   Use them unless the owner fixed hours.
4. **Write per network**, never one text pasted everywhere:
   - Facebook page: 2 to 4 short lines, the benefit, price, product link, a question that invites comments.
   - Instagram: hook line, 3 short lines, call to action "link in bio" or product sticker, 5 to 10 hashtags.
   - YouTube Shorts: title under 60 characters with the main keyword, description with the product link.
   - TikTok: hook in the first 2 seconds of the script, caption under 150 characters, 3 to 5 hashtags.
   Vary the format through the week: product video, before/after, question post,
   bundle offer, customer question answered, behind the scenes.
5. **Humanize.** Run the text through the humanizer skill the repo has (`li-human`
   rules: no em dashes, no AI filler words). Keep the owner's dialect.
6. **Schedule for review.** Create each post in Metricool as a draft or "for review" at its
   best time, with its media and link. Report a table: date, time, network, first line,
   product, status.
7. **Approval.** The owner approves in Metricool or says "اعتمد الكل" for that batch.
   Only an explicit yes for that batch moves posts to scheduled. A yes covers that batch
   only, never later batches.
8. **Learn weekly.** Read last week's metrics per post (reach, clicks, comments). Keep the
   top two formats, drop the weakest, and write the lesson into the content log.

## Prompt that works (marketing brief style)

Tell Claude the thinking, not just the task:
"Goal: [orders/messages]. Audience: [who, where, what problem]. Offer: [product, price,
link]. Proof: [real benefit or review]. Channels: [list]. Tone: [dialect]. Schedule [n]
posts from [date] at Metricool's best times, as drafts for my review."

## Rules

- Never invent a price, discount, delivery time or review. Missing facts → write "غير متوفر" and ask.
- Never publish without the owner's yes for that batch. Drafts and "for review" are fine.
- One link per post, the product page, not the home page.
- Respect each network's rules: no fake giveaways, no engagement bait, no copied media.
- Keep within the Metricool plan limit; say when the queue is full.
