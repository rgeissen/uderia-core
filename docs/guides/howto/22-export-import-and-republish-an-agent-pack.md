# 22 · Export, import and republish an agent pack

> **Track 5 — Sharing** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md) (and ideally [Guide 08](08-build-a-coordinate-agent.md) · Build a Coordinate agent from experts)

By the end of this guide you will have:

- an **agent pack** made from your own agents, and its portable **`.agentpack` file**;
- installed that file on **another account** (or another deployment) and made its agents answer there;
- met a **tag conflict** and chosen between **Replace Existing** and **Expand Tags**;
- **republished** a changed pack *in place* — previewed first with a dry run — so the installed copy keeps its ids;
- **uninstalled** a pack, knowing exactly what is deleted and what is kept.

```mermaid
flowchart LR
    A[1 · Create the pack] --> B[2 · Export the file]
    B --> C[3 · Install elsewhere]
    C --> D[4 · Test and activate]
    D --> E[5 · Tag conflict]
    E --> F[6 · Republish in place]
    F --> G[7 · Uninstall]
```

---

## The idea in one minute

An **agent pack** is a bundle of agents (profiles) with what they need to work — the knowledge and
planner repositories they use, their skills, their knowledge graph — written to one `.agentpack`
file (a ZIP with a `manifest.json`). You install that file on another account or deployment, and the
agents appear there with the same tags.

What the file carries is **what the agents are**, never **what this deployment can reach**:

| Travels in the file | Does not travel — must exist on the target |
|---|---|
| Each selected agent: tag, name, description, class, its tool selection, its configuration blocks — knowledge, skills, **components** (`componentConfig`), trust posture | **LLM configurations** and their keys — you choose one on install |
| A Coordinate agent's experts — added automatically, also when nested | **MCP server definitions and credentials** — only the server's **name** travels; on install it is matched to a server of yours by name, or you pick one |
| Knowledge repositories (`knowledgeConfig`) and, for agents that use tools, planner repositories — documents included | Vector store **credentials** — the store's name, type and settings travel; credentials stay empty |
| Your own skills that are **on for every turn** in an agent's skills list | Built-in skills — every deployment has them already |
| The **active knowledge graph** of each agent, with its assignments to other agents in the pack | A knowledge graph you **subscribed** to from the marketplace — skipped, with a warning |
| The attestation of a signed member, matched by content on install | Activation, the default agent, sessions — they belong to the account |

> **The file contains data.** Repository documents and graph contents are inside it. Share it the way you
> would share those documents.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server.
- Optional, [Guide 08](08-build-a-coordinate-agent.md) · Build a Coordinate agent from experts: **@DESK**, a Coordinate agent with the
  experts @FIT and @UDERIA. Pack @DESK instead of @FIT and both experts come along.
- A **second place to install**: either a second account on the same deployment (**Administration** →
  **Users** → **Create User**, then sign in as that user in a private browser window) or another
  deployment. The second account starts from the same starter configuration, so it already has the
  demo server **Uderia demo — read-only (fitness_db)**; give it one LLM configuration with a key, as in
  [guide 01](01-zero-to-first-answer.md).

Everything in this guide works in the public core. Marketplace publishing is the next guide.

---

## Step 1 · Create a pack from your agents

1. Open **Anatomy** → **Agent Packs**.
2. Press **+ Add Agent Pack**. The **Create Agent Pack** dialog opens.
3. Fill it in:

   | Field | Enter |
   |---|---|
   | Pack Name | `Fitness Desk` |
   | Description | `@FIT on fitness_db` |
   | Select Profiles | On the left, a tab for each class you have agents in (**Coordinate**, **Optimize**, **Focus**, **Ideate**), with a count. Open **Optimize** and click **@FIT** — a check mark appears |

4. Read the summary strip under the list. It counts the profiles selected and names every repository
   that will travel. Selecting a Coordinate agent adds its experts and says so: *+2 auto-included
   (@FIT, @UDERIA)* for @DESK.
