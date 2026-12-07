# 20 · Work the review queue

> **Track 4 — Trust and governance** · about 20 minutes · after [guide 19](19-set-answer-gates-and-posture-modes.md)

By the end of this guide you will have:

- found the **Assurance Inbox** and know what lands in it: answers a gate kept for review, questions an
  agent is waiting on you to answer, trust incidents — and, with the enterprise package, writes and
  platform changes an agent parked for approval;
- set **@FIT** to keep what its gates hold back, and got a real item into the queue;
- decided it with **Approve + release**, and watched the released original reach the next turn of the
  conversation — and no turn before it;
- the three decisions told apart: **Approve**, **Approve + release**, **Uphold**;
- read the Trust Circle's **REVIEWED** station move from `0 open` to `1 open` and back.

```mermaid
flowchart LR
    A[1 · Keep for review] --> B[2 · Get an item]
    B --> C[3 · Open the Inbox]
    C --> D[4 · Decide]
    D --> E[5 · See the effect]
    E --> F[6 · Uphold one]
```

---

## The idea in one minute

A gate on *enforce* acts: it withholds, masks or refuses. With **Keep withheld originals in the Assurance
Inbox for my review** ticked — the rung that reads **enforce + keep for review** — it also keeps the
original and makes it **owed work**: a person decides what happens to it. Nothing is lost, and nothing is
delivered without a decision.

```mermaid
flowchart LR
    D[Draft answer] --> G{Gate on enforce<br/>+ keep for review}
    G -- acts --> R[Reader gets the withheld / masked answer]
    G -- parks --> I[(Assurance Inbox<br/>owed work)]
    I --> A[Approve — record only]
    I --> AR[Approve + release — the next turns may use it]
    I --> U[Uphold — the withholding stands]
```

The delivered turn is **sealed**: no decision ever rewrites it. A release works **forward only** — from the
next turn on, the agent can see and state what you released.

Plain *enforce* without the box behaves differently: a full withholding keeps its original as a
**recoverable** entry, but nobody owes a decision, and the Inbox does not count it as open work.

---

## Before you start

- [Guide 19](19-set-answer-gates-and-posture-modes.md) done: **Grounding Enforcement** and **Guardrails
  (P2)** are switched on, and @FIT's grounding gate is on **Enforce**.
- @FIT has the **Fitness DB** graph from [guide 09](09-ground-an-agent-with-a-knowledge-graph.md).
- Nothing in the hands-on needs the enterprise package. Two kinds of item — parked writes (OBDA-ACT) and
  parked platform changes — come from components of the enterprise package; this guide shows what they
  look like.

---

## Step 1 · Tell @FIT to keep what its gates hold back

The grounding gate on the demo database almost never withholds (guide 19, step 6). The outbound guardrail
acts deterministically on personal data — and `fitness_db` holds customer e-mail addresses. Arm both:

1. **Anatomy** → **Agent Profiles** → **Optimize** → @FIT's **⋯** → **Edit Profile** → **Trust**.
2. **Grounding** → **Knowledge graph**: keep **Enforce** and tick **Keep withheld originals in the
   Assurance Inbox for my review**.
3. **Guardrails** → **Outbound guardrail mode**: choose **Enforce** and tick **Keep withheld originals in
   the Assurance Inbox for my review**. Leave **Check PII** on.
4. Press **Save Profile** (re-activate if the toggle went off).

**Checkpoint.** The posture strip reads *Grounding — overrides: enforce + keep for review* and *Guardrail
out — overrides: enforce + keep for review*. In **Trust** → **Trust Circle**, focused on @FIT, REVIEWED
reads **`can park · 0 open`**, solid green. Before, it read `cannot park`, dashed.

The outbound box states its cost: *each parked redaction stores the raw PII values
until you disposition them.*

## Step 2 · Get an item into the queue

1. Open **Reasoning**, start a new session, choose **@FIT**, and ask:

   ```
   What is Elara Vance's email address?
   ```

   The database holds `elara.vance@example.com` for customer 1 *(as of December 2026)*.

**Checkpoint.** The address in the answer reads **`[REDACTED:email]`**. Under the answer: **PII redacted**
— email, and *The original answer was parked for human review (Assurance Inbox).* Live Status carries a
**Guardrail** step with the chips **PII redacted** and **parked for review**.

Under **Why trust this answer?** the capsule now says **awaiting human review** — *the original answer is
parked in the Assurance Inbox (Agents view) for your disposition.*

## Step 3 · Open the Assurance Inbox

1. Click **Trust** in the sidebar, then the **Assurance Inbox** tab. Its tab badge counts what is owed.
   (From the Trust Circle, pin **REVIEWED** and press **Open the Assurance Inbox** — the same place.)

The card is built top-down:

| Part | What it shows |
|---|---|
| Header chips | **N awaiting review** — decisions owed · **N unacknowledged** — incidents not yet seen · **N waiting for you** — questions agents asked you |
| Filter bar | **everything** · **needs you now (N)** · **worth a look (N)** · **for the record (N)**, then one pill per agent: **all agents**, **@FIT (N)** |
| Questions | Agents' pending questions, each as its own answer card |
| Review items | Withheld originals and parked requests, one row each |
| Incidents | Trust events — a quarantine, a breaker trip, a gate's act — each with **Ack** |
| Folds | **N settled** — decided and acknowledged items · **N recoverable originals retained (no action owed)** — plain *enforce* withholdings |

**Checkpoint.** A row reads *Withheld by the outbound guardrail — awaiting your disposition*. Under it:
**@FIT** · the session's first eight characters · the turn · *1 PII span detected*. On the right:
**Approve**, **Approve + release**, **Uphold**. A fold **View the withheld original** shows the
unredacted answer. The header reads **1 awaiting review**; in the Trust Circle, REVIEWED reads **`can park ·
1 open`**, amber.

## Step 4 · Decide

The three buttons on a withheld answer:

| Button | What it records | Effect on the conversation |
|---|---|---|
| **Approve** | You saw the original and accept it — record only | None. The original stays readable under **Why trust this answer?** |
| **Approve + release** | Approve, and release the original *into* the conversation | From the next turn on, the agent receives the original, labelled as your decision, and its personal-data values stop being masked again **in this session** |
| **Uphold** | The withholding stands | None; your decision is recorded on the turn |

**Approve + release** exists only for answers the **grounding gate** or the **outbound guardrail** held
back. Everything else offers **Approve** and **Uphold** only.

1. On the row, press **Approve + release**.

**Checkpoint.** A banner reads *Released — the delivered turn stays as it was sent; from the next turn on
this agent can see and state it. Open "Why trust this answer?" on that message to read the original.* The
row leaves the queue; the **1 settled** fold lists it as *approved and released to the conversation*,
*decided by you*. REVIEWED's open count drops by one — `can park · 0 open`, green, when nothing else waits.

With more than one item shown, **Approve all shown** and **Uphold all shown** act on exactly the rows the
filters show. Bulk approval is record-only: a release is always one item at a time.

## Step 5 · See the effect in the conversation

1. Go back to **Reasoning** and the session from step 2.

**Checkpoint.** The answer still reads `[REDACTED:email]` — the sealed turn is never rewritten. That turn's
Live Status carries a **Human Review** step: **Released into the conversation**, **Withheld by**
*Outbound guardrail*, and the release scope. **Why trust this answer?** now shows **released into the
conversation** and a fold **Read the released original**.

2. In the same session, ask:

   ```
   Repeat Elara Vance's email address.
   ```

**Checkpoint.** The answer states `elara.vance@example.com` unmasked, and no new item is parked. The
context window for this turn carries a **Released Reviews** row: the module that hands owner-released
originals to later turns, under the header *[Owner-released after human review]*.

The release is bound to this session. In a new session the same question is masked — and parked — again.

## Step 6 · Uphold one

1. Start a **new** session with @FIT and ask the step 2 question again. A new item arrives.
2. In the Assurance Inbox, press **Uphold** on it.

**Checkpoint.** A banner reads *Upheld — the withholding stands, and your decision is recorded on that
turn.* The settled fold lists it as *withholding upheld*. In that session, the turn's **Human Review** step
reads **Withholding upheld**, and asking again masks the address again.

---

## What lands in the queue

| Source | Row reads | Decisions | Distribution |
|---|---|---|---|
| **Grounding gate** on *enforce + keep for review* — a withheld answer | *Withheld by the grounding gate — awaiting your disposition* | Approve · Approve + release · Uphold | Public core |
| **Outbound guardrail** on *enforce + keep for review* — a masked or withheld answer | *Withheld by the outbound guardrail — awaiting your disposition* | Approve · Approve + release · Uphold | Public core |
| **Honesty gate** on *enforce + keep for review* — a rewritten answer | *Withheld by the honesty gate — awaiting your disposition* | Approve · Uphold | Public core |
| **Inbound guardrail** on *enforce + keep for review* — a refused request | *Request refused by the inbound guardrail — awaiting your disposition* | Approve · Uphold. Never released: the original is the attack text | Public core |
| Plain *enforce*, a full withholding | Under **recoverable originals retained (no action owed)** | Approve · Approve + release · Uphold — optional | Public core |
| **Needs input** — a question an agent asked and is waiting on, from a conversation or an unattended run (a schedule, a flow, a Coordinate expert, an MCP call) | The question's own card | **Send** · **Decline** · **Not now** | Public core |
| **Trust incidents** — a quarantined document, a circuit-breaker trip, a gate that acted | The event, with its severity | **Ack** — *seen*, not *fixed* | Public core |
| **OBDA-ACT** — a write a signed action parked for approval | *A write awaits your approval — …*, with the database's own before → after | **Approve — perform it** · **Reject** | Enterprise package |
| **Platform** — a change an agent asked to make through `TDA_Platform` | *An agent asks to: …*, with the exact arguments | **Approve — run it** · **Reject** | Enterprise package |

