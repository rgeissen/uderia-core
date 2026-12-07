# 06 · Create a knowledge repository and a Focus agent

> **Track 2 — Building agents** · about 20 minutes · after [guide 05](05-choose-a-profile-class.md)

By the end of this guide you will have:

- a **knowledge repository**, *Store policies*, holding a policy document you wrote yourself, split into
  chunks and embedded, with its embedding model locked;
- **@RET**, a **Focus** agent that answers only from that repository;
- asked it three questions whose answers are in the document, and one whose answer is not;
- read the retrieval in **Live Status** and moved the **relevance threshold** to see what it decides;
- optionally, kept the document **in sync with its source file**, so an edit reaches the agent without a
  new upload.

```mermaid
flowchart LR
    A[1 · Write the document] --> B[2 · Create the repository]
    B --> C[3 · Lock the model]
    C --> D[4 · Create @RET]
    D --> E[5 · Test and activate]
    E --> F[6 · Ask and read]
    F --> G[7 · Move the threshold]
    G -.-> H[8 · Sync with the source]
```

---

## The idea in one minute

A Focus agent does not call tools and does not answer from the model's memory. It answers from the
documents you give it. Two things happen at different times:

```mermaid
flowchart LR
    subgraph Once, when you upload
        D[Document] --> C[Chunks] --> V[Vectors]
    end
    subgraph Every question
        Q[Question] --> QV[Vector] --> S[Nearest chunks<br/>above the threshold] --> L[LLM writes the answer<br/>from those chunks only]
    end
    V --> S
```

The settings live in two places:

| Where | Setting | Decides |
|---|---|---|
| The repository | **Chunking Method** | How a document is cut into chunks |
| The repository | **Embedding Model** | How text becomes a vector. Questions and chunks must use the same model |
| The repository | **Vector Store** | Where the vectors are kept. **Local ChromaDB** is built in |
| The agent | **Min Relevance Score** | How similar a chunk must be to the question to be used (0.0–1.0) |
| The agent | **Max Documents** | How many chunks are retrieved per repository |
| The agent | **Max Tokens** | How much retrieved text may enter the answer call |

If no chunk passes the threshold, the agent says so instead of answering. That refusal is the point of
the class.

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): one LLM configuration that passes its test, and the server log
  shows `Embedding model ready in … s — knowledge retrieval is on`. Repositories cannot be created or
  searched before that line.
- [Guide 05](05-choose-a-profile-class.md): you know when Focus is the right class.
- Your default agent is **activated** (the toggle under its star). The repository constructors check the
  default agent before they open.
- Everything in steps 1–7 is in the public core. Step 8 uses the **Platform Jobs** tab, which only
  administrators see.

---

## Step 1 · Write the document

Save this text as `returns-policy.md` on the computer you use for the browser. It is the policy of the
fitness store whose sales live in `fitness_db` — but none of it is in the database, so only a Focus agent
can answer from it.

```markdown
# Returns, warranty and delivery policy

This policy applies to every order placed in our fitness store, online or in a shop.

## Returns

You can return most products within 30 days of delivery for a full refund. Wearables, such as fitness watches and heart-rate monitors, can be returned within 14 days, and only if the seal on the box is unbroken.

Large equipment (treadmills, ellipticals, rowers, stationary bikes and home gyms) can be returned within 30 days, but a restocking fee of 15 percent of the price applies once the equipment has been assembled.

Weights, bars and accessories that show signs of use cannot be returned.

## How to return a product

Start a return by opening a service ticket and quoting your order number. We confirm the return within two working days. For large equipment we collect the product at your address. Collection is free for orders above 1,000 dollars; below that, we charge a flat collection fee of 79 dollars.

Refunds go back to the original payment method within 10 working days of the product reaching our warehouse.

## Warranty

Treadmills, ellipticals and rowers carry a 5-year warranty on the frame and a 2-year warranty on the motor and electronics. All other products carry a 1-year warranty. The warranty does not cover damage from commercial use, such as use in a gym that charges its members.

To make a warranty claim, open a service ticket with your order number, a description of the fault and a photo or short video of it.

## Delivery

Standard delivery is free within the continental United States and takes 3 to 5 working days. Large equipment is delivered to the room of your choice; assembly costs 149 dollars and can be booked up to 48 hours before delivery.
```

Keep the blank lines between paragraphs: the chunker splits on them.

**Checkpoint.** A file of about 1.7 KB named `returns-policy.md`.

## Step 2 · Create the repository

1. Open **Intelligence** → the **Knowledge Repositories** tab.
2. Press **New** and choose **Knowledge Repository - Document Storage**. (The same constructor has a card
   under **Knowledge Repository Constructors** further down; its **Deploy** button opens the same dialog.)
