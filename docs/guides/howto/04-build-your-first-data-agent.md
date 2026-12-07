# 04 · Build your first data agent

> **Track 1 — Getting started** · about 20 minutes · after [guide 03](03-connect-a-data-source.md)

By the end of this guide you will have:

- **@FIT**, an **Optimize** agent of your own that answers questions about the `fitness_db` demo database;
- read how it works in the **Live Status** panel — its plan, its tool calls, the SQL it ran;
- asked a **follow-up** that builds on the previous answer, and turned a result into a **chart**;
- checked its answers against the database yourself.

```mermaid
flowchart LR
    A[1 · Create @FIT] --> B[2 · Test and activate]
    B --> C[3 · Ask]
    C --> D[4 · Read the trace]
    D --> E[5 · Follow up]
    E --> F[6 · Chart it]
    F --> G[7 · Verify]
```

---

## The idea in one minute

An **Optimize** agent does not answer from memory. For each question it:

1. **plans** — writes a short strategy of *phases*, each with a goal and the tools that could reach it;
2. **acts** — per phase, picks a tool and its arguments (often a SQL query) and calls the MCP server;
3. **answers** — writes the reply from the rows it actually got back; when an administrator has switched
   on grounding enforcement, it also checks that the reply is grounded in them.

Every step is visible as it happens. When the plan already settles a phase's tool and arguments, the
platform skips the LLM call for that step — the *fast path* — and the trace says so.

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): one LLM configuration that passes its test.
- [Guide 03](03-connect-a-data-source.md): the demo connection passes its test.

> **A shortcut exists.** Your starter configuration already holds Optimize agents for this database —
> `@OPGGT` (on Gemini) and `@OPTIM` (on OpenRouter). This guide builds one from scratch, so that you know
> every switch you touch.

---

## Step 1 · Create the agent

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab (purple).
2. Press **+ Add Profile**. The dialog opens for an Optimize agent because that tab is selected.
3. **Profile Details**

   | Field | Enter | Why |
   |---|---|---|
   | Profile Name | `Fitness Analyst` | What people see |
   | Profile Tag | `FIT` | How people call it: `@FIT`. Up to five characters, upper case |
   | Description | `Answers questions about fitness_db sales, stock and service.` | Shown in the `@` menu and to coordinating agents |

4. **Provider Configuration** → **LLM Configuration**: the configuration you tested in guide 01.
5. **Data sources** → **MCP server**: **Uderia demo — read-only (fitness_db)**.
6. **Tools in context**: leave **Relevant per turn**.

   | Setting | What the model sees on each turn |
   |---|---|
   | **Relevant per turn** *(default for new agents)* | Only the tools that could answer *this* question — matched by its words and its meaning — plus a search tool to find the rest |
   | All enabled tools | All 47 every turn: more tokens per call, more room to pick the wrong one |

   Either way the agent may only *call* the tools enabled below. This setting changes what is shown, never
   what is permitted.

7. **Resources** → **MCP Tools & Prompts**: the lists load from the server with everything enabled. Leave them as they are.
   (To narrow an agent later, switch off the families it should never use — `dba_` and `sec_`, for a business
   analyst.)
8. Press **Save Profile**.

**Checkpoint.** The Optimize tab shows a **Fitness Analyst** card with a purple **@FIT** tag.

## Step 2 · Test and activate it

1. On the card, press **Test**. The platform makes a real round trip to the LLM and checks the MCP server
   binding; each check reports its own line.
2. Switch on the toggle under the star — **Activate for Consumption**.

**Checkpoint.** The toggle stays on. An agent can only be activated once its tests pass; activation is what
lets you call it by its tag from the chat and through the REST API.

> You do not have to make @FIT your default — guide 01's @UDERIA can stay the default, and you call @FIT by
> name. That is how several agents share one conversation.

## Step 3 · Ask a first question

1. Open **Reasoning** and start a new session.
2. In the question box, type `@` — a menu lists your activated agents. Choose **@FIT** (arrow keys and
   **Tab**, or click). A purple badge appears in the box.
3. Ask:

   ```
   Which five products have the lowest stock?
   ```

**Checkpoint.** The answer lists five products with their stock, lowest first:

| Product | Stock |
|---|---|
| Precor EFX 835 Elliptical | 7 |
| Force USA G20 All-In-One Trainer | 8 |
| Life Fitness Club Series+ Treadmill | 9 |
| Life Fitness T5 Treadmill | 10 |
| Assault AirRunner | 11 |

*(Values as of December 2026. The demo data is stable, but if yours differ, step 7 shows how to check.)*

## Step 4 · Read the trace

The **Live Status** panel on the right recorded every step. Read it top to bottom:

| You see | What happened |
|---|---|
| **Tool Surface** | Which of the 47 tools were shown to the model for this question — the "Relevant per turn" choice at work |
| **Calling LLM for Planning** → **Strategic Meta-Plan Generated** | The phases and their goals |
| **Calling LLM for Tactical Action** | The tool chosen for a phase and its arguments — or, instead, **Plan Optimization** · *FASTPATH initiated*, when the plan already settled them |
| **Tool Execution Intent** → **Tool Execution Result** | The tool it called — usually `base_readQuery` — with the SQL it ran, then the rows that came back |
| **Grounding Gate** | *(Only when an administrator has switched on **Grounding Enforcement**, Administration → Config → Trust → Enforcement — off on a new deployment)* whether every figure in the answer can be traced to those rows |

The token counters in the header show what the turn cost; the **Context Window Assembly** step shows how
the context was spent.

> **Why this matters.** You never have to take a number on trust: the SQL and its result are one click
> away. If an answer looks wrong, this trace is where you find out why — guide 33 is built on it.

## Step 5 · Ask a follow-up

Without retyping the products, ask:

```
Do any of those have open service tickets?
```

(The `@FIT` badge stays in the box for the next question; if it is gone, choose @FIT again.)

**Checkpoint.** Two of the five have an **Open** ticket — the **Assault AirRunner** and the
**Precor EFX 835 Elliptical**; the **Life Fitness Club Series+ Treadmill** has one **In Progress**.

The agent resolved *"those"* from the previous turn: the session carries the conversation and the results of
earlier turns, so the plan can build on them instead of fetching them again.

## Step 6 · Turn a result into a chart

```
Chart the open service tickets by product type.
```

**Checkpoint.** A bar chart appears in the answer. Stationary bikes lead with **7** open tickets, ahead of
treadmills (**5**) and ellipticals and home gyms (**4** each).

New agents start with the **Data Visualization** component on, so the agent can draw what it fetched. Which
components an agent has — and what each costs per turn — is the subject of guide 10.

## Step 7 · Verify an answer yourself

Trust, then verify — the platform makes it cheap. Ask @FIT a question with a definite answer:

```
Who are our top three customers by total spend?
```

Then open the **Tool Execution Intent** step of the `base_readQuery` call in Live Status and read its SQL. It should join `Sales` to `Customers`,
sum `TotalAmount` per customer, and keep the top three:

| Customer | Total spend |
|---|---|
| Mikhail Smirnov | 6,999.00 |
| Leo Taylor | 6,495.00 |
| Peregrine Took | 5,999.99 |

If the agent's SQL differs but returns the same rows, that is fine — there is more than one correct query.
If the *numbers* differ, the trace tells you which step went wrong.

---

## Check it worked

- [ ] The **@FIT** card is activated (toggle on).
- [ ] The `@` menu in the question box offers @FIT.
- [ ] The lowest-stock answer matches the table in step 3.
- [ ] You found the SQL of a turn in Live Status.
- [ ] A follow-up with *"those"* was understood.
- [ ] A chart rendered in the answer.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The tool lists in the dialog stay on *Loading…* or read *No tools found* | The demo server is not reachable from the platform | Guide 03, *If something goes wrong* |
| The activation toggle flips back off | A test failed — usually the LLM | Press **Test** and read the failing line; fix the LLM configuration (guide 01, step 6) |
| @FIT is not in the `@` menu | The agent is not activated | Step 2 |
| The answer is right but different in form | Models phrase and format differently | Expected; check the figures, not the wording |
| An answer has wrong figures | The model chose a wrong table, column or join | Read the SQL in Live Status. Ask again, naming the table (*"using SaleDetails"*); or try a stronger model — guide 02 |
| The agent writes SQL but the turn fails with a database error | Self-correction ran out of attempts | Expand the failing step; the database's error message says what the SQL got wrong |
| *"delete…"* or *"update…"* requests fail | The demo account may only read | Expected — see guide 03, *Read-only, by account* |
| No chart, only a table | The model answered in text | Ask explicitly: *"as a bar chart"* |

## What you just used

- **Optimize** — the agent class that plans, calls tools and answers from their results.
- **Strategic plan** and **tactical step** — the two levels of that work; the **fast path** skips the second
  when the first already settles it.
- **Tools in context** — what the model is *shown* per turn (Relevant per turn · All enabled), distinct from
  what it is *allowed* to call.
- **Activation** — the switch that lets an agent be called by tag and over the REST API, earned by passing
  its tests.
- **Grounding Gate** — the check, once an administrator switches it on, that the answer's figures come from
  the data the agent actually fetched (guide 17 shows where its state reads).

## Next

| Where to | Why |
|---|---|
| [Guide 05 · Choose a profile class](05-choose-a-profile-class.md) | When Optimize is the right class — and when Ideate, Focus or Coordinate is |
| [Guide 07 · Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) | Make @FIT faster and cheaper on questions it has answered before |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Ask @FIT from a script, a scheduler or another system |
| [Guide 17 · Read the Trust Circle in ten minutes](17-read-the-trust-circle.md) | See how the platform scores @FIT's behaviour over time |

All guides are listed in the [how-to index](README.md).
