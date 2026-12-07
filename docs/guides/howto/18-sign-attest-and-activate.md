# 18 · Sign, attest and activate an agent for REST use

> **Track 4 — Trust and governance** · about 20 minutes · after [guide 17](17-read-the-trust-circle.md)

By the end of this guide you will have:

- called **@FIT** through the REST API — and watched the **activation firewall** refuse it while it was
  switched off;
- the four acts of agent trust told apart: **activate**, **sign**, **attest**, **verify** — what each one
  means for a reader, who may perform it, and which ones your deployment carries;
- *with the enterprise package:* **@FIT signed** and **its deployment attested**, so the Trust Circle's
  SIGNED station reads **attested**;
- broken that signature on purpose, read which half moved, and restored it.

```mermaid
flowchart LR
    A[1 · Activate] --> B[2 · Call over REST]
    B --> C[3 · See the firewall]
    C --> D[4 · Check the licence]
    D --> E[5 · Sign]
    E --> F[6 · Attest]
    F --> G[7 · Verify]
    G --> H[8 · Break it]
    H --> I[9 · Re-sign]
```

---

## The idea in one minute

Four acts, four different questions:

| Act | The question it answers for a reader | Who may perform it | Where it lives |
|---|---|---|---|
| **Activate for Consumption** | *May this agent be called by its tag — in the chat and over the REST API?* | The agent's owner; the card's toggle runs the agent's tests first | Public core |
| **Sign** (sign-off) | *Is this the agent that was validated — the same ingredients, the same safety posture, the same capabilities?* | A signer tier — **admin** by default | Enterprise package |
| **Attest this deployment** | *Are the model, the tool catalog and the connectors this agent reaches **here** the ones its owner intends?* | The agent's owner, any tier | Enterprise package |
| **Verify** | *Does the stored signature still match, cryptographically?* | Anyone, for their own agents | Public core |

An agent's signature has **two halves**, because one hash cannot answer both questions:

```mermaid
flowchart TB
    subgraph P[Portable half — signed, travels with a pack]
        P1[Ingredients: knowledge graph, skills, repositories]
        P2[Safety posture: grounding, guardrail and honesty modes]
        P3[Capability: class, enabled tools and prompts, components]
    end
    subgraph D[Deployment half — attested, never travels]
        D1[The model the LLM configuration resolves to]
        D2[The tool and prompt catalog the MCP server offers]
        D3[Connector opt-ins and the file store]
    end
    P --> S{SIGNED station}
    D --> S
```

A subscriber who installs a signed pack runs their own model on their own server, so the portable half
can travel and the deployment half cannot. The SIGNED station reads **attested** only when both halves
are vouched for.

All four acts are **acts of a person**. In the platform's operation catalog they are marked
`human_only` — listed, so an agent can see that they exist, and never callable by one. No agent can
activate itself, sign itself or attest its own deployment.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and its tests pass.
- [Guide 17](17-read-the-trust-circle.md): you can find @FIT in the Trust Circle and pin a station.
- For the REST steps: `curl` and `jq`, and your sign-in from guide 01.
- **@FIT is not your default agent.** The default agent cannot be switched off (step 3 needs that).

> **Which parts you can do.** Part A (activation) works on every deployment. Parts B and C (signing and
> attesting) need the enterprise package with its **trust-signing** entitlement. On the public core,
> read Parts B and C to know what the readings mean — the box *On the public core* says exactly what
> your deployment does instead.

---

## Part A — Activation, and the REST firewall

### Step 1 · Activate @FIT

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **Fitness Analyst** card, look at the toggle under the star. Its tooltip reads **Active for
   Consumption** when it is on, **Click to test and activate** when it is off.
3. If it is off, switch it on. The platform runs the agent's tests first — *Testing and classifying
   profile...* — and keeps the toggle on only if every test passes.

**Checkpoint.** The toggle stays on, and `@` in the question box offers @FIT.

If a test fails, the toggle flips back and a notification reads *Profile tests failed. Cannot activate
profile.* The failing line is shown on the card.

### Step 2 · Call @FIT over the REST API

```bash
BASE=http://localhost:5050

JWT=$(curl -s -X POST $BASE/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<your password>"}' | jq -r '.token')

# @FIT's profile id
FIT=$(curl -s $BASE/api/v1/profiles -H "Authorization: Bearer $JWT" \
  | jq -r '.profiles[] | select(.tag=="FIT") | .id')

# The list the firewall reads
curl -s $BASE/api/v1/profiles/active_for_consumption \
  -H "Authorization: Bearer $JWT" | jq '.profiles'

# A session (on your default agent), then one question to @FIT
SID=$(curl -s -X POST $BASE/api/v1/sessions \
  -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
  -d '{}' | jq -r '.session_id')

TASK=$(curl -s -X POST $BASE/api/v1/sessions/$SID/query \
  -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
  -d "{\"prompt\": \"How many customers are there?\", \"profile_id\": \"$FIT\"}" | jq -r '.task_id')

sleep 20
curl -s $BASE/api/v1/tasks/$TASK -H "Authorization: Bearer $JWT" \
  | jq '{status, answer: .result.final_answer_text}'
```

