# 14 · Build a flow

> **Track 3 — Components in practice** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- **Restock check**, a flow of three steps on the `fitness_db` demo database: a **Tool** step that finds the
  product type with the most open service tickets, an **@FIT** step that lists the lowest-stock products of
  that type, and an **@FIT** step that writes a short restock note;
- built it partly by conversation and partly in the canvas editor, with one **flow parameter**;
- run it, watched each step light up as it ran, and read what each step produced;
- found its run history, and know what happens when the flow is changed elsewhere, how to schedule it, and
  what a step that asks a question does to a run.

```mermaid
flowchart LR
    A[1 · Switch Flow on] --> B[2 · Create by conversation]
    B --> C[3 · Add a parameter]
    C --> D[4 · Tool step]
    D --> E[5 · @FIT step]
    E --> F[6 · Last step by conversation]
    F --> G[7 · Run and watch]
    G --> H[8 · Read results]
    H --> I[9 · Run history]
    I --> J[10 · Changed elsewhere]
    J --> K[11 · Schedule]
```

---

## The idea in one minute

A **flow** is a graph of steps that you save once and run whenever you like. Each box is a **node**; each
arrow says which step runs after which. A flow runs from **Start** to **End**.

```mermaid
flowchart TB
    S([Start]) --> T["Top ticket type<br/>Tool · base_readQuery<br/>no LLM, 0 tokens"]
    T -->|"product_type, open_tickets"| L["Lowest-stock items<br/>LLM Task · @FIT"]
    L -->|output| N["Restock note<br/>LLM Task · @FIT"]
    N --> E([End])
```

| Node | What it does | Costs tokens |
|---|---|---|
| **LLM Task** | Sends a prompt to an agent, which runs a full turn — for @FIT, plan, SQL and answer | Yes |
| **Tool** | Calls one tool directly with the arguments you give — for example `base_readQuery` with fixed SQL | No |
| **Prompt** | Runs an MCP prompt; offered only when the flow's default agent is an Optimize agent | Yes |
| **Function** | Evaluates a Python expression over earlier results | No |
| **Decision** | Evaluates a condition and follows its **true** or its **false** branch | No |
| **Merge** | Joins branches | No |
| **Judge** | Gives a pass or fail verdict on the step before it; can end a loop | Yes |
| **Canvas** | Writes the previous step's code into a canvas, one version per run | No |
| **File input** · **File output** | Read a file kept in Files · keep a step's result as a file; offered when Files is available to you | No |

A step reads the results of the steps **directly before it**, by name:

| Earlier step | Later steps refer to |
|---|---|
| A Tool step that ran SQL | Each column of its **first row** by name — `{product_type}` for `... AS product_type` |
| An LLM Task | Its answer text as `{output}` |
| A flow parameter you defined | `{top_n}` or `$top_n`, in every step |

An LLM Task's prompt can only reach the step immediately before it. To use a value from further back, let the
step in between carry it.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, answers on `fitness_db` and is
  **activated**. A flow's LLM steps send their questions through the platform's REST API, and only an
  activated agent can be called that way.
- Everything in this guide is in the public core; no licence is needed. (An **Action** node, which performs a
  signed write, comes with the OBDA planes of the enterprise package and is not used here.)
- If you signed @FIT in guide 18, switching a component on changes what was signed — re-sign afterwards.

> **Why a switch is needed.** New agents made in the editor start with the Flow Orchestrator component off.
> You need it on for @FIT only to build and run flows **by conversation**. The canvas editor and the
> **Components** view work without it.

---

## Step 1 · Switch the Flow Orchestrator on for @FIT

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **Fitness Analyst** card, open **More options** ⋯ → **Edit Profile**.
3. Choose **Capabilities**. Under **Component Configuration**, find the **Flow Orchestrator** row and switch it
   on. Leave the intensity at **Medium**: the agent then uses flows when you ask for one, and does not propose
   them on its own.
4. Press **Save Profile**.

The row carries **Reset to default** and no **Auto** mark: when @FIT was created, the editor stored *off* for
this component, so the switch is yours. With the component on, its companion skill (`flow-designer`) is
applied to @FIT automatically.

**Checkpoint.** Reopen **Edit Profile** → **Capabilities**: the **Flow Orchestrator** row is on.

## Step 2 · Create the flow by conversation

