# Agentic OS · a personal operating system for Claude Code

[العربية](README.ar.md)

Turn Claude Code into a chief of staff. One kernel file (`CLAUDE.md`) reads your request,
routes it to the right specialist agent, loads that agent's memory from plain Markdown files,
does the work under strict safety rules, and logs what happened.

```
your request → kernel (CLAUDE.md) → specialist (agents/*.md) → memory (data/) → result → one line in data/daily-logs/
```

No database, no server, no API keys. Just Markdown files that Claude Code reads.
Designed for weak machines too (e.g. 4 GB RAM, no GPU).

**Contents:** [Quick start](#quick-start) · [Agents](#agents) · [Commands](#commands) ·
[Memory](#memory) · [Safety rules](#rules) · [Customize](#customize) · [File tree](#tree) ·
[Skills catalog (1735 skills)](skills-catalog.md)

---

<a id="quick-start"></a>

## Quick start

1. Clone this repository (or download the ZIP).
2. Fill in `data/profile.md`: who you are, your goals, your language, your machine.
3. Fill in only the project files you need in `data/projects/` (job search, app, study,
   store, marketing context). Leave the rest empty.
4. Open the folder in Claude Code. The kernel loads automatically.
5. Start with `/daily-sync`, or just type a request in your own language.

---

<a id="agents"></a>

## 1. Agents (6)

The kernel picks an agent from the **trigger words** in your request
(English and Arabic are included; add your own language). If two agents match, they run one after the other.

### 🎓 Career and study

| Agent | What it does | Memory |
|---|---|---|
| [**@jobs**](agents/jobs.md) | Finds recent postings that fit your profile, tailors your CV and cover letter from real facts only, tracks applications | `data/projects/job-search.md` · `data/contacts/` |
| [**@study**](agents/study.md) | Exam tutor that teaches *how to reach* the answer: what the question asks, the reasoning path, the keyword clue, a memory hook. Keeps a mistakes notebook | `data/projects/study.md` |

### 💻 Building

| Agent | What it does | Memory |
|---|---|---|
| [**@dev**](agents/dev.md) | Builds and fixes your app or website with small, safe changes; asks before deploying | `data/projects/app.md` · `data/decisions/` |

### 🛒 Business

| Agent | What it does | Memory |
|---|---|---|
| [**@marketing**](agents/marketing.md) | Campaigns, posts, ad copy and content calendars in your language and dialect. Routes each task to the right public marketing skill. Drafts only; you publish | `data/projects/marketing/` · `data/projects/commerce.md` |
| [**@commerce**](agents/commerce.md) | Dropshipping, eBay, Amazon and importing: product research, landed cost, margin, break-even, supplier checklists | `data/projects/commerce.md` |
| [**@trading**](agents/trading.md) | TradingView Pine indicators, strategies and backtests with honest limits. **Tools and education only, never buy/sell advice** | `data/projects/trading.md` |

---

<a id="commands"></a>

## 2. Commands (8)

Type them in Claude Code inside this folder. `< >` is required, `[ ]` is optional.

### 📅 Daily and decisions

| Command | Usage | What it does |
|---|---|---|
| [`/daily-sync`](.claude/commands/daily-sync.md) | `/daily-sync` | Morning briefing: top 3 priorities, blockers, follow-ups due today |
| [`/decision`](.claude/commands/decision.md) | `/decision <topic>` | Logs a decision: context, options with pros and cons, choice, why, revisit date |

### 🎓 Career and study

| Command | Usage | What it does | Agent |
|---|---|---|---|
| [`/apply-job`](.claude/commands/apply-job.md) | `/apply-job <link or text>` | Tailored CV summary and cover letter for one posting, plus an honest gap list | @jobs |
| [`/study-q`](.claude/commands/study-q.md) | `/study-q <question and options>` | Explains an exam question in the tutor's fixed format | @study |

### 📣 Marketing

| Command | Usage | What it does | Agent |
|---|---|---|---|
| [`/campaign`](.claude/commands/campaign.md) | `/campaign <product or goal> [budget] [duration] [channels]` | Full campaign: big idea, headlines, ad, visuals, budget split, KPIs, risks, A/B tests | @marketing |
| [`/post`](.claude/commands/post.md) | `/post <product> [platforms] [angle]` | A different, native post per platform, with a 15-30 s video script for video platforms | @marketing |
| [`/content-calendar`](.claude/commands/content-calendar.md) | `/content-calendar [month] [posts/week] [platforms]` | Monthly plan that repeats what worked in your results and drops what did not | @marketing |

### 🛒 Commerce

| Command | Usage | What it does | Agent |
|---|---|---|---|
| [`/product-research`](.claude/commands/product-research.md) | `/product-research <product or link> [platform]` | Demand, competitors, landed cost, margin, break-even, risks, and a test / skip verdict | @commerce |

---

<a id="memory"></a>

## 3. Memory (`data/`)

Plain Markdown instead of a database. Agents read it at the start of a task and update it at the end.

| Path | What it holds |
|---|---|
| `data/profile.md` | You: role, goals, language, machine limits. **Fill this first** |
| `data/daily-logs/<date>.md` | What was done each day, next actions, end-of-session reflection. Append only |
| `data/projects/job-search.md` | CV facts and the application tracker |
| `data/projects/app.md` | Your app's status, priorities and known issues |
| `data/projects/study.md` | Exam, weak topics, mistakes notebook |
| `data/projects/commerce.md` | Store, products, prices, product studies, suppliers |
| `data/projects/marketing/context.md` | Product angles, audience, voice, channels |
| `data/projects/marketing/results.md` | Real campaign results only, never estimates |
| `data/projects/trading.md` | Scripts and backtests |
| `data/decisions/` | One file per decision |
| `data/contacts/` | People and companies |
| `data/inbox/` | Ideas and tasks that are not for now |

---

<a id="rules"></a>

## 4. Safety rules (every agent)

1. **Nothing is sent, posted, submitted, bought or paid** without your explicit yes for that one action. Drafts are fine; sending is your call.
2. **No invented facts:** no made-up qualifications, prices, sales numbers or results. Missing data is written as "not available".
3. **No secrets in files:** passwords and API keys stay in environment variables.
4. **Weak-machine mode:** one agent at a time, no background servers or browsers unless you ask.

> If you keep real personal data in `data/`, keep your copy in a **private** repository.

---

<a id="customize"></a>

## 5. Customize

- **Add an agent:** create `agents/<name>.md` (Identity, Memory Scope, What you do, Constraints)
  and add one row to the Agent Registry in `CLAUDE.md`.
- **Add a command:** create `.claude/commands/<name>.md` with a `description` and optional
  `argument-hint` in the frontmatter; use `$ARGUMENTS` in the body.
- **Add a language:** add trigger words in your language to the registry, and set the reply
  language in `data/profile.md`.
- **Find skills:** [skills-catalog.md](skills-catalog.md) maps 1735 Claude Code skills
  into 19 sections (marketing, AI/ML, security, video, design, and more).

---

<a id="tree"></a>

## 6. File tree

```
agentic-os-template/
├── CLAUDE.md                  kernel: identity, agent registry, routing and safety rules
├── README.md / README.ar.md   this guide (English / Arabic)
├── skills-catalog.md          1735 Claude Code skills in 19 sections
├── LICENSE                    MIT
├── agents/                    6 specialist agents
│   ├── jobs.md  study.md  dev.md
│   └── marketing.md  commerce.md  trading.md
├── .claude/commands/          8 slash commands
│   ├── daily-sync.md  decision.md
│   ├── apply-job.md  study-q.md
│   ├── campaign.md  post.md  content-calendar.md
│   └── product-research.md
└── data/                      memory (empty forms to fill in)
    ├── profile.md
    ├── daily-logs/  decisions/  contacts/  inbox/
    └── projects/  (job-search, app, study, commerce, trading, marketing/)
```

## License

MIT. See [LICENSE](LICENSE). The skills listed in the catalog belong to their own authors.

## Bundled skills

Three Claude Code skills ship in `.claude/skills/` and load automatically when you open this folder in Claude Code:

| Skill | What it does |
|---|---|
| `dev-stack-setup` | Install and use Addy Osmani's Agent Skills, Context7, Graphify, 21st MCP and Strix |
| `context7-docs` | Pull current library docs through Context7 instead of writing from memory |
| `skill-router` | Pick and load the right skills at the start of every task |

To use them in every project: `cp -r .claude/skills/* ~/.claude/skills/`, then restart Claude Code.
Strix: only scan apps you own or have written permission to test.