Send the bare question. `profile_id` alone selects the agent; an `@FIT` typed into the prompt text is
not removed over REST and would change what the agent retrieves.

**Checkpoint.** The activation list contains `{"tag": "FIT", …}`, and the task reads `"status":
"complete"` with an answer of **100** customers *(as of December 2026)*. If the status is still
`"pending"` or `"processing"`, wait and repeat the last command.

### Step 3 · Watch the firewall refuse

1. Back on the **Fitness Analyst** card, switch the toggle **off**. A notification reads *Profile
   deactivated successfully*.
2. Repeat the query:

   ```bash
   curl -s -X POST $BASE/api/v1/sessions/$SID/query \
     -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
     -d "{\"prompt\": \"How many customers are there?\", \"profile_id\": \"$FIT\"}" | jq
   ```

**Checkpoint.** The answer is HTTP **403**, before anything runs:

```json
{
  "code": "profile_not_activated",
  "error": "Profile @FIT is not activated and cannot be used via the API. Activate it in Anatomy → Agent Profiles first — activation requires all of the profile's tests to pass (check its LLM credentials and, for tool-enabled profiles, its MCP server).",
  "profile_id": "<FIT's id>",
  "profile_tag": "FIT"
}
```

3. Switch the toggle **on** again (the tests run again).

The firewall stands at every REST entry point that chooses an agent — creating a session, a query, and
running an MCP prompt — for the default agent and for a `profile_id` override alike. It fails closed: if
the check itself cannot run, the request is refused. The one exception: the sessions a Coordinate agent
opens for its experts are let through, because the coordinator drives its experts itself — the
coordinator still has to be activated.

> **Two things are called "activate".** `POST /api/v1/profiles/<id>/activate` runs the tests and switches
> your *working context* to the agent; it does **not** open the agent to REST use, and its reply says so in
> a `note`. What opens it is the activation list, written by the card's toggle or by
> `POST /api/v1/profiles/set_active_for_consumption` — which **replaces the whole list**. Read
> `GET /api/v1/profiles/active_for_consumption` first and send the list back with your change, or every
> agent you leave out is switched off.

---

## Part B — Sign and attest (enterprise package)

### Step 4 · Check that your deployment can sign

Open the **User Menu** → **Info**. The **Licence** box says what this deployment runs:

| The box reads | Signing |
|---|---|
| **Public core** · *No licence · the public core* | Not carried — see the box below |
| *The whole enterprise package* | Carried |
| *N of 5 groups*, with a chip per group | Carried only if the **trust-signing** chip is solid, not dashed |

You also need to be a **signer** for step 5: an **admin**, unless an administrator has changed the policy.
Step 6 needs only that @FIT is yours.

> **On the public core.** The platform *shows* trust and *verifies* signatures; it does not sign. The
> Trust Circle, the SIGNED station, the shield badges, **Verify** and the `/api/v1/trust/…` reads all
> work. The acts stay visible where they are owed, marked **· ENTERPRISE**; pressing one shows *Signing
> and attestation are part of the enterprise package. This deployment shows trust and verifies
> signatures; it does not sign.* Over REST, every sign-off, attestation and signature withdrawal answers
> **404**.
>
> What that means for a reader:
>
> | Agent | SIGNED reads | Meaning |
> |---|---|---|
> | Built here, like @FIT | `— · unsigned`, dashed: *not turned on* | No agent here carries a signature, so nothing is owed. A change to its make-up cannot be detected by a signature — read its trace instead |
> | Installed from a pack its publisher signed | `— · not attested here`, amber | The publisher's portable signature came with it and still matches; this deployment cannot add its own half |
>
> Once one signed pack is installed, the deployment counts as practising signing, and agents built here
> read `unsigned` in **amber** — sign-off outstanding — although the public core cannot perform it.
> Activation (Part A) and every reading in guide 17 are unaffected.

### Step 5 · Sign @FIT

1. Open **Trust** → **Trust Circle**, focus **@FIT**, and click **SIGNED** to pin it.
2. Press **Sign this agent**.

The status line reads *Signing — step 1 of 2 (this deployment then attests its own half)…*. Signing works
**bottom-up**: an agent is signable only once every ingredient it contains — its knowledge graph, its
skills, the repositories it reads — is signed, so the flow signs each unsigned ingredient first
(*Signing …* names each one), then *Signing the agent…*. A repository's signature is earned: if its scan
found something, the flow stops and says why, and the pinned panel offers a button to open the
repository.

