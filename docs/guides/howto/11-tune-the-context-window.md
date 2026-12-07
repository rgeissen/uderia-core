# 11 · Tune the context window

> **Track 2 — Building agents** · about 30 minutes · after [guide 10](10-control-what-the-agent-sees.md)

By the end of this guide you will have:

- read how one **@FIT** turn spent its context — in Live Status and in the Resource Panel's **Context** view;
- held a twelve-turn conversation with @FIT and read it back in **Utilization Analytics**;
- capped the context with a **session** limit and a **profile** limit, and seen which one wins;
- sent one turn on **Turn summaries** instead of the full history;
- created your own **context window type** that gives the knowledge graph more room, and bound it to @FIT.

```mermaid
flowchart LR
    A[1 · Read one turn] --> B[2 · Hold a long session]
    B --> C[3 · Read the analytics]
    C --> D[4 · Cap the context]
    D --> E[5 · Turn summaries]
    E --> F[6 · Your own type]
    F --> G[7 · Bind and compare]
```

---

## The idea in one minute

Before every LLM call the platform assembles the model's context from **modules** — the system prompt,
the tool definitions, the conversation so far, the knowledge graph, and so on. A **context window type**
decides how the budget is shared between them.

```mermaid
flowchart LR
    L[Context limit<br/>model · profile · session] --> R[minus output reserve]
    R --> B[Input budget]
    B --> M1[System Prompt]
    B --> M2[Tool Definitions]
    B --> M3[Conversation History]
    B --> M4[Knowledge Graph]
    B --> M5[… other modules]
```

| Term | Meaning |
|---|---|
| **Context limit** | The model's limit — from the platform's model catalogue, 128K tokens when the model is not listed — unless an agent or a session sets a lower one |
| **Output Reserve %** | The share kept free for the model's answer. The rest is the **input budget** |
| **Target %** | A module's share. Targets are weights: the platform scales the active modules' targets so they fill the input budget |
| **Min % · Max %** | Bounds on a module's share, whatever the scaling and the rules do |
| **P** (priority) | Higher-priority modules are assembled first |
| **Condensation Order** | When the assembled context is still over budget, modules are shortened top to bottom — **Truncate**, or **RAG Offload** (keep a floor, bring back only the parts most similar to the question) |
| **Dynamic Adjustments** | Rules that move budget on conditions: **First Turn**, **No Documents**, **Long Conversation**, **High Confidence RAG** |

The four context window types every account starts with:

| Type | id | What it favours | Modules switched off |
|---|---|---|---|
| **Balanced** *(default)* | `cwt-default-balanced` | Everything evenly; reserve 12% | None |
| **Knowledge Heavy** | `cwt-knowledge-heavy` | Knowledge documents (target 40%) | Tool Definitions, Plan Hydration, Workflow History |
| **Conversation First** | `cwt-conversation-first` | Conversation history (target 50%) | Tool Definitions, RAG Cases, Plan Hydration, Workflow History |
| **Token Efficient** | `cwt-token-efficient` | The smallest viable context; reserve 15% | Knowledge Documents, Uploaded Documents, Component Instructions, Knowledge Graph |

Knowledge Heavy and Conversation First are made for Focus and Ideate agents. On an Optimize agent such as
@FIT, switching Tool Definitions off saves nothing: the planner then reads its tool list outside the
budget, where the context window card no longer shows it.

The modules, as their labels read in Live Status:

| Module | Holds | Optimize | Focus · Ideate |
|---|---|---|---|
| **System Prompt** | The agent's instructions | yes | yes |
| **Tool Definitions** | The tools shown this turn (guide 10) | yes | — |
| **Conversation History** | Earlier questions and answers | yes | yes |
| **RAG Cases** | Champion cases ([guide 07](07-teach-an-optimize-agent-with-planner-repositories.md)) — reads 0: the planner adds them outside this budget | yes | — |
| **Knowledge Documents** | Chunks from knowledge repositories | yes | yes |
| **Knowledge Graph** | The subgraph the question touches ([guide 09](09-ground-an-agent-with-a-knowledge-graph.md)); the more budget, the more nodes | yes | yes |
| **Plan Hydration** | Results of the previous turn, so the plan can reuse them | yes | — |
| **Uploaded Documents** | Files attached to the question | yes | yes |
| **Component Instructions** | How to use the enabled components (guide 10) | yes | Ideate only |
| **Workflow History** | Earlier turns' plans and tool calls | yes | — |
| **Findings** | The verified results of earlier turns | yes | yes |
| **Agent Memory** | What the agent remembers about you, when the Agent Memory component is on | yes | yes |
| **Released Reviews** | Answers an owner released from the review queue ([guide 20](20-work-the-review-queue.md)) | yes | yes |