5. Press **Create**.

**Checkpoint.** A notice reads *Agent pack "Fitness Desk" created (1 profiles, …)* and a **Fitness Desk**
card appears with the buttons **Export**, **Edit**, **Publish**, **Govern** and **Uninstall**.

> **Creating a pack moves nothing.** The pack *refers to* @FIT; @FIT stays where it is. That is why
> uninstalling this pack later keeps your agents (step 7).

## Step 2 · Export the file

On the **Fitness Desk** card, press **Export**.

**Checkpoint.** The notice *Agent pack exported successfully* appears and your browser saves
`Fitness_Desk.agentpack` (the pack name, spaces turned into underscores).

The file is written from the agents **as they are now**. Change @FIT later and press **Export** again to
get the new version — that is how you republish (step 6).

## Step 3 · Install it on the other account

Sign in as the second account (or open the other deployment).

1. **Anatomy** → **Agent Packs** → **Install**, and choose `Fitness_Desk.agentpack`.
2. Answer the dialogs. Each appears only when it applies:

   | Dialog | When | What to choose |
   |---|---|---|
   | **MCP Server Binding — Fitness Desk** | The pack has agents that call tools, and the account has at least one MCP server | Each agent row says *pack expects* the server's name and whether it is *matched* here. The demo server has the same name on both accounts, so it shows **matched: Uderia demo — read-only (fitness_db)**. Keep it and press **Continue**. **Use for all agents** sets one server for every agent; **Assign individually** appears when the pack's agents name different servers |
   | **LLM Configuration** | Always | *Select which LLM configuration to use for all profiles created by this agent pack.* Pick the configuration you keyed. Pre-selected: the one your default agent uses, else the account's active configuration, else the first |
   | **Vector Store Backend** | The pack carries knowledge repositories (@DESK does, through @UDERIA) | **Use Original** keeps the backend from the export; or pick one of yours |
   | **Tag Conflict** | A tag in the pack already exists here | Step 5 |

**Checkpoint.** A notice reads *Agent pack installed: Fitness Desk (1 profiles, … collections)*, and a
**Fitness Desk** card appears with the badge **Single** (one agent), **Bundle** (several) or
**Coordinator** (a pack with a Coordinate agent).

> **Which LLM is used.** Every agent the pack creates gets the one configuration you choose here. Over
> the REST API the rule is the same, without the dialog: the `llm_configuration_id` you send (an id
> that does not exist is refused, never substituted), else the account's active configuration, else
> its first.

## Step 4 · Test and activate the installed agents