**Checkpoint.** SIGNED turns **amber** and reads **`— · not attested here`**. The headline: *Signed and
intact, but this deployment has not attested its own half — so the badge cannot go green here.* The
offered act is now **Attest this deployment**.

Two things you may also see:

- **Evidence** says *signed with a caveat* — @FIT's gates only watch, so no gate stops anything. Signing
  never blocks on that; it records it. Guide 19 turns a gate to *enforce*.
- Your **other** unsigned agents turn amber. This deployment now practises signing, so sign-off is
  outstanding for each of them; on the **Whole estate**, SIGNED's Evidence lists them as *sign-off owed*.

### Step 6 · Attest this deployment

1. With SIGNED still pinned, press **Attest this deployment**.

**Checkpoint.** The status line reads *Attested — this instance has recorded its model, tools and
connectors.* SIGNED turns **green** and reads **`— · attested`**; the headline reads *Content-bound and
offline-verifiable — any change to its make-up will show.* The only trust act still offered is **Verify
offline**.

Attest **after** the agent has been activated and used, as @FIT has. The tool catalog is read from the
classification the platform records when an active agent is first used; attesting before that records an
empty catalog, and the first real use then reads as drift.

### Step 7 · Verify

1. Press **Verify offline**.

**Checkpoint.** *Verified — the signature matches what runs, checked without this server.*

The same acts live on the agent itself: in **Anatomy** → **Agent Profiles**, a signed agent's card shows a
shield beside its name. Click it — or open **⋯** → **Edit Profile** and click the shield beside the dialog's
title — and a **Trust · @FIT** dialog lists every ingredient, the **This deployment** row (**Attested** ·
**Drifted** · **Not attested**), and the buttons **Sign off** / **Re-sign**, **Attest deployment** /
**Re-attest deployment**, and **Verify**. Users who are not signers see *Sign-off is admin-only.* instead
of the sign button.

---

## Part C — What breaks a signature, and how to restore it

### Step 8 · Change a signed field

1. **Anatomy** → **Agent Profiles** → @FIT's **⋯** → **Edit Profile**.
2. Under **MCP Tools & Prompts**, switch off one tool you do not need — any `dba_` tool.
3. Press **Save Profile**, and go back to the Trust Circle with SIGNED pinned.

**Checkpoint.** SIGNED turns **red** and reads **`— · changed`**. The headline: *Its make-up changed after
sign-off — the signature no longer matches what runs.* The offered act is **Re-sign this agent**.

Red is right: a signed agent whose make-up moved is a detected discrepancy, not outstanding work.

### Step 9 · Read which half moved, then restore it

`changed` says that something moved, not which half. The panel says which, and offers only the act that
can clear it:

| What moved | SIGNED's Evidence names | The act offered |
|---|---|---|
| The portable half | the change since sign-off | **Re-sign this agent** |
| The deployment half | the drift, e.g. *model changed: <provider>/<model> → <provider>/<model>* | **Re-attest this deployment** |
| Both | both, separately | both, re-sign first |

1. Press the act offered. For step 8 that is **Re-sign this agent**; if the Evidence also names a
   deployment drift, press **Re-attest this deployment** after it.

**Checkpoint.** SIGNED reads **`— · attested`** again, green.

Re-signing cannot clear a deployment drift — the portable signature was never broken there. That is why
the panel never offers *Re-sign* for it.

**What changes which half:**

| You change | Half | Remedy |
|---|---|---|
| The enabled MCP tools or prompts | portable | Re-sign |
| A component switched on or off | portable | Re-sign |
| A grounding, guardrail or honesty mode, or their thresholds | portable | Re-sign |
| The knowledge graph, an active skill, a bound repository — or its content | portable (an ingredient) | Sign the ingredient, then re-sign the agent |
| A coordinator's experts | portable | Re-sign |
| The turn budget, or the knowledge sufficiency bar | portable | Re-sign |
| The LLM configuration, or its fallback | deployment | Re-attest |
| The tools the MCP server offers (seen at the next classification) | deployment | Re-attest |
| A connector opt-in, or the file store | deployment | Re-attest |
| **Agent Authority** (scope, denied tools, autonomy) | neither — not signed | — |
| **Tools in context** (Relevant per turn · All enabled) | neither | — |
| Cache, judge and next-step settings | neither | — |

Agent Authority is deliberately outside the signature: it governs what an agent may do on whose behalf and
legitimately differs per deployment. It is still enforced at every tool call, whether signed or not.

---

## The acts over REST

Every act is a REST call made with **your** token. An agent cannot make them: its catalog lists the
`human_only` acts so it can say what a person owes, and never calls them.

