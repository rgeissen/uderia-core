# 09 · Ground an agent with a knowledge graph

> **Track 2 — Building agents** · about 20 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- a **knowledge graph** of the `fitness_db` demo database — its tables, columns and join keys, plus the
  business concepts an LLM read from them;
- that graph **bound to @FIT** as its active graph, with the **Knowledge Graph** component switched on;
- watched @FIT use it: a **Knowledge Graph Enrichment** step in Live Status and a **Knowledge Graph** row
  in the context window;
- asked a question that crosses three tables — `SaleDetails`, `Products`, `ServiceTickets` — and checked
  the answer against the database.

```mermaid
flowchart LR
    A[1 · Ask without a graph] --> B[2 · Build the graph]
    B --> C[3 · Read the card]
    C --> D[4 · Switch the component on]
    D --> E[5 · Ask again]
    E --> F[6 · Verify]
```

---

## The idea in one minute

An Optimize agent writes SQL against tables it has to discover: it lists tables, describes columns, and
guesses how they join. A **knowledge graph** gives it that map before it plans. On every turn the
platform takes the part of the graph that the question touches — the tables, their columns, the keys that
join them, the business terms that name them — and puts it into the agent's context.

```mermaid
flowchart LR
    Q[Question] --> S[Subgraph the question touches]
    G[(Knowledge graph<br/>bound to @FIT)] --> S
    S --> P[Plan and SQL]
    P --> M[MCP server · fitness_db]
```

The graph has two layers, joined by `implements` links:

| Layer | Node types | Holds |
|---|---|---|
| Logical — what the data *means* | `database`, `entity`, `attribute` | Business view of each table and column |
| Physical — what SQL *addresses* | `schema`, `table`, `column` | Real names and types |

Three things must line up for an agent to use a graph:

| Condition | Where it is set |
|---|---|
| A graph exists | **Intelligence** → **Knowledge Graphs** — built by a constructor |
| It is the agent's **active** graph | The graph card — an agent can hold several graphs, only one is active |
| The **Knowledge Graph** component is on for the agent | **Edit Profile** → **Capabilities** → **Component Configuration** |

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, is activated and answers questions on
  `fitness_db`.
- Everything in this guide is in the public core; no licence is needed.
- The constructor only *reads*: it lists tables and columns and, if you ask it to, runs `SELECT` statements.
  It works against the read-only demo account.

> **Why the component is off.** New agents made in the editor start with only a few components on. The
> Knowledge Graph component is not one of them, so the editor stored it *off* for @FIT. Step 4 switches it
> on.

---

## Step 1 · Ask once without a graph

This is your baseline. Open **Reasoning**, start a new session, choose **@FIT** with `@`, and ask:

```
For the four product types with the most open service tickets, how many units were sold and what revenue did those sales bring in?
```

**Checkpoint.** You get an answer, and Live Status has **no** step named **Knowledge Graph Enrichment**.
The agent found its way through the tables on its own — look at how many tool calls that took.

## Step 2 · Build the graph

1. Open **Intelligence** → the **Knowledge Graphs** tab.
2. Press **New** and choose **Knowledge Graph Constructor - Database Context**. (The same constructor has a
   card under **Knowledge Graph Constructors** further down; its **Deploy** button opens the same dialog.)

   | Constructor | Reads |
   |---|---|
   | **Database Context** | A database, through the MCP tools of an agent — the one for this guide |
   | AI-Native Data Product | A deployed data product's own semantic catalog, over a database connection |
   | Declared Model (ISO/IEC 11179) | A metadata registry stored with a model on Teradata |

3. Fill in the **Knowledge Graph Constructor** dialog:

   | Field | Enter | Why |
   |---|---|---|
   | Target Profile | **@FIT (Optimize)** | The agent whose MCP tools read the schema. It becomes the graph's owner, and the graph becomes its active graph |
   | Graph Store Backend | leave **Use profile / system default** | SQLite, built in. See *Choosing a graph store* below |
   | Knowledge Graph Name | `Fitness DB` | Left empty, the name is the database name |
   | Database Name | `fitness_db` | Required |
   | Description | `Sales, stock and service of the fitness store.` | Optional |
   | Include business analysis | leave **on** | A second LLM pass adds business concepts, metrics and taxonomies |
   | Validate against the source data | switch **on** | Reads the data once per table — date shapes, key uniqueness, row counts — with `SELECT` only |

   Leave **Schema discovery tools (advanced — defaults to auto)** closed: the LLM picks which MCP tool lists
   tables and which describes columns.

4. Press **Generate Knowledge Graph**. The status line moves through *Creating system session...*,
   *Discovering database structure via MCP tools...* and, with business analysis on,
   *Running business analysis (Turn 2)...*. Expect a minute or two.

**Checkpoint.** The dialog shows **Knowledge Graph Generated** with three lines — **Structural (tables,
columns)**, **Semantic (business concepts)** and **Total** — each as *N nodes, M relationships*. A banner
reads *Knowledge Graph completed: … nodes and … relationships imported.* Press **Done**.

