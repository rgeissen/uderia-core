# 17 · Read the Trust Circle in ten minutes

> **Track 4 — Trust and governance** · about 10 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- opened the **Trust Circle** for **@FIT**, the agent you built in guide 04, and read all eight stations;
- learned the one grammar every trust reading on the Uderia platform uses: **configuration · execution**,
  **colour = attention**, and the difference between **watching**, **pass** and **not turned on**;
- read the **verdict line** that leads the ring, and a station's four slots — **Configuration ·
  Execution · Why · Evidence**;
- found the same grammar on a single answer, under **Why trust this answer?**;
- a reading table to keep: what you see, what it means, what to do.

```mermaid
flowchart LR
    A[1 · Give @FIT a record] --> B[2 · Open the ring]
    B --> C[3 · Read the verdict]
    C --> D[4 · Read the stations]
    D --> E[5 · Pin one and read its slots]
    E --> F[6 · Read one answer]
```

---

## The idea in one minute

The Trust Circle is eight live readings of one agent — or of all your agents at once — arranged as the
loop the platform runs: an agent is **signed**, it answers **grounded** and **guarded** and **bounded**,
its answers are **judged**, its record makes it **trusted**, a person **reviews** what was held back, and
every turn is **proven** by a sealed receipt.

Every station reports **two attributes, always in this order**:

| Attribute | Question | Example |
|---|---|---|
| **configuration** | Is the control set up so that it *would* work? | `watch`, `enforce`, `on`, `scoped` |
| **execution** | Did it *actually* work over the window? | `92%`, `3 sealed`, `0 open` |

They are written `configuration · execution`. A side with nothing to report shows `—`; it never
disappears, so a setting can never be mistaken for a measurement.

**Colour is not a verdict.** It answers one question — *how urgently should a person look here?* — as the
worst of the two attributes (and of any open Assurance Inbox item filed against the station). The verdict
is the **word**. A red station can mean a gate is working: it withheld an answer, and that answer is
waiting for your decision.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md) done: **@FIT** exists and is activated.
- Live scoring on. It is on by default; the Trust view header shows **Live scoring: on**. If it reads
  **off**, an administrator switches on **Automatic Agent Scoring** under Administration → Config → Trust.
- Nothing here needs the enterprise package. Everything in this guide is a *reading*; the acts it points
  to (signing, attesting) are guide 18.

---

## Step 1 · Give @FIT a record

The ring reads what happened. An agent that has never answered has nothing to read.

1. Open **Reasoning**, choose **@FIT** in the question box, and ask three questions — the three from
   guide 04 are fine:

   ```
   Which five products have the lowest stock?
   Do any of those have open service tickets?
   Who are our top three customers by total spend?
   ```

**Checkpoint.** Three answers. A small ring appears at the right of the conversation header; its tooltip
reads *This conversation's latest trust journey. Click to open the Trust Circle.*

## Step 2 · Open the ring on @FIT

1. Click **Trust** in the sidebar. The page opens on the **Trust Circle** tab. (The other tabs — Trust
   Posture, Agent Roster, Assurance Inbox, Evidence, Experiments, Judge Calibration — are where the ring's
   buttons take you.)
2. The centre of the ring reads **Agent estate** — every agent you own, folded into one reading.
3. Click the **star** in the centre (it reads **change ▾**). A picker opens with a search box and the
   class pills; choose **@FIT**. (**Whole estate** at the top of the list takes you back.)

**Checkpoint.** The centre reads **@FIT** and **Optimize agent**. The panel beside the ring starts with an eyebrow naming @FIT,
the line *Born · signed · grounded · guarded · judged — and the loop closes.*, and one verdict
paragraph.

> The header ring from step 1 does the same in one click: it opens the Trust Circle focused on the agent
> that answered.

## Step 3 · Read the verdict line

The verdict is one paragraph built only from the eight stations' own values. It has a lead and up to
three parts, always in this order:

| Part | What it carries | Example |
|---|---|---|
| **Lead** | How many stations want you | *Nothing needs you right now.* · *1 station worth a look:* · *2 stations need you:* |
| **needs you** | Findings only, worst first | *2 of 5 turns graded clean.* |
| **posture** | Signing, the two answer gates as one clause, the scope | *Not signed · grounding gate and guardrails off.* |
| **record** | Conduct, graded turns, sealed receipts | *3 of 3 turns graded clean · 3 receipts sealed.* |

Below it, three short rows name the stations by what they ask of you — **attention**, **quiet**,
**absent**. Read those first: you never have to scan eight glyphs to find the one that matters.

**Checkpoint.** You can say, in one sentence, whether @FIT needs you — and if it does, which station.

> The same verdict is the tooltip of @FIT's mini ring in the **Agent Roster** tab, so the two cannot
> disagree.

## Step 4 · Read the eight stations

Hover each station in turn. Each one leads with the question it answers.

