# 30 · Quotas, rate limits and cost tracking

> **Track 7 — Operating a deployment** · about 25 minutes · after [guide 29](29-users-tiers-and-single-sign-on.md)

By the end of this guide you will have:

- read the four **consumption profiles** and know what each limit counts;
- given **analyst** (from guide 29) the **Free** profile and seen its limits from analyst's side;
- hit a limit on purpose — the cheapest one, at no token cost — and read the refusal;
- seen a question refused, in the chat and over REST;
- know what **Rate Limiting** and **Global Override** govern;
- read the cost of a turn, a session and the deployment;
- corrected the price of one model and priced a model that had none.

```mermaid
flowchart LR
    A[1 · Read the profiles] --> B[2 · Give analyst Free]
    B --> C[3 · Hit a limit]
    C --> D[4 · See a refused question]
    D --> E[5 · Rate limiting]
    E --> F[6 · Read the cost]
    F --> G[7 · Fix a price]
```

---

## The idea in one minute

Three separate controls, each with its own place under **Administration**:

| Control | Governs | Where |
|---|---|---|
| **Consumption profile** | Per account: prompts per hour and per day, configuration changes per hour, input and output tokens per month | **Quotas** (the profiles) · **Users** (who has which) |
| **Rate limiting** | Per network address: sign-ins, registrations and calls made without a valid token; plus a **Global Override** that replaces every consumption profile | **Config** → **Security** → **Rate Limiting** |
| **Cost tracking** | What each LLM call costs: a price per model, applied to the tokens the provider reported | **Cost** |

```mermaid
flowchart LR
    Q[Question] --> C{Consumption profile<br/>within limits?}
    C -- no --> R[Turn refused<br/>Rate limit exceeded · Token quota exceeded]
    C -- yes --> T[Turn runs]
    T --> K[Tokens per LLM call] --> P[Price table] --> S[Turn cost · Session cost · Cost Analytics]
    K --> U[Usage counted against the profile]
```

Admin-tier accounts are exempt from every consumption limit. That is why this guide works with
**analyst**, a user-tier account.

---

## Before you start

- [Guide 29](29-users-tiers-and-single-sign-on.md): the account **analyst** exists on the **user** tier,
  has keyed one LLM configuration and has a default agent (guide 29, step 3).
- You can sign in as **admin** and as **analyst** — two browsers, or a private window for analyst, save
  switching back and forth.

Everything in this guide is part of the public core.

---

## Step 1 · Read the four consumption profiles

As **admin**, open **Administration** → **Quotas**. The **Consumption Profiles** table lists the four
profiles the platform creates on its first start (from `tda_config.json`):

| Profile | Prompts/Hour | Prompts/Day | Input Tokens/Month | Output Tokens/Month | Config changes/hour* |
|---|---|---|---|---|---|
| **Free** | 50 | 500 | 100,000 | 50,000 | 5 |
| **Pro** | 200 | 2,000 | 500,000 | 250,000 | 20 |
| **Enterprise** | 500 | 5,000 | 2,000,000 | 1,000,000 | 50 |
| **Unlimited** — **Default** | 1,000 | 10,000 | no limit | no limit | 100 |

\* Not shown in the table and not editable in the dialog; it is stored with the profile.

What each limit counts:

| Limit | Counts | Resets |
|---|---|---|
| **Prompts per Hour / per Day** | Every LLM call made for the account — a question that plans, queries and answers makes several | At the start of each hour and each day (UTC) |
| **Input / Output Tokens per Month** | The tokens the providers reported for the account's calls | On the 1st of the month (UTC) |
| Configuration changes per hour | Creating, changing or deleting an agent, an LLM configuration or an MCP server. Activating one does not count | Rolling 60 minutes |

**Unlimited** carries the **Default** badge: an account without an assigned profile gets it. Despite its
name it still caps prompts (1,000 per hour) — only its token limits are open.

**Checkpoint.** Four rows, **Unlimited** marked **Default**, and the **Users** column counting the accounts
assigned to each profile.

> **Editing a profile.** **Edit Profile** opens the same dialog as **+ Add Profile** (**Profile Name**,
> **Description**, **Prompts per Hour**, **Prompts per Day**, **Input Tokens per Month**, **Output Tokens
> per Month** — empty means unlimited — and the **Active** and **Default Profile** switches). Saving it
> also sets the profile's configuration-change limit to **10** per hour, whatever it was.

## Step 2 · Give analyst the Free profile

