# 10 · Control what the agent sees: tool surface, components, skills

> **Track 2 — Building agents** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- measured what **Tools in context** costs: the same question on **@FIT** with *Relevant per turn* and with
  *All enabled tools*, compared in the token counters;
- read a **Tool Surface** step — *Offered*, *Held*, *Found by the model*, *Denied by authority* — and made a
  tool appear under *Denied by authority*;
- read @FIT's **Component Configuration**: which components are on, which ones the platform holds (**Auto**)
  and which ones you hold (**Reset to default**);
- switched a **skill** on for @FIT and called it with `#name` from the question box;
- read every badge on the **Resource Panel** rail.

```mermaid
flowchart LR
    A[1 · Measure Relevant per turn] --> B[2 · Measure All enabled tools]
    B --> C[3 · Narrow and deny tools]
    C --> D[4 · Read the components]
    D --> E[5 · Use a skill]
    E --> F[6 · Read the rail]
```

---

## The idea in one minute

On every turn an agent's model reads four kinds of material besides your question. Each has its own
control, and each costs tokens:

| Material | Control | Where |
|---|---|---|
| **Tool definitions** — what each MCP tool does and takes | Which tools are enabled; which of them are *shown* on a turn; which are *denied* | **Edit Profile** → **Resources** → **MCP Tools & Prompts**; **Data sources** → **Tools in context**; **Trust** → **Agent Authority** |
| **Component instructions** — how to use a chart, the compute tool, a graph | Which components are on, and how intensely | **Edit Profile** → **Capabilities** → **Component Configuration** |
| **Skills** — reusable instructions: a style, domain knowledge | Which skills are enabled, which apply on every turn | **Edit Profile** → **Resources** → **Skills**; `#name` in the question box |
| **Everything else** — history, graph, documents | The context window type | [Guide 11 · Tune the context window](11-tune-the-context-window.md) |

Three words describe the state of any of these for an agent, and every badge uses them:

| Word | Question it answers |
|---|---|
| **available** | Is it on this agent's list at all? |
| **enabled** | Is it switched on — usable *when asked*? |
| **active** | Is it in effect on *every turn*, without being asked? |

What the model is *shown* and what the agent is *allowed* to call are separate. **Tools in context** changes
only what is shown; a tool that is not enabled, or that Agent Authority denies, cannot be called either way.

```mermaid
flowchart LR
    S[MCP server<br/>47 demo tools] --> E[Enabled for the agent<br/>MCP Tools & Prompts]
    E --> D{Agent Authority}
    D -- denied --> X[Never offered,<br/>never found]
    D -- allowed --> T{Tools in context}
    T -- All enabled tools --> M[Every tool, every turn]
    T -- Relevant per turn --> O[Offered: the tools<br/>this question needs]
    T -- Relevant per turn --> H[Held: findable<br/>with TDA_FindTools]
```

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, is activated and answers on `fitness_db`.
- [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md) is optional. If you did it, @FIT has the
  Knowledge Graph component on; the steps work either way.
- Everything here is in the public core; no licence is needed.

> **A signed agent.** If you signed @FIT in [guide 18](18-sign-attest-and-activate.md): switching a component,
> or enabling or disabling an MCP tool, changes its signed make-up, and it reads *changed* until you re-sign.
> **Tools in context** and **Agent Authority** are not part of the signature.

---

## Step 1 · Measure a turn on *Relevant per turn*

@FIT was created with **Tools in context** on **Relevant per turn**. On each turn the platform decides which
of the enabled tools could answer *this* question and shows the model only those, with their full
descriptions:

| Offered on every turn | Why |
|---|---|
| The *backbone* — the database, table and column discovery tools and the SQL execution tool | Every data question may need them |
| Every framework and component tool — names starting `TDA_` | They are the agent's own instruments |
| Tools whose name, category or description share a word with the question — or with the tables a bound knowledge graph named | Matched by **words** |
| Up to 5 more tools that are near the question in **meaning** | Matched by an embedding: at least 0.18 similar, and at least 80% as similar as the question's best match |

