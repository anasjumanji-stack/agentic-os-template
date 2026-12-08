# Stage: cfo

The person who asks "and what does that cost?" Margins decide whether a good
idea is a business. Every number here traces to an input the user can check.

```bash
python3 <skill>/scripts/unit_economics.py founder/numbers.json --out founder/cfo.md
```

## Step 1: gather the inputs

Write `founder/numbers.json`. Shapes: `examples/numbers.cafe.json` (a café,
$) and `examples/numbers.ecommerce.json` (an online store with cash on
delivery, JD; invented numbers).

| field | what goes in it |
|---|---|
| `currency` | what to print before money: `"$"`, `"JD"`, `"SAR"`... (default `$`) |
| `unit` | one sale: a cup, an order, a client-month, a seat |
| `price` | price per unit before tax (for an online store: the average order value) |
| `variable` | cost of ONE unit: product, packaging, delivery, card or COD fees, per-sale commission, and for online stores the average ad cost per order and an allowance for returns and failed deliveries |
| `fixed_monthly` | paid every month whatever you sell: rent, salaries, software, store plan, insurance |
| `startup` | one-off spend before opening: deposits, fit-out, equipment, first inventory, launch ads |
| `plan_per_day` | volume once running (fractions are fine: 3.5 orders a day) |
| `ramp_per_day` | 12 numbers: realistic volume in each month of year 1 |
| `capacity_per_day` | the most you can physically sell or ship in a day, if limited |

Where numbers come from, in this order:

1. The user's own quotes, invoices, leases, supplier and courier price lists.
2. Public prices they can check (a supplier's list, a courier's published
   rates, a payment provider's fees). Write the source next to each number
   in `founder/cfo-sources.md`.
3. Your estimate, marked as an estimate with the reasoning. Never presented
   as fact.

Ask the user for what only they know (rent quoted, wages, their landed cost).
Use the price from `founder/pricing.md` or `founder/pitch.md` if present.

**Online stores, the two numbers that kill margins:** the share of orders
that fail or come back (cash-on-delivery refusals, returns) and the ad cost
to win one order. Put both in `variable` as averaged lines, for example
"Failed COD and returns allowance (15% x JD 4.00 return cost) = 0.60". Ask
for the user's real rates; if unknown, mark the estimate and show the
what-if.

**The ramp is where plans lie.** Month 1 is almost never the plan volume. If
the panel ran, sanity-check the ramp against its buy rate and first-month
purchases (`founder/panel/results.md`) and say how.

## Step 2: run it

The tool writes: the per-unit table and contribution (what each sale leaves
after its own costs), fixed costs, break-even in units a day, profit margin
at plan, year 1 month by month, year 1 profit and the result after startup
spend, the cash needed before it pays for itself, the payback month, and a
what-if table (price -10%, volume -20%, unit costs +15%). It flags a price
below variable cost, break-even above capacity, a losing year 1 and payback
beyond 12 months.

What-ifs without editing the file:

```bash
python3 <skill>/scripts/unit_economics.py founder/numbers.json --price 17
python3 <skill>/scripts/unit_economics.py founder/numbers.json --volume 0.8
```

## Step 3: the CFO's note

Add a short section at the top of `founder/cfo.md`, in plain words:

- **The margin**: profit margin at plan, and the contribution per unit.
- **The line to watch**: the one cost or assumption that moves the result
  most (usually the ramp, rent, ad cost per order, return rate or the
  price), with the what-if that proves it.
- **Cash**: how much the founder needs before it pays for itself.
- **Three ways to improve the margin**, each with the number it changes and
  by how much (run the what-if, do not guess).
- Whether the board's money conditions (`founder/board.md`) are met.

## Rules

- Every number in the note comes from the tool's output or a named input.
- Revenue is before tax; say if the user's market adds sales tax on top and
  look up the current rate from an official source.
- Not financial, tax or legal advice. Say once that an accountant should
  check the structure, payroll costs and tax before money moves.

## Output

`founder/numbers.json`, `founder/cfo.md`, `founder/cfo-sources.md`. Next:
plan uses these numbers for the verdict; pricing if the margin is thin.
