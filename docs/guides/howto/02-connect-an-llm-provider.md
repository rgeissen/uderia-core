# 02 · Connect an LLM provider

> **Track 1 — Getting started** · about 20 minutes · after [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- a **second LLM configuration**, added and tested — from another provider, or another model of the same one;
- read the model list: the starred **Recommended** models, the **All Models** below them, and the refresh button that loads them;
- two agents on **different LLMs** answering the **same question**, side by side, with what each turn cost;
- optionally, a **fallback LLM** that takes over when an agent's own LLM is unavailable.

```mermaid
flowchart LR
    A[1 · Pick a provider] --> B[2 · Add the configuration]
    B --> C[3 · Test it]
    C --> D[4 · Give two agents different LLMs]
    D --> E[5 · Ask both the same question]
    E --> F[6 · Read the cost]
    F --> G[7 · Optional: a fallback LLM]
```

---

## The idea in one minute

An **LLM configuration** is a named pairing of a provider, its credentials and one model —
*Google - Gemini Flash Lite*, for example. Agents do not hold keys; each agent names the configuration it
reasons with. So you can:

| You want to | You do |
|---|---|
| Try another model | Add a configuration, then point one agent at it |
| Rotate a key | Edit the configuration once; every agent using it follows |
| Compare two models | Put the same kind of agent on two configurations and ask both the same question |

Every save is followed by a real call to the provider; a new configuration whose call fails is not kept.

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): one LLM configuration that reads **✓ Credentials valid**.
- Credentials for a **second** provider — or a second model of the first one. The table in step 1 lists what
  each provider asks for.
- Steps 4 and 5 use the public demo database through the starter agents. Its connection is already in
  your configuration; [guide 03](03-connect-a-data-source.md) tests it, but you do not need to have done so.

---

## Step 1 · Pick a provider and gather its credentials

The **Provider** list in the dialog offers eleven providers. The fields each one asks for:

| Provider (as listed) | Fields | Notes |
|---|---|---|
| Google | **API Key** | Shows a **Thinking Budget** field as well — see step 2 |
| Anthropic | **API Key** | |
| OpenAI | **API Key** | |
| OpenRouter | **API Key** | One key reaches many vendors' models |
| xAI (Grok) | **API Key** | |
| Celeris | **API Key**, **Base URL (Optional)** | Leave the URL empty for the default endpoint |
| Microsoft Azure | **Azure API Key**, **Azure Endpoint**, **Deployment Name**, **API Version** | The endpoint looks like `https://your-resource.openai.azure.com/`; the version like `2024-02-01`. The model list offers exactly one entry: your deployment name |
| Amazon | **AWS Access Key ID**, **AWS Secret Access Key**, **AWS Region**, and **Model Listing Method** | Region like `us-east-1`. **Foundation Models** (default) lists model ids; **Inference Profiles** lists inference-profile ARNs — use it when your account reaches a model only through a profile |
| Friendli.ai | **Personal Access Token**, **Dedicated Endpoint URL (Optional)** | Empty URL = serverless models, chosen from the list. With a dedicated URL, the model list and refresh button are replaced by a text box: enter the endpoint ID |
| Ollama (Local) | **Ollama Host** | For example `http://localhost:11434`. No key |
| MLX (Apple Silicon) | **MLX LM Server URL** | For example `http://localhost:8080`. No key |

Local hosts must be reachable **from the platform's process**, not just from your browser.