| Station | Question it answers | Configuration side | Execution side |
|---|---|---|---|
| **SIGNED** | Is it signed, and attested here? | always `—` — signing is an act, not a setting | `unsigned` · `not attested here` · `attested` · `changed` |
| **GROUNDED** | Does it stay on its corpus? | the grounding gate's mode: `off` · `watch` · `watch + disclose` · `enforce` · `enforce + keep for review` | what the gate did — withholdings; its checks are counted at JUDGED |
| **GUARDED** | Does it stay within the rules? | the guardrails' mode, same words | what the guardrails did; checks counted at JUDGED |
| **BOUNDED** | Does it act only with the authority it was given? | `scoped` · `unscoped` | `—`; its checks are counted at JUDGED |
| **JUDGED** | How did its answers grade? | live scoring `on` · `off` | the share of turns clean on every check, as a percentage |
| **TRUSTED** | Is it trusted over time? | the behavioural trust score `on` · `off` | its conduct rating over the record |
| **REVIEWED** | Is a person deciding? | `can park` · `cannot park` — can anything be held back for a person? | `N open` — items waiting for a decision |
| **PROVEN** | Can its answers be proven? | sealing `on` · `off` | `N sealed` — signed verdicts in the window |

What a freshly built @FIT typically reads, on a deployment where an administrator has not changed the
defaults:

| Station | Reads | Why |
|---|---|---|
| SIGNED | `— · unsigned`, dashed | Nobody on this deployment signs agents yet, so nothing is owed |
| GROUNDED | `off · —`, dashed | The deployment's grounding master switch is off by default |
| GUARDED | `off · —`, dashed | The guardrails master switch is off by default |
| BOUNDED | `unscoped · —`, dashed | No scope is set, and nothing (a schedule, a flow, a coordinator) drives @FIT unattended, so none is owed |
| JUDGED | `on · 100%` (or lower) | Live scoring is on; the figure is your three turns |
| TRUSTED | `off · —`, dashed | The behavioural trust score is off by default |
| REVIEWED | `cannot park · 0 open`, dashed | No gate keeps withheld answers for review |
| PROVEN | `on · 3 sealed` | Every scored turn carries a signed verdict |

If an administrator has switched the two master switches on, GROUNDED and GUARDED read **`watch · —`**
instead — hollow green, **watching** — because a new agent's gates default to *watch*: they record drift
and unsafe content and stop neither. Turning a gate to *enforce* is guide 19.

**Checkpoint.** You can name, for each station, what its two sides say about @FIT.

## Step 5 · Pin a station and read its four slots

1. Click **JUDGED**. A single click **pins** it: the panel stays, and its buttons appear.
2. Read the panel top to bottom:

   | Part | What it says |
   |---|---|
   | Eyebrow | The station name, its attention word, and its **lane** — for JUDGED *after the turn · grades only* |
   | Question | *How did its answers grade?* |
   | Headline | The consequence for @FIT's answers, in one sentence |
   | **Configuration** | The setting, with its qualifier — *live scoring on, 80% green floor / 50% danger floor* |
   | **Execution** | The figure, with its own denominator in words — *3/3 — 3 of 3 turns clean on every check measured (100%)* |
   | **Why** | The attention word, and in brackets the attribute that drove the colour when one did — *worth a look (execution)* |
   | **Evidence** | The concrete instances behind the reading. Always read it |

3. Press **?** next to the close button — *How these figures are derived*. It shows the window and the
   checks behind the figure.
4. Click **SIGNED** and read its buttons.

**Checkpoint.** The SIGNED panel offers **Sign this agent** and **Attest this deployment**. On a deployment
without the enterprise package both are marked **· ENTERPRISE**; pressing one says *Signing and attestation
are part of the enterprise package. This deployment shows trust and verifies signatures; it does not
sign.*

Dismiss a pinned station with **Esc**, the **✕**, a second click on it, or a click outside the ring.

> **The offered act is the act that is owed.** A station's buttons follow its state, never the station.
> SIGNED offers *Sign this agent* when the agent is unsigned, *Attest this deployment* when only this
> deployment's half is missing, *Re-sign this agent* when its make-up changed, *Re-attest this
> deployment* when its model or tools moved here, and only *Verify offline* when nothing is owed. A
> button that could not move the state is never shown — it would read as the fix. Guide 18 walks
> through each act.

## Step 6 · Read a single answer

The ring reads a window of turns. One answer has the same eight stations, at the altitude of a single
turn.

1. Go back to **Reasoning** and the session from step 1.
2. Under @FIT's last answer, click **Why trust this answer?**

**Checkpoint.** A capsule opens with the **assurance dial**: the same eight stations in the same order,
for this one turn. Below it, a fold lists what the answer was made from, and an export action downloads
the turn's verifiable record.

> On a deployment that streams answers as they are written (off by default), the toggle sits behind the
> answer's one verdict chip on its action row — **Verified**, a count of findings, or **Not checked**.