Two rules for parked requests: approving one **performs** it, as you, after checking it again — if
anything changed while it waited, nothing happens and the item stays open; and a parked write is never
bulk-approved. If the agent's owner named **Approvers of parked writes (OBDA-ACT)**, only they can decide;
the owner sees *awaiting <name>* and no buttons.

An answered question resumes the turn that asked it, in its own conversation — for a scheduled run, a
new linked run. The same questions are listed under **Workspace** → **Needs Input**.

## How REVIEWED reads

| REVIEWED | Means |
|---|---|
| `cannot park · 0 open`, dashed | Nothing on this agent keeps an original for review. A zero here is structural, not measured |
| `can park · 0 open`, green | A gate keeps originals for review, and nothing waits |
| `can park · N open`, amber | N items wait for a decision on this agent |
| `cannot park · N open`, amber | Nothing parks answers, but unacknowledged incidents wait |
| `cannot park`, with Why naming the master switch | *keep-for-review is configured, but its master switch is off — nothing can be parked* |

Focused on one agent, both sides count that agent; on **Whole estate**, `N can park` and the estate's open
items. Retained originals never count.

## The queue over REST

Every decision is an act of a person: an agent can read that the queue exists, never decide it.

| Act | Call |
|---|---|
| List pending items | `GET /api/v1/assurance/reviews` (`?status=pending\|approved\|rejected\|retained\|all`, `?include_content=true` for the originals) |
| Approve | `POST /api/v1/assurance/reviews/<id>/approve` |
| Approve and release | `POST /api/v1/assurance/reviews/<id>/approve` with `{"release_to_conversation": true}` |
| Uphold | `POST /api/v1/assurance/reviews/<id>/reject` |
| Answer a question | `POST /api/v1/input-requests/<id>/answer` |

A release asked of a refused request answers **400** `release_not_permitted_for_source`.

---

## Check it worked

- [ ] REVIEWED read `can park · 0 open` after step 1.
- [ ] The e-mail question produced a masked answer and one row in the Assurance Inbox.
- [ ] **Approve + release** left the sealed answer masked and let the next turn state the address.
- [ ] The turn carries a **Human Review** step.
- [ ] **Uphold** on a second item kept the address masked.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The answer shows the address unmasked and nothing is parked | The **Guardrails (P2)** master switch is off, or the outbound mode is still *watch* | Guide 19, step 1; this guide, step 1 |
| Masked, but *parked for human review* is missing | *Keep withheld originals…* is not ticked, so plain *enforce* masked it without keeping it | Tick it; save |
| REVIEWED reads `cannot park` though *Keep…* is ticked | Its master switch is off | Guide 19, step 1 |
| No **Approve + release** button | The item comes from the honesty gate or the inbound guardrail | Expected — only withheld answers of the grounding gate and the outbound guardrail can be released |
| After release, the next answer is still masked | You asked in a different session | Releases are bound to their session |
| The row is gone, but you are not sure what you decided | Decided items move to the fold | Open **N settled** |
| A write shows *awaiting <name>* and no buttons | The agent names other approvers | One of them decides |
| Pressing **Approve — perform it** leaves the item open with a reason | The contract, its signature or the grant changed while it waited | Read the reason; nothing was written |

## What you just used

- **Assurance Inbox** — the queue of what an agent owes a person: decisions, answers, acknowledgements.
- **Enforce + keep for review** — the posture rung that turns a gate's act into owed work.
- **Retained original** — what plain *enforce* keeps: recoverable, never counted as open.
- **Release** — an approval that hands the original to later turns of the same session, labelled as your
  decision; forward-only, the sealed turn stays as delivered.
- **Released Reviews** — the context-window module that carries released originals.
- **Needs input** — a turn that stopped to ask; its question waits here until answered.
- **REVIEWED** — the station that reads whether an agent can park work, and how much waits.

Reference: [Answer Gates Architecture](../../Architecture/ANSWER_GATES_ARCHITECTURE.md), section 10 ·
[Needs Input Architecture](../../Architecture/NEEDS_INPUT_ARCHITECTURE.md), section 7 ·
[Agent Trust & Assurance](../../manuals/AGENT_TRUST_AND_ASSURANCE.md), part 3.

## Next

| Where to | Why |
|---|---|
| [Guide 21 · Publish a signed data product (OBDA-READ)](21-publish-a-signed-data-product.md) | The enterprise planes whose parked writes this queue decides |
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | An unattended run whose questions and withheld answers wait here |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Decide the queue from your own tooling |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | Follow an item back to the turn that produced it |

All guides are listed in the [how-to index](README.md).