Everything else is **held**. A held tool is not lost: the model can call **TDA_FindTools** with a short
description of what it needs, and the matching held tools join the turn.

1. Open **Reasoning**, start a new session, choose **@FIT** with `@`.
2. Ask:

   ```
   Which five products have the lowest stock?
   ```

3. In **Live Status**, expand **Tool Surface**.

   | On the card | Meaning |
   |---|---|
   | A chip *offered N of M* | N tools were shown, of M that the agent has |
   | **What happened** | The same in words, plus *N denied by authority* and *N found by the model* when they apply |
   | **Ranked by** | *words · meaning (…: N added)* — the embedding model and how many tools it added. *meaning: warming up — words only this turn* right after a server start |
   | **Offered** · **Held** | The tools on each side. Hover a chip for the reason, e.g. *backbone — discovery and execution* or *held — findable with TDA_FindTools* |
   | **Found by the model** | Held tools the model brought in with TDA_FindTools |
   | **Denied by authority** | Tools Agent Authority forbids (step 3) |

4. Expand **Context Window Assembly** and note the **Tool Definitions** label's tokens. Note **Last Turn**
   **In** in the counters at the top of Live Status.

**Checkpoint.** The **Tool Surface** step reads *offered N of M* with N well below M, and the answer lists
the five products of [guide 04, step 3](04-build-your-first-data-agent.md#step-3--ask-a-first-question) —
the Precor EFX 835 Elliptical (7 in stock) first. You have two numbers written down: Tool Definitions and
Last Turn In.

## Step 2 · Measure the same question on *All enabled tools*

1. **Anatomy** → **Agent Profiles** → **Optimize** → **Fitness Analyst** → **More options** ⋯ →
   **Edit Profile**.
2. **Data sources** → **Tools in context**: choose **All enabled tools**. Press **Save Profile**.
3. Start a **new session** (the first turn of a session is the fair comparison — see below), choose @FIT, and
   ask the question from step 1 again.
4. Read the same two numbers.

**Checkpoint.** There is **no Tool Surface step** — nothing was selected, every enabled tool was shown.
The **Tool Definitions** label is larger than in step 1, and so, normally, is **Last Turn** **In**.

| | Relevant per turn | All enabled tools |
|---|---|---|
| Tools shown on turn 1 | The few that could answer, in full | All enabled tools, in full |
| Tools shown on later turns | Again the few for *that* question, in full | All enabled tools, **names only** |
| A tool the model was not shown | Found with TDA_FindTools | — (it saw every name) |
| Tool Surface step | Yes | No |

5. Switch **Tools in context** back to **Relevant per turn** and press **Save Profile**.

> **When to keep *All enabled tools*.** An agent with only a handful of tools gains little from selection.
> Relevant per turn pays off with many tools — the demo server has 47 — and with weaker models, which
> pick the wrong tool more often from a long list.

## Step 3 · Narrow the enabled tools, and deny one

Two controls remove tools for good. They do different things:

| Control | Effect | Typical use |
|---|---|---|
| **Resources** → **MCP Tools & Prompts** → **Available Tools** — uncheck a tool | The agent does not have the tool: it is not in the M of *offered N of M*, and cannot be found | Families the agent should never need — `dba_`, `sec_` for a business analyst |
| **Trust** → **Agent Authority** → **Denied tools** | The tool stays on the list but is refused at every call; the surface lists it under *Denied by authority* and TDA_FindTools never finds it | A guarantee you want recorded and enforced, not just hidden |

**Narrow the list.**

1. Open @FIT's **Edit Profile** → **Resources** → **MCP Tools & Prompts**.
2. Under **Available Tools**, uncheck the three `sec_` tools (`sec_userDbPermissions`, `sec_rolePermissions`,
   `sec_userRoles`). **Check All** and **Uncheck All** set the whole list at once.
3. Press **Save Profile**.

**Deny one.**

4. In the same dialog, open **Trust** → the **Agent Authority** card.
5. **Denied tools**: enter `dba_tableSpace`.
6. Further down in the same card, switch on **Apply to interactive turns too**. Without it, Agent Authority applies only when the agent runs
   unattended — as a Coordinate expert, a scheduled task, in a flow or over MCP — and your own chat is not
   restricted.
7. Press **Save Profile**. Then, in a new session, ask @FIT:

   ```
   How much disk space does each table in fitness_db use?
   ```

**Checkpoint.** The **Tool Surface** step shows `dba_tableSpace` under **Denied by authority**, and *offered
N of M* has an M three lower than in step 1. If the model asked for the denied tool anyway, an **Asked for,
denied** row names it.

8. Undo the denial: clear **Denied tools**, switch **Apply to interactive turns too** off, press
   **Save Profile**. Keep the `sec_` tools off or switch them back on, as you prefer.

## Step 4 · Read the agent's components

Open @FIT's **Edit Profile** → **Capabilities** → **Component Configuration**. One row per installed
component, alphabetical:

| On a row | Meaning |
|---|---|
| The toggle | On: the component's instructions and its tool reach the model. Off: they do not |
| `action` · `system` | An action component is called by the model (a chart, a computation); a system component works on its own |
| **every turn** | The component acts on every turn without being called — it is **active** whenever it is on: **Context Window Manager**, **Agent Memory**, **Needs Input** |
| **Auto** | The platform holds the switch: the agent stores no setting and follows the component's default for its class. A release may change that default |
| **Reset to default** | You hold the switch: the agent stores your setting. Pressing it hands the switch back (the row shows **Auto** again) |
| **Disabled globally** | An administrator switched the component off for the deployment (**Administration** → **Config** → **Features** → **Component Management**); the row is greyed out |
| **exclusive** | Switching it on switches another off — **Data Visualization** and **Dashboard** |
| Intensity — **Minimal** · **Low** · **Medium** · **High** | On action components. On the **Knowledge Graph** it sets how many columns per table the graph contributes (Low 6 · Medium 12 · High 24). Leave the others at **Medium** |

What a new agent made in the editor starts with — @FIT's rows read like this unless you changed them:

| State on a new agent | Components |
|---|---|
| On, **Auto** | **Context Window Manager**, **Needs Input**, **Compute with Lineage**, **Data Visualization**, **Files**, **Tool Finder**, **Skill Library** |
| Off, **Reset to default** — the editor stored *off* | **Agent Memory**, **Canvas Workspace**, **Dashboard**, **Database Navigator**, **EXPLAIN Plan**, **Flow Orchestrator**, **Knowledge Graph**, **Task Scheduler** |
| Off, **Auto** — off for every class | **Platform**; and, with the enterprise package, **OBDA-READ**, **OBDA-MODEL**, **OBDA-ACT** |

Three of the default-on components cost nothing until they are needed: **Tool Finder** is offered only on
*Relevant per turn*; **Skill Library** only when the agent has a progressive skill active; and **Files**
gives the model a tool only when you switch on its second toggle, *The agent can list, read and save files
itself (TDA_Files)*.

**What a component costs per turn.** An enabled component adds its instructions to the **Component
Instructions** module of the context window, and — if it has one — its **companion skill** (step 5) to the
skills of the turn. Measured on the shipped files (cl100k tokenizer, as of December 2026; rounded):

| Component | Instructions | Companion skill |
|---|---|---|
| Data Visualization | about 1,300 | `chart-expert`, about 800 |
| Compute with Lineage | about 200 | `compute-expert`, about 900 |
| Knowledge Graph | about 500 *(plus the graph's own share, guide 09)* | `knowledge-graph-expert`, about 700 |
| Agent Memory | about 200 | `memory-expert`, about 900 |
| Database Navigator | about 400 | `database-navigator-expert`, about 1,300 |
| Dashboard | about 200 | `dashboard-expert`, about 1,100 |
| Task Scheduler | about 300 | `scheduler-expert`, about 800 |
| Flow Orchestrator | about 800 | `flow-designer`, about 1,700 |
| Needs Input | about 100 | — |

Your own figures are in every turn's trace: the **Component Instructions** label under **Context Window
Assembly**, and the **Skills applied** step.

**Change one, to see the mark move.** Switch **Agent Memory** on (it reads **Reset to default** — the switch
was already yours), then press **Reset to default** on it: the toggle returns to off and **Auto** appears.
Press **Save Profile** — or **Cancel** to leave @FIT as it was.

**Checkpoint.** You can name, for @FIT, one component the platform holds (**Auto**) and one you hold
(**Reset to default**), and which components act on **every turn**.

> **Your own defaults for new agents.** In the **Components** view (side bar), choose a component: its
> **On for my new agents** switch decides whether *your* next new agent starts with it. It never changes an
> existing agent.

## Step 5 · Switch a skill on and call it with `#`

A **skill** is a block of instructions added to the model's context for a turn. It never enters the
conversation history.

| Skill kind | Examples | How it reaches a turn |
|---|---|---|
| **Companion skill** of a component | `chart-expert`, `compute-expert`, `knowledge-graph-expert` | Automatically, while its component is on for the agent (the **Auto** badge) |
| Style | `concise`, `detailed`, `step-by-step`, `table-format` | When you call it with `#name`, or on every turn if you make it active |
| Domain | `teradata-sql-expert`, `teradata-patterns` | The same |

All skills are listed in **Anatomy** → **Skills**, where **+ Add Skill** writes your own (**Create Skill**)
and **Import** loads one from a `.zip` file.

1. Open @FIT's **Edit Profile** → **Resources** → **Skills** (*Auto-assigned skills for this profile*).
   Each row has two switches:

   | Column | Switch on | The skill is |
   |---|---|---|
   | **Enabled** (blue) | May be called with `#name` on a turn | **enabled** |
   | **Auto** (green) | Applied on every turn without being called | **active** — which needs Enabled |

   Companion skills carry an **Auto** badge next to their name: they follow their component — on while the
   component is on. Toggling one makes it yours (**Reset to default** appears, as with components).
2. On the **concise** row (*Brief, focused responses without preamble or filler text*), switch **Enabled**
   on; leave its **Auto** column off. Press **Save Profile**.
3. Start a new session, choose **@FIT**, and type `#` in the question box. A menu lists @FIT's enabled
   skills; skills already applied on every turn carry an **AUTO** tag and cannot be picked. Choose
   **#concise** — a badge appears in the box.
4. Ask:

   ```
   How many service tickets are open, in progress and closed?
   ```

**Checkpoint.** Live Status has a **Skills applied** step listing `#concise` — with `chart-expert` and
`compute-expert`, applied because their components are on (and `knowledge-graph-expert`, if you did
guide 09) — each with its injection target and estimated tokens. The answer is short: **35** open, **24** in progress, **41** closed *(as of December 2026)*.

A skill called with `#name` must be **Enabled** on the agent: a name the agent does not have enabled is
skipped. A skill with parameters is called as `#name:param`.

## Step 6 · Read the Resource Panel rail

The **Resource Panel** sits above the chat in **Reasoning**; if it is closed, open it with the round button
on the top edge of the chat (*Toggle Capabilities Panel*). It always shows the agent chosen in the question
box — choose @FIT with `@` and the rail switches to @FIT.

| Rail label (hover title) | Holds | Badge |
|---|---|---|
| **Comps** (Components) | The components, with an **Enabled** / **Enable** button each | *active/enabled/available* |
| **Connect** (Connectors) | Platform connectors offered to the agent | *enabled/available* |
| **Context** (Context) | The agent's context window type and the last turn's use of it — [guide 11](11-tune-the-context-window.md) | The last turn's utilisation, as a percentage |
| **Graphs** (Knowledge Graphs) | Graphs assigned to the agent; shown only when there is one | *enabled/available* — the active graph over the assigned ones |
| **MCP Prompts** | The server's prompts, per category | *enabled/available* |
| **MCP Tools** | The server's tools, per category | *enabled/available* |
| **Extensions** | Activated extensions | *enabled/available* |
| **Skills** | The skills on the agent's list | *active/enabled/available* |
| **Sources** (Resources) | MCP resources — shown only when the server offers any | *enabled/available* |
| **Work** (Workspace) | What the agent's components keep — dashboards, flows, canvases, files | *items · sections* |

How to read a badge:

| Badge form | Read it as |
|---|---|
| `a/b` | **a** enabled of **b** available |
| `a/b/c` | **a** active, of **b** enabled, of **c** available. Skills: always-on skills, of the skills you may call, of the skills on the list. Components: those that act on every turn, of those on, of those installed |
| `a · b` | Workspace: **a** items in **b** sections. A middle dot, never a slash — it is not a fraction |

**Checkpoint.** With @FIT chosen, the **Skills** badge reads three figures whose middle one counts
`concise` among the enabled skills, and the **Comps** badge's first figure counts the components marked
**every turn** that are on for @FIT.

---

## Check it worked

- [ ] You compared Tool Definitions and Last Turn In between *Relevant per turn* and *All enabled tools*.
- [ ] @FIT is back on **Relevant per turn**.
- [ ] A **Tool Surface** step showed a tool under **Denied by authority** — and the denial is undone.
- [ ] You can say which of @FIT's components are **Auto** and which are yours.
- [ ] `#concise` was offered by the `#` menu and appeared in **Skills applied**.
- [ ] You can read the **Skills**, **Comps** and **Work** badges on the rail.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| No **Tool Surface** step | **Tools in context** is *All enabled tools* | Step 2, item 5 |
| **Ranked by** reads *meaning: warming up — words only this turn* | The embedding model is still loading after a server start | Expected; the next turns use it |
| **Ranked by** ends with *no Tool Finder on this agent — nothing held* | The **Tool Finder** component is off, so nothing can be held | Switch **Tool Finder** on in **Component Configuration** |
| The right tool is under **Held** and the model never found it | The question shares no word with the tool, and the meaning match was too weak | Name the capability (*"table space"*, *"permissions"*); or enable fewer, clearer tools |
| `dba_tableSpace` is not under **Denied by authority** | **Apply to interactive turns too** is off, so the authority does not apply to your chat | Step 3, item 6 |
| The `#` menu does not open, or lacks a skill | The skill is not **Enabled** on the agent, or the badge in the box is a different agent | Step 5, item 2; choose @FIT with `@` first |
| **Skills applied** lists a skill you did not call | A companion skill of an enabled component, or a skill with **Auto** on | Expected — switch the component off, or the skill's **Auto** column |
| A component row is greyed out with **Disabled globally** | An administrator switched it off for the deployment | Ask an administrator |
| Switching **Data Visualization** on turned **Dashboard** off | The two are **exclusive** | Expected |
| The activation toggle on @FIT is off after saving | A test is needed again | Press **Test**, then switch **Activate for Consumption** on (guide 04, step 2) |

## What you just used

- **Tools in context** — *All enabled tools* or *Relevant per turn*: what the model is shown, never what it is
  permitted. See [Tool surface architecture](../../Architecture/TOOL_SURFACE_ARCHITECTURE.md).
- **Offered · held · found · denied** — the four places a tool can be on a governed turn; **TDA_FindTools**
  moves a held tool to *found*.
- **Words and meaning** — the two rankers that pick the offered tools: shared identifier words, then up to
  five tools near in meaning (floor 0.18, 80% of the best match).
- **Agent Authority** — the per-agent scope enforced at every tool call; **Denied tools** is one part of it.
  See [Agent authority architecture](../../Architecture/AGENT_AUTHORITY_ARCHITECTURE.md).
- **Component** — an instrument the agent can use; **Auto** means the platform holds its switch.
  See [Component architecture](../../Architecture/COMPONENT_ARCHITECTURE.md).
- **Skill** — instructions added for a turn; **companion skills** follow their component. See
  [Skill architecture](../../Architecture/SKILL_ARCHITECTURE.md).
- **available · enabled · active** — the three states every badge counts.

## Next

| Where to | Why |
|---|---|
| [Guide 11 · Tune the context window](11-tune-the-context-window.md) | Decide how the budget is split between tools, history, graph and documents |
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | The tables a graph names also widen the tool surface |
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | Other per-agent controls in the **Trust** section |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | *Tool not offered* and *slow or expensive* turns, diagnosed from the trace |

All guides are listed in the [how-to index](README.md).
