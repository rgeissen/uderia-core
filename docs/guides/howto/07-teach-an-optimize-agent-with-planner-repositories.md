# 07 · Teach an Optimize agent with planner repositories

> **Track 2 — Building agents** · about 30 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- watched **@FIT** store one of its own successful turns as a **champion case** in its learning repository,
  *@FIT — learned*;
- seen the champion **recalled** when the question comes again, and compared the tokens of the cold and
  the warm turn;
- built a **planner repository** of seeded question/SQL pairs for `fitness_db` with the
  **SQL Query Constructor - Database Context**, and bound it to @FIT;
- optionally **locked** that repository, so a seeded question asked word for word is replayed without a
  planning call.

```mermaid
flowchart LR
    A[1 · Find where @FIT learns] --> B[2 · Ask cold]
    B --> C[3 · See the case land]
    C --> D[4 · Ask warm]
    D --> E[5 · Default @FIT]
    E --> F[6 · Build a repository]
    F --> G[7 · Review the seeds]
    G --> H[8 · Bind it]
    H --> I[9 · Ask a seeded question]
    I -.-> J[10 · Lock and replay]
```

---

## The idea in one minute

An Optimize agent plans before it acts (guide 04). A **planner repository** holds plans that worked, so
the planner does not start from nothing.

```mermaid
flowchart LR
    Q[Question] --> R[Find champions with a<br/>similar question]
    PR[(Planner repositories<br/>bound to the agent<br/>+ its own)] --> R
    R --> P[Planning call<br/>champions shown as examples]
    P --> X[Tool calls] --> A[Answer]
    A -- successful turn --> L[(The agent's own<br/>learning repository)]
```

| Term | Meaning |
|---|---|
| **Case** | One question, the plan that answered it, and the tool calls with their arguments — the SQL, for `base_readQuery` |
| **Champion** | The best case for one question. Shown as **Efficient: Yes** in a repository |
| **Learning** | After a successful turn the platform stores it as a case in the agent's **own** repository, `@TAG — learned`. Nothing to switch on |
| **Seeding** | A constructor writes cases for questions nobody has asked yet. Seeded cases start as champions |
| **Recall** | Before planning, the platform looks for up to **3** champions whose question has a similarity of at least **0.7** to yours, and puts them into the planning prompt as examples |

A recalled champion is a **hint**: the planner still writes the plan, adapted to your question. Only a
seeded case in a **locked** (or signed) repository, asked word for word, is replayed as it is — step 10.

Which turn becomes a case, and which case becomes the champion:

| A turn is stored only when | Why |
|---|---|
| Every phase of its plan completed without a critical error | A failed plan is not a lesson |
| The plan fetched data from the MCP server | A follow-up that only draws a chart or writes a report has nothing reusable |
| No answer gate withheld the answer | A withheld answer is not a trustworthy template |
| It was a real turn, not a system run (a constructor's own prompt execution) | System runs are not your questions |

| For the same question, the champion is | |
|---|---|
| A case marked **helpful** over one that is not | Your vote decides first; a case marked **unhelpful** never becomes champion |
| Otherwise, the case with fewer **output tokens** | The cheaper plan wins |

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, is activated and answers on `fitness_db`.
- Everything in this guide is in the public core. Step 10's **Lock** is public too; *signing* a repository
  is the enterprise package's act (guide 18) and has the same replay effect.
- Step 6 runs an MCP prompt and an LLM through your **default agent**. For that step @FIT becomes your
  default; step 5 says how, and how to go back.

---

## Step 1 · Find where @FIT learns

1. **Anatomy** → **Agent Profiles** → **Optimize** → **Fitness Analyst** → **More options** ⋯ → **Edit
   Profile**.
2. Choose **Resources** in the side bar → **Intelligence Collections** → **Planner Repositories**.

**Checkpoint.** A purple row **@FIT — learned** carries the badge **LEARNS HERE** and reads **own
repository**. Close the dialog without saving.

Every Optimize agent made in the editor gets its own learning repository when it is created. It is not a
*binding*: @FIT reads it on every turn, writes to it after every successful turn, and no other agent reads
it unless you bind it there. Because it is not a binding, what @FIT learns never changes its signature.

> **No such row?** The agent was created before agents learned on their own (October 2026), or is a
> starter agent. It learns into your shared default planner repository instead — marked **DEFAULT** in the
> same list. Everything below still works; read *@FIT — learned* as that repository. An existing agent can
> be given its own: `POST /api/v1/profiles/<profile id>/learning-repository`.

Now open **Intelligence** → **Planner Repositories**. The **@FIT — learned** card shows **N cases** —
the questions from guides 04 and 09 that met the rules above. Press **Inspect** to see them: **User
Query**, **Strategy**, **Efficient**, **Feedback**, **Output Tokens**, **Timestamp**.

## Step 2 · Ask a question cold

Choose a question @FIT has not been asked. **Reasoning** → new session → **@FIT** →

```
What is the total revenue for each product type?
```

**Checkpoint.** Twenty product types with their revenue, led by:

| Product type | Revenue |
|---|---|
| Treadmill | 28,236.97 |
| Stationary Bike | 11,583.96 |
| Elliptical | 10,919.00 |
| Rower | 10,514.98 |
| Functional Trainer | 9,499.98 |

The twenty add up to **90,801.15** — the same as `SUM(TotalAmount)` over all 100 sales *(values as of
December 2026)*. The SQL sums `Quantity × UnitPrice` from `SaleDetails`, joined to `Products` on
`ProductID` (`Products.Price` gives the same figures: every sale was made at list price).

Before you move on, write down what the turn cost. At the top of **Live Status**:

| Turn | Last Turn In | Last Turn Out | Turn Cost | Tool calls in the trace |
|---|---|---|---|---|
| Cold (this step) | | | | |
| Warm (step 4) | | | | |

Count the tool calls too: a cold turn often looks at the schema before it writes the query.

## Step 3 · See the case land

The platform stores the turn in the background, a moment after the answer.

1. **Intelligence** → **Planner Repositories** → refresh (the round arrow at the top right).
2. On **@FIT — learned**, press **Inspect**.

**Checkpoint.** The card shows one case more than in step 1. In the table, a row has **User Query**
*What is the total revenue for each product type?* and **Efficient** **Yes**. Click the row: **Selected
Case Details** shows its plan and the SQL it ran.

> The cards at the top of **Intelligence** count this across all your repositories: **Champion Strategies**
> (*Available for RAG*), **RAG Activation Rate** (*Tasks Enhanced*), **Plan Quality** and **Speed Boost**.
> They become meaningful after a few dozen turns.

## Step 4 · Ask it warm

Start a new session (so the earlier answer is not in the conversation), choose **@FIT**, and ask the same
question again.

1. Click the status word next to your avatar (**Ready**, *System status — click to show every indicator*).
   The indicator strip opens: **MCP**, **LLM**, **CTX**, **KNW**, **CCR**, **SSE**.
2. **CCR** is *Champion case retrieval*. It blinked yellow while @FIT planned. Click its dot.

**Checkpoint.** A window **RAG Case Details:** followed by a case id opens, showing the champion @FIT
recalled — its `user_query` is your question, its `collection_id` is the id of *@FIT — learned*. Close it
and fill in the **Warm** row of your table.

The answer is the same. What typically differs is the work around it: no schema exploration, a plan that
names the right tables at once, fewer corrections. How large the difference is depends on the model and on
how much the cold turn had to explore; on a question this small it can be modest. The repository earns its
keep on questions that are hard to get right the first time.

Try a neighbour:

```
Total revenue by brand?
```

Its similarity to the stored question is about 0.75 (all-MiniLM-L6-v2, the planner repositories' embedding
model), so the champion is recalled again — but the question is different. **Checkpoint:** the answer is by
**brand**, led by Life Fitness **11,598.00**, Force USA **9,499.98**, NordicTrack **6,496.00**. That is the
hint at work: the planner adapted the recalled plan instead of copying it.

## Step 5 · Make @FIT your default agent

The constructor in step 6 runs an MCP prompt and an LLM through your **default** agent, which must be an
Optimize agent with an MCP server. @UDERIA, a Focus agent, has none.

1. **Anatomy** → **Agent Profiles** → **Optimize** → on **Fitness Analyst**, press the **star** (*Click to
   test and set as default*).

**Checkpoint.** The star is yellow and the card has an orange border. (Step 11 puts @UDERIA back.)

## Step 6 · Build a planner repository from the database

1. **Intelligence** → **Planner Repositories** → **New** → **SQL Query Constructor - Database Context**.
   (Or its card under **Planner Repository Constructors** → **Deploy**.)
2. The **Add Planner Repository** dialog opens.

   | Field | Enter |
   |---|---|
   | Collection Name | `Fitness SQL patterns` |
   | Associated MCP Server | **Uderia demo — read-only (fitness_db)** — the first server is preselected; check it |
   | Description (Optional) | `Seeded question/SQL pairs for fitness_db.` |

3. Under **Template Configuration** → **Configuration**:

   | Field | Enter | Why |
   |---|---|---|
   | Context Topic | `sales revenue, product stock and service tickets` | What the questions should be about |
   | Conversion Rules | leave empty | SQL dialect hints. The questions are written for Teradata, which the demo database is |
   | Database Name | `fitness_db` | Used in every generated query |
   | Num Examples | `10` | Up to 20 are generated in one LLM call; more are made in batches |
   | MCP Context Prompt | `base_databaseBusinessDesc` | The MCP prompt that describes the database. Type it if the field is empty |

4. Under **Workflow**:

   | Step | Press | You see |
   |---|---|---|
   | **1 Generate Context** — *Extract database schema* | **Generate** | *Executing base_databaseBusinessDesc prompt...*, then a **Database Context Result** window with the prompt, the description it produced, and its tokens. **Close** it |
   | **2 Generate Questions** — *Create question/SQL pairs* | **Generate** | *Generating 10 Teradata question/SQL pairs...* |
   | **3 Review & Populate** | — | *N Questions Generated*, each question with the start of its SQL, and **✓ Questions Generated Successfully** |

   The middle column, **Generation Prompt**, previews the prompt behind step 2 (press **Refresh**).

5. Press **Create Collection** at the bottom.

**Checkpoint.** Two notifications: *Collection "Fitness SQL patterns" created (ID: N)* and *Populated N
cases successfully!*. The dialog closes; a **Fitness SQL patterns** card shows **Active**, **Owner**,
**MCP Server: Uderia demo — read-only (fitness_db)** and its number of cases.

> The context step runs in a temporary session of your default agent, archived when it ends, and is
> never stored as a case.

## Step 7 · Review the seeds

Seeded cases start as champions, and the LLM wrote their SQL. Check them before an agent relies on them.

1. On **Fitness SQL patterns**, press **Inspect**.
2. Click each row and read the SQL in **Selected Case Details**.

| Check | A good seed |
|---|---|
| Tables | Only `Customers`, `Products`, `Sales`, `SaleDetails`, `ServiceTickets`, qualified with `fitness_db.` |
| Revenue | `SaleDetails.Quantity × SaleDetails.UnitPrice`, or `Sales.TotalAmount` — both total **90,801.15** |
| Open tickets | `ServiceTickets.Status = 'Open'` — **35** of 100 *(as of December 2026)* |
| Stock | `Products.StockQuantity` |

**Checkpoint.** Every row reads **Efficient: Yes**, and you found no query that uses a table or column
outside the list above.

If a seed is wrong, do not bind the repository as it is: press **Reset** on the card (it removes every
case) and generate again with a narrower **Context Topic**.

## Step 8 · Bind the repository to @FIT

1. **Edit Profile** on @FIT → **Resources** → **Intelligence Collections** → **Planner Repositories**.
2. In the **Fitness SQL patterns** row:

   | Toggle | Set | Effect |
   |---|---|---|
   | **Query** | on | @FIT recalls champions from it when it plans |
   | **Autocomplete** | on, if you like | The question box suggests its questions as you type |

3. Press **Save Profile**.

**Checkpoint.** The row keeps both toggles on when you reopen the dialog. @FIT now reads **@FIT —
learned** *and* **Fitness SQL patterns**; it still writes only to *@FIT — learned*.

> Binding is part of the agent's configuration: unlike its own learning repository, a bound repository is
> one of the ingredients a signature covers (guide 18).

## Step 9 · Ask a seeded question

1. In the **Fitness SQL patterns** inspect view, pick a question you have not asked @FIT yet; hover the
   **User Query** cell to read it whole.
2. New session → **@FIT** → ask that question.
3. Open the **CCR** dot as in step 4.

**Checkpoint.** **RAG Case Details** shows a case whose `collection_id` is the id of **Fitness SQL
patterns** and whose `metadata` reads `"template_generated": true`. The SQL in Live Status usually follows
the seed's SQL, adapted where your wording asks for it. Note the turn's **Last Turn In / Out** and **Turn
Cost**: this was the *first* time @FIT
saw this question, and it was already warm. That is what seeding buys — no cold first turn.

## Step 10 · Optional: lock the repository and replay a seed

A recalled case is a hint the planner may follow. A **locked** repository says: these cases were put here
on purpose, and none will be added. Then a seed asked word for word *is* the plan.

1. On the **Fitness SQL patterns** card, press **Lock** (*Lock: seal every case (learning included) and stop
   the agent writing learned cases here*).
2. New session → **@FIT** → ask the same seeded question again, **word for word** — case, spaces and a
   final question mark do not matter, other words do.

**Checkpoint.** A banner read *"Fitness SQL patterns" locked — every case is now under the seal*, and the card
shows a **Locked** badge. In Live Status, a step **Signed seed replayed verbatim** replaces the planning
call, and **Calling LLM for Planning** records **0** input and **0** output tokens. The seed's SQL ran as it
was stored. Compare **Last Turn In / Out** with step 9: the whole planning call is gone.

That is also why step 7 matters: a locked seed is executed, not reconsidered. Press **Unlock** to go back.

## Step 11 · Give the default back to @UDERIA

**Anatomy** → **Agent Profiles** → **Focus** → on **@UDERIA**, press the star. @FIT stays activated and
callable by its tag.

---

## Check it worked

- [ ] **@FIT — learned** gained a case for *What is the total revenue for each product type?*, with
      **Efficient: Yes**.
- [ ] On the warm turn, **CCR** opened a **RAG Case Details** window with that case.
- [ ] Your table holds the cold and warm token figures.
- [ ] **Fitness SQL patterns** exists, its seeds passed your review, and its **Query** toggle is on for @FIT.
- [ ] A seeded question was recalled from **Fitness SQL patterns** the first time it was asked.
- [ ] *(Step 10)* **Signed seed replayed verbatim** appeared, with 0 planning tokens.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The **@FIT — learned** card does not grow after a turn | The turn did not meet the rules in *The idea in one minute*, or the list was not refreshed | Refresh; check that the turn fetched data and finished without an error; a downvoted turn is stored but never champion |
| **CCR** does not blink, and its window does not open | No champion was similar enough (below 0.7), or the repository is not bound or is **Disabled** | Ask with closer wording; step 8; **Enable** on the card |
| **New** or **Deploy** shows *No Default Profile configured…* or *Default profile is not yet activated…* | The constructor needs an activated default agent | Step 5 |
| **Generate** under *1 Generate Context* stays greyed out | **Database Name** or **MCP Context Prompt** is empty | Step 6.3 |
| *Failed to generate context: MCP server not configured. Please activate a profile in Anatomy → Agent Profiles.* | The default agent has no MCP server | Step 5 |
| *Failed to generate context: …* naming the prompt | The prompt is switched off for the default agent, or the MCP server is unreachable | Check **MCP Tools & Prompts** in @FIT's profile; guide 03 for the connection |
| *Please generate database context first (Step 1)* | Step 2 of the workflow was pressed first | Run **1 Generate Context** |
| *Failed to generate questions: MCP client not configured for profile* | The default agent is not an Optimize agent with a server | Step 5 |
| **Create Collection** stays disabled | No questions generated yet (*Generate questions first to enable this button*) | Run **2 Generate Questions** |
| *Collection created but population failed: …* | The pairs could not be stored | The empty repository exists; **Delete** it and run the constructor again |
| No **Signed seed replayed verbatim** | The wording differs, the repository is not locked, or the recalled case is a learned one | Copy the question from the inspect view; **Lock**; seeds only — learned cases are never replayed |
| A seeded answer is wrong | The seed's SQL is wrong | Step 7: **Reset** and regenerate; mark the turn **unhelpful** (*Mark answer as unhelpful*) so it never becomes a learned champion |

## What you just used

- **Planner repository** — a store of cases for one MCP server. Two kinds feed it: **learning** (the agent's
  own successful turns) and **seeding** (a constructor).
- **Champion case** — the best case for a question: helpful votes first, then fewer output tokens.
- **Own learning repository** — `@TAG — learned`: where an Optimize agent writes what it learns. Read every
  turn, never a binding, outside the agent's signature.
- **Binding** — the **Query** toggle in **Intelligence Collections**: which other repositories an agent
  recalls from. Nothing bound, nothing read — except the agent's own repository.
- **Recall** — up to three champions with similarity of at least 0.7, given to the planner as examples.
- **Lock** — freezes a repository: no learned case is written into it, and its seeds asked word for word are
  replayed without a planning call.
- **CCR** — the header indicator for champion case retrieval; click it for the last case recalled.

The rules in full: [RAG system](../../RAG/RAG.md). Writing your own constructor:
[RAG templates](../../RAG_Templates/README.md). Where recall sits in the planning pipeline:
[Fusion Optimizer architecture](../../Architecture/FUSION_OPTIMIZER_ARCHITECTURE.md). How a vote reaches a
champion: [Feedback signal architecture](../../Architecture/FEEDBACK_SIGNAL_ARCHITECTURE.md).

## Next

| Where to | Why |
|---|---|
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | Give the planner the schema and join keys, not only past plans |
| [Guide 10 · Control what the agent sees: tool surface, components, skills](10-control-what-the-agent-sees.md) | The other half of a lean planning prompt |
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | Sign the agent with its bound repository as an ingredient |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Ship @FIT with *Fitness SQL patterns* to another installation |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | When a recalled champion led the planner astray |

All guides are listed in the [how-to index](README.md).
