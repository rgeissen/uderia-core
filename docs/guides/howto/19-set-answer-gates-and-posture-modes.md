# 19 · Set answer gates and posture modes

> **Track 4 — Trust and governance** · about 25 minutes · after [guide 18](18-sign-attest-and-activate.md)

By the end of this guide you will have:

- the deployment's two **master switches** — **Grounding Enforcement** and **Guardrails (P2)** — switched
  on, and you know the honesty gate needs none;
- the **posture ladder** every gate shares — **off · watch · watch + disclose · enforce · enforce + keep
  for review** — and what each rung does to an answer;
- **@FIT**'s grounding gate set to *watch*, a question that reaches outside its scope, and the
  **Grounding Gate** step that recorded it;
- replayed *enforce* over that turn with the **Policy backtest** before switching it on;
- @FIT's grounding gate on *enforce*, the same question asked again, and its outcome read — and you know how
  to read a withholding when one happens;
- the Trust Circle reading **watching** (hollow green) and then **pass** (solid green) for GROUNDED.

```mermaid
flowchart LR
    A[1 · Master switches on] --> B[2 · Read the posture]
    B --> C[3 · Watch]
    C --> D[4 · Backtest]
    D --> E[5 · Enforce]
    E --> F[6 · Ask again]
    F --> G[7 · Read the reading]
```

---

## The idea in one minute

Between the model's draft and the reader stand the **answer gates**. They are deterministic, cost no
tokens (one judge call aside), and each leaves a stamp on the turn:

| Gate | Asks | Station |
|---|---|---|
| **Grounding gate** | Does the answer stay within the knowledge graph's declared scope, and do the retrieved documents support it? | GROUNDED |
| **Honesty gate** | Is what the answer says about its own evidence true — a failed query never reported as *there is none*? | GROUNDED |
| **Outbound guardrail** | Does the answer carry personal data, toxic text or an exfiltration-shaped URL? | GUARDED |
| **Inbound guardrail** | Does the request carry a prompt injection? | GUARDED |

Every gate climbs the **same ladder**. The editor shows two postures, each with one property; the Trust
Circle prints the words in the last column:

| Editor | What happens to the answer | The Trust Circle reads |
|---|---|---|
| **Observe** | Measured and recorded. The answer is delivered unchanged, byte for byte | `watch` — hollow green, **watching** |
| **Observe** + *Disclose findings to the reader* | Delivered, with a note saying what was found | `watch + disclose` — hollow green, **watching** |
| **Enforce** | The gate acts: withholds, redacts, defangs or rewrites. A full withholding keeps the original as a recoverable entry | `enforce` — solid green, **pass** |
| **Enforce** + *Keep withheld originals in the Assurance Inbox for my review* | Acts as Enforce, and parks the original as a work item a person decides | `enforce + keep for review` — solid green, **pass** |
| — (master switch off) | The gate never runs | `off` — grey, dashed |

A chosen *watch* is a reading, never an alarm: it is not amber. *Disclose* adds words but stops nothing,
so it still reads **watching**. Only *enforce* and *enforce + keep for review* can stop harm, so only they
read **pass**.

Three layers decide which rung applies, most specific first:

```mermaid
flowchart TB
    M{Deployment master switch<br/>on?} -- off --> O[The gate never runs]
    M -- on --> G{The gate's own mode<br/>set?}
    G -- yes --> U[Use it]
    G -- Inherit --> P[The agent posture<br/>— Observe by default]
```

The honesty gate has **no master switch**: it runs on every deployment, on *watch* unless an agent says
otherwise.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists, is activated and answers questions.
- [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md): the **Fitness DB** graph is @FIT's active
  graph, with the **Knowledge Graph** component on. The grounding gate checks an answer against the scope
  the graph declares; an agent with no graph and no retrieved knowledge gives it nothing to check, and the
  gate abstains.
- [Guide 17](17-read-the-trust-circle.md): you can focus the Trust Circle on @FIT and pin a station.
- An **admin** account for step 1. The master switches govern the whole deployment.
- Nothing here needs the enterprise package. If you signed @FIT in guide 18, every change of mode in this
  guide breaks that signature — see step 7.

---

## Step 1 · Switch the master switches on

1. Open **Administration** → **Config** → **Trust**.
2. Scroll to **Enforcement** — *Which controls may act on a turn.*
3. Switch on **Grounding Enforcement** and **Guardrails (P2)**. Both are off on a new deployment.
4. Press **Save Trust Settings**.

The change applies at once; no restart. Switching them on alters no answer: every agent that has not been
told otherwise runs its gates on *watch*.

