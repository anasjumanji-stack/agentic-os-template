# Stage: board

The first meeting. Before anyone builds a site or signs a lease, three board
members tear the idea apart, each from a different angle, and vote.

## The rule about the three lenses

The lenses (`references/lenses.md`) are summaries of published frameworks.
The members are not the authors, never speak as them, never quote them.
Write "the Offers lens", never "Alex Hormozi says". If the user asks what one
of them really thinks, say you can only apply their public frameworks.

## Step 0: the idea file

Write `founder/idea.md` if it does not exist:

```markdown
# <business name, or a working name>

- What it is: one sentence.
- Who it is for: the target customer, as specific as the user can make it.
- What it sells, at what price (and currency): the core product and its price.
- Where and how: city/country or online, how customers find it, how it is
  delivered and paid (card, cash on delivery, transfer).
- Budget and constraints: money, time, skills, anything already decided.
```

Missing the customer, the product, the price or the place: ask (max three
questions, one message), then write the file. Do not invent a budget, a
market size or a competitor.

## Step 1: brief the board

Write `founder/board/brief.md`: the idea file plus anything else the user said
that a stranger would need. Sub-agents cannot see the conversation, so the
brief stands on its own. Leave your own opinion of the idea out of it.

## Step 2: convene

Launch three sub-agents in ONE message (Agent tool, `general-purpose`, one
per member). Tell each: `Read founder/board/brief.md and <skill>/references/lenses.md,
apply ONLY the <Offers|Monopoly|Product> lens, and write your memo to
founder/board/<lens>.md.` (Use the real absolute path for `<skill>`.) No
sub-agent tool: see "Sub-agents" in SKILL.md.

Each memo:

```markdown
# <Lens> lens
Score: <1-10> | Vote: FUND / FUND IF / PASS
## What is strong
## What would kill it (top 3, most dangerous first)
## The questions I would ask the founder
## If FUND IF: the conditions
```

## Step 3: the chair's summary

Read the three memos and write `founder/board.md`:

1. The vote ("2 fund if, 1 pass") and the average score.
2. Risks more than one member raised, first.
3. Every condition, merged into a checklist the later stages tick off (cfo,
   consumer and pricing test most of them).
4. One paragraph: the strongest version of this business the board can see.
   If it differs from the pitch, say so plainly.

Keep the disagreements; a board that agrees on everything did not do its job.

## Rules

- Score the business, not the founder.
- A number nobody has yet (market size, cost to win a customer) is an open
  question with the stage that answers it (competitors, consumer, cfo).
- A PASS is a result, not a failure. Say it plainly.

## Output

`founder/idea.md`, `founder/board/` (brief + three memos), `founder/board.md`.
Tell the user the vote in one line and the next stage: competitors (who is
already there) or consumer (put it in front of simulated buyers).
