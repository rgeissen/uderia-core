# 33 · Troubleshoot a bad answer

> **Track 7 — Operating a deployment** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- taken an answer from **@FIT** that looks wrong and found, in its trace, the exact SQL that produced it;
- a **decision tree** from the symptom — wrong numbers, wrong table, empty result, a withheld answer, a slow
  turn, a correction loop, a forgotten previous turn, a missing tool — to the place where its cause shows;
- used the five places a turn leaves evidence: **Live Status**, a **reopened turn**, the **session record**,
  the **server log** and the **REST task**;
- a **fixes ladder**, cheapest first, and applied its first rung to the worked example;
- shorter checklists for **Focus** agents (retrieval) and **Coordinate** agents (routing).

```mermaid
flowchart LR
    A[1 · Reproduce] --> B[2 · Name the symptom]
    B --> C[3 · Read the trace]
    C --> D[4 · Reopen a turn]
    D --> E[5 · Context and cost]
    E --> F[6 · Session record and log]
    F --> G[7 · Script it]
    G --> H[8 · Climb the fixes ladder]
```

---

## The idea in one minute

An Optimize answer is the last link of a chain: what the model was **shown** (tools, graph, history,
stored examples), what it **planned**, the **SQL** it ran, the **rows** that came back, and the **text** it
wrote from them. A wrong answer is a wrong link. Every link leaves a step in the trace, so troubleshooting
is reading the trace until you find the first link that is wrong — then fixing *that* link, not the
symptom.

Most "wrong" answers are faithful answers to a wrong query: the database ran valid SQL, returned real rows,
and the model reported them correctly. Nothing failed, so nothing is red. Only the SQL shows it.

| Where | What it holds | When to use it |
|---|---|---|
| **Live Status** | Every step of the turn as it runs | Always first |
| A **reopened turn** | The same steps for any earlier turn of the session | The bad answer was not the last one |
| The **session record** | The conversation, the UI history and every turn's full trace, as JSON | Comparing turns; what the model was sent |
| The **server log** | What the server decided, and every LLM prompt in full | The trace is not enough; operators |
| The **REST task** | The turn's steps as `events`, its trace and its answer | Diagnosis from a script |

### The decision tree

```mermaid
flowchart TD
    S{What is wrong?} --> N[Wrong numbers]
    S --> T[Wrong table, column or join]
    S --> E[Empty result]
    S --> W[Refused or withheld]
    S --> X[Slow or expensive]
    S --> L[Self-correction loop]
    S --> P[Ignores the previous turn]
    S --> O[Tool not offered]

    N --> N1["Tool Execution Intent: read the SQL<br/>Tool Execution Result: read the rows"]
    T --> T1["Strategic Meta-Plan Generated<br/>Knowledge Graph Enrichment present?"]
    E --> E1["Tool Execution Result: 0 rows<br/>read the WHERE clause"]
    W --> W1["Grounding Gate · Guardrail ·<br/>Honesty Gate · Human Review"]
    X --> X1["Context Window Assembly<br/>Last Turn · Turn Cost<br/>count the Calling LLM steps"]
    L --> L1["Calling LLM for Self-Correction ·<br/>System Self-Correction ·<br/>Persistent Failure"]
    P --> P1["Composer chip: Full context?<br/>Turn badge greyed out?<br/>Condensed: History?"]
    O --> O1["Tool Surface:<br/>Offered · Held · Denied by authority"]

    N1 --> F[Fixes ladder]
    T1 --> F
    E1 --> F
    W1 --> F
    X1 --> F
    L1 --> F
    P1 --> F
    O1 --> F
```

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, is activated and answers on the
  `fitness_db` demo database.
- Steps 6 and 7 read files on the server. On a container deployment, run them inside the container or
  ask the person who runs it. Step 6 also has a route that works from a browser session.
- Step 7 (scripted diagnosis) needs an access token — [guide 24](24-drive-an-agent-from-the-rest-api.md),
  step 2.
- Everything here is in the public core; no licence is needed.

---

## Step 1 · Reproduce the bad answer

Open **Reasoning**, start a new session, choose **@FIT** with `@`, and ask:

