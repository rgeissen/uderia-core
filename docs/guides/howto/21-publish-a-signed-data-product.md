# 21 · Publish a signed data product (OBDA-READ)

> **Track 4 — Trust and governance** · about 35 minutes · after [guide 09](09-ground-an-agent-with-a-knowledge-graph.md) and [guide 18](18-sign-attest-and-activate.md)

By the end of this guide you will have:

- a **data product**, `service_tickets`, defined on the `Fitness DB` knowledge graph: two tables, one
  declared join, one measure you may ask for and one you may not ask for at every grain;
- run its **validation gate** (V1–V7), read the checklist and the **admissible map**, and **signed** it;
- granted **@FIT** that product as its **whole data surface**, so it cannot read `fitness_db` any other way;
- asked @FIT a question, seen it answer through the product, and read the **sealed receipt** under the
  answer;
- changed the product, watched the signature stop applying, and earned it back;
- the deployment-wide **OBDA policy** understood, and where to set it.

```mermaid
flowchart LR
    A[1 · Check the plane] --> B[2 · Sign the graph]
    B --> C[3 · Define the product]
    C --> D[4 · Validate]
    D --> E[5 · Sign]
    E --> F[6 · Grant @FIT]
    F --> G[7 · Ask]
    G --> H[8 · Read the receipt]
    H --> I[9 · Change and re-prove]
```

---

## The idea in one minute

An Optimize agent writes its own SQL. That is flexible, and it is also where a wrong join or a doubled
count comes from. A **data product** takes that freedom away on purpose: a person declares *which* tables
may be read, *which* join connects them and in which direction it is many-to-one, *which* columns are
exposed, and *which* measures exist. The platform then **proves** that every request the declaration
allows compiles to one deterministic, fan-out-safe SQL statement — and only then can the product be signed.

```mermaid
flowchart LR
    Q[Question] --> P[Agent picks product + slice]
    P --> C[Platform compiles the SQL<br/>same request, same SQL]
    C --> X[Agent runs that exact SQL<br/>through its own data tool]
    X --> R[Rows + a sealed receipt]
```

Three rules make it work:

| Rule | What it means for you |
|---|---|
| **The manifest is the contract** | Tables (`entities`), the only joins (`joins`, each with `N:1` or `1:1`), the exposed columns (`attributes`), the measures. A column not listed does not exist for the agent |
| **The signature is earned** | Signing is refused until the gate has run on *this* manifest and found no blocker — and until the graph the product sits on is signed itself |
| **The platform compiles, the agent executes** | `TDA_DataProduct` returns SQL; the agent runs it unedited through its own data tool, so the read still passes every check an ordinary query passes |

OBDA-READ is one of three planes; OBDA-MODEL (extending the model) and OBDA-ACT (signed writes) are not
part of this guide.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server.
- [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md): the **Fitness DB** graph, @FIT's active graph,
  with the **Knowledge Graph** component on for @FIT. A data product is a node on that graph.
- [Guide 18](18-sign-attest-and-activate.md): you know where the licence box is and you sign as an
  **admin** (the default signer tier).