A module with nothing to contribute — no graph bound, no file attached — uses no tokens.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and is activated.
- [Guide 10](10-control-what-the-agent-sees.md): you know where **Edit Profile**, **Live Status** and the
  **Resource Panel** are.
- [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md) for step 7. Without a graph, step 7 still works,
  but the **Knowledge Graph** module stays at 0.
- Everything here is in the public core.

> **A large model hides the effects.** On a model with a context of a million tokens, a twelve-turn session
> uses a few percent of it. Step 4 lowers the limit so that you can watch the budget bind.

---

## Step 1 · Read the context window of one turn

1. Open **Reasoning**, start a new session, choose **@FIT** with `@`, and ask:

   ```
   How many customers are in the Customers table?
   ```

2. In **Live Status**, expand **Context Window Assembly** — the turn's full assembly.

   | On the card | Meaning |
   |---|---|
   | **Context Window (Balanced)** | The type @FIT is bound to |
   | *used*K / *budget*K tokens (*%*) | What the assembly used of the input budget |
   | The coloured bar and the labels, e.g. *System Prompt(…K)* · *Tool Definitions(…K)* | Each module's tokens |
   | **Condensed:** *module (strategy, saved …K)* | A module was shortened to fit (step 4) |
   | **Distilled:** *N rows → metadata* | A large tool result was summarised for the model |
   | **Reallocated:** *…K surplus → module (+…K)* | Budget a module did not use was given to one that needed it |
   | **Profile override:** / **Session override:** (a yellow line) | A lower limit is in force (step 4) |

   Further down, **Context Assembly (Strategic)** — and **Context Assembly (Tactical)** for each tactical
   call — shows the subset that planning call actually read.

3. Open the Resource Panel's **Context** view (rail label **Context**).

   | In the view | Meaning |
   |---|---|
   | Title, description, *Profile: Fitness Analyst*, *N active / 12% reserve* | The bound type |
   | **Session Context Limit** | Step 4 |
   | **Target** bar · **Actual** bar | The type's targets, and what the last turn allocated |
   | One card per module: target %, **P**, then **Alloc** (with the difference from the target) and **Used** | **Used** turns yellow above 50% of the allocation and red above 80%; *idle* when the module contributed nothing |
   | Purple tags on a card, e.g. **first turn**, **no documents attached** | Dynamic adjustments that fired for this module |
   | **Last Query** · Turn N | The last turn's total, its limit, and the adjustments, condensations and reallocations |

   Modules the type does not list — **Findings**, **Agent Memory**, **Released Reviews** — run with their
   defaults; they appear in the Live Status card, not as cards here.

**Checkpoint.** The answer is **100** customers. The Live Status card reads **Context Window (Balanced)**,
and the Context view shows **first turn** on **Tool Definitions** and **no documents attached** on
**Uploaded Documents** and **Conversation History**: on the first turn the tools get their maximum share,
and with no file attached the documents' share goes to the history.

## Step 2 · Hold a long conversation

Stay in the same session and ask the next eleven questions in order. Each builds on earlier answers, so
the history matters. Expected answers are given where they are definite *(values as of December 2026)*.

| Turn | Ask | Expect |
|---|---|---|
| 2 | `How many service tickets are open, in progress and closed?` | 35 · 24 · 41 |
| 3 | `Which month of 2023 had the highest sales revenue?` | October 2023 — 15,116.94 |
| 4 | `Who was the top customer in that month?` | Mikhail Smirnov — 6,999.00 |
| 5 | `Which brand has the most open service tickets?` | Schwinn — 5 |
| 6 | `List that brand's products with their stock.` | Five products: 170 Upright Bike 71 · 270 Recumbent Bike 65 · 470 Elliptical 47 · Airdyne AD7 32 · IC4 Indoor Cycle 55 |
| 7 | `Which five products have the lowest stock?` | Guide 04, step 3 — Precor EFX 835 Elliptical (7) first |
| 8 | `Do any of those have open service tickets?` | Assault AirRunner and Precor EFX 835 Elliptical |
| 9 | `Chart the open service tickets by product type.` | Stationary Bike 7 · Treadmill 5 · Elliptical 4 · Home Gym 4 lead |
| 10 | `Summarise in three sentences what we found about service tickets.` | A summary of turns 2, 5, 8 and 9 |
| 11 | `How many sales were made in the month you named in your third answer?` | 10 |
| 12 | `And what did that month's top customer spend in it?` | 6,999.00 |

After each turn, glance at the **Conversation History** label in **Context Window Assembly** and at the
**Last Turn** **In** counter.

**Checkpoint.** The **Conversation History** label grows from turn to turn. From turn 11 the Context view
shows a **long conversation** tag on **Conversation History** — the Balanced rule for long sessions fired.
Turns 11 and 12 answer **10** and **6,999.00**: the history still reaches back to turns 3 and 4.

## Step 3 · Read the session in Utilization Analytics