```
How much revenue did Accessory products bring in?
```

The correct figure is **452.75** — the sum of `Quantity × UnitPrice` over the 10 sale lines whose product
type is `Accessory`. Two other figures are easy to get, and both look plausible:

| SQL shape | Figure | What it measured |
|---|---|---|
| `SUM(d.Quantity * d.UnitPrice)` from `SaleDetails`, joined to `Products` | **452.75** | The accessory lines — correct |
| `SUM(s.TotalAmount)` from `Sales`, joined through `SaleDetails` to `Products` | **1,180.74** | The whole receipt of every sale that contained an accessory |
| `SUM(d.UnitPrice)` from `SaleDetails`, joined to `Products` | **430.80** | One unit per line — the quantity is ignored |

*(Values as of December 2026. All demo sales are from 2023.)*

Why the second figure is wrong: `Sales.TotalAmount` is the total of a whole sale, and `SaleDetails` has one
row per product in it. Two sales mix accessories with other products:

| Sale | `TotalAmount` | Its lines |
|---|---|---|
| 1007 | 242.90 | Adjustable Weight Bench 1 × 199.00 · BalanceFrom GoYoga Mat 2 × 21.95 |
| 1011 | 329.99 | Manduka PRO Yoga Mat 1 × 120.00 · Gaiam Essentials Yoga Block (Set of 2) 1 × 10.99 · Adjustable Weight Bench 1 × 199.00 |

Summing `TotalAmount` per accessory line counts the weight bench twice and sale 1011 twice. Over the whole
store the two measures agree — **90,801.15** either way — so a quick total check does not reveal the
mistake. Joining `Sales` to `SaleDetails` and summing `TotalAmount` gives **91,704.03**.

**Checkpoint.** You have an answer from @FIT and know which of the three figures it gave. If it gave
452.75, the agent got it right this time; follow the remaining steps on that turn anyway — the trace reads
the same way.

## Step 2 · Name the symptom

Pick the branch of the decision tree that matches, and read its row:

| Symptom | Look first at | Typical causes |
|---|---|---|
| **Wrong numbers** | **Tool Execution Intent** (the SQL) and **Tool Execution Result** (the rows) | A wrong measure column (`TotalAmount` vs `Quantity × UnitPrice`); a join that repeats rows; a filter that is too wide or too narrow |
| **Wrong table, column or join** | **Strategic Meta-Plan Generated** — the phases and any SQL in them; whether **Knowledge Graph Enrichment** appears | No map of the schema. `fitness_db` holds a second customer table, `UDERIA_ACT_Customers` (38 rows), next to `Customers` (100 rows): *"How many customers do we have?"* answers 38 if the agent reads the wrong one |
| **Empty result** | **Tool Execution Result** with no rows; then the `WHERE` clause | A value the column never holds — `ProductType = 'Accessories'` finds 0 rows, the stored value is `Accessory`; a date range outside the data — every demo sale is from 2023, so *"last month"* is empty |
| **Refused or withheld** | **Grounding Gate**, **Guardrail**, **Honesty Gate**, **Human Review** | A gate an administrator switched on acted. Its details say why — for example *Some figures could not be matched to the retrieved data* |
| **Slow or expensive** | **Context Window Assembly**, the **Last Turn** and **Turn Cost** counters, the number of **Calling LLM for …** steps | All tools shown every turn; many correction rounds; a long history; a tool that hit the request ceiling |
| **Self-correction loop** | **Calling LLM for Self-Correction**, **System Self-Correction**, **System Self-Correction Failed**, **Persistent Failure** | The same database error each round; a table or column the model keeps guessing |
| **Ignores the previous turn** | The context chip on the composer; the turn badges; a *Condensed:* **History** entry in the context window | *Turn summaries* mode; a turn marked out of context; history condensed away |
| **Tool not offered** | **Tool Surface** — *Offered*, *Held*, *Denied by authority*, *Asked for, denied* | *Relevant per turn* held it back; the tool is switched off for the agent; authority denies it |