> **Which model?** The **Model Guide** button beside **+ Add Configuration** opens
> [llm.uderia.com](https://llm.uderia.com), a comparison of models on this platform's tasks.

## Step 2 · Add the configuration

1. Open **Anatomy** → **LLMs**.
2. Press **+ Add Configuration**. The **Add LLM Configuration** dialog opens.

   > Your account started with a keyless card for each of the nine cloud providers. If your second provider
   > has one, you may press **Edit** on its card instead — the steps below are the same, except that the
   > provider cannot be changed and the save button reads **Update**.

3. Fill it in:

   | Field | Enter |
   |---|---|
   | **Configuration Name** | A name that says provider and model, e.g. `Anthropic - Haiku 4.5` |
   | **Provider** | Your provider. Fixed once saved: *Provider cannot be changed after creation* |
   | Credential fields | As in step 1. If you already have a configuration for this provider, its credentials are filled in for you |

4. **Load the models.** Press the **refresh** icon to the right of **Model**. The platform asks the provider
   for its current list, using the credentials you entered; a banner reports
   *Found N models (M recommended)*. If a required field is empty, it says *Please enter: …* instead.
5. Open **Model**. The list has a search box (*Search models…*) and two groups:

   | Group | What it holds |
   |---|---|
   | **Recommended** — each marked ★ | Models the platform ships as recommended for this provider. The first one is selected for you |
   | **All Models** | Everything else the provider offers your account, unstarred. Any of them can be chosen |

   Recommended is a starting point, not a limit: an unstarred model works the same way, it has just not
   been chosen for the shipped list.

6. **Google only — Thinking Budget.** Leave it empty for the model's own default. `0` asks for thinking
   off, `-1` for dynamic. Some Gemini models refuse a disabled budget; the platform then runs them with
   thinking on rather than failing the turn, so `0` is best-effort.
7. **Judging role.** The **Judge** switch is on by default: the model also sits on the panel that scores
   answers and that the answer gates consult. Switch it off only for a model that often fails to respond.
8. Press **Add**. The button reads **Testing credentials...** while the platform saves the configuration and
   makes a test call.

**Checkpoint.** The dialog closes with *LLM configuration added successfully with validated credentials*
(*…updated…* after **Update**), and the card shows your **Provider** and **Model**. If the test fails, the
dialog stays open with *Credential validation failed: …*; a new configuration is then not saved.

> A second banner may follow: either *price added from …*, or *"…" has no price — its calls would be billed
> at the fallback rate (an estimate)*. Step 6 explains both.

## Step 3 · Test it from the card

1. On the new card, press **Test**.

**Checkpoint.** The card reads **✓ Credentials valid**. Press **Test** whenever you rotate a key or suspect a
provider outage; the provider tabs above the cards (**All**, **Amazon**, **Anthropic**, …) filter the list
when it grows.

## Step 4 · Give two agents different LLMs

To compare models fairly, compare the **same kind of agent** with the **same tools** on each model. Your
starter configuration has two Ideate agents with the same wiring — the demo database's tools — on different
LLMs:

| Agent | Starter LLM configuration |
|---|---|
| **@IDGGT** · *Ideate and Explore (fitness_db) - Entry Frontier* | Google - Gemini Flash Lite |
| **@IDEAT** · *Ideate and Explore (fitness_db) - Open Model* | OpenRouter - Llama 4 Scout |

Point one at your guide 01 configuration and the other at the new one:

1. **Anatomy** → **Agent Profiles** → the **Ideate** tab (green).
2. On **@IDGGT**, open **More options** (⋯) → **Edit Profile**.
3. Under **Provider Configuration**, set **LLM Configuration** to your guide 01 configuration (leave it if it
   already is). Press **Save Profile**.
4. Do the same on **@IDEAT** with the configuration from step 2.
5. On each card, press **Test**, then switch on **Activate for Consumption**.

**Checkpoint.** Both toggles stay on. The test of these agents includes a line on **tool calling**, because
they call tools through the LLM: *Tool calling: supported (model emitted a tool call).* On the **LLMs** tab,
both configurations now carry a green **Active** badge.

> **The toggle flips back off?** A line of the test was not a success. A model that does not call tools
> reads *Tool calling: the model did not use the provided tool …* — choose another model for this
> comparison, or compare two Optimize agents instead (`@OPGGT` and `@OPTIM` are the same pair in the
> Optimize class).

## Step 5 · Ask both the same question

Ask each agent in its **own new session**, so that neither sees the other's answer:

1. **Reasoning** → start a new session. Type `@`, choose **@IDGGT**, and ask:

   ```
   Which five products have the lowest stock?
   ```

2. Start another new session. Choose **@IDEAT** and ask the same question.

**Checkpoint.** Both answers should list the same five products:

| Product | Stock |
|---|---|
| Precor EFX 835 Elliptical | 7 |
| Force USA G20 All-In-One Trainer | 8 |
| Life Fitness Club Series+ Treadmill | 9 |
| Life Fitness T5 Treadmill | 10 |
| Assault AirRunner | 11 |

*(Values as of December 2026.)*

Then compare the two sessions in **Live Status**:

| Look at | What it tells you about the model |
|---|---|
| The **Executing Tool: …** steps | Which tools the model chose, and how many calls it needed |
| The `base_readQuery` arguments | The SQL it wrote — the same rows can come from different SQL |
| **Last Turn** In / Out | How many tokens the model read and wrote for this answer |
| **Turn Cost** | What this answer cost at the configuration's price |

A model that reaches the right rows in fewer calls is both cheaper and faster on this kind of question.

## Step 6 · Read what a turn costs

**In every session.** The token counters at the top of the Live Status panel show **Last Stmt**, **Last Turn** and
**Session Total** (each with *In* and *Out* tokens), and below them **Turn Cost** and **Session Cost** in
dollars. They are counted from the tokens the provider reports, priced at the model that served the turn.

**Across the deployment** *(admin accounts)*. **Administration** → **Cost**:

| Section | What it holds |
|---|---|
| **Cost Analytics** | **Total Cost**, **Avg / Session**, **Avg / Turn**, **Sessions**; **Cost by Provider**; **Top 5 Expensive Models** |
| **Model Cost Configuration** | The price per model. The sync icon (*Sync pricing and availability*) checks the providers for model availability and fetches current prices; **Add Manual Entry** sets a price yourself — a manual price is never overwritten by a sync |
| **Default Fallback Cost** | The price, per 1M input and output tokens, *used for models not found in the pricing table* |

This is where the banner from step 2 points (it calls the place *Cost Management*): a model without a price is
billed at the **Default Fallback Cost**, so its **Turn Cost** is an estimate until you add its price. OpenRouter
and Friendli publish their prices; the platform reads them directly. Other providers' prices come from
LiteLLM's public price list.

## Step 7 · Optional: give an agent a fallback LLM

A fallback is the one configuration an agent may switch to when its own LLM is exhausted — rate-limited,
overloaded, timed out after retries — or its provider is marked down.

1. **Edit Profile** on the agent → **Provider Configuration** → **Fallback LLM**.
2. Choose a configuration. The list starts with **None — no fallback** and never offers the agent's own LLM.
3. Press **Save Profile**.

| What you will see when it acts | Where |
|---|---|
| A **served by …** chip on the answer | The chat |
| A **Served by Fallback** step | Live Status |
| The turn's cost, at the fallback's price | **Turn Cost** |

> **The fallback acts only when the Resilience Envelope is on.** The Docker Compose file switches it on
> (`TDA_RESILIENCE_ENVELOPE=1`); a server started with `python -m trusted_data_agent.main` has it off unless
> you add `TDA_RESILIENCE_ENVELOPE=1` to `.env` and restart. With it off, an exhausted LLM is reported as an
> error and the fallback is not used.

The fallback is part of the agent's deployment record: changing it later shows up as a change to that
agent's deployment ([guide 18](README.md#track-4--trust-and-governance) covers signing).

---

## Check it worked

- [ ] Two LLM cards read **✓ Credentials valid**.
- [ ] You loaded a model list with the refresh icon and saw the **Recommended** and **All Models** groups.
- [ ] @IDGGT and @IDEAT are activated, on different configurations.
- [ ] Both returned the five products in step 5.
- [ ] You read a **Turn Cost** for each of them.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| *Please enter: …* when you press refresh | A required credential field is empty | Fill the fields named in the message |
| *Failed to fetch models: …* | Wrong key, wrong region or endpoint, or no network route to the provider | Correct the credential; for a local host, check it answers from the machine the platform runs on |
| *No models found* | The account sees no models through this listing | Amazon: try **Inference Profiles**. Azure: check **Deployment Name** |
| *Please select a model* | No model chosen | Refresh, then pick one |
| *Credential validation failed: …* | The test call failed; a new configuration was not kept | Read the provider's message: key, model access, or quota |
| Friendli: no model list, only a text box | A **Dedicated Endpoint URL** is set | Enter the endpoint ID, or clear the URL for serverless models |
| A Gemini model ignores a Thinking Budget of `0` | The model refuses disabled thinking | Expected; the platform runs it with thinking on |
| An agent's activation toggle flips back off | One line of its test failed | Press **Test** and read the failing line |
| **Turn Cost** looks too low or too high | The model has no price and the **Default Fallback Cost** applies | **Administration** → **Cost**: sync, or **Add Manual Entry** |
| The fallback never acts | The Resilience Envelope is off | Step 7 |

## What you just used

- **LLM configuration** — provider + credentials + one model, named, tested on save, encrypted at rest.
- **Recommended models** — a shipped, per-provider starting list, starred in the model picker; **All
  Models** lists the rest of what your account can reach.
- **Thinking Budget** — Gemini's reasoning-token setting; best-effort when set to `0`.
- **Judge** — whether a configuration also scores answers and serves the answer gates.
- **Fallback LLM** — the one alternative an agent may use when its LLM is unavailable; always disclosed on the
  answer.
- **Turn Cost** — tokens reported by the provider, priced at the model that served the turn.

## Next

| Where to | Why |
|---|---|
| [Guide 03 · Connect a data source](03-connect-a-data-source.md) | Test the demo database the starter agents just used |
| [Guide 04 · Build your first data agent](04-build-your-first-data-agent.md) | Build an Optimize agent of your own on the LLM you prefer |
| [Guide 05 · Choose a profile class](05-choose-a-profile-class.md) | See how the same question behaves in Ideate, Focus, Optimize and Coordinate |
| [Guide 30 · Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) | Budgets and cost governance for a whole deployment |
| [LLM provider architecture](../../Architecture/LLM_PROVIDER_ARCHITECTURE.md) | How providers, retries and fallbacks work underneath |

All guides are listed in the [how-to index](README.md).
