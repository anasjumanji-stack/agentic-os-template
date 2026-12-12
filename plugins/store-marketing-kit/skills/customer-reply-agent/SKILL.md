---
name: customer-reply-agent
description: Build an AI employee that answers customer questions on Instagram, Facebook Messenger and WhatsApp in the owner's own voice, using only the store's real prices, shipping and policies, with a test before it goes live. Use when the user is tired of answering the same DMs, wants auto-replies, a WhatsApp or Instagram bot, ManyChat with Claude, "رد آلي", "موظف يرد على العملاء", or a sales assistant for the store.
---

# Customer reply agent

A replying assistant that sounds like the owner, answers price, delivery and "does it fit"
questions from a fixed knowledge base, and hands anything else to a human.

Method source: lesson 8 of the public Instagram series "Claude in Marketing" by Nada Odeh
(@nad.aodeh): ManyChat connected to Claude with an API key, answers written by the owner,
"never invent a price or a date", test from a second account. Rewritten and extended here
for an online store; not affiliated with her.

## Pick the route

| Route | Channels | Needs |
|---|---|---|
| ManyChat + Claude (native integration) | Instagram, Facebook, WhatsApp, Telegram | ManyChat account with the channels connected; Claude Console API key |
| WhatsApp agent on a messaging platform connector (for example Bird) | WhatsApp | A WhatsApp Business number connected on that platform |
| n8n or Make workflow | Any | A hosted workflow and the same API key |

ManyChat steps (from ManyChat's help centre): Claude Console → API Keys → Create Key →
copy; ManyChat → Settings → Integrations → Claude → paste → Connect Claude Account.
Then a flow: trigger (keyword, any DM, or comment) → "Claude" action with the prompt below →
save the answer to a custom field (for example `claude_response`) → send it.

The key is a password. Store it with the repo's secrets skill or the platform's own field,
never in chat, a file or a screenshot. Creating the Console key and the ManyChat account
is the owner's step.

## Build the knowledge base (kb.md)

Pull it from the store, not from memory:
- Every active product: name, price with currency, product link, what it fits, 1 benefit.
- Shipping: areas, fees, free-shipping threshold, delivery time as the store's FAQ says it.
- Payment methods, returns, damaged item, order tracking, contact, working hours.
- 10 real questions customers asked, each with the owner's answer.
Mark anything not decided as "unknown: hand over to the owner".

## System prompt template

```
You are [name], who answers customers for [store] on [channels].
Speak like the owner: [dialect, short lines, friendly, no exaggeration, emoji rule].
Answer ONLY from the knowledge base below. If the answer is not there, say you will check
and that the owner will reply soon, and add the tag HANDOFF.
Never invent or change a price, discount, delivery date, stock level or policy.
Never take payment details in chat; send the product link to order.
Keep replies under 60 words. One question back at most.
When someone wants to buy: confirm the product, give its link, mention the shipping rule.
Knowledge base:
[kb.md]
```

## Test before going live

From a second account send at least these and check every reply against kb.md:
price of each product, shipping fee and time to two places, "is it cash on delivery?",
"does it fit [car/size]?", a complaint about a late order, an off-topic question, an attempt
to get a discount, a message in English. Any invented fact → fix the prompt and test again.
Show the owner the test log; the bot goes live only on his yes.

## Run

- Weekly: read the HANDOFF conversations, add the missing answers to kb.md.
- When a price or policy changes in the store, rebuild kb.md the same day.
- The bot never sends broadcasts or first messages; it only replies.