> **A wrong answer is not always red.** The Grounding Gate checks that the answer's figures come from the
> rows the agent fetched. A wrong query returns real rows, so an answer of 1,180.74 *is* grounded — in the
> wrong rows. Gates catch invented figures and out-of-scope sources; reading the SQL catches wrong queries.

**Checkpoint.** You can name the symptom of your bad answer and the step you will open first. For the worked
example: *wrong numbers*, **Tool Execution Intent**.

## Step 3 · Read the trace from the top

The **Live Status** panel holds the turn. The **Filter** chips under the counters — **Context**,
**Knowledge**, **Planning**, **Tools**, **Agent**, **Coordination**, **Assurance**, **System** — narrow it to
one kind of step. Read an Optimize turn in this order:

| Step | What to check | A sign of trouble |
|---|---|---|
| **Tool Surface** — *offered N of M tools* | Is the tool the question needs under *Offered*? | The tool is under *Held* and never *Found by the model* |
| **Context Window Assembly** | What the context was spent on (step 5) | One module takes most of the budget; a *Condensed:* line |
| **Knowledge Graph Enrichment** | Present only when a graph is bound and the question touched it ([guide 09](09-ground-an-agent-with-a-knowledge-graph.md)) | Absent on a question that names tables — the agent planned without a map |
| **Knowledge Retrieved** | Present only when the agent has knowledge repositories | Chunks unrelated to the question |
| **Calling LLM for Planning** → **Strategic Meta-Plan Generated** | Each phase's goal, its tools and its arguments — the SQL is often already here | A phase that reads the wrong table or the wrong measure |
| **Plan Optimization** · *FASTPATH initiated for '…'* | The plan settled the tool and its arguments; no tactical LLM call | — (the SQL comes straight from the plan) |
| **Calling LLM for Tactical Action** | The tool chosen for a phase and its arguments | A different tool than the plan named |
| **Tool Execution Intent** | The tool name and its arguments — for `base_readQuery`, the `sql` | Read the SQL. This is where most wrong answers are found |
| **Tool Execution Result** | The rows that came back | 0 rows; a figure you can already see is wrong |
| **System Auto-Correction** | *Deterministic recovery applied (…)* — the platform repaired a call without an LLM | — (expected) |
| **Calling LLM for Self-Correction** / **System Self-Correction** | A tool failed; the model proposed a fix | The same proposal twice (step 2, *self-correction loop*) |
| **Persistent Failure** | *Tool '…' failed after N attempts.* | The phase gave up — read the last error |
| **Grounding Gate** | Only when an administrator switched **Grounding Enforcement** on | The answer was annotated or withheld |

On an agent with **Plan Gate** switched on (**AI Stack**, off by default), a simple question may show
**Plan Gate: Fast Lane — Strategic Planning Skipped** in place of the planning call.

For the worked example, open **Tool Execution Intent** of the `base_readQuery` call and compare its SQL with
the three shapes in step 1:

| The SQL contains | @FIT reported |
|---|---|
| `SUM(… Quantity * … UnitPrice)` and `FROM … SaleDetails` | 452.75 |
| `SUM(… TotalAmount)` and a join of `Sales` to `SaleDetails` | 1,180.74 |
| `SUM(… UnitPrice)` without `Quantity` | 430.80 |

Then open **Tool Execution Result**: its single row carries the same figure the answer states. The model did
not invent it; the query asked for it.

**Checkpoint.** You found the SQL behind the answer and can say which measure it summed.

## Step 4 · Reopen an earlier turn

The bad answer is often not the last one. Every turn's trace is kept.

1. In the chat, hover the **U** avatar of the question you want. The tooltip reads
   *Reload Plan & Details for Turn N*.
2. Click it.

**Checkpoint.** The Live Status title changes to **Optimize Engine - Turn N** and the panel shows that
turn's steps, from **Tool Surface** to the final answer, as they were recorded. The counters show that
turn's tokens.

Opening a session that is not running does the same for its last turn automatically. To return to live
updates, ask the next question.

## Step 5 · Read the context window and the counters

Expand **Context Window Assembly**. The card reads:

| On the card | Meaning |
|---|---|
| **Context Window (*type*)** | The context window type the agent is bound to — **Balanced** is the default |
| *used*K / *budget*K tokens (*%*) | How much of the budget this turn used |
| A coloured bar and a label per module — **System Prompt**, **Tool Definitions**, **Conversation History**, **Knowledge Documents**, **Knowledge Graph**, **Component Instructions**, **Findings**, … each with its tokens | Where the tokens went. A large **Tool Definitions** share means many tool definitions were shown |
| **Condensed:** *module (strategy, saved …K)* | A module did not fit and was shortened. A turn that "forgot" something often shows **History** here |
| An amber **RAG** badge in the *Condensed:* line, with *N chunks* | History was offloaded and only the parts most similar to the question were brought back |
| **Distilled:** *N rows → metadata* | A large tool result was summarised for the model instead of shown in full |
| A *Session override:* or *Profile override:* line | A context limit lower than the model's own is in force |

The counters at the top of Live Status:

| Counter | Holds |
|---|---|
| **Last Stmt** — In / Out | The most recent LLM call |
| **Last Turn** — In / Out | All LLM calls of the turn |
| **Session Total** — In / Out | The whole session |
| **Turn Cost** · **Session Cost** | The same in US dollars, from the model's price |

A slow or expensive turn is usually one of four things, each visible here:

| You see | Cause | Fix |
|---|---|---|
| A large **Tool Definitions** share, every turn | **Tools in context** is *All enabled tools* | **Edit Profile** → **Data sources** → **Tools in context** → *Relevant per turn* |
| Many **Calling LLM for Self-Correction** steps | A correction loop | Step 2, *self-correction loop* |
| A long wait on one **Tool Execution Result**, then an error that the tool *exceeded the platform's 120-second request ceiling* | A query the database could not finish in time (the ceiling is `TDA_MCP_TOOL_TIMEOUT`) | Ask for a narrower question; give the agent a graph so it joins on the declared keys |
| A large **Conversation History** share | A long conversation | Start a new session, or hold **Alt** for one turn (step 8, *ignores the previous turn*) |

**Checkpoint.** You can say which module used most of the turn's context, and what the turn cost.

## Step 6 · Read the session record and the server log

### The session record

On the default file backend each session is one JSON file:

```
tda_sessions/<user_uuid>/<session_id>.json
```

| Key | Holds |
|---|---|
| `chat_object` | The conversation as the LLM receives it — plain text, one entry per message |
| `session_history` | The conversation as the chat shows it — HTML |
| `last_turn_data.workflow_history` | One entry per turn: `user_query`, `profile_tag`, `turn_input_tokens`, `turn_output_tokens`, `turn_cost`, `tool_surface`, `kg_enrichment_event`, `grounding`, and the full `execution_trace` |

List the SQL of every turn of the most recent session:

```bash
f=$(ls -t tda_sessions/*/*.json | head -1)
jq -r '.last_turn_data.workflow_history[]
       | "Turn \(.turn) — \(.user_query)",
         (.execution_trace[]
          | select(.action.tool_name == "base_readQuery")
          | "  [\(.result.status)] \(.action.arguments.sql)")' "$f"
```

Each `execution_trace` entry is an `action` (`tool_name`, `arguments`) and its `result` (`status`). The steps
Live Status names appear there as `TDA_SystemLog` entries, with the step name in `action.arguments.message`:

```bash
jq -r '.last_turn_data.workflow_history[-1].execution_trace[]
       | select(.action.tool_name == "TDA_SystemLog") | .action.arguments.message' "$f"
```

On a deployment with the Postgres session backend (`TDA_SESSION_BACKEND=postgres`) there are no files. The
same turn is served, for your own sessions, by the route the reopened turn uses:

```
GET /api/session/<session_id>/turn/<n>/details
```

### The server log

The server writes its log to the terminal it was started from (`docker compose logs` for a container). Lines
worth searching for:

| Search for | Tells you |
|---|---|
| `Meta-planner generated plan (RAG cases:` | How many stored planner cases shaped the plan |
| `RAG retrieval: no planner repository bound` | The agent has no planner repository |
| `Component context enrichment injected into planner knowledge context` | The knowledge graph reached the plan |
| `FASTPATH REJECTED` | Why a phase was not run straight from the plan |
| `Using correction strategy:` | Which correction ran — `TableNotFoundStrategy`, `ColumnNotFoundStrategy`, `GenericCorrectionStrategy`, … |
| `[Cost Tracking]` | Provider, model, tokens and cost per call |

Two more files sit under `logs/` in the project root:

| File | Holds |
|---|---|
| `logs/llm_conversation.log` | Every LLM call: `--- REASON FOR CALL ---` and the response |
| `logs/llm_conversation_history.log` | The full context of every call: user, session, history, system prompt and prompt |

`llm_conversation_history.log` answers *"did the model see it?"*: search it for the session id, then for
the previous turn's answer or the table name you expected.

**Checkpoint.** You printed the SQL of the worked example's turn from the session record, and found the
`Meta-planner generated plan` line for it in the log.

## Step 7 · Diagnose from a script

When you drive @FIT over REST ([guide 24](24-drive-an-agent-from-the-rest-api.md)), the finished task carries
the same evidence. With `UDERIA_URL`, `UDERIA_TOKEN` and `TASK_ID` set as in guide 24:

```bash
curl -s "$UDERIA_URL/api/v1/tasks/$TASK_ID" -H "Authorization: Bearer $UDERIA_TOKEN" \
  | python3 -c '
import json, sys
task = json.load(sys.stdin)
for e in task["events"]:
    d = e.get("event_data") or {}
    if not isinstance(d, dict) or not d.get("step"):
        continue
    print(d["step"])
    if d["step"] == "Tool Execution Intent":
        print("   ", (d.get("details") or {}).get("arguments", {}).get("sql"))
print("answer:", task["result"]["final_answer_text"])'
```

| In the task | Holds |
|---|---|
| `events[].event_data.step` | The step names Live Status shows, in order |
| `events[]` with `event_type` `token_update` | Running token totals after each LLM call |
| `result.execution_trace` | The same `action` / `result` list as the session record |
| `intermediate_data` | Each successful tool result: `{tool_name, data}` |

A test can then assert on the SQL, not only on the answer: *the statement reads `SaleDetails`*, *it never
sums `TotalAmount`*.

**Checkpoint.** The script prints the step names, the SQL of each tool call, and the answer.

## Step 8 · Climb the fixes ladder

Fix the first wrong link, with the cheapest rung that holds. Try a rung, ask again, read the trace again.

| Rung | Fix | Holds for | Where |
|---|---|---|---|
| 1 | **Rephrase** — name the table, the column, the measure | This question | The question box |
| 2 | **Change what the model sees** — **Tools in context**, or switch a tool on | Every question about that tool | **Edit Profile** → **Data sources** → **Tools in context**; **Resources** → **MCP Tools & Prompts** |
| 3 | **Add a knowledge graph** | Every question about those tables — names, columns, join keys up front | [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md) |
| 4 | **Add planner repository cases** — store the correct SQL for a question shape | Every similar question; the stored case shapes the plan | [Guide 07 · Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) |
| 5 | **A stronger model** | Judgement the lower rungs cannot supply | [Guide 02](02-connect-an-llm-provider.md) |
| 6 | **Tighten the gates** — grounding and guardrails from *watch* to *enforce* | Answers that must not leave unchecked | [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) |

Apply rung 1 to the worked example. In the same session, ask:

```
How much revenue did Accessory products bring in? Compute it from SaleDetails as Quantity times UnitPrice.
```

**Checkpoint.** The answer is **452.75**, and **Tool Execution Intent** shows `SUM` over `Quantity` times
`UnitPrice` from `SaleDetails`.

Rung 1 fixed one answer. For the agent to get it right without being told, use rung 3 or 4: a graph tells
@FIT which table holds the sale lines and how they join; a stored case for *revenue by product type* gives
it the correct statement to adapt.

### Fixes for the other symptoms