1. Open **Anatomy** → **Memory** → **Context Window**, and scroll to **Utilization Analytics**.
2. **Session**: choose the session of step 2.

| Section | Shows |
|---|---|
| **Context Window Type:** | The type the session ran with |
| **Avg Utilization** · **Peak Utilization** · **Condensations** · **Turns Analyzed** | The session in four figures; utilisation is green, yellow above 50%, red above 80% |
| **Utilization Per Turn** | One stacked bar per turn, coloured by module |
| **Module Utilization Summary** | Per module id (`conversation_history`, `tool_definitions`, …): **Avg Util %** of its allocation, and how often it was **Condensed** |
| **Dynamic Adjustments Fired** | How often each rule fired, e.g. *First Turn: 1x*, *Long Conversation: 2x* |

**Checkpoint.** **Turns Analyzed** counts the turns of steps 1 and 2, and **Utilization Per Turn** shows the
conversation history's colour growing toward the last bars.

## Step 4 · Cap the context: session, then profile

Two sliders lower the limit. The lowest one wins, and a session can only go lower than its agent:

| Limit | Where | Lasts |
|---|---|---|
| **Session** | Resource Panel → **Context** → **Session Context Limit** | This session only |
| **Profile** | **Edit Profile** → **AI Stack** → **Provider Configuration** → **Context Limit** | Every session of the agent |
| **Model** | The model's own limit | — |

**Session limit.**

1. In the Context view, **Session Context Limit**: untick **Model default**. A slider and a field in K appear.
2. Enter `16` in the field (16K tokens), then ask, in the same session:

   ```
   Which brand has the most closed service tickets?
   ```

**Checkpoint.** The status under the slider reads *Session limited to 16K of …*. The Live Status card shows
**Session override: 16K limit** and a budget of **14.4K** tokens — 16,384 less the 12% output reserve.
If the turn no longer fits, a **Condensed:** line names the module that was shortened — often **History**.

A limit this small also shortens the tool definitions and component instructions. Use it to watch the
budget bind, not to run an agent. Tick **Model default** again when you are done.

**Profile limit.**

3. Open @FIT's **Edit Profile** → **AI Stack** → **Provider Configuration**. Under **Context Limit**, switch
   **Use model default** off and enter `20` in the field (K). The line below reads *Context limited to 20K
   tokens (model supports …)*. Press **Save Profile**.
4. Ask @FIT any question.

**Checkpoint.** The Live Status card shows **Profile override: 20K limit**. In the Context view, the
session box's checkbox now reads **Profile default**, and its slider stops at 20K.

5. Switch **Use model default** back on and press **Save Profile**. (A profile limit is worth keeping when
   an agent should stay cheap per turn — set it well above what its turns need.)

## Step 5 · Send one turn on Turn summaries

The chip on the composer says which history the next turn reads:

| Chip reads | The next turn reads | How |
|---|---|---|
| **Full context** *(default)* | The whole conversation | — |
| **Turn summaries** | Only the summaries of earlier turns' workflows | Hold **Alt** while you send — for this question only |
| **Turn summaries · locked** | The same, for every turn until you unlock | Click the chip, or press **Shift + Alt**; again to unlock |

1. Hold **Alt**, and while holding it send:

   ```
   Which customer bought the most units in total?
   ```

**Checkpoint.** While **Alt** is down the chip reads **Turn summaries**; after you release it, it reads
**Full context** again. Use Turn summaries for a question that does not need the conversation — a new topic
in a long session — and the turn does not carry the whole history.

## Step 6 · Create your own context window type

Give the knowledge graph a larger share, and let long histories be offloaded instead of cut.

1. **Anatomy** → **Memory** → **Context Window** → **Context Window Types**. On the **Balanced** card, press
   **Duplicate**. A card **Balanced (Copy)** appears.
2. On it, press **Edit**. The **Edit Context Window Type** dialog opens.

   | Field | Enter | Why |
   |---|---|---|
   | **Name** | `Fitness Graph` | Names must be unique |
   | **Description** | `Balanced, with more room for the knowledge graph.` | Shown on the card and in the Context view |
   | **Output Reserve %** | leave `12` | 5 to 30 |

3. **Module Composition**: on the **Knowledge Graph** row set **Target** `16` and **Max** `30`.
   The line above the rows reads *Total: N% / 88% available (12% reserved)* — red when the targets add up to
   more than the available share. That is not an error: targets are weights, scaled to fit at run time.
4. **Condensation Order**: on the **Conversation History** row, change **Truncate** to **RAG Offload**.
   Leave **Floor %** at `30` and **Max Store MB** at `10`. Only Conversation History, Uploaded Documents,
   Plan Hydration and Workflow History offer RAG Offload.