1. Open **Reasoning** and start a new session.
2. Type `@`, choose **@FIT**, and ask:

   ```
   Create a flow named Restock check.
   ```

3. Under the answer, a flow card appears. Press **View in Canvas →** on it.

**Checkpoint.** The card reads **Restock check** · **2 nodes · 1 edge** (Start and End). A panel opens beside
the conversation with **Start** joined to **End**. Its toolbar shows the flow's name, **Params**, **History**,
**Layout**, **Auto** · **Off**, **Options**, **In Chat** · **New Session** and **Run Flow**; the button for the
flow's **default profile** reads **FIT** — the agent that created the flow. Steps that name no agent of their
own run under it. The column on the left, **Add**, is the node palette.

## Step 3 · Add a flow parameter

A parameter is a value every step can read. Here it is how many products to list.

1. Press **Params**. Under **Flow Parameters**, press **Add parameter**.
2. Enter `top_n` as the name and `3` as the value. The value is saved when you leave the field.
3. Click on the canvas to close the panel.

**Checkpoint.** **Params** carries a badge **1**.

**Global Variables**, in the same panel, are shared by all your flows. Both are stored in plain text — never
put a secret in either.

## Step 4 · Add the first step — a Tool node

1. Hover over the line between **Start** and **End**. Press **+** (*Insert a node on this connection*) and
   choose **Tool**.
2. Click the new **Tool** node. The inspector opens, titled **Edit: Tool**.

   | Field | Enter |
   |---|---|
   | Label | `Top ticket type` |
   | Tool | **Select a tool…** → `base_readQuery` (the list holds @FIT's tools) |
   | Arguments (JSON) | the SQL below |
   | Profile (optional — selects the data connection) | leave **— inherit flow default: FIT —** |

   ```json
   {
     "sql": "SELECT TOP 1 p.ProductType AS product_type, COUNT(*) AS open_tickets FROM fitness_db.ServiceTickets t JOIN fitness_db.Products p ON p.ProductID = t.ProductID WHERE t.Status = 'Open' GROUP BY p.ProductType ORDER BY open_tickets DESC"
   }
   ```

3. Press **Save changes**.

**Checkpoint.** The canvas reads **Start** → **Top ticket type** → **End**.

A Tool node always calls exactly the tool you named, with exactly these arguments — no model chooses anything,
and it costs no tokens. Use one wherever the query is known in advance. The `AS product_type` and
`AS open_tickets` aliases are the names the next step will use.

## Step 5 · Add the @FIT step — an LLM Task

1. Hover over the line between **Top ticket type** and **End**, press **+** and choose **LLM Task**.
2. Click the new node and fill in the inspector:

   | Field | Enter |
   |---|---|
   | Label | `Lowest-stock items` |
   | Prompt template | the text below |
   | Profile ID | leave **— inherit flow default: FIT —**, or pick **@FIT** |
   | Session context | leave **In session (result in chat)** |

   ```
   From fitness_db, list the $top_n products of type '{product_type}' with the lowest StockQuantity, lowest first. Give each product's stock and its number of open service tickets. This type has {open_tickets} open tickets in all.
   ```

3. Press **Save changes**.

**Checkpoint.** The canvas reads **Start** → **Top ticket type** → **Lowest-stock items** → **End**.

When the step runs, `$top_n` becomes `3` and `{product_type}` and `{open_tickets}` become the values in the first
row the Tool step returned. @FIT then answers the resulting question with a full turn of its own.

## Step 6 · Add the last step by conversation

The canvas stays open. In the conversation, ask @FIT:

```
In the flow Restock check, add an LLM step after Lowest-stock items, labelled Restock note, with the prompt: Write a three-sentence restock note for the service manager from this list: {output}
```

**Checkpoint.** @FIT confirms in one sentence, and the open canvas shows the new node without a reload:
**Start** → **Top ticket type** → **Lowest-stock items** → **Restock note** → **End**.

The agent edited the same stored flow the canvas shows; its edits during your turn reach the open canvas
live. Edits are kept as versions — a burst of edits from one agent turn as one: **History** lists them,
and **Restore** brings one back. **⌘Z** undoes your last edit in the canvas.

## Step 7 · Run it and watch

1. In the toolbar, leave **In Chat** selected — the run's LLM steps post into this conversation. (**New
   Session** runs each time in a fresh session named after the flow.)