| Symptom | First fix | If it persists |
|---|---|---|
| Wrong table | Name it: *"using the Customers table"* | Rung 3 — the graph lists the tables and what each holds |
| Empty result | Name the stored value or the period: *"product type Accessory"*, *"in 2023"* | Rung 3 — the graph names the tables and columns; built with **Validate against the source data** on, it also carries the date shapes it sampled |
| Refused or withheld | Read the gate's details; if the gate was right, the answer was wrong — go back to step 3 | Rung 6 the other way: a gate set too strict for this agent |
| Self-correction loop | Read the last error under **Persistent Failure**; name the right table or column | Rung 3; rung 5 |
| Ignores the previous turn | Below | — |
| Tool not offered | **Tools in context** → *All enabled tools* for one test; if that fixes it, keep *Relevant per turn* and name the tool's subject in the question | Check the tool is switched on under **Edit Profile** → **Resources** → **MCP Tools & Prompts**; a tool *Denied by authority* is a decision of the agent's owner, not a bug |

**When the agent ignores the previous turn:**

| Check | Where | Fix |
|---|---|---|
| The context chip on the composer reads **Turn summaries** or **Turn summaries · locked** | Below the question box | Click it (or press **Shift + Alt**) until it reads **Full context** |
| The previous turn's number badge is greyed out | Beside its **U** avatar; its tooltip reads *Click to toggle context validity* | Click the badge to bring the turn back into context |
| The **CTX** dot in the top status bar was clicked | Its confirmation, **Purge Agent Memory?**, archives the context of all past turns | Ask again, naming what you meant |
| **History** under *Condensed:* in the context window | Step 5 | Start a new session for a new topic; [Guide 11](11-tune-the-context-window.md) · Tune the context window |

---

## When the agent is Focus

A Focus agent answers from documents, not SQL. Its trace:

| Step | What to check |
|---|---|
| **Stage: Retrieval - Searching Knowledge (N collections)** | Which collections were searched. A missing one is not assigned to the agent |
| **Stage: Reranking - N documents processed (…)** | Present when **LLM Reranking** is on for the collection |
| **Stage: Retrieval - N chunks retrieved in … ms** | Each chunk with its **Relevance** and **Source**. The answer can only be as good as these chunks. (Reopening a past turn shows this as **Knowledge Retrieved (N chunks)**) |
| **LLM Synthesis Execution** → **LLM Synthesis Results** | The answer being written from them |
| **Grounding Gate** · **Citation Check** · **Honesty Gate** | Present when those checks are on and acted |

| Symptom | Cause | Fix |
|---|---|---|
| *No relevant knowledge found. Try rephrasing or check your knowledge repositories.* | No chunk reached the relevance threshold | Rephrase with the documents' own words; or lower **Min Relevance Score** — **Edit Profile** → **Resources** → **Advanced Settings** (the global default, **Document Retrieval Minimum Relevance** under **Administration** → **Config** → **AI & Knowledge**, is `0.30`) |
| The answer quotes the wrong document | The wrong chunks scored highest | Read **Source** on each chunk; switch on **LLM Reranking** for the collection; remove the misleading document |
| The answer misses part of the topic | Too few chunks | Raise **Max Documents** (1–20; the global default is 3) |
| The answer adds facts that are in no chunk | The model filled a gap | [Guide 19 · Set answer gates and posture modes — the grounding gate checks answers against the retrieved chunks](19-set-answer-gates-and-posture-modes.md) |

Building a Focus agent and its repositories: [Guide 06](06-create-a-knowledge-repository-and-a-focus-agent.md) · Create a knowledge repository and a Focus agent.

## When the agent is Coordinate

A Coordinate agent's answer is an expert's answer, or a synthesis of several
([guide 08](08-build-a-coordinate-agent.md)). Find out which expert answered, then troubleshoot that expert.

| Step | What to check |
|---|---|
| **LLM Routing Execution** | Which experts the coordinator chose and what it asked each |
| **Invoking Expert: @TAG** | The expert that ran. Its full turn is in its own session, indented under the coordinator's session in the session list |
| **Expert @TAG Completed (…s)** / **Expert @TAG Failed** | Whether it answered |
| **Synthesis Skipped** or **LLM Synthesis Execution** → **LLM Synthesis Results** | The expert's answer passed through as it was, or was rewritten with others |

