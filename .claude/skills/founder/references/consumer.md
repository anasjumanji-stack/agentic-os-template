# Stage: consumer (the buyer panel)

Instead of guessing whether people will buy, ask a panel of simulated
buyers, each a sub-agent playing one specific person drawn from the target
customer. You are the moderator. You never answer for a buyer.

Arguments: `--n 100` (default), `--quick` (= `--n 20`), `--seed S`.

## The tool

```bash
python3 <skill>/scripts/panel.py <command>      # state lives in founder/panel/
```

Below, `PANEL` means that command with the real path.

## Step 1: the target customer

Write `founder/customer.json`. Shapes: `examples/customer.cafe.json` (yearly
incomes in $, English) and `examples/customer.ecommerce.json` (monthly
incomes in JD, answers in Jordanian Arabic).

- `business`, and `target`: who the customer is, in one specific line.
- `segments`: 2 to 4 groups, each with a `share`, an `income` [low, high]
  and, if it differs from the overall `age`, its own `age` [low, high] (so a
  "student" segment does not deal a 42-year-old).
- `behaviours`: 4 to 8 buying behaviours with a `share` and a `how` line
  (daily regular, deal hunter, cash on delivery only, asks on WhatsApp
  first, loyal to a competitor...).
- `objections`: the 4 to 8 doubts this buyer really has, in their words.
- `habits` (optional): everyday context lines that make a buyer concrete.
- `names` (optional): local first names for the buyers; default is a mixed list.
- `currency` (default `$`), `income_period` (`year` default, or `month`,
  which suits markets where people think in monthly salary), `language`
  (optional: the language buyers answer in, e.g. `Jordanian Arabic`).

Ground it in something real: what the user knows about their customers,
the complaints in `founder/competitors.md`, and real data (messages,
reviews, order history, survey answers) over guesses. Say which parts are
guesses. Show the user the profile in a few lines and let them correct it
before dealing; a wrong customer makes the whole panel wrong.

## Step 2: the pitch

Write `founder/pitch.md`: what a buyer would actually see. Product, price
with currency, where and how to get it (delivery, payment), any opening
offer. Three to six plain lines, in the buyers' language, no superlatives,
nothing the business cannot deliver. Every buyer sees exactly this.

## Step 3: deal and run

```bash
PANEL init --customer founder/customer.json --pitch founder/pitch.md --n 100
PANEL prompts
```

`init` deals the persona cards (same seed, same cards; the seed is recorded).
`prompts` writes one brief per buyer and lists them in waves of 10. For each
wave, send ONE message with one Agent call per buyer:

- `subagent_type`: `general-purpose`
- `description`: `panel <id>`
- `prompt`: `Read <brief path> and follow it exactly. It is your whole brief.`

Wait for the whole wave before the next. After the last wave:

```bash
PANEL check      # lists missing or broken answers
PANEL prompts    # rewrites briefs for those only; run them once more
PANEL tally
```

A buyer that printed its JSON instead of writing the file: file its own reply
with `PANEL save <id>` (reply on stdin); `save` refuses anything invalid. A
buyer that fails twice is left out and counted. Never write an answer for a
buyer yourself. No sub-agent tool: see "Sub-agents" in SKILL.md, and add
`--single-agent` to `PANEL init` so the results say so.

Before a 100-buyer run, tell the user it is 100 sub-agent calls and offer
`--quick` first. In Claude Code's default permission mode each answer file
asks for approval, so suggest accept-edits mode (Shift+Tab) for the run.

## Step 4: read it to the user

`PANEL tally` writes `founder/panel/results.md` and `results.json`. Give:

1. The headline: "40 buy · 60 pass" and the buy rate.
2. Who buys and who doesn't: the segment and behaviour rows that differ most.
3. Why they pass: the top three reasons, one quote each, as written.
4. What would flip a no: the most repeated answers.
5. One sentence on what to change before spending, and which stage does it.

## Honest limits, say once

Simulated buyers surface objections, segments and wording well, and predict
real conversion badly: models lean agreeable, so the buy rate is an upper
bound. Confirm big calls with real people (a pre-order post with a price, a
waitlist, a small test ad) before signing anything. Never present panel
quotes as customer testimonials.

## The brief every buyer gets

`panel.py` fills the card into a fixed template (`BRIEF` in the script): who
the buyer is (name, age, segment, income, behaviour, a habit, the doubt that
comes to mind), the pitch word for word, an instruction not to be agreeable
and not to invent facts, the answer language if set, and the exact JSON to
write: buys, purchases in the first month, a reason code, the reason in
their voice, their main objection, what would change their mind, and four
price answers (too cheap, a bargain, getting expensive, too expensive).
Never edit a brief for one buyer.

## Output

`founder/customer.json`, `founder/pitch.md`, `founder/panel/` (cards,
briefs, answers, results). Next: pricing reads the price answers; offer and
marketing read the objections.