3. Fill in **Create Knowledge Repository**:

   | Field | Enter | Why |
   |---|---|---|
   | Repository Name | `Store policies` | Required |
   | Description | `Returns, warranty and delivery rules of the fitness store.` | Shown on the card |
   | **Vector Store** → Vector Store | leave **Local ChromaDB (ChromaDB)** | Built in, nothing to set up. See *Choosing a vector store* below |
   | **Processing Strategy** → Chunking Method | leave **Semantic - Smart splitting based on meaning** | Keeps paragraphs together. **Fixed Size** shows **Chunk Size** (default 1000) and **Chunk Overlap** (default 200) |
   | Embedding Model | leave **all-MiniLM-L6-v2 (fast, lightweight)** | The model the platform loads at start, and the one the bundled repository uses |

4. Under **Initial Documents**, drop `returns-policy.md` on **Drop files or click to browse** (accepted:
   PDF, TXT, DOCX, MD, up to 50 MB each). It appears under **Selected Files:**, and the optional
   **Category**, **Author** and **Tags** fields appear below it.
5. Optional: press **Show Preview** on the right. **Chunking Preview** shows how the file will be cut.
6. Press **Create Repository**. The progress line reads *Creating repository...*, then
   *Processing returns-policy.md (1/1)...*.

**Checkpoint.** A banner reads *Knowledge repository created successfully!* and a **Store policies** card
appears, marked **Active** and **Owner**, with **1 documents • 2 chunks** and **Embedding Model:
all-MiniLM-L6-v2**. The tab now reads **Knowledge Repositories (N)**.

> Two chunks, because the chunker keeps paragraphs together up to about 1,000 characters: the first chunk
> ends after the collection fee, the second starts with the refund rule.

## Step 3 · Lock the embedding model

The new card carries an amber line: *Embedding model not locked — run **Re-index** to verify all chunks use
the same model.* A repository whose chunks were embedded by different models returns poor matches, so
the platform asks you to confirm once.

1. On the card, press **Re-index**.

**Checkpoint.** A banner reads *Re-index complete — reindexed: 0, skipped: 1*. The amber line is gone and
a green check stands after **Embedding Model**.

*Skipped: 1* is expected: re-indexing re-reads a document from its **source URI**, and an uploaded file has
none (step 8 gives it one). The check is what you wanted — every chunk in the repository now uses one
model, and the repository records that.

> Press **Inspect** on the card to see the two chunks themselves. **Upload** adds more documents to the
> repository later; **Disable** switches it off without deleting it.

## Step 4 · Create the Focus agent

1. Open **Anatomy** → **Agent Profiles** → the **Focus** tab (blue).
2. Press **+ Add Profile**.
3. **Profile Details**

   | Field | Enter |
   |---|---|
   | Profile Name | `Store Policies` |
   | Profile Tag | `RET` |
   | Description | `Answers questions about returns, warranty and delivery from the store's policy documents.` |

4. **Provider Configuration** → **LLM Configuration**: the configuration you tested in guide 01.
5. Choose **Resources** in the dialog's side bar. Under **Intelligence Collections** → **Knowledge
   Repositories**, switch on **Query** in the **Store policies** row.
6. Leave the fields of **Advanced Settings**, further down the same card, empty. Empty fields use the
   global defaults:

   | Field | Global default | Meaning |
   |---|---|---|
   | Min Relevance Score | 0.30 | Cosine similarity a chunk must reach |
   | Max Documents | 3 | Chunks retrieved per repository |
   | Max Tokens | 2000 | Knowledge text allowed into the answer call |

   An administrator sets these defaults in **Administration** → **Config** → **AI & Knowledge** →
   **Knowledge Repository Configuration**, and may lock them (a **Locked** badge then shows next to the field).
7. Press **Save Profile**.

**Checkpoint.** The Focus tab shows a **Store Policies** card with a blue **@RET** tag and **no** yellow
**No Knowledge Collections** badge.

> A Focus agent cannot be saved without a repository: the dialog answers *RAG focused profiles require at
> least 1 knowledge collection.*

## Step 5 · Test and activate it

1. On the card, press **Test**.
2. Switch on **Activate for Consumption**.

**Checkpoint.** The test reports *RAG focused profile with 1 knowledge collection(s).* next to its LLM
check, and the toggle stays on. @RET is now in the `@` menu of the question box.

## Step 6 · Ask and read the retrieval

Open **Reasoning**, start a new session, choose **@RET** with `@`, and ask:

```
How long do I have to return a treadmill, and does it cost anything?
```

Read **Live Status**:

| You see | What happened |
|---|---|
| **Stage: Retrieval - Searching Knowledge (1 collection)** | The question was turned into a vector and compared with the repository |
| **Stage: Retrieval - 2 chunks retrieved in … ms** | Both chunks passed the threshold. The step's details list each chunk with its source, its text and its similarity score |
| **Calling LLM for Knowledge Synthesis**, then **LLM Synthesis Results** | One LLM call wrote the answer from those chunks; **LLM Synthesis Results** carries its token counts |
| **Stage: Complete - 1 collection, 2 documents in … s** | The end of the turn |

**Checkpoint.** The answer says: **30 days**; a **15 percent restocking fee** once the treadmill has been
assembled; collection is **free above 1,000 dollars**, otherwise **79 dollars**. No database tool appears in
the trace.

Ask two more, each in the same session:

| Question | The answer must say |
|---|---|
| `Can I return a fitness watch after I opened the box?` | Wearables can be returned within **14 days**, and only if the **seal is unbroken** — so not once the box seal is broken |
| `What warranty does a rower have?` | **5 years** on the frame, **2 years** on the motor and electronics; commercial use is not covered |

Every figure in these answers is in the document you wrote — check them against step 1. A figure that is
not there was not retrieved, it was invented: see *If something goes wrong*.

## Step 7 · Move the relevance threshold

Ask @RET:

```
What does assembly cost?
```

**Checkpoint.** **Stage: Retrieval - 0 chunks retrieved in … ms**, and the answer reads *No relevant knowledge
found*. The answer *is* in the document — so why?

The two chunks are long, and a three-word question resembles neither of them closely. Measured with
all-MiniLM-L6-v2 against the two chunks of step 2 (as of December 2026):

| Question | Similarity to chunk 1 | Similarity to chunk 2 | Passes 0.30? | Passes 0.20? |
|---|---|---|---|---|
| How long do I have to return a treadmill, and does it cost anything? | 0.71 | 0.73 | both | both |
| What warranty does a rower have? | 0.41 | 0.61 | both | both |
| What does assembly cost? | 0.15 | 0.24 | none | chunk 2 |
| Do you ship to Canada? | 0.15 | 0.10 | none | none |

Lower the threshold for @RET:

1. **Edit Profile** on @RET → **Resources** → **Advanced Settings** → **Min Relevance Score**: `0.2`.
2. **Save Profile** (if the activation toggle turned off, press **Test** and switch it on again).
3. New session → **@RET** → `What does assembly cost?` again.

**Checkpoint.** **1 chunk retrieved**, and the answer: assembly costs **149 dollars** and can be booked up
to **48 hours** before delivery. `Do you ship to Canada?` still finds nothing.