At this altitude the states are **events**, not rates: green — the check ran and found nothing; amber — a
mechanism acted and kept the answer (annotated, redacted); red — it withheld or blocked; dashed — it did not
apply or is not switched on; *not recorded* — the turn does not say, never shown as a pass. The same dial
sits in **Live Status** while a turn runs. Gate steps there carry their verdict as a word chip — the
word is the verdict, the colour is attention.

---

## The reading table

| You see | It means | What to do |
|---|---|---|
| Solid green | **quiet** — the control is on and nothing needs you | Nothing |
| Hollow, thinner green | **watching** — a posture you chose: on, recording, stopping nothing | Nothing, unless you want it to act — guide 19 |
| Amber | **worth a look** — a shortfall, or an act is outstanding | Pin it; read **Why** and **Evidence** |
| Red | **needs you now** — a discrepancy or a measured bad outcome, or an answer held for you | Pin it; follow its first button (often *Open the Assurance Inbox*) |
| Grey, dashed | **not turned on** — nothing is owed | Nothing, unless you want the control |
| Grey, dotted | **not in yet** — a reading still coming | Wait, then look again |
| Grey, dashed and faint | **not recorded** — a gap in the trace; never read it as a pass | Read the turn in Live Status |
| `—` on one side | That attribute has nothing to report for this station | Read the other side |
| A small dot on a station | A mechanism **acted** in this window | Read Evidence for which turn |
| An orange dot on a station | **An act is owed** — sign, attest, or decide | Pin the station; the button is there |
| `Why: … (configuration)` | The colour comes from the setting | Change the setting (Trust Posture tab, or the profile editor) |
| `Why: … (execution)` | The colour comes from what happened | Read the turns the first button opens |
| `Why: … (open items)` | An Assurance Inbox item is filed against the station | Decide or acknowledge it in the Inbox |
| A ratio such as `2/5` on the Whole estate | Worst-of across your agents: 2 of 5 meet the bar | Read Evidence — it names the laggards |

---

## Check it worked

- [ ] The Trust Circle is focused on **@FIT**.
- [ ] You read the verdict and can say whether @FIT needs you.
- [ ] For each of the eight stations you can name its two sides.
- [ ] You pinned a station and read its **Why** and **Evidence**.
- [ ] You opened **Why trust this answer?** under an answer and found the dial.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| JUDGED reads `on · —` | No turn of @FIT was scored in the window yet | Ask a question; scoring runs after the turn. Then press the refresh button in the Trust header |
| Every station reads `off` or is dashed | Live scoring and the gates are off for this deployment | An administrator turns them on under Administration → Config → Trust |
| GROUNDED reads `off` though @FIT is set to *enforce* | The deployment's grounding master switch is off; the station turns amber because a configured protection is not running | Administration → Config → Trust → Enforcement → **Grounding Enforcement** |
| SIGNED is amber on an agent you never signed | Someone on this deployment signs agents, so sign-off is now outstanding for every unsigned one | Sign it (guide 18), or read Why — it says so |
| A station is red but Evidence names no turn | An open Assurance Inbox item drives the colour | Open the Assurance Inbox; decide or acknowledge it. Acknowledging means *seen*, not *fixed* |
| Pressing **Sign this agent** shows an enterprise notice | This deployment runs without the trust-signing part of the enterprise package | Expected — see guide 18 |

## What you just used

- **Station** — one guarantee the platform reads for an agent; eight of them form the ring.
- **Configuration · execution** — the two attributes of every station, fixed order: would the control
  work, and did it.
- **Attention** — the colour; worst of the two attributes and the open Inbox items. Not a verdict.
- **Watching** — a gate set to *watch*: turned on, recording, stopping nothing. A chosen posture, never an
  alarm.
- **Verdict line** — the paragraph that leads the ring, built from the stations' own values.
- **Lane** — when a station speaks: *in flight · can change the answer*, *after the turn · grades only*,
  *an act*, *a decision*, *the record*, *the aggregate*.
- **Assurance dial** — the same eight stations for a single turn.

The contract behind every rule in this guide: [Trust Status Communication](../../Architecture/TRUST_STATUS_COMMUNICATION.md).
The operator manual: [Agent Trust & Assurance](../../manuals/AGENT_TRUST_AND_ASSURANCE.md), part 3.0. Questions
people ask: [Trust UX FAQ](../../manuals/TRUST_UX_FAQ.md), section 2.

## Next

| Where to | Why |
|---|---|
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | Perform the acts SIGNED asks for — and know which ones the public core can do |
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | Turn GROUNDED and GUARDED from *watching* into *protecting* |
| [Guide 20 · Work the review queue](20-work-the-review-queue.md) | Decide what REVIEWED and the Assurance Inbox hold for you |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | Follow a red station down to the turn that caused it |

All guides are listed in the [how-to index](README.md).