> The constructor worked in a **system session** — its short id is the last line of the result. Open it to
> see every tool call the discovery made.

## Step 3 · Read the graph card

A **Fitness DB** card is now in the Knowledge Graphs tab.

| On the card | Meaning |
|---|---|
| **Optimize** pill | The class of the owning agent |
| **SQLite** badge | The graph store it lives in |
| **@FIT (owner)** with a green dot | This is @FIT's **active** graph. Click it to switch activation off and on |
| Amber warning triangle next to it | The Knowledge Graph component is off for @FIT, so the graph is not used yet. Step 4 removes it |
| Pills such as `entity (…)`, `table (…)`, `attribute (…)`, `column (…)` | Nodes by type — one `entity` and one `table` per table, one `attribute` and one `column` per column |
| Relationship pills such as `contains`, `implements`, `foreign_key` | How the nodes connect. `foreign_key` edges are the join keys |
| **Assigned to profiles** → **Manage** | Lets other agents use the same graph (**Assign Profiles** → **Save Assignments**) |

Press **Inspect**. A full-page view opens, titled **Inspect:** and the agent's name, and draws the graph.
Find `ServiceTickets`: it links to both `Customers` and `Products`, and `SaleDetails` links to `Sales` and
`Products`. Those links are what @FIT will be shown.

> The database holds two working tables next to the five business tables, `UDERIA_ACT_Customers` and
> `campaign_scratch` (as of December 2026). The constructor maps every table it finds, so they appear too.

**Checkpoint.** The card shows **@FIT (owner)** with a green dot, and **Inspect** draws a graph that
contains `SaleDetails`, `Products` and `ServiceTickets`.

## Step 4 · Switch the Knowledge Graph component on for @FIT

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **Fitness Analyst** card, open **More options** ⋯ → **Edit Profile**.
3. Choose **Capabilities** in the dialog's side bar. Under **Component Configuration**, find the
   **Knowledge Graph** row and switch it on.

   | Control on the row | Leave at | Meaning |
   |---|---|---|
   | Intensity | **Medium** | How many columns per table the graph contributes to each turn: Low 6 · Medium 12 · High 24. A higher level costs more tokens per turn |
   | Ground on | **Ground on: live draft** | Every edit to the graph applies at once. *released version only* waits for a released ontology version |

   The row carries **Reset to default** and no **Auto** mark: when @FIT was created, the editor stored
   *off* for this component, so the switch is already yours. Switching it on keeps it yours. (**Reset to
   default** would hand the switch back to the platform, which turns the component on for Optimize agents —
   the toggle is the clearer way.)

4. Press **Save Profile**.

**Checkpoint.** Back in **Intelligence** → **Knowledge Graphs**, the amber triangle next to **@FIT (owner)**
is gone.

> The graph store for an agent is chosen in the same dialog: **AI Stack** → **KG Backend**
> (**Default (automatic)**). It decides where *new* graphs for the agent are stored. A graph built with a
> store chosen in **Graph Store Backend** stays on that store; one built with *Use profile / system
> default* records no store and is read from wherever the agent's **KG Backend** points.

## Step 5 · Ask again and read the trace

Start a new session, choose **@FIT**, and ask the question from step 1 again:

```
For the four product types with the most open service tickets, how many units were sold and what revenue did those sales bring in?
```

Read Live Status from the top:

| You see | What happened |
|---|---|
| **Context Window Assembly** with a **Knowledge Graph** row | The context-window module that holds the graph's share of the budget, and how much of it was used |
| **Knowledge Graph Enrichment (N nodes, M relationships)** | The subgraph the question touched was put into the plan's context |
| Its details: **Graph** · **Grounded on** · **Seeded by** | Which graph (`Fitness DB`), that it grounded on the live draft, and whether nodes were matched by words only or also by meaning |
| **Calling LLM for Planning** → the tool calls | The plan, now written with the table schemas and join keys in view |

**Checkpoint.** The step **Knowledge Graph Enrichment** is in the trace, and the answer reads:

| Product type | Open tickets | Units sold | Revenue |
|---|---|---|---|
| Stationary Bike | 7 | 12 | 11,583.96 |
| Treadmill | 5 | 12 | 28,236.97 |
| Elliptical | 4 | 7 | 10,919.00 |
| Home Gym | 4 | 4 | 2,796.99 |

*(Values as of December 2026. The next type, with 3 open tickets, is a tie between Rower and Weights —
that is why the question asks for four.)*

Compare with step 1: the number of tool calls, the tokens in the header, and whether the SQL needed a
correction. The graph saves the discovery calls and names the joins up front; the larger the database, the
larger that saving.

## Step 6 · Verify the answer

Open the `base_readQuery` call and read the SQL. A correct query:

| Part of the answer | Comes from |
|---|---|
| Product type | `Products.ProductType` |
| Open tickets | `ServiceTickets` rows with `Status = 'Open'`, joined to `Products` on `ProductID` |
| Units sold and revenue | `SaleDetails.Quantity` and `Quantity × UnitPrice`, joined to `Products` on `ProductID` |

