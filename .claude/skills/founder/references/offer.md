# Stage: offer

Most businesses sell a product. Good ones sell an offer: the product plus
everything that makes buying it an easy yes. Method: the Offers lens in
`references/lenses.md` (a summary of a published framework; never present
it as its author's words).

## Step 1: read what is known

- `founder/idea.md`, `founder/pitch.md`: what is sold today.
- `founder/panel/results.md`: why buyers pass, in their words. Every top
  objection should be answered by something in the offer.
- `founder/numbers.json`: what each extra costs, so the stack stays profitable.
- `founder/board.md`: the board's conditions.

## Step 2: the problem list

Every obstacle between the buyer and the result, in the buyer's words:
before buying (doubt, price, effort to switch, "is it like the photo?"),
during (waiting, delivery, fitting or learning), after (does it last, what
if it fails). Aim for 15 to 30. Panel objections and competitor complaints
first.

## Step 3: solutions, trimmed and stacked

Turn each problem into a solution (a feature, a service, a guarantee, a
format, a video showing it in use). Score each on value to the buyer (1 to
5) and cost to deliver (1 to 5, from the CFO numbers). Keep high value, low
cost. Stack what is left:

- **The core**: the thing itself, described by the outcome.
- **Bonuses**: two or three, each killing one specific objection.
- **The guarantee**: what happens if it does not deliver (a return window,
  "fits your space or free exchange"). Model its cost at a realistic claim
  rate with the CFO tool before promising it.
- **Urgency and scarcity**: only if true (a launch week, a limited first
  batch). Never a fake countdown or "only 3 left".
- **The name**: a clear, specific name for the offer, not the company.

## Step 4: score it

Value equation, before and after, 1 to 10 each: dream outcome, perceived
likelihood of getting it, time to the result, effort and sacrifice. Say which
part of the stack moves which score.

## Step 5: re-test it

Save the old pitch as `founder/pitch-v1.md`, write the new offer into
`founder/pitch.md`, and re-run the consumer stage with `--quick` and the
same seed. Report the buy rate before and after and which objections dropped.
Nothing moved? Say so: the problem may be the market or the price.

## Rules

- Every promise is deliverable and affordable; check costs with the CFO.
- No fake reviews, testimonials, scarcity, discounts or "as seen on".
- Follow the user's market's consumer-protection and advertising rules for
  guarantees, returns and claims. Not legal advice.

## Output

`founder/offer.md` (problem list, stack, costs, scores, re-test result) and
the updated `founder/pitch.md`. Next: cfo with the stack, then marketing.