1. **Administration** → **Users** → **User Tiers**.
2. In analyst's row, open the **Assign Consumption Profile** select (the second select under **Actions**)
   and choose **Free**.

**Checkpoint.** A notice reads *User profile updated to Free*, and analyst's **Consumption Profile**
badge reads **Free**. The change applies to analyst's next request — no sign-out needed.

From analyst's side: signed in as analyst, open the user menu → **Profile**. Under **Usage Statistics**,
**Input Tokens** now shows the tokens used this month against **100,000**, **Output Tokens** against
**50,000**, and a **Quota Status** bar.

From admin's side: **Users** → **User Consumption** lists every account with its **Consumption Profile**,
**Tokens Consumed**, **Monthly Limit**, **Usage %** and a **Status** (*Good*, *Moderate*, *Warning*,
*Critical*, or *Unlimited*).

## Step 3 · Hit the cheapest limit

The cheapest limit to reach is **configuration changes**: the Free profile allows five per hour, and
saving an agent costs no tokens.

Signed in as **analyst**:

1. **Anatomy** → **Agent Profiles** → **Ideate** → **@IDEAT** → **More options** (⋯) → **Edit Profile**.
   (Use an agent that is not analyst's default, so nothing analyst relies on changes.)
2. Press **Save Profile**. A notice reads *Profile updated successfully. Please test the profile before
   activating.*
3. Repeat — **Edit Profile**, **Save Profile** — until a save is refused.

**Checkpoint.** At most five saves succeed within 60 minutes — fewer if analyst changed configuration in
the last hour, for example keying the LLM in guide 29. The next one leaves the dialog open with a red
notice:

```
Hourly configuration change limit exceeded (5 changes/hour)
```

Over REST the same refusal is `429` with `"type": "rate_limit_exceeded"`. The count is kept in the audit
log, so it survives a restart. It frees itself as the oldest change passes the 60-minute mark.

## Step 4 · See a question refused

Reaching 50 LLM calls or 100,000 input tokens takes a while, so make a short-lived profile with a limit
of one.

As **admin**:

1. **Administration** → **Quotas** → **+ Add Profile**. In **Create Consumption Profile** enter:
   **Profile Name** `Trial`, **Prompts per Hour** `1`, **Prompts per Day** `10`, both token fields empty;
   keep **Active** on, **Default Profile** off. Press **Save Profile**.
2. **Users** → analyst's row → **Assign Consumption Profile** → **Trial**.

As **analyst**, in **Reasoning**, start a new session and ask two questions:

```
How many products are there?
```

```
How many service tickets are there?
```

**Checkpoint.** The first is answered: **100** products. The second is refused at once, before any LLM
call — the chat shows an **ERROR** message and Live Status an **Error** step:

```
Rate limit exceeded: Hourly limit exceeded (1 requests/hour)
```

*(Value as of December 2026.)* If even the first question is refused, analyst already made an LLM call in
this clock hour; wait for the hour to turn, or set **Prompts per Hour** to `3`.

Every refusal of a question reads one of these:

| Message | Cause |
|---|---|
| `Rate limit exceeded: Hourly limit exceeded (N requests/hour)` | **Prompts per Hour** reached |
| `Rate limit exceeded: Daily limit exceeded (N requests/day)` | **Prompts per Day** reached |
| `Token quota exceeded: Input token quota exceeded (N tokens/month)` | **Input Tokens per Month** reached |
| `Token quota exceeded: Output token quota exceeded (N tokens/month)` | **Output Tokens per Month** reached |
| `Rate limit exceeded: Your consumption profile is inactive. Please contact administrator.` | The profile's **Active** switch is off |

Over REST the turn is a task whose `status` is `error`, with the same text in `result.error`
([guide 24](24-drive-an-agent-from-the-rest-api.md), step 5).

Clean up:

1. **Users** → analyst's row → **Assign Consumption Profile** → **Free**.
2. **Quotas** → the **Trial** row → **Delete Profile** → confirm in **Delete Consumption Profile**. (A
   profile with assigned users cannot be deleted.)

## Step 5 · Know what rate limiting governs

As **admin**, open **Administration** → **Config** → **Security** and expand **Rate Limiting**.

| Setting | Default | Governs |
|---|---|---|
| **Enable Rate Limiting** | on | The per-address limits below, and access to **Global Override** |
| **Login Attempts per Minute** | 5 | Sign-ins per address |
| **Registrations per Hour** | 3 | Self-registrations per address ([guide 29](29-users-tiers-and-single-sign-on.md), step 6) |
| **API Calls per Minute** | 60 | Calls to `/api/…` **without** a valid token, per address — over it: `429` *Too many requests from this address. Retry in … seconds.* |
| **Global Override** | off | When on, every non-admin account gets the three **Per-User Limits** below instead of its consumption profile, with no token limits |
| **Prompts per Hour** · **Prompts per Day** · **Config Changes per Hour** | 100 · 1,000 · 10 | Used only while **Global Override** is on |

Press **Save Security Settings** to apply a change; it takes effect within 60 seconds.

**Consumption profiles do not depend on this switch.** With **Enable Rate Limiting** off, analyst's Free
limits still apply; only the per-address limits stop. **Global Override** is the emergency brake: one
switch that puts every account on the same limits.

**Checkpoint.** The section shows **Enable Rate Limiting** on and **Global Override** off — the defaults.

## Step 6 · Read what a turn costs

The platform prices every LLM call: the tokens the provider reported, times the model's price per million
tokens.

| Where | What it shows | Who |
|---|---|---|
| **Live Status**, top of the panel | **Last Stmt**, **Last Turn** and **Session Total** tokens (**In** / **Out**), then **Turn Cost** and **Session Cost** in dollars | Every account, for its own session |
| **Administration** → **Cost** → **Cost Analytics** | **Total Cost**, **Avg / Session**, **Avg / Turn**, **Sessions**, **Cost by Provider**, **Top 5 Expensive Models**; **Refresh**, **Auto-refresh** | Admin |
| **Administration** → **Users** → **User Consumption** | Tokens per account, against its limit | Admin |
| REST task result | `result.turn_input_tokens` and `result.turn_output_tokens` per turn | Every account ([guide 24](24-drive-an-agent-from-the-rest-api.md), step 6) |

Ask a question as admin in **Reasoning** and watch **Turn Cost** and **Session Cost** appear once the first
LLM call returns.

**Checkpoint.** **Turn Cost** shows a dollar amount with six decimals, and **Session Cost** grows with each
turn.

> **Cost Analytics reads your own sessions.** By default (`TDA_SESSIONS_FILTER_BY_USER=true`) each account
> — admin included — reads only its own sessions there. Set the variable to `false` for a deployment-wide
> view; analyst's usage is always visible under **User Consumption**.

## Step 7 · Fix the price of a model

Open **Administration** → **Cost** → **Model Cost Configuration**. Each row is one model: **Provider**,
**Model**, **Input Cost (per 1M)**, **Output Cost (per 1M)**, **Source**, **Last Updated**, and **Save** /
**Delete**.

Where a price comes from, highest precedence first:

| Source | Comes from | Overwritten by a sync? |
|---|---|---|
| `manual` (**MANUAL** badge) | You — an edited row or **Add Manual Entry** | Never |
| `config_default` | The starter price list in `tda_config.json` | Never |
| `openrouter` · `friendli` | The provider's public price list, read on every sync and whenever that provider's model list is opened | Not by LiteLLM |
| `litellm` | LiteLLM's model price table | Yes, by the next sync |
| fallback | **Default Fallback Cost** — $0.10 input, $0.40 output per 1M tokens | Used only for a model with no row; its cost is an estimate |

**7a · Sync prices.** Press the sync button (the circular-arrows icon left of **Add Manual Entry**; its
tooltip reads *Sync pricing and availability …*). It checks which models the providers still offer, pulls
LiteLLM's prices, then the OpenRouter and Friendli price lists. Rows a provider no longer offers get a
**DEPRECATED** badge and are hidden unless **Show Deprecated** is ticked. Over REST:
`POST /api/v1/costs/sync` (admin).

**7b · Correct a price.** Type the model your agents use into the search box — for example `llama-4-scout`
— change **Input Cost (per 1M)** or **Output Cost (per 1M)** on its row and press **Save** on that row.

**Checkpoint.** The row's **Source** now reads **MANUAL** and the row is marked with a green dot. Press the
sync button again: the price you typed stays.

**7c · Price a model that has none.** A model the price sources do not know runs at the fallback rate.
When an LLM configuration with such a model is saved, a warning banner says so:

```
"Celeris - Celeris-1" has no price — its calls would be billed at the fallback rate (an estimate). Add its price under Cost Management.
```

To price it:

1. Press **Add Manual Entry**. The **Add Manual Pricing** dialog opens.
2. **Provider** and **Model** exactly as the LLM configuration names them — `Celeris` and `celeris-1` for
   the starter **Celeris - Celeris-1** card. **Input cost (USD per 1M tokens)** and **Output cost (USD per
   1M tokens)**: the provider's published prices. **Notes**: optional.
3. Press **Confirm**.

**Checkpoint.** Search `celeris`: the row is listed with **Source** **MANUAL**. Its calls are now priced,
not estimated.

To list every model in use and whether it has a price: `GET /api/v1/costs/coverage` (admin);
`?fill=1` first fills what the price sources can.

---

## Check it worked

- [ ] **Quotas** lists Free, Pro, Enterprise and Unlimited; Unlimited is **Default**.
- [ ] analyst's **Consumption Profile** reads **Free**; analyst's **Profile** shows the 100,000 / 50,000
      token limits.
- [ ] A save of @IDEAT was refused with *Hourly configuration change limit exceeded (5 changes/hour)*.
- [ ] On **Trial**, analyst's second question was refused with *Rate limit exceeded: Hourly limit exceeded
      (1 requests/hour)*; analyst is back on **Free** and **Trial** is deleted.
- [ ] **Rate Limiting** shows **Enable Rate Limiting** on, **Global Override** off.
- [ ] **Turn Cost** and **Session Cost** appeared in Live Status.
- [ ] One model's row reads **MANUAL** and kept its price through a sync.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| No limit ever applies | The account is admin-tier — admins are exempt | Test with a user- or developer-tier account |
| A limit hits far earlier than the number of questions suggests | **Prompts per Hour / per Day** count LLM calls, and one question makes several | Raise the limit; size it as calls, not questions |
| *Hourly configuration change limit exceeded (N changes/hour)* | The account changed agents, LLM configurations or MCP servers N times in 60 minutes | Wait, or assign a profile with a higher limit |
| Free allows 10 configuration changes, not 5 | Free was saved in the **Quotas** dialog, which writes 10 | Expected; the dialog has no field for it |
| *Rate limit exceeded: Your consumption profile is inactive. …* | The profile's **Active** switch is off | **Quotas** → **Edit Profile** → **Active** on, or assign another profile |
| *Token quota exceeded: …* | The month's tokens are used up | Assign a larger profile, or wait for the 1st of the month (UTC) |
| **Delete Profile** is unavailable (*Cannot delete profile with assigned users*) | Accounts are still assigned | Move them to another profile first |
| `429` *Too many requests from this address* | Calls without a valid token from one address | Send a token; adjust **API Calls per Minute** |
| **Turn Cost** stays `$0.000000` | No LLM call has returned in this turn yet, or the model is priced at 0 (Ollama, MLX) | Wait for the first call; check the model's row |
| Costs look implausible | The model has no row and runs at the fallback rate, or a LiteLLM price is wrong | Step 7: correct it or add a manual entry |
| A synced price came back after you changed it | The row was saved without its **Save** button | Edit the row and press **Save** on that row; it becomes **MANUAL** |
| **Cost Analytics** shows only admin's turns | Sessions are read per account (`TDA_SESSIONS_FILTER_BY_USER=true`) | Use **User Consumption**, or set the variable to `false` |

## What you just used

- **Consumption profile** — a named set of per-account limits; one is the **Default** for accounts
  without an assignment.
- **Prompt limits** — LLM calls per hour and per day, checked before every turn, in the UI and over REST.
- **Token quotas** — input and output tokens per month.
- **Configuration-change limit** — changes to agents, LLM configurations and MCP servers per rolling hour.
- **Rate limiting** — per-address limits on sign-ins, registrations and calls without a token; **Global
  Override** replaces every profile at once.
- **Price table** — one row per model; manual prices win over every source.
- **Turn cost · session cost** — the priced tokens of one turn and of one session.

## Next

| Where to | Why |
|---|---|
| [Guide 29 · Users, tiers and single sign-on](29-users-tiers-and-single-sign-on.md) | Accounts, tiers and pane visibility |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Where a REST script meets these limits |
| [Guide 31 · Choose vector and graph stores](31-choose-vector-and-graph-stores.md) | The next operating decision for a deployment |
| [Guide 32 · Upgrade a deployment safely](32-upgrade-a-deployment-safely.md) | Profiles and prices are kept across an upgrade |
| [Consumption profiles](../CONSUMPTION_PROFILES.md) | The reference for profiles and rate limiting |
| [Cost tracking architecture](../../Architecture/COST_TRACKING_ARCHITECTURE.md) | Token metering, pricing sources and enforcement in depth |

All guides are listed in the [how-to index](README.md).