`SaleDetails` and `ServiceTickets` both point at `Products` through `ProductID`. Count tickets and sum sales
**each on its own**, per product type, then put the two results side by side. Joining `SaleDetails`
directly to `ServiceTickets` pairs every sale of a product with every ticket on it — on a larger database
that multiplies the totals. The graph's join keys are what tell the agent to go through `Products`.

If the agent's SQL is shaped differently but returns the same figures, that is fine.

---

## Check it worked

- [ ] The **Fitness DB** card exists, with **@FIT (owner)** and a green dot.
- [ ] No amber triangle next to **@FIT (owner)**.
- [ ] The **Knowledge Graph** row is on in @FIT's **Component Configuration**.
- [ ] Live Status shows **Knowledge Graph Enrichment** for the question in step 5.
- [ ] The **Context Window Assembly** step lists a **Knowledge Graph** row.
- [ ] The answer matches the table in step 5.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| **Target Profile** does not list @FIT | The list holds only Optimize agents (and Ideate agents with MCP tools) that have an MCP server | Guide 04, step 1 — check **MCP server** |
| Banner: *Please enter a database name.* | **Database Name** is empty | Enter `fitness_db` |
| Banner: *Knowledge graph feature is not enabled for your account tier.* | An administrator switched graphs off for your tier | Ask an administrator; graphs are on for every tier by default |
| Generation fails or reports *partially completed* | The LLM or the MCP server did not answer in time | Open the system session to see which call failed; run the constructor again |
| Pressing **New** or **Deploy** shows *No Default Profile configured…* or *Default profile is not yet activated…* | The constructor needs a working default agent | Guide 01 — set and activate a default |
| Amber triangle stays on the card | The component is still off for @FIT, or the profile was not saved | Step 4; press **Save Profile** |
| The **Knowledge Graph** row is greyed out with *Disabled globally* | An administrator switched the component off for the deployment | Ask an administrator — **Administration** → **Config** → **Features** → **Component Management** |
| No **Knowledge Graph Enrichment** step | The graph is not @FIT's active graph, or nothing in the question matched the graph | Click **@FIT (owner)** on the card until the green dot shows; name a table or column in the question |
| The activation toggle on @FIT is off after saving | A test is needed again | Press **Test**, then switch **Activate for Consumption** on (guide 04, step 2) |
| Figures differ from step 5 | The SQL joined `SaleDetails` to `ServiceTickets` directly, or counted all tickets, not only open ones | Read the SQL (step 6); ask again, saying *"count open tickets and sales separately per product type"* |

## Choosing a graph store

| Store | When | How |
|---|---|---|
| **SQLite** *(default)* | One server, any size you are likely to start with. Nothing to install | Nothing — used when no other store is chosen |
| **Neo4j** | A graph database you already run, or graphs shared with other tools | **Anatomy** → **Graph Stores**: add and test a configuration; then pick it in the constructor's **Graph Store Backend**, or as the agent's **KG Backend** |

By default the `user` tier may use SQLite only; `developer` may use SQLite and Neo4j; administrators may
use both. Details: [KG store abstraction](../../Architecture/KG_STORE_ABSTRACTION_ARCHITECTURE.md).

## What you just used

- **Knowledge graph** — a typed map of a data source: tables, columns, join keys and business concepts.
- **Constructor** — a builder that fills a graph from a source. *Database Context* reads it through an
  agent's MCP tools; with business analysis on, an LLM adds concepts, metrics and taxonomies.
- **Two layers** — the logical layer (what the data means) and the physical layer (what SQL addresses),
  linked by `implements`. The canonical form is described in
  [Ontology architecture](../../Architecture/ONTOLOGY_ARCHITECTURE.md).
- **Owner, assigned, active** — a graph belongs to one agent, can be assigned to others, and each agent has
  at most one **active** graph: the one used on its turns.
- **Knowledge Graph component** — the switch that lets an agent use its graph. Off for new agents.
- **Knowledge Graph Enrichment** — the per-turn step that puts the question's subgraph into the context;
  the **Knowledge Graph** row of the context window is its budget. See
  [Knowledge graph architecture](../../Architecture/KNOWLEDGE_GRAPH_ARCHITECTURE.md) and
  [Context window architecture](../../Architecture/CONTEXT_WINDOW_ARCHITECTURE.md).
- **Inspect** — the full-page graph view; [KG inspector architecture](../../Architecture/KG_INSPECTOR_ARCHITECTURE.md)
  explains how large graphs are drawn.

## Next

| Where to | Why |
|---|---|
| [Guide 10 · Control what the agent sees: tool surface, components, skills](10-control-what-the-agent-sees.md) | What each component costs per turn, and when to switch one off |
| [Guide 11 · Tune the context window](11-tune-the-context-window.md) | Give the **Knowledge Graph** module more or less of the budget |
| [Guide 31 · Choose vector and graph stores](31-choose-vector-and-graph-stores.md) | Move graphs to Neo4j for a shared or larger deployment |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | Use the enrichment step and the SQL to find where an answer went wrong |

All guides are listed in the [how-to index](README.md).