2. Press **Run Flow**. While the run lasts, the button reads **Cancel**.

Watch the canvas: each node turns blue while it runs and green when it has finished; **Top ticket type** is
done almost at once, because it calls no model. In the conversation, each LLM step appears as a turn of its
own, its question tagged **Flow**; a **Flow Run** card closes the run.

**Checkpoint.** All nodes are green, and the **Flow Run** card in the conversation reports the run as
complete. The results are these *(values as of December 2026)*:

| Step | Result |
|---|---|
| Top ticket type | **Stationary Bike**, **7** open tickets |
| Lowest-stock items | **Peloton Bike+** — stock 15, 1 open ticket · **Keiser M3i Indoor Cycle** — 18, none · **NordicTrack S22i Studio Cycle** — 24, 1 open ticket |
| Restock note | Three sentences, in @FIT's words, built on that list |

## Step 8 · Read what each step produced

1. Click **Top ticket type**. Under the inspector, the **Data** panel shows the step's **Input** and
   **Output**; the output holds the row `"product_type": "Stationary Bike"`, `"open_tickets": "7"`.
2. Click **Lowest-stock items**: its output is @FIT's answer text.
3. Press the bar-chart button in the toolbar (*Show per-node execution stats*) to see tokens and cost per
   node. The Tool step shows none.

**Run node** in the **Data** panel reruns one step with its last inputs. Right-click a node for **Run only
this node** and **Run from here →** — useful while you adjust one prompt, since the steps before it are not
run again.

**Checkpoint.** The **Data** panel of **Top ticket type** shows **Stationary Bike** and **7**.

## Step 9 · Find the run history

Each run is stored with its status, its tokens and cost, and the result of every node.