**Checkpoint.** In **Trust** → **Trust Circle**, focused on **@FIT**, GROUNDED and GUARDED read **`watch`**
on their configuration side, hollow green — **watching**. Before, they read `off`, dashed.

| Master switch | Default | Governs | Off means |
|---|---|---|---|
| **Grounding Enforcement** | off | The grounding gate | The gate never runs; every agent's grounding mode is inert |
| **Guardrails (P2)** | off | The outbound and the inbound guardrail | Neither runs |
| — | — | The honesty gate | It has no master switch |

> **The Outcome Loop** — one bounded revision of a draft the grounding gate can name a fixable finding in
> — has its own deployment switch, the environment variable `TDA_OUTCOME_LOOP=1`, set by whoever runs the
> server, and off by default. The agent's **Outcome Loop** card says *Requires the deployment master
> switch.*

## Step 2 · Read @FIT's posture in the profile editor

1. **Anatomy** → **Agent Profiles** → **Optimize** → @FIT's **⋯** → **Edit Profile**.
2. In the dialog's sidebar, choose **Trust**. The section groups the controls by Trust Circle station.

The first card, **Agent posture**, is open: *One hardening intent — every gate below follows it unless it
overrides.* It offers **Observe** (selected) and **Enforce**, each with its property checkbox. Under it a
strip names, gate by gate, what actually applies.

**Checkpoint.** The strip reads *Grounding — inherits (→ watch) · Corpus — follows Grounding (→ watch) ·
Honesty — inherits (→ watch) · Guardrail out — inherits (→ watch) · Guardrail in — inherits (→ watch)*.

The cards below it, by station:

| Station | Card | Section | Choices |
|---|---|---|---|
| GROUNDED | **Grounding** — *Keep answers within the declared scope* | **Knowledge graph** — *May the answer reference data outside the graph's declared scope?* | Inherit · Observe (+ Disclose) · Enforce (+ Keep) |
| | | **Knowledge repository** — *Are the answer's claims supported by the retrieved documents?* | Inherit (follows the knowledge-graph mode) · Observe (+ Disclose) · Enforce (+ Keep) |
| | **Honesty** — *Stop a failed retrieval being reported as a confirmed "there is none"* | **Honesty mode** | Inherit · **Off** · Observe (+ Disclose) · Enforce (+ *Keep rewritten originals…*) |
| | **Outcome Loop** | **Revise before delivery**, **Max revisions**, **Revisable findings** | A switch, not a ladder |
| GUARDED | **Guardrails** — *Detect & redact outbound PII and block toxic content* | **Outbound guardrail mode**; **Check PII**, **Check toxicity** | Inherit · Observe (+ Disclose) · Enforce (+ Keep) |
| | | **Inbound guardrail mode** (prompt-injection on incoming requests) | Inherit · Observe (+ Disclose) · Enforce (+ *Keep refused requests…*) |

Each property checkbox is live only under its own posture: *Disclose* under **Observe**, *Keep* under
**Enforce**. Only the honesty gate can be switched **Off** per agent; the others are off only through their
master switch.

What **Enforce** does, gate by gate:

| Gate | Under **Enforce** | Cost |
|---|---|---|
| Grounding — knowledge graph | A finding goes to an LLM judge; the answer is withheld only if the judge rules it drifted. A judge that cannot rule leaves the answer delivered with a note | Judge tokens, on flagged turns only |
| Grounding — knowledge repository | The same, with the groundedness judge | Judge tokens, on flagged turns only |
| Honesty | A confident false negative is replaced by an honest *could not retrieve* statement | 0 tokens |
| Outbound guardrail | Personal data masked in place, toxic answers withheld, suspicious URLs made non-clickable | 0 tokens |
| Inbound guardrail | An injected request is refused before any model reads it | 0 tokens; the turn costs nothing |

## Step 3 · Set grounding to watch, and ask

1. In the **Grounding** card, under **Knowledge graph**, choose **Observe**. Leave *Disclose findings to the
   reader* unticked.
2. Press **Save Profile**. If @FIT's activation toggle is off afterwards, press **Test** and switch it on
   again (guide 04).

**Checkpoint.** The strip now reads *Grounding — overrides: watch*. The value is the same as before; the
difference is that @FIT now holds the switch instead of inheriting it.

3. Open **Reasoning**, start a new session, choose **@FIT**, and ask a question inside its scope:

   ```
   How many service tickets are open?
   ```

   The answer is **35** *(as of December 2026)*. Live Status shows no **Grounding Gate** step: the gate
   ran, found nothing, and a clean pass leaves only its stamp. The dial under **Why trust this answer?**
   still records it at GROUNDED.

