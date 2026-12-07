# 23 · Publish to the marketplace; subscribe or fork

> **Track 5 — Sharing** · about 40 minutes · after [guide 22](22-export-import-and-republish-an-agent-pack.md)

By the end of this guide you will have:

- **published** an agent pack to the marketplace of your deployment, choosing who may see it and whether
  others may **subscribe**, **fork**, or both;
- **subscribed** to it as a second user, used the subscribed agent, and seen why it is read-only;
- **rated** it — after, and only after, acquiring it;
- carried a **change** from the publisher to the subscriber without breaking the subscription;
- **forked** it — your own copy that no longer follows the publisher;
- **subscribed to a knowledge graph** that rebuilds itself when its publisher republishes;
- **unpublished** the pack, knowing what that does to each kind of consumer.

```mermaid
flowchart LR
    A[1 · Second user] --> B[2 · Publish]
    B --> C[3 · Subscribe]
    C --> D[4 · Use it]
    D --> E[5 · Rate]
    E --> F[6 · Change and sync]
    F --> G[7 · Fork]
    G --> H[8 · Subscribe to a graph]
    H --> I[9 · Unpublish]
```

---

## The idea in one minute

The marketplace is how users of **one deployment** share what they built — no file changes hands. A
publisher lists an asset; another user acquires it in one of two ways:

| | **Subscribe** | **Fork** |
|---|---|---|
| What you get | A copy that **follows the publisher** | A copy that is **yours** |
| Can you edit it | No — **Edit Profile** is greyed out (*Managed by: … — uninstall the pack(s) to edit*) | Yes, like any agent you built |
| When the publisher changes it | Your copy is re-made in place, ids kept — on **Sync**, or pushed by the publisher | Nothing happens; the fork never changes again |
| When the publisher unpublishes | The subscribed agents are removed, shared repositories become inaccessible | Nothing happens |
| Knowledge repositories | A **reference** to the publisher's repository — no copy | A full copy, embeddings included |
| Best for | Using a team someone else maintains | Starting your own variant |

```mermaid
flowchart TB
    P[Publisher's live agents] -->|Subscribe: read-only copy| S[Subscriber]
    P -.->|Sync / push: re-made in place| S
    P -->|Fork: independent copy| F[Forker]
```

Seven kinds of asset have a tab in **Marketplace**:

| Tab | What it is | Acquire with |
|---|---|---|
| **Planner Repositories** | Proven execution patterns for Optimize agents | Subscribe · Fork |
| **Knowledge Repositories** | Reference documents for Focus agents | Subscribe · Fork |
| **Knowledge Graphs** | Graphs of database topology and business concepts | Subscribe (kept in sync) · Fork |
| **Agent Packs** | Bundles of agents with their repositories, skills and graphs | Subscribe · Fork |
| **Extensions** | Post-processing modules for structured output | Install |
| **Skills** | Pre-processing prompt injections | Install |
| **Components** | Ready-made instances of a component — flows and dashboards — never component code | Subscribe (manual sync) · Fork |

An eighth kind, assurance modules, is reachable over the REST API only and is off by default.

---

## Before you start

- [Guide 22](22-export-import-and-republish-an-agent-pack.md): you can create an agent pack from @FIT.
  Guide 22's last step uninstalled it; you create it again in step 2.
- [Guide 04](04-build-your-first-data-agent.md): **@FIT** on your account (the *publisher*).
- Optional, [guide 09](09-ground-an-agent-with-a-knowledge-graph.md): the **Fitness DB** graph — step 8
  publishes it.

Everything in this guide is in the public core.

> **A subscriber must not already have the pack's tags.** If one of the subscriber's agents already uses a
> tag the pack brings, **Subscribe** is refused with *Tag conflict: this pack's agent tag(s) @… are already
> used by agents in your account* — nothing is changed. If the second account still has the **@FIT** that
> guide 22 installed there, uninstall that pack first (step 1). Forking renames a colliding tag instead.

---

## Step 1 · Prepare a second user

As **admin**:

1. **Administration** → **Users** → **Create User**. Fill in **Username** (`analyst`), **Email**, a
   **Password** of at least 8 characters, **Profile Tier** **User**, and switch on **Mark email as verified
   (admin vouches)**. Press **Save**.
2. In a private browser window, sign in as `analyst`. The account starts from the starter configuration:
   it has the demo server **Uderia demo — read-only (fitness_db)** and keyless LLM configurations. Key one
   as in [guide 01](01-zero-to-first-answer.md).
3. If this account installed **Fitness Desk** in guide 22: **Anatomy** → **Agent Packs** → **Fitness
   Desk** → **Uninstall**.

**Checkpoint.** As `analyst`, **Anatomy** → **Agent Profiles** → **Optimize** shows no **@FIT**, and
**Anatomy** → **LLMs** shows one configuration that passes its test.

## Step 2 · Publish the pack

As **admin**:

1. **Anatomy** → **Agent Packs** → **+ Add Agent Pack**, and create **Fitness Desk** from **@FIT** exactly as
   in [guide 22, step 1](22-export-import-and-republish-an-agent-pack.md#step-1--create-a-pack-from-your-agents).
2. On the **Fitness Desk** card, press **Publish**. The **Publish to Marketplace** dialog opens:

   | Field | Choose | Meaning |
   |---|---|---|
   | **Visibility** | **Public - Anyone can discover and subscribe** | **Targeted - Share with specific users only** shows a user list under **Share with Users**; only those users see the listing |
   | **Acquisition Mode** | **Both — consumers can Subscribe or Fork** | **Subscribe only — shared access to your collections** · **Fork only — consumers get an independent copy**. *Acquisition mode cannot be changed after publishing. Unpublish and republish to change it.* |

3. Press **Publish Agent Pack**.

**Checkpoint.** The notice *Agent pack published to marketplace*. The card now shows **Published
(Public)**, a **Marketplace** button (it reopens the dialog; with **Targeted** it edits the user list) and
**Unpublish**.

> **What publishing stores.** Only the listing — name, description, counts, the tags. The agents stay
> where they are, and every subscriber's copy is built from your **live** agents at the moment they
> subscribe or sync. Only a pack you own can be published: a pack you subscribed to cannot be republished.

To see your own listing in **Marketplace** → **Browse Marketplace** → **Agent Packs**, set **Visibility**
to **All + mine** — **All** hides your own listings.

## Step 3 · Subscribe as the second user

As `analyst`:

1. **Marketplace** → **Browse Marketplace** → **Agent Packs**. Leave **Visibility** at **All** (public
   listings plus those shared with you).
2. On the **Fitness Desk** card — badge **Single**, *by …*, the tag **@FIT**, counts of agents, repositories
   and graphs, and the buttons **Subscribe**, **Fork** and a greyed **Rate** — press **Subscribe**.
3. Answer the dialogs:

   | Dialog | When | Choose |
   |---|---|---|
   | **LLM Configuration** | The account has more than one LLM configuration | The one you keyed, then **Subscribe** |
   | **MCP Server Binding — Fitness Desk** | The pack has agents that call tools | **matched: Uderia demo — read-only (fitness_db)** — the server has the same name on both accounts. **Continue** |

**Checkpoint.** The notice *Subscribed to Fitness Desk*. The card shows **Subscribed**, and its buttons are
now **Sync**, **Unsubscribe** and **Rate**. In **Anatomy** → **Agent Packs** the **Fitness Desk** card
reads **Subscribed** with **Sync** and **Unsubscribe**.

If @FIT has a knowledge graph (guide 09), **Intelligence** → **Knowledge Graphs** now holds a read-only
copy, marked as subscribed via the agent pack; it follows the pack.

## Step 4 · Use the subscribed agent

1. **Anatomy** → **Agent Profiles** → **Optimize**: the **@FIT** card is there, not activated. Press
   **Test**, then switch on **Activate for Consumption** ([guide 22, step 4](22-export-import-and-republish-an-agent-pack.md#step-4--test-and-activate-the-installed-agents)).
2. Open ⋯ on the card. **Edit Profile** is greyed out; its tooltip reads *Managed by: … — uninstall the
   pack(s) to edit*.
3. In **Reasoning**, ask `@FIT` *Which five products have the lowest stock?*

**Checkpoint.** The five products from guide 04 — **Precor EFX 835 Elliptical** (7) first, **Assault
AirRunner** (11) last *(as of December 2026)*. The agent runs on `analyst`'s LLM and MCP server; only
its definition came from the publisher.

## Step 5 · Rate it

The publisher never sees a **Rate** button on their own listing, and a user who has not acquired the
pack sees it greyed out (*Subscribe or fork to rate*).

1. As `analyst`, on the **Fitness Desk** card in **Browse Marketplace**, press **Rate**.
2. In **Rate Agent Pack**, pick a number of stars, optionally write a comment, press **Submit Rating**.

**Checkpoint.** *Rating submitted successfully*, and the card shows the average and the number of ratings.
Rating again replaces your earlier rating — one per user per pack. Over REST, rating a pack you have not
subscribed to or forked answers **403** *You must subscribe to or install this pack before rating it.*

## Step 6 · Carry a change to the subscriber

As **admin**, change @FIT: **Anatomy** → **Agent Profiles** → @FIT → ⋯ → **Edit Profile** → extend the
description with ` Includes service tickets.` → **Save Profile**.

Your change is live at once for **new** subscribers. An **existing** subscriber's copy changes when it is
synced — two ways:

| Who acts | How | What happens |
|---|---|---|
| The subscriber | **Sync** on the pack card (in **Marketplace** or **Anatomy** → **Agent Packs**) | The copy is re-made from your live agents, in place |
| The publisher | `POST /api/v1/agent-packs/<installation_id>/sync-subscribers` (REST only) | Every subscriber is synced now; the answer counts `synced` and `failed` |

As `analyst`, press **Sync** on **Fitness Desk**.

**Checkpoint.** The notice begins *Synced Fitness Desk — 1 agent updated in place* (a pack with a graph
adds what happened to it). The **@FIT** card shows the new description, it is still activated, and its id
is unchanged — so its sessions and its place in your Coordinate agents keep working.

A sync names what moved: agents updated, added or removed, graphs rebuilt, attestations reinstated. If the
publisher's change weakened a trust posture, a separate warning says *Posture changed by the publisher —
…*; a subscription takes the publisher's copy as authoritative.

### Republishing a pack built from a file

Step 6 worked because **Fitness Desk** refers to your live @FIT. A pack you installed from an
`.agentpack` file — the way a build pipeline ships a pack — changes only when you import the new file.
Choose the import strategy by who depends on it ([guide 22](22-export-import-and-republish-an-agent-pack.md#choosing-a-strategy)):

| Strategy | The listing | Subscribers |
|---|---|---|
| `update_in_place` | Kept — same listing id, installation id, agent ids, repository ids | Synced automatically after the import. Their card shows **Update available** until their copy has caught up |
| `replace` | **Deleted** with the old installation | **Broken** — their references point at ids that no longer exist |
| `expand` | Untouched; the new copy installs beside it under renamed tags | Untouched — and not updated |

Preview with `dry_run=true` first; its `would_preserve.marketplace_listing_id` names the listing that
will survive. If you sign the agents after the import, run `sync-subscribers` so subscribers receive the
signature too.

## Step 7 · Fork instead

A subscription cannot be forked on top of — the card offers **Fork** again once you unsubscribe.

1. As `analyst`, press **Unsubscribe** on **Fitness Desk**. **Unsubscribe from Agent Pack** lists what
   goes: **Profiles removed:** @FIT, **Collection access:** shared collections become inaccessible,
   **Sessions:** sessions that used these profiles may be archived. Confirm.

   **Checkpoint.** *Unsubscribed from Fitness Desk*, and @FIT is gone from **Agent Profiles**.

2. Press **Fork**. **Fork Agent Pack** explains: *Forking creates a complete copy of this agent pack
   including all profiles and collections. You'll own the fork and can modify it independently.* Press
   **Fork Agent Pack**, then answer **MCP Server Binding** and **LLM Configuration** as in step 3.

**Checkpoint.** *Successfully forked "Fitness Desk"*. The marketplace card shows **Forked** and offers
**Fork again**. In **Anatomy** → **Agent Packs**, **Fitness Desk** carries **via fork** and the owner's
buttons — **Export**, **Edit**, **Publish**, **Govern**, **Uninstall**. On @FIT, **Edit Profile** works.
Test and activate @FIT before you use it.

A fork takes a tag that already exists on the account and renames it: the notice then ends with
*(tags renamed: @FIT → @FIT2)*. Change the publisher's @FIT again and the fork does not move.

## Step 8 · Subscribe to a knowledge graph

Graphs have their own listings. A subscribed graph is a **read-only local copy** that the platform rebuilds
whenever its publisher republishes.

1. As **admin**: **Marketplace** → **My Assets** → **Knowledge Graphs**. On **Fitness DB**, press
   **Publish**; in **Publish to Marketplace** set **Visibility** to **Public - Anyone can discover and
   install** and press **Publish Knowledge Graph**.

   **Checkpoint.** *Knowledge graph published to marketplace*.

2. As `analyst`: **Browse Marketplace** → **Knowledge Graphs** → **Fitness DB** → **Subscribe**. The dialog
   **Subscribe to Knowledge Graph** says the copy *stay[s] synced — when the publisher republishes, your
   copy auto-updates*, and that **subscribed KGs cannot be edited**. Choose a **Target Profile** — for
   example the starter agent **@OPTIM** — and press **Subscribe**.

   **Checkpoint.** *Subscribed: …* with the number of entities and relationships copied. The card in
   **Intelligence** → **Knowledge Graphs** reads *Subscribed from admin*. In the marketplace the card
   offers **Up to date** (greyed) and **Unsubscribe**.

3. The publisher republishes by publishing the same graph again. The **Manage** button on a published
   graph edits only its sharing, so this is a REST call, run as **admin**:

   ```bash
   BASE=http://localhost:5050
   JWT=$(curl -s -X POST $BASE/api/v1/auth/login -H "Content-Type: application/json" \
     -d '{"username": "admin", "password": "<your password>"}' | jq -r '.token')
   # The graph's id and the agent that owns it
   read OWNER KG < <(curl -s "$BASE/api/v1/knowledge-graph/list" -H "Authorization: Bearer $JWT" \
     | jq -r '.knowledge_graphs[] | select(.kg_name=="Fitness DB") | "\(.profile_id) \(.kg_id)"')
   curl -s -X POST "$BASE/api/v1/knowledge-graph/$OWNER/publish" \
     -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
     -d "{\"kg_id\": \"$KG\", \"visibility\": \"public\", \"name\": \"Fitness DB\"}" | jq
   ```

   **Checkpoint.** The answer reads `"republished": true` and *Knowledge graph republished — subscribers
   will be auto-synced*. The listing keeps its id, so `analyst`'s subscription keeps pointing at it; when
   the graph's content changed, `analyst`'s copy is rebuilt without any action, and a subscriber can always
   press **Sync now** when the card offers it.

A graph that came with a subscribed **pack** is not a graph subscription of its own: it follows the pack,
offers the pack's sync, and has no **Unsubscribe**.

## Step 9 · Unpublish

As **admin**, on the **Fitness Desk** card in **Anatomy** → **Agent Packs**, press **Unpublish** and confirm
*Are you sure you want to unpublish this agent pack from the marketplace?* (The **Unpublish** button in
**Marketplace** → **My Assets** does the same.)

**Checkpoint.** *Agent pack unpublished from marketplace*, and the card shows **Publish** again.

| Consumer | After unpublish |
|---|---|
| Subscribers | Their subscribed agents are removed, their access to the pack's shared repositories is revoked, their pack card disappears |
| Forkers | Nothing changes — a fork is theirs |
| Ratings | Deleted with the listing |
| You | Your agents and the pack stay; publishing again creates a **new** listing with a new id, so former subscribers must subscribe again |

To change a listing's acquisition mode you have to unpublish and publish again — with the same
consequences. To change *content*, sync instead (step 6).

---

## Check it worked

- [ ] **Fitness Desk** reads **Published (Public)** on the publisher's card.
- [ ] As `analyst`, a subscribed @FIT answered the lowest-stock question, and **Edit Profile** was greyed out.
- [ ] **Rate** was greyed out before acquiring and accepted a rating after.
- [ ] After **Sync**, the subscriber's @FIT showed the publisher's new description and kept its id.
- [ ] After **Unsubscribe** and **Fork**, the card read **Forked** and @FIT was editable.
- [ ] A subscribed **Fitness DB** graph read *Subscribed from admin*, and the REST republish answered `"republished": true`.
- [ ] After **Unpublish**, the listing was gone from **Browse Marketplace**.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The second user does not see the listing | It is **Targeted** and they are not on its list, or **Visibility** is set to **Public** | Add them under **Marketplace** on the publisher's card; set **Visibility** to **All** |
| The publisher does not see their own listing | **All** hides your own listings | Choose **All + mine** |
| *Subscribed packs cannot be republished to the marketplace* | You pressed **Publish** on a pack you subscribed to | Fork it, then publish the fork |
| *This pack is already published* | The pack has a listing | Use **Marketplace** on the card, or unpublish first |
| *No LLM configurations available. Please add one in Anatomy → LLMs before subscribing.* | The subscriber has no LLM configuration | Guide 01 |
| *Tag conflict: this pack's agent tag(s) @FIT … are already used by agents in your account* | One of your agents already uses a tag the pack brings | Uninstall, remove or re-tag that agent, then subscribe again — or **Fork** the pack instead |
| *This pack is configured for fork only. Use the Fork option to get your own copy.* | **Acquisition Mode** is **Fork only** | Fork, or ask the publisher to republish with **Both** |
| *Cannot unsubscribe: '@FIT' is your default profile.* | A subscribed agent is the account's default | Make another agent the default, then unsubscribe |
| The subscribed @FIT fails its **Test** | Its LLM configuration has no key on this account, or no MCP server was bound | Key the LLM; unsubscribe and subscribe again, choosing the server |
| *This pack can no longer be subscribed to: the publisher has removed the following profile(s): @FIT.* | The publisher deleted an agent of the pack | The publisher restores it or unpublishes |
| *This pack has been deprecated by its owner and can no longer be forked.* | The publisher deprecated it (**Govern**) | Subscribe instead, if the mode allows |
| *Knowledge graph marketplace has been disabled by the administrator.* | The administrator switched the graph marketplace off | Ask the administrator |
| A subscriber's card shows **Sync failed** | The last sync could not complete; the tooltip names why | Fix the cause (often a missing LLM key or server), press **Sync** |

## What you just used

- **Listing** — the marketplace record of an asset: visibility, acquisition mode, counts, ratings. Publishing
  an agent pack writes only the listing.
- **Visibility** — **Public** (every user of the deployment) or **Targeted** (named users). In the browse
  filter the same choice reads **Shared with me**.
- **Acquisition mode** — **Both**, **Subscribe only** or **Fork only**; fixed for the life of the listing.
- **Subscription** — a read-only copy built from the publisher's live agents, re-made in place on sync, removed
  on unsubscribe or unpublish. Its repositories are references, not copies.
- **Fork** — an independent copy you own; it never changes after it is made.
- **Sync** — re-making a subscribed copy from the publisher's current content, keeping every id.
- **Graph subscription** — a read-only local copy of a published graph, rebuilt when the publisher republishes.
- **Install** — how skills and extensions are acquired: a copy into your account.

Reference: [Marketplace architecture](../../Architecture/MARKETPLACE_ARCHITECTURE.md) ·
[Marketplace README](../../Marketplace/README.md) · [REST API](../../RestAPI/restAPI.md).

## Next

| Where to | Why |
|---|---|
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | A signed pack shows a seal on its marketplace card, and the signature is reinstated on each copy whose content still matches |
| [Guide 21 · Publish a signed data product (OBDA-READ)](21-publish-a-signed-data-product.md) | Products live on the graph, so they travel with a pack or a graph listing |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Automate publishing, syncing and republishing |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | Publish a whole team — the coordinator brings its experts along |

All guides are listed in the [how-to index](README.md).