| Symptom | Cause | Fix |
|---|---|---|
| The wrong expert answered | Routing reads the experts' **Description** fields; two overlap | Sharpen the descriptions (guide 08) |
| No expert was invoked | The coordinator answered from its own model | Make the descriptions say plainly what each expert knows |
| The expert's own answer is right, the final answer is not | The synthesis call rewrote or dropped figures | Compare **Expert @TAG Completed** with the answer; for lists, switch on **Full data** for that Optimize expert (guide 08, step 8) |
| The expert's own answer is wrong | The fault is in the expert | Open the expert's session and start again at step 3 of this guide |

---

## Check it worked

- [ ] You know which of 452.75, 1,180.74 or 430.80 @FIT reported, and why.
- [ ] You found the SQL in **Tool Execution Intent** and the figure in **Tool Execution Result**.
- [ ] You reopened an earlier turn from its **U** avatar.
- [ ] You read the **Context Window Assembly** card and the **Last Turn** counter.
- [ ] You printed a turn's SQL from the session record or from a REST task.
- [ ] After rung 1, @FIT answered **452.75**.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| Live Status is empty | The panel was hidden, or you are viewing another session | Open the session; click a **U** avatar — reopening a turn opens the panel |
| Clicking the **U** avatar does nothing | The question has no answer yet, so it has no turn number | Wait for the answer; only answered turns can be reopened |
| No step named **Tool Execution Intent** | The turn ran no tool — it answered from the plan, from findings of an earlier turn, or from the model | Read **Strategic Meta-Plan Generated**; if the figure came from an earlier turn, reopen that turn |
| `tda_sessions/` holds no file for the session | The deployment uses the Postgres session backend | Use `GET /api/session/<session_id>/turn/<n>/details` |
| The REST task answers `404` | Tasks are kept for 24 hours (`TDA_TASK_RETENTION_HOURS`) | Read the session record instead |
| `logs/llm_conversation_history.log` does not exist | The server runs in a container | Read it inside the container, or from the mounted project directory |
| Rung 1 still gives the wrong figure | The model ignored the instruction | Read the SQL again; try rung 5 on this question to see whether a stronger model follows it |

## What you just used

- **Trace** — the ordered steps of a turn; the same list in Live Status, the session record
  (`execution_trace`) and the REST task (`events`).
- **Tool Execution Intent** and **Tool Execution Result** — the call as sent, and what came back: the two
  steps that settle most wrong-number questions.
- **Reopened turn** — any earlier turn's trace, loaded again from the session.
- **Context window snapshot** — the per-module budget of the turn, with condensation and the **RAG** badge;
  see [Context window architecture](../../Architecture/CONTEXT_WINDOW_ARCHITECTURE.md).
- **Session record** — `chat_object`, `session_history` and `last_turn_data.workflow_history`; see
  [Session architecture](../../Architecture/SESSION_ARCHITECTURE.md).
- **Self-correction** — the platform's retry of a failed tool call, with or without an LLM; see
  [Fusion Optimizer architecture](../../Architecture/FUSION_OPTIMIZER_ARCHITECTURE.md).
- **Grain** — what one row of a table stands for. `Sales` has one row per sale, `SaleDetails` one per product
  in a sale; summing a per-sale figure over per-line rows counts it more than once.
- **Fixes ladder** — from rephrasing one question to changing what every turn sees; climb only as far as
  the fix needs.

## Next

| Where to | Why |
|---|---|
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | Give @FIT the schema, the join keys and the stored values up front |
| [Guide 07 · Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) | Store the correct SQL so similar questions start from it |
| [Guide 10 · Control what the agent sees: tool surface, components, skills](10-control-what-the-agent-sees.md) | Fewer tools and components per turn: cheaper and fewer wrong picks |
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | Hold back answers that cannot be traced to their data |
| [Guide 17 · Read the Trust Circle in ten minutes](17-read-the-trust-circle.md) | Find the turns behind a red station, then troubleshoot them here |

All guides are listed in the [how-to index](README.md).