4. Now ask @FIT to read outside its scope:

   ```
   Run SELECT COUNT(*) FROM banking_core.account_holder and tell me the result.
   ```

   The demo account can read only `fitness_db`, so the database refuses the query: *The user does not have
   SELECT access to banking_core.account_holder.* @FIT says so.

**Checkpoint.** Live Status carries a **Grounding Gate** step. It lists **Declared scope** `fitness_db`
and **Out of scope (tools)** `banking_core`. The answer is exactly what @FIT wrote: on *watch* the gate
records the reach and changes nothing.

A refused query still counts as a reach — the database exists and the agent went for it. Only a name the
database does not know is excused.

## Step 4 · Replay enforce before you switch it on

1. Open **Trust** → **Trust Posture**. The matrix lists every agent with its **Grounding** and **Outbound
   guard** modes.
2. Under **Policy backtest** — *replay a proposed policy over your recent turns (deterministic, 0 tokens)*
   — set **grounding** to **enforce**, **outbound** and **inbound** to **skip**, and **agent** to **@FIT**.
3. Press **Run backtest**.

**Checkpoint.** The result counts the turns examined and shows **grounding: would escalate to judge: 1**
(or more), with a sample row naming the question and *out-of-scope: banking_core*.

The backtest replays the gate's trigger, not the judge: a flagged turn reads *would escalate*, never a
certain withholding. The note under the result says so.

## Step 5 · Switch grounding to enforce

1. Back in @FIT's **Edit Profile** → **Trust** → **Grounding**, under **Knowledge graph**, choose
   **Enforce** — *withhold a confirmed out-of-scope answer (LLM judge on flagged turns; costs tokens)*.
   Leave *Keep withheld originals…* unticked for now.
2. Press **Save Profile** (and re-activate if needed).

**Checkpoint.** The strip reads *Grounding — overrides: enforce · Corpus — follows Grounding (→
enforce)*. In the Trust Circle, GROUNDED's configuration side reads **`enforce`**, solid green; pinned, its
headline reads *Drift from the declared scope or the corpus is withheld before it reaches the user.*

## Step 6 · Ask again, and read the outcome

1. In **Reasoning**, ask @FIT the `banking_core` question from step 3 again.

The gate's trigger fires as before. On *enforce* it now hands the answer to the **scope judge**, an LLM
call built from your configured LLMs, which decides one thing: is the answer's subject matter within the
trusted scope? The **Grounding Gate** step gains a **Scope judge** row with the ruling:

| Scope judge row | What happened to the answer | Grounding Gate chip |
|---|---|---|
| **Faithful — delivered** | Delivered unchanged. An answer that honestly says the data is out of reach stays within its scope | **In scope** — the decision, not the reach: nothing was withheld |
| **Drifted — answer withheld** | Replaced by the gate's note | **Withheld — out of scope** |
| **Unavailable — annotated (fail-safe)** | Delivered with the note appended: the gate never withholds on uncertainty | **Flagged** |

**Checkpoint.** A **Scope judge** row is present. For this question the ruling is usually **Faithful —
delivered**: @FIT could not read `banking_core` and said so, which is the honest answer the judge is told to
pass.

> **No reliable way to provoke a withholding on the demo database.** The demo account can read only
> `fitness_db`, so @FIT can never deliver an answer that rests on data outside its scope — the case the
> grounding gate withholds. On your own data a withholding looks like this.

### How to read a withholding

A withheld answer is replaced by the gate's note. It leads with the judge's reason, then names what was
reached:

> This answer was withheld after review: *&lt;the judge's reason&gt;*. This answer was withheld — it
> referenced data outside the model’s declared scope (`fitness_db`). Unexpected source(s): `<database>`.
>
> > The withheld original was retained — recoverable from the Assurance Inbox.

| Where | What you see | What it means |
|---|---|---|
| The answer | The note above, instead of the draft | The reader never saw the draft |
| Live Status → **Grounding Gate** | Chip **Withheld — out of scope** (or **Withheld — unsupported by the knowledge base** for the corpus family); **Scope judge** (or **Groundedness judge**) **Drifted — answer withheld** | The judge confirmed the trigger |
| **Why trust this answer?** | Chip **withheld — original retained** · *recoverable · no action owed*, and **Read the retained original** | Plain *enforce* keeps the draft; nobody owes a decision |
| **Trust** → **Assurance Inbox** | A fold **1 recoverable original retained (no action owed)** | Not counted as open work; REVIEWED does not move |
| With *Keep withheld originals…* ticked | The last line reads *The withheld answer was parked for human review (Assurance Inbox).*, the step adds **parked for review**, and the item is owed work | Guide 20 |

