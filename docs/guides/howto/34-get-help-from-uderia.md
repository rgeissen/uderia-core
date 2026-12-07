# 34 · Get help from @UDERIA, the built-in help agent

> **Track 1 — Getting started** · about 30 minutes · after [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- a clear picture of what **@UDERIA** knows — and what it deliberately does not;
- asked it questions that get precise answers, and a follow-up that stays on topic;
- read the documents behind an answer, in **Live Status** and under the answer itself;
- called @UDERIA by `@`, from a Coordinate agent and over the REST API;
- given a second user their own @UDERIA, and refreshed yours after an upgrade without losing its id.

```mermaid
flowchart LR
    A[1 · Check it is ready] --> B[2 · Ask well]
    B --> C[3 · Read the sources]
    C --> D[4 · Follow up]
    D --> E[5 · Call it by @]
    E --> F[6 · As an expert]
    F --> G[7 · Over REST]
    G --> H[8 · Another user]
    H --> I[9 · Keep it current]
    I --> J[10 · Change its LLM]
```

---

## The idea in one minute

@UDERIA is a **Focus** agent named *Uderia Expert*. It answers from one knowledge repository, **Uderia
Documentation**: the platform's own documentation, split into passages and embedded before it ships. For
every question it searches that repository, keeps the passages that are relevant enough, and lets its LLM
write the answer from them.

```mermaid
flowchart LR
    Q[Your question] --> S[Search Uderia Documentation]
    S --> K[Up to 10 passages<br/>relevance at least 0.25<br/>at most 3 per document]
    K --> L[LLM writes the answer]
    L --> A[Answer + Sources]
```

**What it knows** is decided by a list in the repository, `agent_packs/uderia_expert/corpus.json`. Its
rule: documentation describes the platform **as it ships**. Plans do not.

| In the corpus | Left out, on purpose |
|---|---|
| The README, the [documentation index](../../README.md), the [capabilities](../../capabilities/README.md) and value pages | Roadmaps and plans — they describe features not built yet |
| The [Install](../INSTALL.md) and [User](../USER_GUIDE.md) guides and **these how-to guides** | Proposals, including options that were rejected |
| The architecture documents (not their implementation or test plans) | Assessments — findings since fixed would read as current fact |
| The REST API reference, the manuals, the integration guides (n8n, Airflow, Flowise) | Strategy and positioning pages — framings, not descriptions |
| RAG, marketplace, schema and cost guides | The change history and the release notes (the welcome screen's *What's New*) — superseded states |

**It points to the walkthroughs.** Every passage it reads from a how-to guide carries that guide's web
page — for example `/static/howto/04-build-your-first-data-agent.html` — so when an answer comes from a
guide, @UDERIA can send you to the step-by-step page. The same pages open from the user menu →
**How-to guides** and from the welcome screen.

**What it does not know** is anything about *your* installation. It cannot see your agents, your LLM
keys, your sessions, your data or your trust readings. For those, look where they live:

| You want to know… | Look in |
|---|---|
| How an agent is configured, whether it is activated | **Anatomy** → **Agent Profiles** |
| What happened on a turn | **Live Status**, on the right of **Reasoning** |
| Past sessions and their cost | **Awareness** |
| An agent's trust readings | **Trust** ([guide 17](17-read-the-trust-circle.md)) |

One exception: @UDERIA has **Agent Memory** switched on, so it can remember something you tell it about
yourself across sessions. It still sees nothing you did not tell it.

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): @UDERIA answered a first question, on an LLM configuration you
  tested.
- For steps 6 and 7: [guide 08](08-build-a-coordinate-agent.md) (a Coordinate agent) and
  [guide 24](24-drive-an-agent-from-the-rest-api.md) (the REST API). You can skip those steps and come back.
- For steps 8 and 9: the file `agent_packs/uderia_expert/bundled/uderia_expert.agentpack` in the directory
  you cloned (in the Docker image: under `/app/`). The public core ships it; each release builds it from
  that release's documentation, vectors included.

> **Running from the development repository?** It has no bundled pack: the `bundled/` folder holds only
> an ignore file, and @UDERIA is never seeded. Build the pack yourself with
> `python agent_packs/uderia_expert/build.py` (it needs `sentence-transformers`, `langchain-text-splitters`,
> `requests` and `numpy`), which writes `agent_packs/uderia_expert/output/uderia_expert.agentpack`; install
> that file as in step 8. Its corpus is the repository's documentation, which includes the roadmap
> documents the README cites as references — the public core ships no roadmap documents at all.