5. **Dynamic Adjustments**: leave the four rules. **+ Add Rule** adds one:

   | Action | Effect |
   |---|---|
   | **Force Full** | Raise a module to its **Max** while the condition holds |
   | **Transfer** | Move a module's whole share to another module |
   | **Reduce** | Cut a module's share by a percentage |

6. Press **Update**.

**Checkpoint.** A **Fitness Graph** card shows *Modules:* and *Output Reserve: 12%*, with **Edit**,
**Duplicate** and **Delete**. The **Balanced** card keeps its **Default** badge and a disabled **Delete**.

## Step 7 · Bind the type to @FIT and compare

1. @FIT's **Edit Profile** → **AI Stack** → **Provider Configuration** → **Context Window**: choose
   **Fitness Graph**. Press **Save Profile**.
2. Start a new session, choose @FIT, and ask the question from guide 09:

   ```
   For the four product types with the most open service tickets, how many units were sold and what revenue did those sales bring in?
   ```

**Checkpoint.** The Live Status card reads **Context Window (Fitness Graph)**. In the Context view, the
**Knowledge Graph** card shows a target of **16%**. With a graph bound (guide 09), the **Knowledge Graph**
label and the **Knowledge Graph Enrichment** step are there, and the answer matches
[guide 09, step 5](09-ground-an-agent-with-a-knowledge-graph.md#step-5--ask-again-and-read-the-trace).

Compare the **Knowledge Graph** label with a turn of the same question on **Balanced**. A larger budget
lets a larger subgraph in; on a database as small as `fitness_db` the whole relevant subgraph may already
fit, and the two read the same.

3. To go back, choose **Balanced (Default)** in **Context Window** and press **Save Profile**. A type an
   agent is bound to cannot be deleted: **Delete** answers *Cannot delete context window type: 1 profile(s)
   assigned: …*.

---

## Check it worked

- [ ] You read **Context Window Assembly** and the Resource Panel's **Context** view for one turn.
- [ ] Your twelve-turn session appears in **Utilization Analytics**.
- [ ] You saw **Session override** and **Profile override** on the card — and cleared both, or chose to
      keep a profile limit.
- [ ] The chip read **Turn summaries** while **Alt** was held.
- [ ] A **Fitness Graph** type exists, and a turn of @FIT ran with it.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The Context view says *No context window type bound to profile "…"* | The agent stores no type | **Edit Profile** → **AI Stack** → **Context Window**; save |
| The Context view shows another agent | The view follows the agent chosen in the question box | Choose @FIT with `@` |
| Utilisation stays at a few percent | The model's context is large | Expected; step 4 makes the budget small enough to watch |
| No **Condensed:** line, even at 16K | Every module fitted its allocation | Expected on short turns; continue the session, or lower the limit further (the minimum is 4K) |
| Turns go wrong after a small limit | Tools and component instructions were shortened too | Tick **Model default**; keep a profile limit no lower than the agent needs |
| **Update** shows *Context window type name '…' is already in use.* | Another type has that name | Choose another name |
| **Delete** is disabled on **Balanced** | The default type cannot be deleted | Expected |
| **Delete** fails with *Cannot delete context window type: …* | An agent is bound to the type | Bind the agent to another type first (step 7, item 3) |
| Turn 11 or 12 names the wrong month or customer | The model lost track of an earlier turn | Read **Conversation History** in the card; name the month (*"in October 2023"*) |
| An Optimize agent on **Knowledge Heavy** or **Conversation First** shows no **Tool Definitions** label | Those types switch the module off | Use **Balanced**, **Token Efficient** or your own type |
| The activation toggle on @FIT is off after saving | A test is needed again | Press **Test**, then switch **Activate for Consumption** on (guide 04, step 2) |

## What you just used

- **Context window type** — the plan for sharing the input budget between modules: targets, bounds,
  priority, condensation order, dynamic adjustments.
- **Module** — one source of context; it contributes up to its allocation and nothing when it has nothing.
- **Five-pass assembly** — resolve the active modules, apply the adjustments, allocate and assemble, give
  unused budget to modules that need it, condense if still over budget.
- **Condensation** — **Truncate**, or **RAG Offload**: keep a floor and retrieve only the parts most similar
  to the question; the **RAG** badge in the *Condensed:* line marks it.
- **Context limit** — model, profile, session; the lowest wins.
- **Full context · Turn summaries** — which history the next turn reads.
- Details: [Context window architecture](../../Architecture/CONTEXT_WINDOW_ARCHITECTURE.md).

## Next

| Where to | Why |
|---|---|
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | A turn that "forgot" something, or cost too much, read from the same card |
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | What fills the **Knowledge Graph** module |
| [Guide 15 · Use Agent Memory across sessions](15-use-agent-memory-across-sessions.md) | What fills the **Agent Memory** module |
| [Guide 30 · Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) | Put the token figures into money and limits |

All guides are listed in the [how-to index](README.md).