An installed agent is a new agent on this account. It is **not activated**: open **Anatomy** →
**Agent Profiles** → **Optimize**, find the **@FIT** card, press **Test**, then switch on **Activate for
Consumption** — exactly as in [guide 04, step 2](04-build-your-first-data-agent.md#step-2--test-and-activate-it).

Then, in **Reasoning**, ask `@FIT` *Which five products have the lowest stock?*

**Checkpoint.** The same five products as in guide 04, step 3 — Precor EFX 835 Elliptical (7) first,
Assault AirRunner (11) last *(as of December 2026)*. Its component switches travelled in the pack
(`componentConfig`), so it has the same components as the original — ask for a chart to see one.

## Step 5 · Meet a tag conflict

Back on your **first** account, install the same file once more: **Install** → `Fitness_Desk.agentpack`
→ the binding and LLM dialogs as before. Now @FIT already exists here, and the **Tag Conflict** dialog
lists **@FIT** with two choices:

| Button | What happens |
|---|---|
| **Replace Existing** | *Delete the existing profiles with these tags and import the new ones* |
| **Expand Tags** | *Auto-rename conflicting tags (e.g. @FIT → @FIT2) and update all references* |

Choose **Expand Tags**.

**Checkpoint.** The notice ends with *Tags renamed: @FIT → @FIT2*. A second card appears named
**Fitness Desk (2)** — a pack name that already exists gets a number. Your original @FIT is untouched.

There is a third strategy the dialog does not offer, `update_in_place`. Over the REST API, an import
whose tags collide and that names no strategy is refused with **409** and `"status": "tag_conflict"`,
listing `conflicting_tags`; you repeat it with `conflict_strategy` set.

### Choosing a strategy

| Strategy | Offered in | Existing agents with the colliding tags | Ids that survive | Who is affected |
|---|---|---|---|---|
| `expand` | UI (**Expand Tags**) and REST | Untouched; the pack installs **beside** them under `TAG2`, `TAG3`, … (references between the pack's agents follow) | All existing ones — nothing existing changes | Nobody |
| `replace` | UI (**Replace Existing**) and REST | **Deleted**, then created anew; repositories only they used are deleted; the old pack's installation and its marketplace listing are removed once all its agents were replaced. If one was your default agent, the new one becomes the default | **None** — new profile, repository and installation ids | Anything that pointed at the old ids — notably every marketplace subscriber of that pack |
| `update_in_place` | **REST only** | **Updated** where they stand, from the new file; repositories patched document by document | Installation id, marketplace listing id, the profile id of every tag, the collection id of every repository | Nobody loses a reference; subscribers of a published pack receive the update |

Rules of thumb: trying a pack next to your own agents → `expand`; a fresh install over agents you no
longer need → `replace`; a **new version of a pack already installed** → `update_in_place`.

## Step 6 · Republish a changed pack, in place

The publisher changes an agent; the installed copy should follow without losing its ids.

1. **On the first account** — change @FIT: **Agent Profiles** → @FIT → ⋯ → **Edit Profile**; extend the
   description with ` Includes service tickets.`; **Save Profile**. Then on the **Fitness Desk** card
   press **Export** again. You have a new `Fitness_Desk.agentpack`.
2. **On the second account** — re-import it with `update_in_place`. The UI does not offer this strategy;
   use the REST API (next section): first with `dry_run=true`, read the plan, then without it.

**Checkpoint.** The dry run answers `"status": "dry_run"`, lists **FIT** under
`would_change.profiles.updated`, and shows under `would_preserve.profile_ids_by_tag` the id @FIT
already has. The real run answers `"status": "updated_in_place"` with `"profiles_updated": 1`; on the
second account @FIT shows the new description and keeps its id.

What `update_in_place` checks before it changes anything — each failure stops the import, and a dry run
reports it as `"status": "dry_run_failed"` with `validation_errors`:

| Code | Means | Way out |
|---|---|---|
| `dropped_tags` | The new file no longer has a tag the installed pack had | Put the agent back in the pack, or send `force_drop_tags=true`: those agents are removed and their sessions archived |
| `ambiguous_target_installation` | The colliding tags belong to more than one installed pack | Uninstall the extra pack, or import with another strategy |
| `embedding_model_lock_violation` | A repository is locked to its embedding model and the file declares another | Unlock the repository or align the models |
| `posture_downgrade` | The file would weaken an agent's trust posture (a weaker gate mode, a detector switched off, wider authority, an unlocked planner repository) | Align the file, or accept with `allow_posture_downgrade=true` |

It also refuses to run when no installed pack owns the tags (*…They were likely created manually. Use
'replace' instead.*) or when nothing matches at all (*…Use a different strategy for fresh installs.*).

### The REST equivalents

Replace the user name and password with your own; each call runs as the account it signs in as.

```bash
BASE=http://localhost:5050
JWT=$(curl -s -X POST $BASE/api/v1/auth/login -H "Content-Type: application/json" \
  -d '{"username": "<user>", "password": "<password>"}' | jq -r '.token')

# Export (first account): the profile ids of the agents to pack, then the file
FIT_ID=$(curl -s -H "Authorization: Bearer $JWT" $BASE/api/v1/profiles \
  | jq -r '.profiles[] | select(.tag=="FIT") | .id')
curl -s -X POST $BASE/api/v1/agent-packs/create \
  -H "Authorization: Bearer $JWT" -H "Content-Type: application/json" \
  -d "{\"profile_ids\": [\"$FIT_ID\"], \"name\": \"Fitness Desk\", \"description\": \"@FIT on fitness_db\"}" \
  -o Fitness_Desk.agentpack
```

`POST /api/v1/agent-packs/create` only writes the file; the **+ Add Agent Pack** button calls
`POST /api/v1/agent-packs/create-and-install`, which also registers the pack on your account.

```bash
# Import (second account): pick the LLM configuration explicitly
LLM_ID=$(curl -s -H "Authorization: Bearer $JWT" $BASE/api/v1/llm/configurations \
  | jq -r '.active_configuration_id')

# First install — no strategy needed when no tag collides
curl -s -X POST $BASE/api/v1/agent-packs/import -H "Authorization: Bearer $JWT" \
  -F "file=@Fitness_Desk.agentpack" -F "llm_configuration_id=$LLM_ID" | jq

# Republish: preview, then commit
curl -s -X POST $BASE/api/v1/agent-packs/import -H "Authorization: Bearer $JWT" \
  -F "file=@Fitness_Desk.agentpack" -F "llm_configuration_id=$LLM_ID" \
  -F "conflict_strategy=update_in_place" -F "dry_run=true" | jq

curl -s -X POST $BASE/api/v1/agent-packs/import -H "Authorization: Bearer $JWT" \
  -F "file=@Fitness_Desk.agentpack" -F "llm_configuration_id=$LLM_ID" \
  -F "conflict_strategy=update_in_place" | jq
```

The dry run's answer has this shape:

```json
{
  "status": "dry_run",
  "would_preserve": {
    "installation_id": 7,
    "marketplace_listing_id": null,
    "profile_ids_by_tag": { "FIT": "profile-…" },
    "collection_ids_by_ref": { }
  },
  "would_change": {
    "profiles": { "updated": ["FIT"], "added": [], "dropped": [] },
    "collections": [ ],
    "marketplace_listing": { "action": "none" }
  },
  "ledger_corrections": [],
  "validation_errors": []
}
```

Each entry under `would_change.collections` counts `docs_unchanged`, `docs_updated`, `docs_added` and
`docs_removed` for one repository.

| Form field | Meaning |
|---|---|
| `file` | The `.agentpack` file |
| `llm_configuration_id` | The LLM for the pack's agents. **Send it on `update_in_place` too**: without it, the updated agents are bound to the account's active configuration |
| `conflict_strategy` | `replace` · `expand` · `update_in_place` |
| `dry_run` | `true` = plan only, nothing written. Only with `update_in_place`, otherwise `400 dry_run_not_supported_for_strategy` |
| `force_drop_tags` | Only with `update_in_place` |
| `mcp_server_id` | One MCP server for every agent that needs one |
| `mcp_bindings` | JSON `{"<TAG>": "<server id>"}` — a choice per agent; it wins over the name match |
| `vector_store_config_id` | A vector store configuration of yours for every knowledge repository in the pack |

The full request and response reference is in [restAPI.md](../../RestAPI/restAPI.md) (agent packs).
For a **published** pack, `update_in_place` is the only safe way to republish — the
[Marketplace README](../../Marketplace/README.md) explains what it does for subscribers; publishing
itself is [Guide 23](23-publish-to-the-marketplace.md) · Publish to the marketplace; subscribe or fork.

## Step 7 · Uninstall a pack

On your first account you now have two packs. Uninstall both and compare.

1. On **Fitness Desk (2)** — the copy you *installed* in step 5 — press **Uninstall**. The dialog
   **Uninstall Agent Pack** asks *Are you sure…? This will permanently delete all profiles and
   collections created by this pack*, and warns when active sessions will be archived. Confirm.
2. On **Fitness Desk** — the pack you *created* in step 1 — press **Uninstall** and confirm.

**Checkpoint.** The first notice reads *Agent pack uninstalled (1 profiles, … collections removed)* —
@FIT2 is gone, plus *… sessions archived* if you had used it. The second reads *(0 profiles, 0
collections removed)* — @FIT is still on the **Optimize** tab.

What an uninstall does, resource by resource:

| Resource | Pack you installed (import, fork, subscribe) | Pack you created from your own agents |
|---|---|---|
| Agents | Deleted — unless another installed pack also holds them. Their sessions are **archived** first | Kept |
| Knowledge and planner repositories | Deleted the same way; sessions that used them archived | Kept |
| Knowledge graphs | Deleted with their entities, relationships and assignments | Kept |
| Skills | Kept, marked as orphaned (you may have edited them) | Kept |
| The pack card, its seal | Removed | Removed |

An uninstall is refused while one of its agents is your **default agent** — make another agent the
default first — or while an agent outside the pack inherits its classification from an agent inside it.

---

## Check it worked

- [ ] A **Fitness Desk** card exists, and **Export** saved `Fitness_Desk.agentpack`.
- [ ] The second account shows @FIT after **Install**, activated, answering the lowest-stock question.
- [ ] **Expand Tags** produced @FIT2 next to your @FIT.
- [ ] A dry run answered `"status": "dry_run"` and the real `update_in_place` kept @FIT's id.
- [ ] Uninstalling the installed copy removed @FIT2; uninstalling the created pack kept @FIT.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| *Install failed: This agent pack contains profiles that require an MCP server (@FIT)…* | No server of this account has the name the pack expects, and none was chosen — also when **None (no MCP server)** was left selected | Add the server (guide 03), or pick one in **MCP Server Binding** |
| *No LLM configurations available. Please add one in Anatomy → LLMs first.* | The account has no LLM configuration | Guide 01, step 6 |
| The installed @FIT fails its **Test** | The chosen LLM configuration has no key on this account | Key it (guide 01), or edit the agent's **LLM Configuration** |
| **Vector store required** | Your tier may not use the pack's vector store backend, and you have no allowed one | **Anatomy** → **Vector Stores**: add an allowed backend, then install again |
| `409` with `"status": "tag_conflict"` over REST | A tag in the pack exists on the account | Repeat with `conflict_strategy` |
| `400` with `"error": "dropped_tags"` | The new file lost a tag | Step 6, the validation table |
| `update_in_place` answers *…none are managed by an existing pack installation* | The colliding agents were made by hand, not installed from a pack | Use `expand`, or `replace` if you mean to overwrite them |
| `ambiguous_target_installation` | The colliding agents sit in two packs on this account — for example @FIT in **Fitness Desk** and in a second pack made from @DESK | Uninstall one of the packs, then repeat |
| After `update_in_place` the agents run on a different LLM | No `llm_configuration_id` was sent | Repeat with `llm_configuration_id` |
| A knowledge graph is missing after install | It was a graph you had subscribed to; those are not exported | Subscribe to it on the target account |

## What you just used

- **Agent pack** — a set of agents plus their repositories, skills and graphs, installed as one unit and
  removed as one unit.
- **`.agentpack` file** — the portable form of a pack: a ZIP with `manifest.json`, `collections/`,
  `skills/` and `knowledge_graphs/`.
- **Binding** — on install, the target's own LLM configuration and MCP servers are attached to the
  agents; the file names servers, it never carries them.
- **Conflict strategy** — what an import does when a tag already exists: `expand`, `replace` or
  `update_in_place`.
- **Dry run** — an `update_in_place` that only reports the plan: the ids it would keep, the agents and
  documents it would change.

## Next

| Where to | Why |
|---|---|
| [Guide 23 · Publish to the marketplace; subscribe or fork](23-publish-to-the-marketplace.md) | Share the pack with other users of the deployment, and keep subscribers in step |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | Pack a whole team — the coordinator brings its experts along |
| [Guide 18 · Sign, attest and activate an agent for REST use](18-sign-attest-and-activate.md) | Sign the agents so their attestation travels with the pack |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Automate install and republish from a build pipeline |

All guides are listed in the [how-to index](README.md).