A lower threshold finds more, and also lets weaker matches into the answer call. Two better fixes than
lowering it further: ask the question with the words the document uses (*"What does it cost to have large
equipment assembled?"*), or write shorter, single-topic documents so each chunk is about one thing. Set
the field back to empty (the global 0.30) when you are done, or keep 0.2 — it is a per-agent choice.

## Step 8 · Optional: keep the document in sync with its source

An uploaded document is a copy. If the policy changes, you would upload it again — unless the repository
knows where the file lives and checks it. This is the repository's **change-data capture** (CDC). It needs
the file on the **server's** machine (or at an `http://` or `https://` address the server can reach); the
example uses a local file.

1. Copy `returns-policy.md` to a folder on the server, for example `/srv/uderia-docs/returns-policy.md`.
2. Open **Components** → the **Task Scheduler** card → the **Jobs** tab → **Platform Jobs**
   (administrators only).
3. Choose **Store policies** in the list (it sits under **Unmonitored**).
4. In the document table, in the **Source URI** column, press the pencil (*Set source URI*), enter
   `file:///srv/uderia-docs/returns-policy.md` and press the check mark.

   | Scheme | Example |
   |---|---|
   | `file://` absolute | `file:///srv/uderia-docs/returns-policy.md` |
   | `file://` relative | `file://returns-policy.md` — resolved against **Source Root** in the same panel |
   | `https://` | `https://example.com/policies/returns-policy.md` |

5. **Sync Interval** reads **Daily**; choose **Hourly**, **Every 6 hours** or **Weekly** if you prefer.
6. Edit the file on the server: change `within 30 days of delivery` to `within 45 days of delivery`.
7. Press **Sync Now**.

**Checkpoint.** The result line reads *1 checked · 1 updated · 0 unchanged · …s* and names
`returns-policy.md`. Back in **Intelligence**, the card now shows **Auto-sync: up to date (1 docs) · daily**
and a **Sync Now** button. Ask @RET *"How many days do I have to return most products?"* — the answer is
**45 days**.

From now on the platform re-reads the file on the interval, and re-embeds it only when its content
changed. The **Re-index** button in this panel now reads the document from there as well (*1 re-indexed ·
0 errors*).

---

## Check it worked

- [ ] The **Store policies** card shows **1 documents • 2 chunks** and a green check after the embedding
      model.
- [ ] **@RET** is on the Focus tab, without the **No Knowledge Collections** badge, and activated.
- [ ] Live Status showed **Stage: Retrieval - Searching Knowledge (1 collection)** and no tool call.
- [ ] The three answers in step 6 match the document.
- [ ] *What does assembly cost?* found nothing at 0.30 and **149 dollars** at 0.2.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The Knowledge Repositories tab reads *Failed to load Knowledge repositories* | The embedding model is still loading (first start) | Wait for `Embedding model ready` in the log; `/api/status` reads `"knowledge": {"state": "ready", …}` then — guide 01, step 4 |
| **Create Repository** stays disabled | No document selected | Add a file under **Initial Documents** |
| Banner: *File … has invalid format. Supported: PDF, TXT, DOCX, MD* | Another file type | Save the text as `.md` or `.txt` |
| The card shows **0 documents** after creating it | The upload failed while the repository was created | Press **Upload** on the card and add the file again; check the server log for the reason |
| **New** or **Deploy** shows *No Default Profile configured…* or *Default profile is not yet activated…* | The constructors need an activated default agent | Guide 01, step 8; then switch on **Activate for Consumption** for it |
| Yellow **No Knowledge Collections** badge on the card | The agent has no repository with **Query** on | Step 4.5 |
| Test: *None of the configured knowledge collections are accessible.* | The repository it names was deleted, or belongs to another installation | Edit the agent and switch **Query** on for a repository you own |
| *No relevant knowledge found* for a question the document answers | No chunk reached **Min Relevance Score** | Step 7: rephrase with the document's words, or lower the threshold |
| An answer states a figure that is not in the document | The model filled a gap | Read the chunks in the retrieval step's details; a stricter **Synthesis Prompt Override** in **Advanced Settings**, or a stronger model ([guide 02](02-connect-an-llm-provider.md)) |
| @RET is not in the `@` menu | Not activated | Step 5 |
| No **Platform Jobs** tab | You are not an administrator | Ask an administrator, or skip step 8 |
| Sync result: an error naming the file | The server cannot read that path or address | Use a path on the server's machine (inside the container, for Docker); check the file permissions |

## Choosing a vector store

| Store | When | How |
|---|---|---|
| **Local ChromaDB** *(default)* | One server; nothing to install | Nothing — always offered |
| **Teradata** | Vectors next to your Teradata data; server-side chunking and embedding; hybrid search | **Anatomy** → **Vector Stores**: add and test a configuration, then choose it under **Vector Store**. **Chunking Method** then offers **Server-Side - Teradata handles chunking & embedding** |
| **Qdrant** | A managed vector database you already use; hybrid search | **Anatomy** → **Vector Stores**, as above |

A **Search Mode** section (**Semantic**, **Hybrid**, **Keyword**) appears only for a store that supports
hybrid search; ChromaDB does not. Which stores each user tier may use is set by an administrator. Details:
[Vector store abstraction](../../Architecture/VECTOR_STORE_ABSTRACTION_ARCHITECTURE.md).

## What you just used

- **Knowledge repository** — documents cut into chunks, each stored with a vector of its meaning.
- **Chunking** — how a document is cut. *Semantic* keeps paragraphs together; *Fixed Size* cuts by
  characters with an overlap.
- **Embedding model** — turns text into vectors. One per repository; **Re-index** confirms it and locks it.
- **Focus** — the agent class that retrieves first and answers only from what it retrieved; with nothing
  above the threshold it says so.
- **Min Relevance Score** and **Max Documents** — the per-agent dials of retrieval; empty means the global
  default.
- **Change-data capture** — a document with a source URI is re-read on an interval and re-embedded when it
  changed.

The whole pipeline — ingestion, retrieval, scoring, synthesis — is described in
[Knowledge retrieval architecture](../../Architecture/KNOWLEDGE_RETRIEVAL_ARCHITECTURE.md).

## Next

| Where to | Why |
|---|---|
| [Guide 07 · Teach an Optimize agent with planner repositories](07-teach-an-optimize-agent-with-planner-repositories.md) | The other kind of repository: plans an Optimize agent learns from |
| [Guide 08 · Build a Coordinate agent from experts](08-build-a-coordinate-agent.md) | Put @RET and @FIT behind one coordinator, so one question can use the policy and the data |
| [Guide 11 · Tune the context window](11-tune-the-context-window.md) | Give knowledge more or less of each call's budget |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Ship @RET with its repository to another installation |
| [Guide 31 · Choose vector and graph stores](31-choose-vector-and-graph-stores.md) | Move repositories to Teradata or Qdrant |

All guides are listed in the [how-to index](README.md).