Everything in this guide is part of the public core.

---

## Step 1 · Check that @UDERIA is ready

1. Open **Anatomy** → **Agent Profiles** → the **Focus** tab (blue).
2. Find the card **Uderia Expert** with the tag **@UDERIA** and the pack badge **Uderia Expert** beside it.
3. Press **Test**.

**Checkpoint.** The test passes, and the card carries no yellow **No Knowledge Collections**
warning. If you followed guide 01, the star is yellow: @UDERIA is your default agent.

> **How it got there.** On the first start of a public-core deployment, the platform installs every
> bundled pack once, for the `admin` account (if there is none, for the earliest administrator), and
> records the fact in the system setting `bundled_packs_seeded`. A later start never installs it again —
> not after an upgrade, not after a rebuilt image, and not after you removed it. Steps 8 and 9 cover
> what to do instead.

## Step 2 · Ask a question it can answer well

**Reasoning** → a new session. With @UDERIA as your default, a question without a tag goes to it.

@UDERIA finds passages by **meaning**, not by keyword, then answers only from what it found. A good
question names the feature and the task, in the words the documentation uses.

| Ask this | You should get the gist | It comes from |
|---|---|---|
| `How do I make an agent callable over the REST API?` | Activate it (**Activate for Consumption**); activation needs every test to pass; otherwise the call is refused with `403 profile_not_activated` | [Security and Trust](../../capabilities/SECURITY_AND_TRUST.md), [guide 18](18-sign-attest-and-activate.md) |
| `What is the difference between Replace Existing, Expand Tags and update_in_place when I import an agent pack?` | Replace deletes and recreates with new ids; Expand installs beside, as `TAG2`; `update_in_place` (REST only) updates in place and keeps every id | [Guide 22](22-export-import-and-republish-an-agent-pack.md) |
| `What does Turn Summaries mode send to the LLM, and how do I switch it on?` | The current prompt, the turn summaries and the system prompt, without the conversation history; hold **Alt** for one question, **Shift** + **Alt** to lock it | [User Guide](../USER_GUIDE.md#turn-summaries-mode) |
| `What are the answer gates, and do they cost tokens?` | Grounding, honesty and the guardrails, plus an honest sentence for a failed turn; deterministic, no tokens except one opt-in judge | [Answer Gates](../../Architecture/ANSWER_GATES_ARCHITECTURE.md) |

These get weak answers — and why:

| Weak question | What happens | Ask instead |
|---|---|---|
| `Why did my last answer fail?` | It cannot see your sessions; at best it lists general causes | Open the failed turn's **Live Status**; then ask about the step that failed, by name |
| `Is @FIT activated?` | It cannot see your agents | Look at the toggle on the card in **Anatomy** |
| `How many service tickets are open?` | It has no database; the documents describe the demo database but hold none of its rows | Ask a data agent (@FIT, [guide 04](04-build-your-first-data-agent.md)) |
| `Tell me about trust.` | Ten loosely related passages, a vague summary | Name one thing: *What does the Grounding Gate check?* |
| A feature you read about in a plan or a roadmap | *No relevant knowledge found*, an answer that says it does not know — or a guess stitched from loosely related passages (step 3 shows which) | Nothing to fix — plans are left out on purpose. What @UDERIA cannot find is not documented as shipped |

**Checkpoint.** Each question in the first table returns an answer whose gist matches the middle column.
The wording is the model's own; the facts must match.

## Step 3 · Read the sources and judge the answer

Every answer shows what it was built from — twice.

**In Live Status**, while the turn runs:

| Step | What it tells you |
|---|---|
| **Stage: Retrieval - Searching Knowledge (1 collection)** | Open it: **Collections** reads *Uderia Documentation*; **Target** reads *Up to 10 documents* |
| **Stage: Retrieval - N chunks retrieved in … ms** | How many passages passed the relevance floor. Open **View Retrieved Chunks (N)**: each **Chunk** shows **Relevance:** in percent, **Source:** — the document's title — and the opening lines |
| **Focus Engine Started (N tools available)** · **LLM Synthesis Execution** · **LLM Synthesis Results (… in / … out)** | The answer call and its tokens. The *N tools* are @UDERIA's component tools, such as memory — not database tools |

**Under the answer**, a collapsed **Sources** row: *N documents*, from *Uderia Documentation*. Expand it and
each passage is listed by its document's title with its relevance score (`0.00`–`1.00`); expand one to
read the whole passage.

To judge an answer:

| You see | It means |
|---|---|
| High-relevance passages from the document you would expect (the REST reference for a REST question) | The answer stands on the right text |
| Only low scores, from loosely related documents | The documentation probably does not cover the question; treat the answer as a guess |
| A statement in the answer you cannot find in any listed passage | The model added it. Check it in the document before you rely on it |
| **No relevant knowledge found** | No passage reached the floor (0.25). Rephrase with the documentation's words, or the topic is not documented |

> Reopening an earlier turn shows the retrieval step as **Knowledge Retrieved (N chunks in … ms)**. Two
> more gate steps,
> **Grounding Gate** and **Honesty Gate**, appear only when they have something to report. **Citation
> Check** belongs to agents that read a progressive skill library; @UDERIA has none, so you will not see it.

**Checkpoint.** For the REST question of step 2, the **Sources** row lists passages from the security or
REST documentation, not only from unrelated guides.

## Step 4 · Ask a follow-up in the same session

Stay in the session of step 2 and ask about access tokens:

```
How do I create an access token for a script?
```

Then follow up:

```
How do I revoke an access token?
```

**Checkpoint.** The answer names **Anatomy** → **Advanced** → **Access Token Management**, the **Revoke**
button, and `DELETE /api/v1/auth/tokens/<id>` for scripts (from [guide 24](24-drive-an-agent-from-the-rest-api.md#step-9--revoke-the-token-when-you-are-done)).

The LLM sees the conversation so far, but the **search uses only the question you just typed**. A bare
*"And how do I revoke it?"* searches for *revoke it* — and may find the wrong documents. In a follow-up,
**name the subject again**. The history then helps with the wording; the search finds the right passages.

## Step 5 · Call @UDERIA when it is not your default

If another agent is your default, address @UDERIA by tag: in the question box, type `@`, pick **@UDERIA**
from the menu, then type the question.

The `@` menu lists only **activated** agents. Setting @UDERIA as default with the star already activated
it — the star tests the agent, sets it as default and switches on **Activate for Consumption**. If it is
not your default and not in the menu:

1. **Anatomy** → **Agent Profiles** → **Focus** → **@UDERIA** → **Test**.
2. Switch on **Activate for Consumption**.

**Checkpoint.** Typing `@` in the question box lists **@UDERIA**.

## Step 6 · Use @UDERIA as an expert in a Coordinate agent

A Coordinate agent routes each question to the experts it is given. Put @UDERIA beside a data agent and
one coordinator answers both data and how-to questions — [guide 08](08-build-a-coordinate-agent.md) builds
exactly that (@DESK, with @FIT and @UDERIA).

| Point | Detail |
|---|---|
| Activation | Not needed for the expert: a coordinator calls its experts directly. The coordinator itself must be activated |
| Routing | The coordinator routes on the experts' descriptions. @UDERIA's reads *Answers questions about the Uderia platform using the full documentation corpus.* |
| Cost | When the coordinator calls **only @UDERIA** while an Optimize expert stands by unused, it still makes its **synthesis** call — to decide whether the Optimize expert is needed after all. A documentation question to such a coordinator costs one LLM call more than the same question to @UDERIA directly ([guide 08, step 6](08-build-a-coordinate-agent.md#step-6--ask-a-documentation-question)) |

**Checkpoint.** In a coordinator session, a documentation question shows **Invoking Expert: @UDERIA** in
Live Status.

## Step 7 · Ask @UDERIA over the REST API

The REST API names an agent by its profile id. Follow [guide 24](24-drive-an-agent-from-the-rest-api.md)
with two changes:

1. **The id.** On the **@UDERIA** card, press the copy icon beside the blue tag (tooltip **Copy Profile
   ID**). A notification reads *Profile ID copied: profile-…*. Use it wherever guide 24 uses @FIT's id.
2. **The question.** Send a documentation question, bare — never `@UDERIA` in the prompt text.

@UDERIA must be **activated** (step 5); otherwise the API answers `403 profile_not_activated`.

**Checkpoint.** The task result holds an answer drawn from the documentation, and its events include the
knowledge retrieval.

## Step 8 · Give another user their own @UDERIA

The bundled pack is installed for **one** account. Every other user starts without @UDERIA, and installs
it into their own account:

1. Get the file onto the user's machine — either the bundled file from the server
   (`agent_packs/uderia_expert/bundled/uderia_expert.agentpack`; from a container:
   `docker cp uderia:/app/agent_packs/uderia_expert/bundled/uderia_expert.agentpack .`), or a file the admin
   saves with **Export** on the **Uderia Expert** card in **Anatomy** → **Agent Packs** (it carries the
   admin's current settings of the agent).
2. The user signs in, opens **Anatomy** → **Agent Packs**, presses **Install** and chooses the file.
3. **LLM Configuration** — *Select which LLM configuration to use for all profiles created by this agent
   pack.* — pick one the user has keyed. If **Vector Store Backend** appears, keep **Use Original (from
   export)**.
4. **Anatomy** → **Agent Profiles** → **Focus** → **@UDERIA**: press **Test**, then switch on **Activate for
   Consumption** — or press the star to make it the user's default.

**Checkpoint.** A notice reads *Agent pack installed: Uderia Expert (1 profiles, 1 collections)*, and the
user's **@UDERIA** answers the questions of step 2.

The same steps **reinstall** @UDERIA on an account that removed it: the platform never seeds it a second
time. The full install dialog, and the REST equivalent, are in
[guide 22](22-export-import-and-republish-an-agent-pack.md#step-3--install-it-on-the-other-account).

## Step 9 · Keep @UDERIA current after an upgrade

An upgrade brings a new `uderia_expert.agentpack`, built from the new release's documentation. It does
**not** touch the @UDERIA you have: the first-start seeding skips a pack that is installed or already
recorded. Until you refresh it, @UDERIA answers from the documentation of the release it came with.

Refresh it in place, over REST — the UI's **Install** offers only **Replace Existing** and **Expand
Tags** for a tag that exists. `update_in_place` keeps @UDERIA's profile id, its repository id and its
default status, and changes only the documents that differ.

```bash
BASE=http://localhost:5050
PACK=agent_packs/uderia_expert/bundled/uderia_expert.agentpack
JWT=$(curl -s -X POST $BASE/api/v1/auth/login -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<your password>"}' | jq -r '.token')

# Keep the LLM @UDERIA runs on now
LLM_ID=$(curl -s -H "Authorization: Bearer $JWT" $BASE/api/v1/profiles \
  | jq -r '.profiles[] | select(.tag=="UDERIA") | .llmConfigurationId')

# Preview: nothing is written
curl -s -X POST $BASE/api/v1/agent-packs/import -H "Authorization: Bearer $JWT" \
  -F "file=@$PACK" -F "llm_configuration_id=$LLM_ID" \
  -F "conflict_strategy=update_in_place" -F "dry_run=true" | jq '.status, .would_change.collections'

# Commit
curl -s -X POST $BASE/api/v1/agent-packs/import -H "Authorization: Bearer $JWT" \
  -F "file=@$PACK" -F "llm_configuration_id=$LLM_ID" \
  -F "conflict_strategy=update_in_place" | jq '{status, docs_added, docs_updated, docs_removed, docs_unchanged}'
```

**Checkpoint.** The preview answers `"dry_run"`; the commit answers `"updated_in_place"` with the document
counts. The **Copy Profile ID** of @UDERIA is the same as before.

| After the refresh | Why |
|---|---|
| The LLM is the one you sent | Without `llm_configuration_id`, @UDERIA is bound to your account's active configuration |
| Retrieval settings and component switches are the pack's again | The pack declares them; your changes from step 10 are overwritten |
| Your trust posture is kept | The pack declares none, so yours is preserved |

Each user with their own @UDERIA (step 8) refreshes it the same way, signed in as themselves. Choosing
**Replace Existing** in the UI also works, but creates a **new** profile id — scripts that use the old one
break. Why `update_in_place` is the safe choice: [guide 22](22-export-import-and-republish-an-agent-pack.md#choosing-a-strategy).

## Step 10 · Change its LLM or retrieval settings — without touching the tag

1. On the **@UDERIA** card, **More options** (⋯) → **Edit Profile**.
2. **LLM Configuration** — any configuration you have tested.
3. Optional: **Intelligence Collections** → **Advanced Settings**: **Min Relevance Score** (the pack sets
   `0.25`), **Max Documents** (`10`), **Max Tokens** (`8000`), **Max Chunks/Doc** (`3`). An administrator
   may have locked some of them for every agent.
4. Press **Save Profile**.

> **Do not touch the Profile Tag field.** It shows `UDERIA` — six characters, one more than the field
> lets you type. Saving it untouched keeps it. Any keystroke in the field, or **Generate tag**, cuts it to
> five characters, and the save is then refused: *Cannot modify tag on a profile managed by: Uderia
> Expert. Uninstall the pack(s) first.* If that happens, press **Cancel** and open the dialog again. The
> same refusal protects its knowledge repository: unticking **Uderia Documentation** cannot be saved either.

**Checkpoint.** The save succeeds, and @UDERIA still answers under the tag **@UDERIA**.

---

## Check it worked

- [ ] **@UDERIA** is on the **Focus** tab, passes **Test**, and has no **No Knowledge Collections** warning.
- [ ] The step 2 questions returned the expected gist, and the **Sources** row named the expected documents.
- [ ] A follow-up that names its subject found the right passages.
- [ ] **@UDERIA** appears in the `@` menu.
- [ ] A second user installed @UDERIA from the `.agentpack` file and it answers for them.
- [ ] A dry run of `update_in_place` answered `"dry_run"`.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| No **@UDERIA** card under **Focus** | A development checkout (no bundled pack); another account received it; or it was removed — the seed never repeats | Step 8: install the bundled file, or build one in a development checkout |
| The welcome line reads *LLM: No credentials found for … Please configure credentials first.* | @UDERIA is the default and points at an LLM configuration without a key | Key that configuration ([guide 01](01-zero-to-first-answer.md), step 6), or step 10 |
| **No relevant knowledge found** | No passage reached the relevance floor of 0.25 | Rephrase in the documentation's words; name the feature. Lower **Min Relevance Score** only if good passages sit just below the floor |
| The answer drifts off topic | Passages that barely passed the floor | Read the scores (step 3); ask a narrower question. Raise **Min Relevance Score** to drop weak passages |
| It says it does not know a feature you read about in a plan or roadmap | By design: plans, roadmaps and proposals are not in its corpus | Not a fault. What is not documented as shipped is not in its corpus |
| It describes a feature your deployment lacks | Its documentation covers the enterprise package too | Features of the enterprise package need a licence |
| It answers from an older release | The installed pack was not refreshed after the upgrade | Step 9 |
| **@UDERIA** is not in the `@` menu | Not activated | Step 5 |
| `403 profile_not_activated` over REST | Not activated | Step 5 |
| *Cannot modify tag on a profile managed by: Uderia Expert…* | The tag field was edited and cut to five characters | **Cancel**, reopen, do not touch the tag (step 10) |
| *Cannot uninstall agent pack: profile '@UDERIA' is set as the default profile…* | Uninstall is refused while @UDERIA is your default | Make another agent the default first |
| `update_in_place` refused: *…none are managed by an existing pack installation* | The @UDERIA in this account was not installed from a pack | Install the pack beside it (**Expand Tags**) or replace it ([guide 22](22-export-import-and-republish-an-agent-pack.md)) |

## What you just used

- **@UDERIA** — the *Uderia Expert* agent, a Focus agent over the **Uderia Documentation** repository,
  shipped as the bundled pack of the public core.
- **The corpus** — the documents it may answer from, chosen rule by rule in
  `agent_packs/uderia_expert/corpus.json`: documentation of the platform as it ships, never plans.
- **Retrieval settings** — the most passages (`maxDocs`), the token budget (`maxTokens`), the relevance floor
  (`minRelevanceScore`) and the per-document limit (`maxChunksPerDocument`).
- **Seeding** — the one-time install of a bundled pack on a deployment's first start, recorded in
  `bundled_packs_seeded`.
- **`update_in_place`** — a pack import that updates the installed agent and repository where they stand,
  keeping their ids.

## Next

| Where to | Why |
|---|---|
| [Guide 05 · Choose a profile class](05-choose-a-profile-class.md) | When Focus is the right class, and when it is not |
| [Guide 06 · Create a knowledge repository and a Focus agent](06-create-a-knowledge-repository-and-a-focus-agent.md) | A Focus agent like @UDERIA, on your own documents |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | @UDERIA beside a data agent, behind one coordinator |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Every import strategy, in detail |
| [Knowledge retrieval architecture](../../Architecture/KNOWLEDGE_RETRIEVAL_ARCHITECTURE.md) | How a Focus agent searches, scores and answers |

All guides are listed in the [how-to index](README.md).
