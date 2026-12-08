---
name: founder
description: Test a business idea, a new product line or a store before spending money - a three-lens board vote, competitor map, a simulated buyer panel, pricing range, offer stack, unit economics (margin, break-even, cash needed), 30-day marketing, brand, operations, launch plan and a business plan whose verdict is computed from the numbers. Use when the user asks "would this sell", "is this profitable", "test my idea", "who are my competitors", "how much should I charge", "find my margins", "break-even", "business plan", "launch plan", or wants to validate a product before stocking it, even if they never say "founder".
---

# Founder (فحص المشروع قبل الصرف)

Eleven stages that test a business before money goes out. Each stage writes
files into a `founder/` folder and reads what earlier stages wrote, so they
build on each other. Any stage also runs on its own.

```
board -> competitors -> consumer -> pricing -> offer -> cfo -> marketing -> brand -> ops -> launch -> plan
```

`<skill>` below means this skill's base directory (printed when the skill
loads). The four tools are standard-library Python 3.8+, no network, no
installs: `<skill>/scripts/unit_economics.py`, `panel.py`,
`van_westendorp.py`, `compile.py`.

## Pick the stage

Read only the reference file for the stage you run.

| The user wants | Stage | Read |
|---|---|---|
| "Is this a good idea?", a first verdict | board | `references/board.md` (+ `references/lenses.md`) |
| Who else sells this, the gap | competitors | `references/competitors.md` |
| Would people buy it, why not | consumer | `references/consumer.md` |
| What price | pricing | `references/pricing.md` |
| Why people say no, a better offer | offer | `references/offer.md` |
| Margins, break-even, cash needed | cfo | `references/cfo.md` |
| How to get customers, ads, hooks | marketing | `references/marketing.md` |
| Name, voice, look | brand | `references/brand.md` |
| Suppliers, staff, routines, permits | ops | `references/ops.md` |
| Test, countdown, launch day | launch | `references/launch.md` |
| One plan with a verdict | plan | `references/plan.md` |

No stage named and the idea is new: start with board, then say which stage
comes next. "Just tell me fast if it's worth it": run board, then consumer
with `--quick`, then cfo, and stop there.

## Before any stage

1. **The idea file.** Everything reads `founder/idea.md`. If it is missing,
   write it from the conversation (format in `references/board.md`, step 0).
   Ask for at most three missing essentials in one message: the customer,
   the product and its price, the place or channel.
2. **The market.** Find out the country, city or channel and the currency.
   Never assume US dollars or US rules. Put the currency in
   `founder/numbers.json` (`"currency": "JD"`) and `founder/customer.json`.
   Look up anything local that changes the numbers (sales tax, delivery
   fees, card or cash-on-delivery fees, wages, permits) from official or
   company sources, with links. Examples for an online store in Jordan:
   `examples/numbers.ecommerce.json`, `customer.ecommerce.json`,
   `pitch.ecommerce.md` (invented numbers, labelled as such).
3. **Language.** Reply in the user's language. Files can stay in the user's
   language too; keep JSON keys and script arguments in English.

## Rules for every stage

- **No invented facts.** No made-up competitor, price, review, market size
  or quote. Public sources only, each fact linked. An estimate is marked as
  an estimate with its reasoning. A missing number is an open question with
  the stage that answers it.
- **Numbers come from the tools.** Margins, break-even, price range and the
  verdict are computed by the scripts, never written by hand or rounded
  into a pass.
- **Simulated buyers are research, not customers.** Models lean agreeable, so
  the panel's buy rate is an upper bound. Panel quotes are never used as
  testimonials or in ads. Real buyers (a pre-sale, a waitlist, a test ad
  with a price) beat the panel every time.
- **Published frameworks, not people.** The board applies short summaries of
  published ideas. It never speaks as their authors, quotes them or claims
  they would endorse anything.
- **Honest marketing.** No fake reviews, scarcity, countdowns, "was" prices,
  follower counts or "as seen on". Disclose paid partnerships.
- **Not financial, legal or tax advice.** Say it once where money, permits,
  trademarks or tax come up, and name who confirms it (accountant, lawyer,
  the authority).

## Sub-agents

The board (3 members) and the consumer panel (one buyer each) work best as
independent sub-agents, because a buyer who can see the other answers, or
the moderator's hopes, stops being a fair test. Use the Agent tool when it
exists. Before a big panel, say how many sub-agent calls it means and offer
`--quick` (20 buyers) first.

No sub-agent tool in this session: say so in one line, then run the members
or buyers yourself one at a time, each from its own brief only, without
rereading earlier answers, and label the result "single-agent run, less
independent". Never tune an answer toward a result.

## Delivering

In a project folder (Claude Code), the files in `founder/` are the output.
In a chat session where the user cannot see your working folder, end each
stage with the short result in the reply and send the key file; for the
final plan, make it a document the user can open and share (a Docs
artifact when available, otherwise the markdown file). Keep the markdown in
`founder/` as the source the next stage reads.

## Credit

Adapted from "founder-skill" by Jake Schincariol (MIT, see `LICENSE`).
Changes: one skill instead of eleven, any currency and language, monthly
incomes, a sub-agent fallback, local-market checks, an online-store example.