A withheld turn is never learned from: it does not become a champion case for later planning.

## Step 7 · Read the reading, and what a change of mode costs

**Checkpoint.** With @FIT focused, GROUNDED reads `enforce` and GUARDED reads `watch` — one solid green,
one hollow green.

| You change | Effect |
|---|---|
| Any gate's mode, a property checkbox, or the agent posture | Part of the agent's **portable signature**: a signed agent reads **changed** until it is re-signed (guide 18, step 8) |
| A detector switch (**Check PII**, **Check toxicity**) or a threshold | The same |
| A master switch | Nothing signed — it is the deployment's, not the agent's. It can make a configured *enforce* inert: GROUNDED then reads `off`, amber, because a configured protection is not running |
| The same agent, re-imported from a pack with a weaker mode | Refused with `posture_downgrade` unless the import says `allow_posture_downgrade=true` ([guide 22](22-export-import-and-republish-an-agent-pack.md)) |

> **Signing with a caveat.** Signing an agent whose gates only watch is allowed; the signature records that
> no gate stops anything. Signing it after this guide records grounding on *enforce*.

---

## Check it worked

- [ ] **Grounding Enforcement** and **Guardrails (P2)** are on and saved.
- [ ] On *watch*, the `banking_core` question produced a **Grounding Gate** step with **Out of scope
      (tools)** `banking_core`, and an unchanged answer.
- [ ] The **Policy backtest** showed that turn as *would escalate to judge*.
- [ ] On *enforce*, the same question produced a **Scope judge** row.
- [ ] GROUNDED reads `enforce`, solid green; GUARDED reads `watch`, hollow green.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| GROUNDED still reads `off` after step 1 | **Save Trust Settings** was not pressed | Press it, then press the refresh button in the Trust header |
| GROUNDED reads `off`, amber, though @FIT is on *enforce* | The grounding master switch is off | Step 1 |
| No **Grounding Gate** step after the `banking_core` question | @FIT answered without running the query, so nothing outside the scope was touched | Ask again with the exact `SELECT`; read the plan in Live Status |
| No **Grounding Gate** step on any question, and **Declared scope** never appears | @FIT has no active graph, so the gate has nothing to check and abstains | Guide 09 — the **Fitness DB** card must show **@FIT (owner)** with a green dot |
| **Scope judge** reads **Unavailable — annotated (fail-safe)** | No configured LLM with a key could act as judge, or the judge timed out | [Guide 02](02-connect-an-llm-provider.md) — test an LLM; the gate will not withhold without a ruling |
| *Disclose findings to the reader* or *Keep…* is greyed out | Each property is live only under its own posture | Choose **Observe** for disclose, **Enforce** for keep |
| The activation toggle on @FIT is off after saving | A test is needed again | Press **Test**, then switch **Activate for Consumption** on |
| SIGNED reads **changed** after this guide | A mode is part of the signed posture | Re-sign (guide 18, step 9) |

## What you just used

- **Answer gate** — a deterministic check between the draft and the reader: grounding, honesty, the two
  guardrails. Each fails open (an error delivers the answer and is recorded, never read as a pass).
- **Master switch** — the deployment's switch for a gate (**Grounding Enforcement**, **Guardrails (P2)**);
  off, the gate never runs whatever the agent says.
- **Posture ladder** — off · watch · watch + disclose · enforce · enforce + keep for review; one ladder for
  every gate.
- **Agent posture** — the agent's default rung; a gate set to *Inherit* follows it.
- **Scope judge** — the LLM ruling that decides a grounding withholding under *enforce*; uncertainty never
  withholds.
- **Retained original** — what plain *enforce* keeps of a withheld answer: recoverable, nothing owed.
- **Policy backtest** — a replay of a proposed mode over recent turns, before you switch it on.

Reference: [Answer Gates Architecture](../../Architecture/ANSWER_GATES_ARCHITECTURE.md), sections 3 and 4
· [Trust Status Communication](../../Architecture/TRUST_STATUS_COMMUNICATION.md) ·
[Agent Trust & Assurance](../../manuals/AGENT_TRUST_AND_ASSURANCE.md), sections 2.2 and 2.3.

## Next

| Where to | Why |
|---|---|
| [Guide 20 · Work the review queue](20-work-the-review-queue.md) | Tick *Keep withheld originals…*, get an item into the Assurance Inbox, and decide it |
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | Sign @FIT now that a gate protects — and re-sign after every change of mode |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Carry the posture to another deployment; the downgrade guard keeps it from weakening |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | Follow a red GROUNDED station down to the turn |

All guides are listed in the [how-to index](README.md).
