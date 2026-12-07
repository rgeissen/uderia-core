# 08 · Build a Coordinate agent from experts

> **Track 2 — Building agents** · about 20 minutes · after [guide 04](04-build-your-first-data-agent.md) and [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- **@DESK**, a **Coordinate** agent whose experts are **@FIT** (Optimize, the `fitness_db` demo database) and
  **@UDERIA** (Focus, the platform documentation);
- watched it route a data question to @FIT, a documentation question to @UDERIA, and a mixed question to both;
- seen when it passes an expert's answer straight through and when it spends an LLM call on *synthesis*;
- switched on **Full data** for @FIT and know what it buys and what it costs.

```mermaid
flowchart LR
    A[1 · Create @DESK] --> B[2 · Pick the experts]
    B --> C[3 · Test and activate]
    C --> D[4 · Data question]
    D --> E[5 · Follow-up]
    E --> F[6 · Docs question]
    F --> G[7 · Both]
    G --> H[8 · Full data]
```

---

## The idea in one minute

A **Coordinate** agent does no work of its own. It has one LLM, and each expert is a tool it can call —
`invoke_FIT`, `invoke_UDERIA`. The tool's description is the expert's tag, name and **Description**, so
that is what the coordinator routes on.

```mermaid
flowchart LR
    Q[Your question] --> R[Routing call<br/>coordinator LLM]
    R -->|invoke_FIT| F["@FIT<br/>own session"]
    R -->|invoke_UDERIA| U["@UDERIA<br/>own session"]
    F --> S{One expert,<br/>nothing to weave?}
    U --> S
    S -->|yes| P[Pass-through:<br/>expert's answer as is]
    S -->|no| Y[Synthesis call<br/>coordinator LLM]
```

Each expert runs in a session of its own, with its own LLM, tools and history; the coordinator only reads
its answer. Then one of two things happens:

| Case | What the coordinator does |
|---|---|
| Exactly one expert called, no earlier turns in this session, and it is not "a Focus or Ideate expert while an Optimize expert stood by unused" | **Pass-through** — hands you the expert's answer unchanged; no second LLM call |
| Anything else — two experts, a follow-up turn, or a knowledge expert with an unused Optimize expert beside it | **Synthesis** — a second LLM call writes one answer from what the experts returned |

The third rule exists for two-step questions: a knowledge expert may have explained *what* to query, and the
coordinator must decide whether the Optimize expert should now run it.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and answers questions on `fitness_db`.
- [Guide 01](01-zero-to-first-answer.md): **@UDERIA** answers, on an LLM configuration that passes its test.
- The experts do **not** have to be activated. The coordinator calls them internally; activation (the
  toggle) only governs calling an agent by its tag from the chat and over the REST API. @UDERIA can stay as
  guide 01 left it.

> **A shortcut exists.** Your starter configuration holds two Coordinate agents, `@COORD` (OpenRouter) and
> `@COGGT` (Gemini), each coordinating `@OPTIM` and `@FOCUS`. This guide builds one from scratch with experts
> you know.

---

## Step 1 · Create the agent

1. Open **Anatomy** → **Agent Profiles** → the **Coordinate** tab (orange).
2. Press **+ Add Profile**. The dialog opens for a Coordinate agent.
3. **Identity** → **Profile Details**

   | Field | Enter | Why |
   |---|---|---|
   | Profile Name | `Fitness Desk` | What people see |
   | Profile Tag | `DESK` | How people call it: `@DESK`. Up to five characters |
   | Description | `Answers questions about fitness_db and about the Uderia platform by asking its experts.` | Shown in the `@` menu |

4. **AI Stack** → **Provider Configuration** → **LLM Configuration**: the configuration @FIT uses. The
   coordinator routes by calling tools, so its model must support tool calling — a model that works for @FIT
   does.

**Checkpoint.** The dialog shows two extra cards under **Capabilities**: **Available Child Profiles** and
**Genie Coordination Settings**.

## Step 2 · Choose the experts

1. Open **Capabilities** → **Available Child Profiles** (*Profiles this Genie can coordinate*). The list holds
   every other agent you have — activated or not.
2. Tick the two experts. Each line shows tag, name and class:

   | Line in the list | Class |
   |---|---|
   | **@FIT** Fitness Analyst *(Efficiency Focused)* | Optimize — the list still uses the older name |
   | **@UDERIA** Uderia Expert *(RAG Focused)* | Focus |

3. Next to @FIT a small **Full data** checkbox becomes usable when @FIT is ticked (it appears only for
   Optimize experts). Leave it **off** for now — step 8 is about it.
4. Open **Genie Coordination Settings** and read, without changing:

   | Setting | Default | What it governs |
   |---|---|---|
   | Temperature | `0.7` (slider 0–1) | The coordinator's own LLM calls — routing and synthesis |
   | Query Timeout (seconds) | empty → global `300` (60–900) | How long the coordinator waits for one expert's answer |
   | Max Iterations | empty → global `10` (1–25) | How many routing rounds one turn may take |
   | Trust-aware routing | off | Route only to experts whose trust badge is green; see below |

   An empty field uses the global default from **Administration** → **Optimizer** → **Genie Coordination**,
   where an admin can also **Lock** a value for every coordinator (the card then reads **Locked by Admin**).

5. Press **Save Profile**.

> **Trust-aware routing — leave it off here.** On, the coordinator calls only experts that are signed and
> unchanged, including everything they are built from; any other expert is excluded, and if none qualify the
> turn refuses with the reasons listed. Signing is part of the enterprise package. In the public core no
> expert of yours is signed, so switching it on makes every @DESK turn refuse. [Guide 18](18-sign-attest-and-activate.md) · Sign, attest and
> activate an agent for REST use covers signing.

**Checkpoint.** The Coordinate tab shows a **Fitness Desk** card with an orange **@DESK** tag.

## Step 3 · Test and activate it

1. On the card, press **Test**. A Coordinate agent tests its own LLM and its list of experts.
2. Switch on **Activate for Consumption** under the star.

**Checkpoint.** Below the LLM line, the test reports *Genie profile coordinating 2 child profile(s): @FIT,
@UDERIA.* and *Genie profiles delegate to child profiles (no direct MCP connection).* The toggle stays on.

The test checks that the experts *exist*, not that they *work*. If an expert's own LLM is broken, you find
out on the first question routed to it — test @FIT and @UDERIA on their own cards first.

## Step 4 · Ask a data question

1. Open **Reasoning** and start a **new session** — the pass-through needs a session with no earlier turns.
2. Type `@`, choose **@DESK**, and ask:

   ```
   How many service tickets are open, in progress and closed?
   ```

**Checkpoint.** The answer gives three counts:

| Status | Tickets |
|---|---|
| Closed | 41 |
| Open | 35 |
| In Progress | 24 |

*(Values as of December 2026; 100 tickets in all.)*

Read **Live Status** top to bottom (other steps, such as **Context Window Assembly**, sit between these):

| You see | What happened |
|---|---|
| **Coordinator Started** — *Experts: 2 available* | @DESK began, with its two experts |
| **LLM Routing Execution** | The coordinator's first LLM call chose `invoke_FIT` — and what to ask it |
| **Invoking Expert: @FIT** → **Expert @FIT: Processing query...** | @FIT runs its full Optimize turn in its own session |
| **Expert @FIT Completed (…s)** | @FIT's answer is back |
| **Synthesis Skipped** — Status *Skipped*, Expert *@FIT* | Pass-through: one expert, no earlier turns, nothing to weave. The *Reason* line reads *Single knowledge expert, no prior context* whatever the expert's class |
| **Coordinator Complete** | Done — the coordinator made **one** LLM call |

The answer you see is @FIT's own, table included. In the session list, @FIT's session appears indented under
the @DESK session; open it to see @FIT's plan and SQL exactly as in guide 04.

## Step 5 · Ask a follow-up

In the same session, ask:

```
And how many of the open ones are for treadmills?
```

**Checkpoint.** The answer is **5**.

Live Status again shows **LLM Routing Execution** and **Invoking Expert: @FIT** — but now ends with
**LLM Synthesis Execution** and **LLM Synthesis Results**, not *Synthesis Skipped*. One expert, but the
session has an earlier turn, so the coordinator writes the answer itself and can tie it to that turn.

Two kinds of memory are at work:

| Memory | Holds |
|---|---|
| The @DESK session | Your conversation with the coordinator — what makes this turn a follow-up |
| @FIT's own session | @FIT's earlier turn: the coordinator reuses one session per expert for the whole @DESK session |

> Holding **Alt** while you send (*hold Alt for turn summaries*) sends a question without the conversation
> history; with one expert, that turn passes through again.

## Step 6 · Ask a documentation question

Start a **new session**, choose **@DESK**, and ask:

```
What is the difference between a Focus agent and an Optimize agent?
```

**Checkpoint.** Live Status shows **Invoking Expert: @UDERIA**, not @FIT. The answer says, in the model's own
words, that a Focus agent answers from knowledge repositories and an Optimize agent plans and calls tools.

This is a first turn with a single expert — yet Live Status ends with **LLM Synthesis Execution** and
**LLM Synthesis Results**. That is the third rule from *The idea in one minute*: @UDERIA is a Focus expert,
and @FIT, an Optimize expert, stood by unused. The synthesis call decides whether @FIT should act on what
@UDERIA said; for a question like this one it answers from @UDERIA's text alone.

## Step 7 · Ask a question that needs both

Start a **new session**, choose **@DESK**, and ask:

```
List our treadmills with their stock, and explain how I could pin that list to a dashboard in the Uderia platform.
```

**Checkpoint.** Live Status shows **Invoking Expert: @FIT** *and* **Invoking Expert: @UDERIA** (the routing
call may send both at once), then **LLM Synthesis Execution** and **LLM Synthesis Results**. The answer has
two parts — the treadmills, and how to pin a result to a dashboard. The full list has twelve treadmills,
341 units in all:

| Treadmill | Stock |
|---|---|
| Life Fitness Club Series+ Treadmill | 9 |
| Life Fitness T5 Treadmill | 10 |
| Assault AirRunner | 11 |
| Peloton Tread | 16 |
| LifeSpan TR5500iM Folding Treadmill | 23 |
| Commercial 1750 Treadmill | 25 |
| ProForm Pro 9000 Treadmill | 27 |
| Sole F80 Treadmill | 29 |
| ProForm SMART Pro 2000 Treadmill | 33 |
| Sole F63 Treadmill | 35 |
| LifeSpan TR1200i Folding Treadmill | 48 |
| XTERRA Fitness TR150 Treadmill | 75 |

*(Values as of December 2026.)*

**Synthesis** is the coordinator's last LLM call: it receives your question and each expert's answer *as
text*, and writes one reply. It does not see the rows behind @FIT's answer — only the words @FIT wrote. If
@FIT summarised (*"12 treadmills, stock between 9 and 75"*), the synthesised reply can only summarise too.
Compare the answer with the table: are all twelve there?

## Step 8 · Give the coordinator the rows — Full data

1. On the @DESK card, **More options** (⋯) → **Edit Profile** → **Capabilities** → **Available Child
   Profiles**.
2. Tick **Full data** next to @FIT (tooltip: *Pass full data rows to coordinator synthesis LLM*).
   **Save Profile**.
3. Start a new session and ask step 7's question again.

**Checkpoint.** The synthesised answer lists the treadmills from the rows themselves — all twelve, matching
the table in step 7.

With **Full data** on, every answer from @FIT reaches the coordinator with the rows @FIT fetched appended as a
plain table — at most **50 rows per result set**.

| | Full data off *(default)* | Full data on |
|---|---|---|
| What the coordinator reads from @FIT | @FIT's written answer | The same, plus the rows as a table |
| When it matters | — | Synthesised turns that must *list* things: enumerations, "all … with …", lists to merge with another expert's answer |
| When it changes nothing | — | Pass-through turns: you already get @FIT's own answer |
| Cost | — | More input tokens on every coordinator call that reads @FIT's answer. The twelve treadmill rows above, four columns, are about 260 tokens; a 50-row result is several times that |
| Limit | — | Lists longer than 50 rows reach the coordinator cut off, marked *showing first 50 of …* |

Turn it on for an Optimize expert whose rows the coordinator needs to repeat or combine; leave it off for
one that answers with counts and totals.

---

## Check it worked

- [ ] The **@DESK** card is activated and its test names **@FIT** and **@UDERIA**.
- [ ] The ticket counts in step 4 match, and Live Status showed **Synthesis Skipped**.
- [ ] The follow-up in step 5 answered **5** and ran a synthesis call.
- [ ] The documentation question went to **@UDERIA**.
- [ ] The mixed question called both experts.
- [ ] With **Full data** on, the synthesised answer listed all twelve treadmills.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| **Save Profile** refuses: *Genie profiles require at least 1 child profile.* | No expert ticked | Step 2 |
| @DESK is not in the `@` menu | @DESK is not activated | Step 3 |
| Every turn fails: *Trust-aware routing: this coordinator requires SIGNED (trusted) experts …* | **Trust-aware routing** is on and no expert is signed | Switch it off (step 2), or sign the experts — guide 18 |
| Live Status shows **LLM Response Generation Execution** and no expert is invoked | The coordinator answered from its own model instead of routing | Make the experts' **Description** fields say plainly what each knows; ask again |
| A question goes to the wrong expert | Routing reads the descriptions; two of them overlap | Sharpen the descriptions — the coordinator reads each one as *@TAG (Name): Description* |
| Live Status shows **Expert @UDERIA Failed**, or the expert's result reads *Error from @UDERIA: …* | The expert's own turn failed — usually its LLM | Press **Test** on that expert's card; fix its LLM configuration |
| The expert's result in Live Status reads *Timeout waiting for @FIT response* | The expert took longer than **Query Timeout** | Raise **Query Timeout** (up to 900 seconds), or open @FIT's session to see why it was slow |
| A synthesised list is shorter than the expert's | The coordinator saw only the expert's words | Step 8 — **Full data** |
| Step 4 shows a synthesis call, not **Synthesis Skipped** | The session already had a turn, or the coordinator called @FIT twice | Start a new session and ask again |

## What you just used

- **Coordinate** — the agent class that routes a question to expert agents and combines their answers; it
  calls no data tools itself.
- **Experts** (*Available Child Profiles*) — the agents a coordinator may call, each as one tool, each in a
  session of its own, activated or not.
- **Routing** — the coordinator's first LLM call, deciding which experts to ask and what to ask them, from
  their tags, names and descriptions.
- **Pass-through** — the shortcut for one expert on a first turn: the expert's answer is delivered as is and
  the second LLM call is saved.
- **Synthesis** — the coordinator's last LLM call, writing one answer from the experts' text answers.
- **Full data** — per Optimize expert, append the fetched rows (up to 50 per result set) to what the
  coordinator reads; for enumerations, at a token cost.
- **Trust-aware routing** — restrict routing to signed, unchanged experts.

## Next

| Where to | Why |
|---|---|
| [Guide 06 · Create a knowledge repository and a Focus agent](06-create-a-knowledge-repository-and-a-focus-agent.md) | Build a documentation expert of your own to put beside @FIT |
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | Give @FIT the meaning of `fitness_db`, so the experts it feeds get better answers |
| [Guide 17 · Read the Trust Circle in ten minutes](17-read-the-trust-circle.md) | See how a coordinator's trust depends on its weakest expert |
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | Sign the experts, so **Trust-aware routing** can be switched on |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Ship @DESK with its experts — the Full data setting travels with it |

All guides are listed in the [how-to index](README.md).
