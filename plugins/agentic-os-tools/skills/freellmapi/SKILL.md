---
name: freellmapi
description: Set up and use FreeLLMAPI, a self-hosted router that puts many providers' free LLM tiers behind one OpenAI-compatible endpoint, for the owner's own scripts, bots and automations. Use when the user mentions FreeLLMAPI, free LLM API keys or free model tiers, a cheap model for a bot or n8n workflow, or pointing an OpenAI SDK at a local router.
---

# FreeLLMAPI

[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi) (MIT) runs locally, stores provider
keys encrypted, routes each request to an available free model, and falls over to the next
provider when one is rate-limited. The repo snapshot of Dec 2026 claims 87 providers and
1,313 free endpoints; check the dashboard for what is live today.

## Fit check first

Good for: drafts, classification, summaries, test runs of a bot, side projects.
Not good for (say so and suggest a paid API instead):
- Anything customer-facing that must stay up (a store's support bot in production).
- Customer personal data (names, phones, addresses, orders): free tiers may log or train on
  prompts, and the data leaves the machine to unknown providers.
- Work that needs the best model: no frontier models, quality dips late in the day as daily
  caps are hit, and resets at UTC midnight. No SLA.

Each provider's terms still apply through the proxy. The project's own disclaimer says it is
for personal experimentation, not production.

## Install (pick one)

| Path | When | Endpoint |
|---|---|---|
| Desktop app from the Microsoft Store (signed, self-updating) | Windows, weak machine | `http://127.0.0.1:31415/v1` |
| Docker one-liner `curl -fsSL https://freellmapi.co/install.sh \| bash` | Mac/Linux with Docker | `http://localhost:3001/v1` |

On a low-RAM Windows machine prefer the desktop app: Docker Desktop alone can use most of the RAM.
Before running the Docker one-liner, open the script and read it; never pipe an unread script to bash.

## Keys

1. Create free-tier keys on each provider's own site (the user does this; never create
   accounts for them).
2. Paste them in the dashboard's **Keys** page. Order the **Fallback Chain**.
3. Copy the **unified key**. Keep it in an environment variable (`FREELLMAPI_API_KEY`), never in
   a repo file, chat log or n8n node text. Bots read it from a secrets manager or the environment.

## Use it

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url=os.environ.get("FREELLMAPI_BASE_URL", "http://127.0.0.1:31415/v1"),
    api_key=os.environ["FREELLMAPI_API_KEY"],
)
r = client.chat.completions.create(
    model="auto",  # router picks; also "auto:fast", "auto:smart", a profile, or a model id
    messages=[{"role": "user", "content": "Write 3 short product titles for a car phone holder."}],
)
print(r.choices[0].message.content)
```

Every response carries an `X-Routed-Via: <platform>/<model>` header that names the provider
that served it; log it when output quality matters. Model ids are listed in the dashboard.
In n8n, use an OpenAI node with a custom base URL and the unified key as a credential.

## Out of scope

- Do not reroute Claude Code itself through FreeLLMAPI and do not turn off Claude Code's
  safety or auto-mode review settings for it. This skill is for the owner's own apps.
- Do not stack several accounts on one provider to dodge its limits.

## Troubleshooting

- 401: wrong or missing unified key. 429 everywhere: daily caps hit, wait for the UTC reset or
  add a provider. Connection refused: the app or container is not running, or the port differs.
