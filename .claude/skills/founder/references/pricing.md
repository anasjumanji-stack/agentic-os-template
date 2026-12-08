# Stage: pricing

Price is the fastest lever on the margin and the one founders guess most.
Set it from three things you can check: what buyers said, what competitors
charge, and what the business needs to earn.

## Step 1: what buyers said

```bash
python3 <skill>/scripts/van_westendorp.py founder/panel/answers --price 15 --currency JD --out founder/pricing-curve.md
```

Input: the panel's answers folder, or a CSV from a real survey with the
columns `too_cheap, cheap, expensive, too_expensive` (real answers beat
simulated ones every time). It reports:

| point | meaning |
|---|---|
| PMC | below this, too many think it is too cheap to be good |
| OPP | the price with the least resistance either way |
| IPP | as many call it a bargain as call it expensive |
| PME | above this, too many will not buy at all |

PMC to PME is the acceptable range. No panel yet: say so and offer the
consumer stage with `--quick`. Do not invent a range.

## Step 2: what competitors charge

From `founder/competitors.md` (or look them up now from their own price
pages and posts, with links): the price of the nearest substitutes for the
same job. Compare like with like, including delivery, installation and
warranty; a delivered price is not a shelf price.

## Step 3: what the business needs

From `founder/numbers.json`: the variable cost per unit and the break-even.
Run the CFO tool at two or three candidate prices:

```bash
python3 <skill>/scripts/unit_economics.py founder/numbers.json --price 17
```

## Step 4: decide

Write `founder/pricing.md`:

1. **The price**, and why: where it sits in the range, against competitors,
   and the margin it gives (from the tool, not a guess).
2. **The ladder**, if it fits: good / better / best (size, bundle, set,
   subscription) with a reason to step up each rung.
3. **The opening offer**: an intro price or bonus with an end date that does
   not train buyers to wait for discounts. Delivery cost is part of the
   price the buyer feels; say whether it is included.
4. **What to test with real buyers**: two prices inside the range and how
   (two posts or ads, a pre-order at each, A/B on the product page).
5. The panel's verbatim price objections (top three) for marketing to answer.

## Rules

- Simulated price answers choose what to test; they are not proof.
- Never price below variable cost to "buy" customers without saying so and
  how long the CFO says the business can afford it.
- No fake anchors: no "was" price that was never charged.

## Output

`founder/pricing-curve.md`, `founder/pricing.md`. If the price changed,
update `founder/numbers.json` and re-run cfo. Next: offer.