| Where | What you see |
|---|---|
| **Earlier runs**, in the canvas status line | Up to the last 15 finished runs — when, status, cost. Pick one and the canvas shows how that run ended |
| **Components** → the **Flow Orchestrator** card → the **Flows** tab → **Profile Flows** → **Restock check** → **Recent Runs** → **Load history** | The ten most recent runs: status, when, how long, tokens |
| `GET /api/v1/flows/<flow_id>/runs` | The same, for a script — see the [REST API reference](../../RestAPI/restAPI.md#332-flow-execution--monitoring) |

If a step fails, the canvas turns it red and shows a banner, *Run failed at "…"*, with the message and two
buttons: **Retry from failed node** reruns that step and everything after it, reusing the results of the
steps before it; **Run full flow** starts over.

**Checkpoint.** **Earlier runs** lists your run as **complete**. Pick it: the status line reads *Showing the
last run of … — complete*.

## Step 10 · When the flow is changed elsewhere

A flow is one stored object. You can edit it in the canvas, @FIT can edit it in conversation, and a script can
edit it over the REST API. The canvas never redraws itself under your hand:

1. Open the platform in a second browser tab, start a session there, and open **Components** → **Flow
   Orchestrator** → **Flows** → **Profile Flows** → **Restock check** → **Open Canvas**.
2. In that tab, double-click **Restock note** and rename it to `Restock summary`.
3. Go back to the first tab.

**Checkpoint.** The flow panel in the first tab shows the notice *Changed elsewhere* with one button,
**Reload**. Press it: the node reads **Restock summary**.

| Change made | What the open canvas does |
|---|---|
| By you, in this canvas | Applies it |
| By the agent, during your turn in this tab | Applies it live (step 6) |
| In another tab, or by a script | Keeps your view and offers **Reload** |
| The flow is deleted anywhere | Closes the panel |

The Canvas Workspace component behaves differently: with nothing unsaved it reloads by itself; with an
unsaved edit it holds the edit and offers **Reload** and **Keep mine**. A flow saves every edit as you make
it, so the flow notice only offers **Reload**.

## Step 11 · Schedule it (optional)

A flow has no timer of its own; the **Task Scheduler** component runs it.

1. In @FIT's **Edit Profile** → **Capabilities** → **Component Configuration**, switch **Task Scheduler** on
   too (it is off for new agents) and press **Save Profile**.
2. In a session with @FIT, ask:

   ```
   Every Monday at 08:00, run the flow Restock check.
   ```

@FIT creates a scheduled task whose prompt asks to execute the flow — the Flow component tells it to write
`Execute flow <flow id>`. When the task fires, @FIT receives that prompt and starts the flow with its Flow
tool, so both components must stay on.

**Checkpoint.** **Components** → **Task Scheduler** → **Jobs** → **Profile Jobs** lists the new job. [Guide 13](13-schedule-a-recurring-report.md) ·
Schedule a recurring report covers schedules, delivery and overlap rules.

---

## When a step asks a question

An LLM step runs a full turn of its agent, and a turn may stop to ask you something — a missing value, a
choice between two readings of the question. In a flow, that does not fail the run:

| What happens | Where you see it |
|---|---|
| The asking step is recorded as waiting, and the run stops with status `input_required` and the results so far | The run's status in **Earlier runs** and **Load history** |
| The question waits for you | Under that step's turn in the conversation, under **Workspace** → **Needs Input**, and in the Assurance Inbox — see [guide 20](20-work-the-review-queue.md) |
| You answer | A new run starts **at the step that asked**, with your answer and the earlier steps' results carried over. The steps before it do not run again |

An unanswered question expires; answer it before then.

---

## Check it worked

- [ ] The **Flow Orchestrator** row is on for @FIT.
- [ ] **Restock check** has five nodes: Start, Top ticket type, Lowest-stock items, Restock note, End.
- [ ] **Params** holds `top_n` = `3`.
- [ ] A run finished with every node green.
- [ ] **Top ticket type** returned **Stationary Bike** and **7**; the list starts with **Peloton Bike+** (15).
- [ ] **Earlier runs** lists the run as **complete**.
- [ ] A rename in a second tab produced *Changed elsewhere* · **Reload**.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| *"Create a flow…"* gets a prose answer and no flow card | The Flow Orchestrator is off for @FIT | Step 1 |
| The **Flow Orchestrator** row is greyed out with *Disabled globally* | An administrator withheld the component | Ask an administrator — **Administration** → **Config** → **Features** → **Component Management** |
| **Open Canvas** is greyed out: *Start a conversation first to enable the canvas* | No session is open in that tab | Open **Reasoning**, start a session, come back |
| The tool list in the inspector has no `base_readQuery` | The node runs under an agent without the demo server | Set the toolbar's default profile, or the node's **Profile**, to **@FIT** |
| **Run Flow** is greyed out | The flow has no steps, or a template left **slots to fill** | Add steps; or press the *N slots to fill* button and give each slot an agent |
| *Run failed at "Lowest-stock items"* — *Profile @FIT is not activated and cannot be used via the API* | LLM steps call agents through the REST API | Activate @FIT — guide 04, step 2 |
| The step's question in the chat shows `{product_type}` literally | The name does not match a column of the step directly before it | Check the `AS` aliases in the SQL; an LLM Task only sees its direct predecessor |
| @FIT's list differs from the table in step 7 | @FIT wrote different SQL | Open that turn's **Tool Execution Intent** in Live Status, as in guide 04, step 7 |
| The run stops with `input_required` | An LLM step asked a question | Answer it — *When a step asks a question* above |
| *Changed elsewhere* appears while you edit | Another tab or a script wrote the flow | Press **Reload** |

## What you just used

- **Flow** — a stored graph of steps, run on demand, by schedule or over REST; each run is recorded.
- **Node** — one step: an agent turn (**LLM Task**), a direct tool call (**Tool**), an expression, a branch,
  a verdict.
- **Default profile** — the agent every step without its own uses; set to the agent that created the flow.
- **Flow parameter** — a value every step reads as `{name}` or `$name`, kept with the flow.
- **Run target** — **In Chat** (this conversation) or **New Session** (a fresh session per run).
- **Run history** — every run's status, tokens, cost and per-node results.
- **Changed elsewhere** — the notice that keeps an open canvas from being redrawn by a change made in another
  place.

## Next

| Where to | Why |
|---|---|
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | Schedules, delivery by e-mail or webhook, overlap rules |
| [Guide 20 · Work the review queue](20-work-the-review-queue.md) | Answer the questions a paused run is waiting on |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | The same token and polling pattern starts a flow: `POST /api/v1/flows/<flow_id>/execute` |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | When the order of steps is not known in advance, let a coordinator choose them |
| [Flow component architecture](../../Architecture/FLOW_COMPONENT_ARCHITECTURE.md) | Loops, decisions, topology templates, session sharing and the full REST surface |

All guides are listed in the [how-to index](README.md).