| Act | Call | Distribution |
|---|---|---|
| Read the activation list | `GET /api/v1/profiles/active_for_consumption` | Public core |
| Replace the activation list | `POST /api/v1/profiles/set_active_for_consumption` `{"profile_ids": [...]}` | Public core |
| Read an agent's trust | `GET /api/v1/trust/agent/<profile_id>` → `.trust.state`, `.trust.portable_state`, `.trust.deployment` | Public core |
| Verify a signature | `POST /api/v1/trust/verify` `{"kind": "agent", "artifact_id": "<profile_id>"}` → `verified` | Public core |
| Sign an agent | `POST /api/v1/trust/agent/<profile_id>/sign-off` | Enterprise |
| Attest its deployment | `POST /api/v1/trust/agent/<profile_id>/attest-deployment` | Enterprise |
| Withdraw a signature | `DELETE /api/v1/trust/agent/<profile_id>/signature` | Enterprise (REST only) |

`.trust.state` is one of `unsigned`, `deployment_unattested`, `trusted`, `changed` — the SIGNED station
writes them as *unsigned*, *not attested here*, *attested*, *changed*. The REST sign-off does not sign
ingredients for you: while one is unsigned it answers **409** with `"reason": "unsigned_ingredients"` and
the `blocking` list. The full catalog of operations, with every `human_only` act marked:
[Platform Operations](../../RestAPI/PLATFORM_OPERATIONS.md).

---

## Check it worked

- [ ] @FIT's **Activate for Consumption** toggle is on.
- [ ] A REST query with `profile_id` set to @FIT completed.
- [ ] With the toggle off, the same query answered **403** `profile_not_activated`.
- [ ] *Enterprise:* SIGNED reads **`— · attested`**, green, and **Verify offline** confirms it.
- [ ] *Enterprise:* after a signed change, SIGNED read **changed**, and the act it offered restored it.
- [ ] *Public core:* you can say why SIGNED reads *not turned on* for @FIT, and what a signed pack's agent
      would read here.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The toggle flips back off | A test failed | Press **Test** on the card and fix the failing line (guide 04, *If something goes wrong*) |
| *Cannot deactivate the default profile. Set a different profile as default first.* | @FIT is your default agent | Make another agent the default (the star), then switch @FIT off |
| REST answers 403 `profile_not_activated` for an agent you activated | `set_active_for_consumption` was called with a partial list | Read the list, add the agent back, write the whole list |
| `/profiles/<id>/activate` succeeded, but REST still refuses | That call switches context; it does not open REST use | Use the toggle, or `set_active_for_consumption` |
| Pressing a sign or attest button shows the enterprise notice | This deployment has no trust-signing entitlement | Expected on the public core; see step 4 |
| Sign-off refused: *tier '…' is not permitted to sign off* | You are not a signer | An admin signs; you can still attest your own deployment |
| Sign-off refused: *separation of duties: you cannot sign off your own artifact under the current approval policy* | **Require approval before publishing** is on (Administration → Config, Ontology Governance) | A second person signs, or an administrator changes the policy |
| Signing stops on an ingredient with a finding | The ingredient's signature is earned, and its scan found something | Open the ingredient (the button names it) and resolve or acknowledge the finding |
| SIGNED reads **changed** right after attesting | The agent was attested before its first use, so the tool catalog arrived later | Re-attest this deployment once — the drift line names the tools |
| SIGNED reads **changed** and **Re-sign** did not clear it | The deployment half moved, or both | Read Evidence; press **Re-attest this deployment** |

## What you just used

- **Activation for consumption** — the per-agent switch that lets an agent be called by tag and over
  REST; the card's toggle turns it on only when the agent's tests pass; checked by the **REST activation
  firewall** at every entry point.
- **Portable half** — the agent's ingredients, safety posture and capability, signed by a signer; it
  travels with a pack and is reinstated on install only if the copy still matches.
- **Deployment half** — the resolved model, tool catalog and connector opt-ins on *this* deployment,
  attested by the owner; it never travels.
- **Bottom-up signing** — an agent is signable only when every ingredient is signed.
- **`human_only`** — an operation a person performs; an agent can see it listed and can never call it.
- **trust-signing** — the entitlement group of the enterprise package that carries the acts of signing.
  Without it the platform reads trust and verifies signatures, and does not sign.

Reference: [Agent Trust & Assurance](../../manuals/AGENT_TRUST_AND_ASSURANCE.md), section 3.5 ·
[Trust Membrane Architecture](../../Architecture/TRUST_MEMBRANE_ARCHITECTURE.md), section 3b ·
[REST API](../../RestAPI/restAPI.md).

## Next

| Where to | Why |
|---|---|
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | Sign an agent whose gates protect, not only watch — and see why that is a signed change |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Carry a signed agent to another deployment; its portable signature goes with it |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Build on step 2: sessions, polling, events and access tokens |
| [Guide 29 · Users, tiers and single sign-on](29-users-tiers-and-single-sign-on.md) | Decide who is a signer |

All guides are listed in the [how-to index](README.md).
