# Stage: plan

The last step. One document the founder can act on, or hand to a partner or
lender, built only from what the other stages found.

## Step 1: see what is there

```bash
python3 <skill>/scripts/compile.py --dir founder --check
```

prints the verdict and each check, all computed:

1. Each unit earns money before fixed costs (`founder/numbers.json`).
2. Year 1 makes an operating profit.
3. Break-even fits inside capacity, if a capacity was given.
4. Enough simulated buyers buy (`founder/panel/results.json`; default bar
   25%, change it with `--min-buy-rate` and say why).

No numbers, or no buyer panel: the verdict is Incomplete, because good
margins mean nothing until someone wants to buy; offer the missing stage
(cfo, or consumer with `--quick`). List the other missing sections with the
stage that fills each. Never fill a missing section from guesses.

## Step 2: the summary

Write `founder/summary.md`, half a page, plain words, in the user's language:

- What the business is and who it is for, in two sentences.
- The verdict and the three numbers behind it (margin, break-even, year 1).
- Where the panel and the board agreed, and where they disagreed.
- The biggest risk and what will be done about it.
- What the founder needs to start (cash from cfo, the first test from launch).
- The one thing to do this week.

Verdict Not yet: lead with what has to change and which stage changes it.
Never soften a failing check.

## Step 3: compile

```bash
python3 <skill>/scripts/compile.py --dir founder
```

writes `founder/business-plan.md`: title, verdict and checks, the key
numbers table (in the business's currency), the idea, every section the
stages produced, and what is not done yet.

## Step 4: the one-pager

Write `founder/one-pager.md` for someone deciding in two minutes: the
problem, the customer, the offer and price, the numbers table, the evidence
(panel result, competitor gap, any real test), what the money is for, and
the ask. Same numbers as the plan, word for word.

## Rules

- The verdict comes from `compile.py`. Never write Profitable by hand, never
  round a failing number into a passing one.
- Say once: the panel is simulated buyers and the numbers are projections;
  real customers and real quotes confirm them. Not financial, legal or tax
  advice.
- Want a PDF, Word file or deck? Export from the plan and keep the markdown
  as the source of truth. In a chat session, deliver the plan as a document
  the user can open (see "Delivering" in SKILL.md).

## Output

`founder/summary.md`, `founder/business-plan.md`, `founder/one-pager.md`.
Then give the verdict in one line and the one thing to do this week.