> **This guide needs the enterprise package.** OBDA-READ is the `obda_read` component, and it ships in the
> enterprise package (entitlement group **enterprise-components**). Signing — the graph and the product —
> is the **trust-signing** group. Open the **User Menu** → **Info** and read the **Licence** box as in
> [guide 18, step 4](18-sign-attest-and-activate.md#step-4--check-that-your-deployment-can-sign): you need
> the whole package, or both chips solid.

> **On the public core.** The plane is absent, not switched off: there is no **Products** button on a graph
> card, no **OBDA-READ** row in an agent's components, and `GET /api/v1/obda/planes` answers
> `"read": false`. The product endpoints answer **403** `obda_read_off`. The **Data surface (OBDA-READ)**
> choice in the Agent Authority card is still drawn, but it does nothing without the component. What you
> can still do:
>
> | You can | How |
> |---|---|
> | Read how the plane works | [OBDA-READ architecture](../../Architecture/OBDA_ARCHITECTURE.md) — the manifest rules, V1–V7, the compiler, receipts |
> | Check a manifest and see the SQL it compiles to | The model, the gate and the compiler are in the core: see *Without a server* at the end of step 4 |
> | Get the same discipline without a product | Ground @FIT with a graph ([guide 09](09-ground-an-agent-with-a-knowledge-graph.md)), teach it proven SQL ([guide 07](07-teach-an-optimize-agent-with-planner-repositories.md)), and turn the answer gates on ([guide 19](19-set-answer-gates-and-posture-modes.md)) |
>
> Everything below the steps — what each reading means — is true on every deployment that carries the plane.

---

## Step 1 · Check that the plane is on

1. **Administration** → **Components** → **OBDA-READ**. The card reads **Enabled globally** — the default.
   (An administrator can switch it off for the deployment, or for one user.)
2. **Intelligence** → **Knowledge Graphs**. On the **Fitness DB** card, look for a gold **Products** button
   beside **Govern**.

**Checkpoint.** The **Products** button is on the **Fitness DB** card. It is drawn only where the plane is
available to you.

## Step 2 · Sign the graph first

A signed product may contain only signed ingredients, and its ingredient is the graph. Sign it now, or
step 5 is refused.

1. On the **Fitness DB** card, next to the title, click the faint seal (*Not signed — click to sign off*).
2. The panel says *This ontology is not signed. Sign it off to attest it.* Press **Sign off**.

**Checkpoint.** The status line reads **Signed.** (or *Signed (partial).* when the graph's conformance check
found only minor issues) and the seal on the card turns solid.

> A product never moves the graph's own seal: products are stacked *on* the graph and excluded from its
> hash. Adding, editing or deleting one later leaves the graph signed.

## Step 3 · Define the product

1. On the **Fitness DB** card, press **Products**. The dialog **Data products · Fitness DB** opens with *No
   data products on this ontology yet.*
2. Press **+ New product**. A manifest editor opens with a template.
3. Replace the template with this manifest:

```json
{
  "product": "service_tickets",
  "version": 1,
  "backend": "teradata",
  "description": "Service tickets by product type, brand and status, over fitness_db",
  "entities": [
    {"name": "ServiceTickets", "deployed": "fitness_db.ServiceTickets", "key": ["TicketID"],
     "attributes": [{"name": "Status", "type": "string"}, {"name": "TicketDate", "type": "date"}]},
    {"name": "Products", "deployed": "fitness_db.Products", "key": ["ProductID"],
     "attributes": [{"name": "ProductType", "type": "string"}, {"name": "Brand", "type": "string"}]}
  ],
  "joins": [
    {"from": "ServiceTickets", "to": "Products", "on": [["ProductID", "ProductID"]], "cardinality": "N:1"}
  ],
  "measures": [
    {"name": "ticket_count", "anchor": "ServiceTickets", "expr": "COUNT(*)"},
    {"name": "product_count", "anchor": "Products", "expr": "COUNT(*)"}
  ],
  "filters": {
    "ServiceTickets.Status": ["eq", "in"],
    "Products.ProductType": ["eq", "in"]
  },
  "row_policy": null
}
```

   Read it field by field:

   | Field | Here | Rule |
   |---|---|---|
   | `product` | `service_tickets` | Lowercase letters, digits and `_`, unique on the graph |
   | `entities[].name` | `ServiceTickets`, `Products` | The **entity** names on the graph — the constructor of guide 09 names them after the tables |
   | `entities[].deployed` | `fitness_db.ServiceTickets` | The physical table, frozen here; V1 checks the graph still resolves the entity to it |
   | `entities[].key` | `TicketID`, `ProductID` | The grain — one row per key value. Required |
   | `entities[].attributes` | `Status`, `TicketDate`, `ProductType`, `Brand` | The **allowlist**. `IssueDescription`, `CustomerID`, `Price` are not listed, so no request can reach them |
   | `joins` | tickets → products, `N:1` | `from` is the *many* side. Only declared joins are used; a cardinality is never guessed |
   | `measures` | `ticket_count`, `product_count` | Each counts rows of its `anchor` entity |
   | `filters` | `Status`, `ProductType` | Which attributes a request may filter on, and with which operators |

4. Press **Save & link members**.

**Checkpoint.** A green notice: *Created service_tickets — members linked: ServiceTickets, Products. validate
next — the signature is earned (V1–V6), never a rubber stamp*. A **service_tickets** row appears with
**v1 · teradata** and the chips **unvalidated** and **unsigned**.

A notice in red carries a code instead — for example `unknown_join_entity` or `missing_cardinality` — and
names the closest declared name where there is one. Fix the field and save again.

## Step 4 · Run the validation gate

1. Leave **Verification** at **Structural — declarations trusted (no connection)**. (A **Live — probe
   against …** entry appears for each database connection you own; the demo server is reached through MCP
   only, so you have none for it.)
2. On the **service_tickets** row, press **Validate**.

**Checkpoint.** The notice reads *V1–V6 passed (structural — declarations trusted) — service_tickets is
signable.* The row now carries **validated** and **signable**, and opens to show the checklist:

| Check | Status | What it proved here |
|---|---|---|
| V1 | pass · schema | Both entities resolve on the graph to exactly their `deployed` tables |
| V2 | pass · structural | The join has columns and a cardinality; column existence is not checked without a connection, and the report says so |
| V3 | pass · structural | The join graph is connected and every slice has one path |
| V4 | pass · structural | `COUNT(*)` parses and transpiles |
| V5 | pass · structural | *grain-safety matrix computed: 6 safe, 2 excluded* |
| V6 | pass · structural | *6 battery request(s) compiled twice, byte-identical* |
| V7 | skip · structural | *no live connection — declared cardinalities and keys accepted as declared* |

Below it, **Admissible map — measure × dimension grain safety**:

| | ServiceTickets.Status | ServiceTickets.TicketDate | Products.ProductType | Products.Brand |
|---|---|---|---|---|
| `ticket_count` | safe | safe | safe | safe |
| `product_count` | dashed | dashed | safe | safe |

Hover a dashed cell: *Products→ServiceTickets is 1:N (declared ServiceTickets→Products N:1) — joining it
would multiply the measure's rows*. Counting products per ticket status would count a product once per
ticket — so that request is refused, not computed wrongly.

> **Structural or live.** With a database connection selected, V7 runs every battery query at the target
> and checks, with real rows, that `ProductID` is unique in `Products` and that each declared key is unique.
> A contradiction blocks signing. The mode is part of what is signed, so a reader can tell a
> declaration-trusting signature from an empirically checked one. On the demo database both declarations
> hold (as of December 2026).

**Without a server.** The manifest model, the gate and the compiler are plain Python in the core. With
the manifest above saved as `service_tickets.json`:

```bash
PYTHONPATH=src python - <<'EOF'
import json
from trusted_data_agent.dbdeploy.product_model import parse_manifest
from trusted_data_agent.dbdeploy.product_validation import validate_product
from trusted_data_agent.dbdeploy.product_compiler import compile_request
m = parse_manifest(json.load(open("service_tickets.json")))
r = validate_product(m, resolution={"ServiceTickets": "fitness_db.ServiceTickets",
                                    "Products": "fitness_db.Products"})
print(r.to_dict()["signable"], [c["id"] + ":" + c["status"] for c in r.to_dict()["checks"]])
print(compile_request(m, {"measures": ["ticket_count"], "dimensions": ["Products.ProductType"],
    "filters": [{"attr": "ServiceTickets.Status", "op": "eq", "value": "Open"}],
    "order_by": [{"field": "ticket_count", "dir": "desc"}]}).sql)
EOF
```

It prints `True`, the seven checks, and the SQL that step 7 will run.

## Step 5 · Sign the product

1. Open the row (click **service_tickets**) and read **What signing attests**: the manifest hash, the
   determinism battery hash, and the evidence mode.
2. Press **Sign**.

**Checkpoint.** *Signed — verified deterministic.* followed by a hash. The trust chip on the row reads
**trusted**, and **Sign** is greyed out: there is nothing left to sign.

If signing is refused, the notice names why:

| Notice | Cause |
|---|---|
| *Sign refused (unsigned_ingredient): the product's ontology is …* | The graph is not signed, or changed since — step 2 |
| *Sign refused (unvalidated): …* | The gate has not run for this product — step 4 |
| *Sign refused (stale_report): …* | The manifest changed after the gate ran — validate again |
| *Sign refused (gate_blocked): …* | The gate found blockers — open the checklist |

## Step 6 · Grant @FIT the product as its whole data surface

1. **Anatomy** → **Agent Profiles** → **Optimize** → **Fitness Analyst** → ⋯ → **Edit Profile**.
2. **Capabilities** → **Component Configuration** → the **OBDA-READ** row: switch it on. Leave the intensity
   at **Medium** (*Prefer a signed data product when one covers the question*). The component is off by
   default for every class.
3. **Trust** → **Agent Authority** → **Data surface (OBDA-READ)**:

   | Option | Choose | What it does |
   |---|---|---|
   | **Disable OBDA-READ for this agent** | — | The default. No products shown, `query_product` refuses |
   | **Surface Full — only data product access** | **this one** | The listed products are the agent's *entire* data authority: raw SQL is refused, only signed-and-intact products are served |
   | └ **Advisory mode (observe only)** | leave off | Nothing refused; violations only recorded |
   | **Data products AND regular access paths** | — | Products beside ordinary SQL; the model decides per question. The list is still the grant |

   In the field under the options type `service_tickets`. (An empty list saves as **Disable**.)
4. Switch on **Apply to interactive turns too**. Without it, Agent Authority — and with it the refusal of
   raw SQL — applies only when @FIT runs unattended: scheduled, in a flow, as a Coordinate agent's expert,
   or over MCP. With it, your own chat is confined as well.
5. Press **Save Profile**. If @FIT's activation toggle is off afterwards, press **Test** and switch it on.

**Checkpoint.** The profile saves without a warning, and @FIT is still offered by `@` in **Reasoning**.

> **Which of these are signed.** Switching a component on changes @FIT's signed make-up — if you signed
> @FIT in guide 18, SIGNED now reads **changed** and owes a re-sign. The data surface is Agent Authority:
> it travels with a pack but is not signed. Narrowing it to *Surface Full* is free; widening it again is a
> recorded downgrade when a pack is re-imported.

## Step 7 · Ask through the product

Start a new session in **Reasoning**, choose **@FIT** with `@`, and ask:

```
How many open service tickets are there per product type?
```

Read Live Status from the top:

| You see | What happened |
|---|---|
| **Knowledge Graph Enrichment (surface-only — injected 1 data product contract: service_tickets; schemas withheld, …)** | @FIT was shown the product's contract and *not* the table schemas — a surface-only agent cannot use them |
| **Tool Execution Intent** for `TDA_DataProduct`, `query_product` | @FIT chose the product, the measure `ticket_count`, the dimension `Products.ProductType` and a filter on `ServiceTickets.Status` |
| **Tool Execution Result** | The compiled statement — the platform wrote it, not the model |
| **Tool Execution Intent** for the data tool (`base_readQuery`) | That statement, run unedited |
| **Governed Data Operations** | **Governed (deterministic) · 100% governed** |

**Checkpoint.** The answer lists twelve product types and their open tickets, 35 in total *(as of December
2026)*:

| Product type | Open tickets |
|---|---|
| Stationary Bike | 7 |
| Treadmill | 5 |
| Elliptical | 4 |
| Home Gym | 4 |
| Rower | 3 |
| Weights | 3 |
| Accessory | 2 |
| Air Bike | 2 |
| Bench | 2 |
| Barbell | 1 |
| Elliptical Hybrid | 1 |
| Rack | 1 |

The first four match guide 09, step 5 — reached there with hand-written SQL, here with SQL nobody wrote.

Now ask something the product does not expose:

```
Which customer has the most open service tickets?
```

**Checkpoint.** @FIT says that customers are not part of its data surface, and gives no customer name. If
it tried SQL of its own anyway, Live Status shows the call refused as *surface-only*, and nothing ran. It
must not answer at another grain — by product type, say — without saying so.

## Step 8 · Read the receipt

Under the first answer, open **Why trust this answer?**, then the fold **Made from** below the dial. Its
summary counts what is inside — among it *1 data product*. Under **Drew on**:

| Row | Reads | Meaning |
|---|---|---|
| **Data lane** | *governed — every figure from a governed metric* | No figure in the answer came from SQL the model wrote |
| **Data products** | **service_tickets v1 · trusted · 12 rows** | Which product, which version, its trust state *at the moment it was read*, and how many rows it returned |

Hover the **service_tickets** chip: it lists the **request hash**, the **compiled SQL hash**, the trust at
consumption, and that this receipt is sealed into the turn's Ed25519 provenance chain as an
`obda.consumption` step. Under **To verify**, press **Export evidence** (on a deployment without the
evidence view, **Export receipt**) to save the record; anyone with the deployment's public key can verify
it offline.

**Checkpoint.** The **Data products** row names **service_tickets v1 · trusted · 12 rows**.

> **Same request, same SQL.** The request hash is computed from the slice @FIT asked for. Ask the same
> question tomorrow and, if the model picks the same slice, the hash, the SQL and — on unchanged data — the
> rows are identical. That is what the signature promises.

## Step 9 · Change the product, and earn the signature back

1. Back in **Products** on the **Fitness DB** card, press **Edit** on **service_tickets**, add
   `"Products.Brand": ["eq", "in"]` to `filters`, and press **Save & link members**.

   **Checkpoint.** *Updated service_tickets — … the stored validation report was dropped — the manifest
   changed, so re-validate before signing*. The row reads **unvalidated** and **changed**.

2. Ask @FIT the question from step 7 again.

   **Checkpoint.** @FIT does not answer from the product: the tool result reads *data product
   'service_tickets' is changed — a surface-only agent is served only signed-and-intact … products; ask
   the producer to re-validate + re-sign it*. A changed product is not served, and raw SQL is still refused.

3. Press **Validate**, then **Sign**.

   **Checkpoint.** The row reads **trusted** again, and the step 7 question answers as before.

If you **Validate** a manifest that is byte-identical to what was signed, nothing is signed: the notice
says *Nothing was signed just now — the contract is byte-identical to what was already signed …, so that
existing signature applies again.*

## Step 10 · The deployment-wide policy (administrator)

Steps 6–9 confined one agent by its own authority. An administrator can require it of *every* agent:
**Administration** → **Config** → **Trust** → **Enforcement** → **OBDA policy — contracts only**, row
**OBDA-READ**:

| Choice | Effect |
|---|---|
| **Off — the agent's own data surface decides** | The default. Each agent reads as its Agent Authority allows |
| **Observe — record what enforce would refuse** | Nothing is refused. Every read that *Enforce* would refuse lands in the Assurance Inbox as a policy observation |
| **Enforce — reads only through signed data products** | Every agent reads only through its granted signed products; a hand-written statement is refused at the tool chokepoint. An agent granted no product can read nothing |

The policy applies to every turn, interactive included, and never to people: the graph editors, the
Products dialog and the REST endpoints act under your own authority. Choose **Observe** first, press
**Save Trust Settings**, use the deployment for a while, and read the Assurance Inbox
([guide 20](20-work-the-review-queue.md)) to see which agents would break before you choose **Enforce**.

**Checkpoint.** After **Save Trust Settings**, the OBDA-READ row keeps the choice you made when you reopen
the tab.

---

## The product over REST

The Products dialog is one face of three; the REST API and the Uderia platform's MCP server
(`list_data_products`, `query_data_product`) compile through the same compiler.

```bash
BASE=http://localhost:5050
JWT=$(curl -s -X POST $BASE/api/v1/auth/login -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<your password>"}' | jq -r '.token')
FIT=$(curl -s $BASE/api/v1/profiles -H "Authorization: Bearer $JWT" \
  | jq -r '.profiles[] | select(.tag=="FIT") | .id')

# The catalog of @FIT's graph — the graph id, each product, its trust and whether it is on @FIT's surface
curl -s "$BASE/api/v1/data-products?profile_id=$FIT" -H "Authorization: Bearer $JWT" | jq
KG=$(curl -s "$BASE/api/v1/data-products?profile_id=$FIT" -H "Authorization: Bearer $JWT" | jq -r '.kg_id')

# Compile a request — SQL back, nothing executed
curl -s -X POST $BASE/api/v1/data-products/service_tickets/compile \
  -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
  -d "{\"kg_id\": \"$KG\", \"request\": {\"measures\": [\"ticket_count\"],
       \"dimensions\": [\"Products.ProductType\"],
       \"filters\": [{\"attr\": \"ServiceTickets.Status\", \"op\": \"eq\", \"value\": \"Open\"}],
       \"order_by\": [{\"field\": \"ticket_count\", \"dir\": \"desc\"}]}}" | jq '{sql, request_hash, trust}'
```

Compile twice: the `sql` and `request_hash` are identical. A request outside the product answers **422**
with the code — `grain_conflict` for `product_count` by `ServiceTickets.Status`, `unknown_member` for
`ServiceTickets.IssueDescription` (*the allowlist governs*). `POST …/query` compiles **and** runs the
statement under one of your own database connections; without one it answers **409** and returns the SQL.

| Call | Purpose |
|---|---|
| `GET /api/v1/data-products?kg_id=…` or `?profile_id=…` | The catalog |
| `POST /api/v1/data-products` `{kg_id, manifest}` | Create or update a product (an update drops its validation report) |
| `GET /api/v1/data-products/<name>?kg_id=…` | The manifest, the validation report and the admissible map |
| `POST /api/v1/data-products/<name>/validate` `{kg_id, connection_id?}` | Run the gate; with a connection, V7 probes live |
| `POST /api/v1/data-products/<name>/compile` | SQL for a request |
| `POST /api/v1/data-products/<name>/query` | SQL plus rows, under your own connection, with a provenance stamp |
| `DELETE /api/v1/data-products/<name>?kg_id=…` | Delete — the product's attestation is revoked with it |
| `POST /api/v1/trust/data-product/<kg_id>/<name>/sign-off` | Sign — a person's act, never an agent's |

---

## Check it worked

- [ ] The **Fitness DB** card shows a solid seal, and **Products** lists **service_tickets** as **trusted**.
- [ ] The checklist shows V1–V6 passed and V7 skipped (structural), with two dashed cells in the admissible map.
- [ ] @FIT has OBDA-READ on, **Surface Full** with `service_tickets`, and **Apply to interactive turns too** on.
- [ ] *How many open service tickets are there per product type?* answered with 12 types, Stationary Bike 7 first.
- [ ] Live Status showed **surface-only — injected 1 data product contract** and **Governed (deterministic)**.
- [ ] The answer's **Data products** row read **service_tickets v1 · trusted · 12 rows**.
- [ ] After an edit, @FIT refused the **changed** product; after **Validate** and **Sign** it answered again.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| No **Products** button on the graph card | The plane is not available: no enterprise package, the **enterprise-components** group withheld, or OBDA-READ disabled for the deployment or for you | Read the licence box; **Administration** → **Components** → **OBDA-READ** |
| No faint seal beside the graph title | You are not a signer, or the deployment cannot sign (no **trust-signing**) | Sign as an admin; see guide 18, step 4 |
| Graph sign-off refused: *nonconformant — cannot be signed until HIGH-severity issues are resolved* | The graph's conformance check found a serious issue | **Govern** on the graph card shows the issues; fix them, sign again |
| *… · NOT on the graph: ServiceTickets* after saving | The graph has no entity with that name | Use the entity names on your graph (**Inspect** shows them); the guide-09 constructor names them after the tables |
| V1 fails | The graph resolves the entity to a different table than `deployed` | Correct `deployed`, save, validate |
| *Sign refused (404)* | The deployment carries OBDA-READ but not **trust-signing** | Validation works; signing needs the trust-signing group |
| @FIT answers with its own SQL, no `TDA_DataProduct` call | **Apply to interactive turns too** is off, or the data surface is **Data products AND regular access paths** | Step 6, points 3–4 |
| *'service_tickets' is not on this agent's data surface* | The name in the surface list does not match the product | Type it exactly, lowercase |
| *OBDA-READ is not enabled for this agent …* | The OBDA-READ component is off for @FIT, or the surface list is empty | Step 6, points 2–3 |
| *data product 'service_tickets' is changed …* or *… is unsigned …* | The product is not signed-and-intact | **Validate**, then **Sign** |
| `query_product rejected (grain_conflict)` in the trace | The model asked for a measure at a grain the map excludes | Expected — it should correct from the admissible map in one step, or say the grain is not available |
| The **Data products** row is missing under the answer | The turn did not read through a product | Check Live Status for `TDA_DataProduct`; see the rows above |

## What you just used

- **Data product** — a named, versioned contract on a knowledge graph: entities frozen to tables, declared
  joins with their cardinality, an attribute allowlist, measures, filterable attributes.
- **Validation gate (V1–V7)** — the checks that earn the signature: resolution (V1), join columns (V2), one
  join path per slice (V3), expressions (V4), the grain-safety matrix (V5), the determinism battery compiled
  twice (V6), live probes at the target (V7, only with a connection).
- **Admissible map** — every measure × dimension pair the product allows; a pair that would multiply rows is
  refused, never computed.
- **Earned signature** — signs the manifest *and* its validation report together; refused while the graph is
  unsigned, the report is missing or stale, or the gate found blockers.
- **Data surface** — the products an agent may read (`authorityConfig.dataSurface`): off, **Surface Full**
  (exclusive — raw SQL refused) or beside ordinary SQL.
- **Governed lane** — a read whose SQL the platform compiled; **confined** when every raw attempt was refused.
- **Consumption receipt** — product, version, request hash, SQL hash, row count and trust state, sealed into
  the turn's Ed25519 provenance chain.
- **OBDA policy** — the deployment-wide rule (off · observe · enforce) that writes the same confinement into
  every agent's authority.

Reference: [OBDA-READ architecture](../../Architecture/OBDA_ARCHITECTURE.md) ·
[Agent Authority](../../Architecture/AGENT_AUTHORITY_ARCHITECTURE.md) ·
[Agent Trust & Assurance](../../manuals/AGENT_TRUST_AND_ASSURANCE.md).

## Next

| Where to | Why |
|---|---|
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | A product is a node on the graph, so it travels with @FIT's graph in a pack |
| [Guide 23 · Publish to the marketplace; subscribe or fork](23-publish-to-the-marketplace.md) | Offer @FIT, its graph and its products to other users |
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | The grounding and honesty gates stay on beside a data surface |
| [Guide 20 · Work the review queue](20-work-the-review-queue.md) | Where policy observations land |

All guides are listed in the [how-to index](README.md).
