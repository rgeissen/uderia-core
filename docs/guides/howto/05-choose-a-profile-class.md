# 05 · Choose a profile class

> **Track 1 — Getting started** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- a rule for choosing between **Ideate**, **Focus**, **Optimize** and **Coordinate** — and the **Ideate + tools**
  variant — for your own use case;
- asked **the same question** of every class, using the starter agents, and seen why the answers differ;
- read what each class spends on a turn;
- seen a Coordinate agent **skip its synthesis call** when one expert has the whole answer.

```mermaid
flowchart LR
    A[1 · Prepare the starter agents] --> B[2 · Ideate]
    B --> C[3 · Ideate + tools]
    C --> D[4 · Focus]
    D --> E[5 · Optimize]
    E --> F[6 · Coordinate]
    F --> G[7 · Compare]
```

---

## The idea in one minute

Every agent — a *profile* in the configuration screens — has one **class**. The class decides *how* the agent
works on a question, and so what it can answer and what a turn costs. It is chosen when the agent is created
(the tab you add it from) and shown by colour everywhere.

```mermaid
flowchart TD
    Q{Does the answer need<br/>live data from a system?}
    Q -- No --> K{Must it come from<br/>your own documents?}
    K -- Yes --> F[Focus]
    K -- No --> I[Ideate]
    Q -- Yes --> M{More than one domain<br/>or agent needed?}
    M -- Yes --> C[Coordinate]
    M -- No --> P{Multi-step, auditable,<br/>repeatable?}
    P -- Yes --> O[Optimize]
    P -- "No — a quick lookup<br/>in a conversation" --> IT[Ideate + tools]
```

| | **Ideate** | **Ideate + tools** | **Focus** | **Optimize** | **Coordinate** |
|---|---|---|---|---|---|
| Colour | Green | Green | Blue | Purple | Orange |
| What it does | Converses with the LLM | Converses, and the LLM calls MCP tools as it goes | Searches knowledge repositories, then answers from what it found | Plans phases, runs tools per phase, answers from the results | Routes the question to other agents (*experts*) and combines their answers |
| Needs an MCP server | No | Yes | No | Yes | No — its experts may |
| Needs a knowledge repository | No (optional: **Use Knowledge Collections**) | No | Yes — at least one | No (a planner repository is created for you) | No — its experts may |
| Cost per turn | One LLM call | One LLM call per tool round | Retrieval (no LLM) + one answer call | A planning call, a call per phase unless the fast path skips it, an answer call | A routing call + each expert's own turn + a synthesis call — skipped when one expert has the whole answer |
| Best for | Drafting, brainstorming, explaining | Quick, conversational lookups | Documentation, policies, reference answers | Data questions, multi-step work, answers you must audit | Questions that span several agents or domains |

The same LLM can serve every class; the class decides how much work is done around it. (The first turn of
a session also makes a small call to name the session, whatever the class.)

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): **@UDERIA** answers, and is your default agent.
- [Guide 03](03-connect-a-data-source.md): the demo connection passes its test.
- [Guide 04](04-build-your-first-data-agent.md): you know how to read Live Status for an Optimize agent.
- The starter agents this guide uses all run on **Google - Gemini Flash Lite**:

  | Class | Tag | Name |
  |---|---|---|
  | Ideate | **@IDGGT** | Ideate and Explore (fitness_db) - Entry Frontier |
  | Focus | **@FOGGT** | Focus (Fitness Grounded Documentation) - Entry Frontier |
  | Optimize | **@OPGGT** | Optimize (fitness_db) - Entry Frontier |
  | Coordinate | **@COGGT** | Coordinate (Fitness Expert) - Entry Frontier |

  If you did not key Gemini in guide 01, point each of them at a configuration you did key
  ([guide 02](02-connect-an-llm-provider.md), step 4).

---

## Step 1 · Prepare the starter agents

Three of the four are ready after a test. Two need a look first.

**Ideate and Optimize.** In **Anatomy** → **Agent Profiles**, on **@IDGGT** (**Ideate** tab) and **@OPGGT**
(**Optimize** tab): press **Test**, then switch on **Activate for Consumption**.

**Focus — check @FOGGT's repository.** The starter Focus agents (@FOGGT, and @FOCUS on OpenRouter) were
configured against a fitness documentation repository by its number, and repository numbers belong to the
installation that made them. On the **Focus** tab, press **Test** on **@FOGGT**:

| The test says | Then |
|---|---|
| *None of the configured knowledge collections are accessible.* | The repository does not exist on your installation. Use **@UDERIA** for the Focus step |
| A success line for its knowledge collections | It is bound to *some* repository of yours — open **Edit Profile** and check which before you trust its answers. If it is not one you meant, use **@UDERIA** |

This guide uses **@UDERIA** for Focus: it is a Focus agent with its repository attached, and it is your
default, so a question without a tag goes to it.

**Coordinate — choose @COGGT's experts.** The starter Coordinate agents route to **@OPTIM** and **@FOCUS**,
which run on OpenRouter, and @FOCUS has the repository issue above. Give @COGGT experts that work:

1. On the **Coordinate** tab, open **@COGGT** → **More options** (⋯) → **Edit Profile**.
2. Open **Available Child Profiles**. Clear **@OPTIM** and **@FOCUS**; tick **@OPGGT** and **@UDERIA**.
3. Press **Save Profile**, then **Test**, then switch on **Activate for Consumption**.

**Checkpoint.** @IDGGT, @OPGGT and @COGGT are activated. @COGGT's test reads *Genie profile coordinating 2
child profile(s): @OPGGT, @UDERIA.* (order may differ). The experts themselves do not need to be activated: a
coordinator calls them directly.

## Step 2 · Ideate — the LLM alone

@IDGGT is an Ideate agent *with* tools. Take them away for one question:

1. **Edit Profile** on @IDGGT → **Conversation Capabilities** → switch off **Use MCP Tools** → **Save Profile**.
2. **Reasoning** → new session → choose **@IDGGT** (if it is no longer in the `@` menu, press **Test** and
   switch **Activate for Consumption** on again). Ask:

   ```
   How many service tickets are open?
   ```

**Checkpoint.** Live Status shows no database tool — no `base_readQuery`, nothing from `fitness_db`. (Its
steps read **Calling LLM: Execution**, or, if the agent keeps a component with a tool such as charting,
**… Started (N tools available)** — those N are component tools, not database tools.) The agent has no way to
read the database: a good answer says so. If it offers a number, that number is invented — which is exactly why
Ideate is not the class for data questions.

## Step 3 · Ideate + tools — the LLM calls tools as it talks

1. Switch **Use MCP Tools** back on for @IDGGT, check that **MCP server** is
   **Uderia demo — read-only (fitness_db)** (switching tools off cleared it), and **Save Profile** (test and
   activate again if needed).
2. New session → **@IDGGT** → the same question.

**Checkpoint.** Live Status shows **… Started (N tools available)**, then **Executing Tool: base_readQuery**
(or a schema tool first), and the answer gives the figure:

| Status | Tickets |
|---|---|
| Open | **35** |
| In Progress | 24 |
| Closed | 41 |

*(Values as of December 2026.)* An answer of **59** counted *In Progress* as open; that is a reading of the
question, not a wrong query — check which statuses it says it counted.

There is no plan: the LLM decides call by call, inside one conversation loop. Light, and good for a quick
lookup; less predictable on multi-step work.

## Step 4 · Focus — answers from documents

New session, **no tag** — your default, @UDERIA, answers (if an agent badge is still in the question box, remove it). Ask the same question:

```
How many service tickets are open?
```

**Checkpoint.** Live Status shows a **Stage: Retrieval - Searching Knowledge (…)** step and no tool call. You get no count from
the database: either *No relevant knowledge found*, or an answer drawn from the platform's documentation —
which describes the demo database but holds none of its rows.

Now ask what Focus is for:

```
What is the difference between an Optimize agent and a Coordinate agent?
```

**Checkpoint.** An answer built from the retrieved documentation; the Live Status step lists the documents it
matched. A Focus agent knows exactly what its repositories hold — no more.

## Step 5 · Optimize — plan, act, answer

New session → **@OPGGT** → the ticket question.

**Checkpoint.** The pattern from guide 04: **Strategic Meta-Plan Generated**, a `base_readQuery` call (via a
tactical step or the fast path), the answer **35** open tickets, and a **Grounding Gate** check that the figure
came from the returned rows.

Optimize spends more calls than Ideate + tools on a one-line question, but every step is planned, recorded and
checked — and repeated questions get cheaper as its planner repository learns (guide 07).

## Step 6 · Coordinate — route to the expert who knows

New session → **@COGGT** → the ticket question.

**Checkpoint.** Live Status shows **LLM Routing Execution**, **Routing to 1 expert**,
**Invoking Expert: @OPGGT**, **Expert @OPGGT Completed**, then **Synthesis Skipped**. The answer is @OPGGT's:
**35**.

The coordinator skipped its own answer call because nothing needed combining. It does so only when all of
these hold — otherwise it synthesises:

| Situation | Synthesis call |
|---|---|
| One expert answered, and there is no earlier turn to weave in | **Skipped** — the expert's answer is passed through |
| One expert answered, but it was a Focus or Ideate expert and an Optimize expert went uncalled | Runs — the coordinator decides whether the Optimize expert is still needed |
| Two or more experts answered | Runs |
| A later turn in **Full Context** mode (there is history) | Runs |

Start another new session and ask a question that spans both experts:

```
What is a Focus agent, and which five products have the lowest stock?
```

**Checkpoint.** **Routing to 2 experts**, both experts invoked, then **LLM Synthesis Started** and
**LLM Synthesis Results**: one answer that explains Focus from the documentation and lists the five products
(Precor EFX 835 Elliptical **7**, Force USA G20 All-In-One Trainer **8**, Life Fitness Club Series+ Treadmill
**9**, Life Fitness T5 Treadmill **10**, Assault AirRunner **11**).

## Step 7 · Compare what each class spent

You now have one session per class for the same question. Open each and read **Last Turn** *In / Out* and
**Turn Cost** at the top of Live Status:

| Class | Where the tokens went |
|---|---|
| Ideate | One call: the question and the agent's instructions |
| Ideate + tools | Each tool round re-sends the conversation and the tool definitions |
| Focus | One call: the question plus the retrieved document chunks |
| Optimize | The planning call, any tactical step the fast path did not skip, the answer |
| Coordinate | The routing call, and the synthesis call when it runs. Each expert's turn runs in its own child session and is billed there, not added again here |

Do not choose the cheapest class: choose the class whose answer you can **use**. Ideate's turn was cheapest
and could not answer; Optimize's was dearest and can be audited line by line.

---

## Check it worked

- [ ] @IDGGT, @OPGGT and @COGGT are activated; @COGGT's experts are @OPGGT and @UDERIA.
- [ ] Ideate without tools gave no database figure; with tools it found **35** open tickets.
- [ ] Focus searched its repository and did not query the database.
- [ ] Optimize planned, queried, and passed the Grounding Gate with **35**.
- [ ] Coordinate showed **Synthesis Skipped** for one expert and **LLM Synthesis Results** for two.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| @FOGGT's test: *None of the configured knowledge collections are accessible.* | Its repository number does not exist on this installation | Use @UDERIA (step 1); guide 06 builds a Focus agent with its own repository |
| @COGGT fails on the starter experts | @OPTIM and @FOCUS run on OpenRouter, which you have not keyed, and @FOCUS has no repository | Step 1: experts @OPGGT and @UDERIA |
| @COGGT's test: *Genie profile has no child profiles configured.* | No expert ticked | Tick at least one in **Available Child Profiles** |
| An agent disappears from the `@` menu after an edit | It is no longer activated | **Test**, then **Activate for Consumption** |
| Ideate + tools: the activation toggle flips back off | The model does not call tools (*Tool calling: …* line) | Choose a tool-capable model ([guide 02](02-connect-an-llm-provider.md)) |
| Coordinate routed the ticket question to @UDERIA | The routing call misread the question | Ask again naming the data (*"in fitness_db"*); a coordinator routes on the experts' descriptions |
| No **Synthesis Skipped** on the first Coordinate question | The session already had a turn | Start a new session |

## What you just used

- **Profile class** — how an agent works: **Ideate** converses, **Focus** answers from knowledge repositories,
  **Optimize** plans and runs tools, **Coordinate** routes to other agents.
- **Ideate + tools** — an Ideate agent with **Use MCP Tools** on: tool calls inside a conversation loop, no plan.
- **Expert** — an agent a Coordinate agent may call; listed under **Available Child Profiles**, called without
  activation.
- **Synthesis pass-through** — a coordinator returning one expert's answer as it is, saving a call.
- **Grounding Gate** — Optimize's check that the answer's figures come from the rows it fetched.

## Next

| Where to | Why |
|---|---|
| [Guide 06 · Create a knowledge repository and a Focus agent](06-create-a-knowledge-repository-and-a-focus-agent.md) | A Focus agent on your own documents |
| [Guide 07 · Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) | Make Optimize cheaper on repeated questions |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | Design experts and descriptions that route well |
| [Coordinator architecture](../../Architecture/COORDINATOR_ARCHITECTURE.md) | Routing and synthesis in detail |
| [Engine modularization](../../Architecture/ENGINE_MODULARIZATION_ARCHITECTURE.md) | One engine per class, underneath |

All guides are listed in the [how-to index](README.md).
