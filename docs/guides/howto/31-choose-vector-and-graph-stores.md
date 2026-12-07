# 31 · Choose vector and graph stores

> **Track 7 — Operating a deployment** · about 30 minutes · after [guide 06](06-create-a-knowledge-repository-and-a-focus-agent.md) and [guide 09](09-ground-an-agent-with-a-knowledge-graph.md)

By the end of this guide you will have:

- **decided** where your knowledge repositories, knowledge graphs and conversations are stored — and why;
- *as an administrator:* checked which stores each user tier may use;
- added a **Qdrant** vector store, tested it, and created a repository on it with **hybrid search**;
- read what changes on **Teradata**: server-side chunking and embedding, native BM25, and the one rule you
  must never break there;
- added a **Neo4j** graph store, tested it, and built a graph on it;
- learned what is **fixed when a repository or graph is created**, and the paths that exist to move one;
- *as an operator:* chosen the file or the Postgres store for sessions.

```mermaid
flowchart LR
    A[1 · Governance] --> B[2 · Read Vector Stores]
    B --> C[3 · Add Qdrant]
    C --> D[4 · Repository on Qdrant]
    D -.-> E[5 · Teradata]
    D --> F[6 · Add Neo4j]
    F --> G[7 · Graph on Neo4j]
    G --> H[8 · What is fixed]
    H --> I[9 · Move data]
    I -.-> J[10 · Sessions]
```

---

## The idea in one minute

The Uderia platform keeps three kinds of state in stores you can choose:

```mermaid
flowchart TB
    KR[Knowledge repository] -->|chosen per repository| VS[(Vector store<br/>ChromaDB · Teradata · Qdrant)]
    KG[Knowledge graph] -->|chosen per graph or per agent| GS[(Graph store<br/>SQLite · Neo4j)]
    S[Conversations] -->|chosen per deployment| SS[(Session store<br/>files · Postgres)]
```

| Store | Holds | Where you choose it | Built in, nothing to set up |
|---|---|---|---|
| **Vector store** | The chunks and vectors of **knowledge repositories** | **Vector Store** in the repository dialog | **Local ChromaDB** |
| **Graph store** | **Knowledge graphs** | **Graph Store Backend** in the constructor; **KG Backend** on the agent | **Local SQLite (Default)** |
| **Session store** | Every conversation and its three histories | An environment variable at start | Files in `tda_sessions/` |

Planner repositories ([guide 07](07-teach-an-optimize-agent-with-planner-repositories.md)) always live in the
local ChromaDB; the vector store choice applies to knowledge repositories only.

### Which vector store

| | **ChromaDB** *(default)* | **Teradata** | **Qdrant Cloud** |
|---|---|---|---|
| Runs | Inside the server, on its disk (`.chromadb_rag_cache/`) | In your Teradata system (Enterprise Vector Store) | In your Qdrant Cloud cluster |
| Who embeds | The platform, with the repository's model (all-MiniLM-L6-v2 by default) | **The Teradata server** (Amazon Bedrock or Azure OpenAI models) | The platform, as for ChromaDB |
| Who chunks | The platform | The platform, **or the Teradata server** (*Server-Side* chunking) | The platform |
| Hybrid search (semantic + keyword) | No — **Search Mode** is not offered | Yes; **native BM25 only on a server-side chunked repository** | Yes — every collection is created ready for it |
| Needs | Nothing | Host, REST API base URL, credentials | Cluster URL and API key |
| Choose it when | One server; most deployments start here | The documents belong next to your Teradata data, or the server should do the embedding | You already run Qdrant, or several servers share one vector store |

### Which graph store

| | **SQLite + NetworkX** *(default)* | **Neo4j** |
|---|---|---|
| Runs | Inside the server, in `tda_auth.db` | Your Neo4j server, over Bolt |
| Needs | Nothing | Bolt URI, user, password, database; the `neo4j` Python package (in `requirements.txt`) |
| Choose it when | One server, any graph size you are likely to start with | You already run Neo4j, or other tools should read the same graphs |

### Which session store

| | **Files** *(default)* | **Postgres** |
|---|---|---|
| Holds | One JSON file per session under `tda_sessions/<user>/` | One row per session in the table `uderia_sessions` |
| Choose it when | One server | Several servers behind one address must see the same sessions |

---

## Before you start

- [Guide 06](06-create-a-knowledge-repository-and-a-focus-agent.md): you created a knowledge repository and
  have `returns-policy.md` at hand. [Guide 09](09-ground-an-agent-with-a-knowledge-graph.md): you built a graph
  with the constructor for @FIT.
- For steps 3–4: a **Qdrant Cloud** cluster — its URL (it ends in `:6333`) and an API key from the Qdrant
  Cloud dashboard. No cluster? Read the steps; nothing else depends on them.
- For steps 6–7: a **Neo4j** server the Uderia platform's machine can reach over Bolt (default port 7687),
  with a user and password. If the platform runs in Docker, `localhost` means the container, not your
  computer — use an address the container can reach.
- Step 1 needs an administrator. Step 10 needs access to the server's environment and a restart.
- **Distribution.** Every store in this guide — ChromaDB, Teradata, Qdrant, SQLite, Neo4j, files and Postgres
  — is in the public core. The words *Teradata (Enterprise)* and *Neo4j (Enterprise)* on the governance
  checkboxes are labels; they do not need the enterprise package or a licence.

---

## Step 1 · Check what each tier may use (administrator)

1. Open **Administration** → **Config** → **Features**.
2. Scroll to **Vector Store Governance** and **KG Store Governance**.

| Section | Tier | Setting | Default |
|---|---|---|---|
| Vector Store Governance | DEVELOPER and USER | **Allowed Vector Store Backends**: ChromaDB (Local) · Teradata (Enterprise) · Qdrant Cloud | All three, for both tiers |
| KG Store Governance | DEVELOPER | **Knowledge Graph feature enabled**; **Allowed Backends**: SQLite + NetworkX (Local) · Neo4j (Enterprise) | Enabled; both |
| KG Store Governance | USER | the same | Enabled; **SQLite only** |

Rules that hold for both sections:

- The `admin` tier always has every backend; these switches do not apply to it.
- The tiers are cumulative: unticking a backend for DEVELOPER unticks and greys it for USER.
- Vector store governance applies to knowledge repositories only — planner repositories are unaffected.

3. Change what you need and press **Save Feature Settings**.

**Checkpoint.** A banner reads *Feature settings saved successfully*. A user of a restricted tier now sees the
store's card on **Anatomy** marked **Restricted** with *Backend restricted by admin*, and the store is missing
from the repository dialog's **Vector Store** list.

## Step 2 · Read the Vector Stores tab

Open **Anatomy** → **Vector Stores** (*Centralized vector store backends for knowledge repositories*). The
filter row reads **All · ChromaDB · Teradata · Qdrant**.

Every account starts with three cards. Each carries a **Default** badge and cannot be deleted:

| Card | Badge | State |
|---|---|---|
| **Local ChromaDB** | ChromaDB | Ready — *Local embedded database* |
| **Teradata Vector Store** | Teradata | An empty placeholder: no host, no credentials |
| **Qdrant Cloud** | Qdrant Cloud | An empty placeholder: no URL, no key |

Each card counts its repositories (*N collections*).

**Checkpoint.** You see the three cards. The two placeholders also appear in the repository dialog's
**Vector Store** list — as *Teradata Vector Store (Teradata)* and *Qdrant Cloud (Qdrant)* — but they cannot
store anything until they hold a connection. Fill one with **Edit**, or add your own as in step 3.

## Step 3 · Add a Qdrant store and test it

1. Press **+ Add Vector Store**. The dialog **Add Vector Store** opens.
2. Fill it in:

   | Field | Enter |
   |---|---|
   | Name | `Qdrant production` |
   | Backend Type | **Qdrant Cloud** |
   | Qdrant Cloud URL | your cluster endpoint, e.g. `https://your-cluster.cloud.qdrant.io:6333` |
   | API Key | the key from the Qdrant Cloud dashboard |
   | Prefer gRPC | leave off (*faster for large payloads, requires gRPC port*) |
   | Embedding Model | leave **all-MiniLM-L6-v2 (fast, lightweight)** — the platform embeds for Qdrant, as for ChromaDB |

3. Press **Test Connection**.
4. Press **Save**. The dialog refuses to save new credentials that were not tested.

**Checkpoint.** Inside the dialog a green box reads **✓ Connection successful** after the test. After **Save**,
a **Qdrant production** card with a **Qdrant Cloud** badge shows your URL and *0 collections*. Its **Test**
button repeats the check; the header banner then reads *success*.

> The Vector Stores tab's banners show only the outcome word (*success*, *error*), not the message. The test
> result inside the dialog carries the full text — test there when you need to read why a connection failed.

## Step 4 · Create a repository on Qdrant, with hybrid search

1. Open **Intelligence** → **Knowledge Repositories** → **New** → **Knowledge Repository - Document Storage**.
2. Fill in **Create Knowledge Repository** as in guide 06, step 2, with these differences:

   | Field | Enter | What changes |
   |---|---|---|
   | Repository Name | `Store policies (Qdrant)` | |
   | **Vector Store** | **Qdrant production (Qdrant)** | The list shows each store as *Name (Type)* |
   | **Search Mode** | **Hybrid** | This section appears only for a store that supports hybrid search. **Keyword Weight** appears, default **0.3** (0 = pure semantic, 1 = pure keyword) |
   | Embedding Model | leave **all-MiniLM-L6-v2 (fast, lightweight)** | |

3. Drop `returns-policy.md` under **Initial Documents** and press **Create Repository**.
4. On the new card press **Re-index** to lock the embedding model (guide 06, step 3).

**Checkpoint.** The card carries a yellow **Hybrid Search** badge next to **Active**. The line under the title
starts with a violet **Qdrant:** badge, then the collection name and *| semantic chunking*. **Embedding Model: all-MiniLM-L6-v2** carries the green check after
**Re-index**. On **Anatomy** → **Vector Stores**, **Qdrant production** now reads *1 collection*.

To use it, give a Focus agent **Query** on this repository (guide 06, step 4). Retrieval works as before; the
vectors are read from Qdrant.

> Search Mode is the one store setting you can change later: **Edit** on the repository card offers
> **Semantic**, **Hybrid** and **Keyword** for a store that supports them.

## Step 5 · On Teradata: what changes

Skip this step unless you store vectors in Teradata. Add the store as in step 3 with **Backend Type**
**Teradata Vector Store**:

| Field | Notes |
|---|---|
| Host | The database host, e.g. `td-server.company.com`. Required |
| Base URL (REST API) | The vector store's REST endpoint. Required — the test answers *Base URL (REST API endpoint) is required for Teradata.* without it |
| Database | Where the platform keeps its objects |
| Username + Password, **or** PAT Token (alternative) | One of the two is required |
| PEM Key Name (required with PEM), PEM Private Key (optional, for PAT auth) | For PAT sign-in on VantageCloud Lake: the key name from the VantageCloud Console, and the key |
| Embedding Model | **amazon.titan-embed-text-v1 (AWS Bedrock)** · **amazon.titan-embed-text-v2:0 (AWS Bedrock v2)** · **text-embedding-ada-002 (Azure OpenAI)**. On Teradata the model chosen here is the one used |

There is no field for Bedrock or Azure credentials. With none configured the Teradata server embeds with its
own access — on **VantageCloud Lake**, its IAM role (*IAM pass-through*). The platform stores no embedding
credentials.

When you then choose this store in **Create Knowledge Repository**:

| What you see | Meaning |
|---|---|
| **Chunking Method** switches to **Server-Side - Teradata handles chunking & embedding** | The server cuts and embeds the files; the platform passes them through. The other methods (platform chunking) stay available |
| **Server-Side Chunking Options**: **Chunk Size (characters)** (default 2000), **Header Trim (points)** and **Footer Trim (points)** (default 0; *recommended: 55* for the footer of PDF pages) | Server-side settings; **Show Preview** is not available |
| **Enable Native BM25 (Hybrid Search) after ingestion** | Builds the server's keyword index after upload (*Building BM25 index...*). **Only a server-side chunked repository can have native BM25** |
| **Search Mode** → **Hybrid** shows **BM25 Scoring Method** (**Reciprocal Rank Fusion (RRF) — recommended**, **Weighted Sum**, **Weighted RRF**) and **BM25 Weight** (default 0.30) | How the vector and keyword rankings are combined |
| The card: *Chunks are stored in Teradata EVS. Count updates within ~90s of ingestion.* | The chunk count arrives late; it is not an empty repository |

**Inspect** on a Teradata hybrid repository shows **Native BM25 (Hybrid Search)**: *Native Teradata BM25 —
active*, or *Python-side RRF (Native BM25 not enabled)* with an **Enable Native BM25** button. A repository
chunked by the platform reads *Native BM25 not available — requires server-side chunking*: re-create it with
server-side chunking to have it.

> **Never drop Teradata vector store objects with SQL.** The objects named `vectorstoreV_*`,
> `vectorstore_*_index*` and `chunks_table_*` belong to the Enterprise Vector Store service. A `DROP TABLE` or
> `DROP VIEW` on them leaves entries in the data dictionary that can no longer be dropped, and they block
> **every** new vector store in that database until a DBA repairs the dictionary. Remove a repository with
> **Delete** on its card — the platform then destroys the vector store through the service and drops only its
> own staging table (`UDERIA_VS_*`).

## Step 6 · Add a Neo4j graph store and test it

1. Open **Anatomy** → **Graph Stores**. The tab is headed **Knowledge Graph Backends**; the filter row reads
   **All · SQLite · Neo4j**. The card **Local SQLite (Default)** is always there and cannot be deleted.
2. Press **+ Add KG Backend**. The dialog **Add KG Backend** opens:

   | Field | Enter | Default |
   |---|---|---|
   | Name | `Neo4j shared` | |
   | Backend Type | **Neo4j** | **SQLite (Local)**. The list holds only the backends your tier may use |
   | Bolt URI | your server, e.g. `bolt://neo4j.example.com:7687` | `bolt://localhost:7687` |
   | Username | your Neo4j user | `neo4j` |
   | Password | its password | |
   | Database | the target database | `neo4j` |

3. Press **Save**. This dialog has no test; the card does.
4. On the new card press **Test**.

**Checkpoint.** A **Neo4j shared** card with a **Neo4j** badge shows **URI**, **Username** and **Database**,
and its id (*ID: kg-…*). Under it, **Test** prints **✓ Neo4j connection OK**.

| Test prints | Meaning |
|---|---|
| ✗ *neo4j package not installed* | The server's Python environment lacks the driver. `pip install -r requirements.txt` (or `pip install neo4j`), restart |
| ✗ *Neo4j unavailable: …* | The Bolt address is unreachable from the server |
| ✗ *Neo4j auth error: …* | Wrong user or password |

## Step 7 · Build a graph on Neo4j

1. Open **Intelligence** → **Knowledge Graphs** and start the constructor as in guide 09, step 2.
2. In **Knowledge Graph Constructor**, set **Graph Store Backend** to **Neo4j shared (Neo4j)** (*Overrides the
   profile's configured backend for this graph only.*). Name it `Fitness DB (Neo4j)`; fill the rest as in
   guide 09.
3. Press **Generate Knowledge Graph**.

**Checkpoint.** The new graph card carries a **Neo4j** badge where guide 09's graph shows **SQLite**. In Neo4j
the graph's nodes carry the label `KGEntity` and a `kg_id` property, so several graphs share one database.

Which store a graph uses is decided in this order:

| Order | Source | Set in |
|---|---|---|
| 1 | The store chosen for this graph | The constructor's **Graph Store Backend**; the marketplace **Fork** dialog's **Graph Store Backend** |
| 2 | The agent's store | Profile dialog → **AI Stack** → **KG Backend** (**Default (automatic)** = no choice) |
| 3 | Your default configuration | **Local SQLite (Default)** |

A graph built with an **explicit** store remembers it and always goes there. A graph built with **Use profile
/ system default** records no store: it is read from wherever its agent's **KG Backend** points. Change an
agent's KG Backend before it owns graphs — or choose the store explicitly in the constructor, as here.

> There is no *make default* switch for vector or graph stores. You choose per repository, per graph and per
> agent; **Local ChromaDB** and **Local SQLite (Default)** apply when nothing is chosen.

## Step 8 · Know what is fixed at creation

| Object | Can change later | Fixed at creation |
|---|---|---|
| Knowledge repository | Name, description, **Search Mode** and **Keyword Weight** (**Edit** on the card); documents (**Upload**, **Sync Now**) | **Vector Store**, **Embedding Model**, **Chunking Method** |
| Vector store card | Name, connection, credentials | **Backend Type** of the three built-in cards; a card that repositories use cannot be deleted |
| Knowledge graph | Its contents (constructor update, edits) | The store it was built on, when chosen explicitly (step 7) |
| Graph store card | Name, connection | **Backend Type** (greyed in **Edit KG Backend**); **Local SQLite (Default)** cannot be deleted |
| Session store | — | Read once at start from the environment |

**Re-index** re-embeds a repository's documents with **its own** model — it unifies the index (guide 06,
step 3), it does not switch models. A different model means a new repository.

## Step 9 · Move data to another store

There is no button that moves a repository or a graph between stores. These paths exist:

**A knowledge repository**

| Path | How | Notes |
|---|---|---|
| Export and import over REST | **Export** on the repository card downloads a `.zip` (chunks with their vectors). Import it with the target store's id — `GET /api/v1/vectorstore/configurations` lists the ids: `curl -X POST http://localhost:5050/api/v1/rag/collections/import -H "Authorization: Bearer $JWT" -F file=@store-policies.zip -F vector_store_config_id=<id>` | The **Import Collection** button keeps the store recorded in the file; the REST field chooses another. The imported repository is not locked: press **Re-index** |
| Through an agent pack | Import a pack that contains the repository ([guide 22](22-export-import-and-republish-an-agent-pack.md)); the dialog **Vector Store Backend** offers **Use Original (from export)** or one of your stores | Asked only when the pack holds knowledge repositories |
| Into Teradata | Create a new repository on the Teradata store and upload the source documents | The server chunks and embeds with its own models, so vectors made by the platform are not the path in |

**A knowledge graph**

| Path | How |
|---|---|
| Rebuild | Run the constructor again with **Graph Store Backend** set to the new store (step 7) |
| Marketplace fork | Publish the graph, then **Fork** it with **Graph Store Backend** set to the new store ([Guide 23](23-publish-to-the-marketplace.md) · Publish to the marketplace; subscribe or fork) |

**Sessions.** The platform reads one session store. It does not copy sessions between files and Postgres;
after a switch, sessions kept by the other store are not listed.

Back up a store outside the server with its own tools — [guide 32](32-upgrade-a-deployment-safely.md) lists
what lives on the host.

## Step 10 · Choose where sessions are stored (operator)

The session store has no screen. Set it in the server's environment — `.env` in the project root (read at
start) or the container's environment — and restart:

| Variable | Value | Meaning |
|---|---|---|
| `TDA_SESSION_BACKEND` | `file` *(default)* or `postgres` | Which store |
| `TDA_SESSION_PG_DSN` | `postgresql://user:password@host:5432/dbname` | The Postgres database (falls back to `TDA_AUTH_DB_URL` when that is a Postgres URL) |
| `TDA_SESSIONS_DIR` | a folder | Where the file store writes, instead of `tda_sessions/` |

**Checkpoint.** The server starts, and new conversations appear in the session list. If Postgres cannot be
reached, the log reads *Postgres session backend unavailable (…); falling back to file backend* — the server
keeps running on files.

---

## Check it worked

- [ ] **Administration** → **Config** → **Features** shows the backends each tier may use, as you want them.
- [ ] **Qdrant production** tested **✓ Connection successful** and reads *1 collection*.
- [ ] **Store policies (Qdrant)** shows the **Qdrant:** and **Hybrid Search** badges and a locked embedding model.
- [ ] **Neo4j shared** tested **✓ Neo4j connection OK**, and **Fitness DB (Neo4j)** carries a **Neo4j** badge.
- [ ] You can name the three settings a repository keeps for life: vector store, embedding model, chunking.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| **Save** is refused and the banner reads *error* | New credentials were not tested (*Please test the connection before saving.*) | Press **Test Connection** first |
| Test: *Qdrant Cloud URL is required.* or *API Key is required.* | A field is empty | Fill both |
| Test: *Connection failed: …* (Qdrant) | Wrong URL, port or key, or **Prefer gRPC** on without an open gRPC port | Copy the endpoint with `:6333`; switch gRPC off |
| Test: *Provide username/password or a PAT token.* or *Host is required.* (Teradata) | Missing sign-in or host | Fill them; add **Base URL (REST API)** too |
| Test: *PEM Key Name is required when providing PEM content …* | A PEM key without its name | Enter the key name from the VantageCloud Console |
| Creating a repository fails right after choosing **Qdrant Cloud (Qdrant)** or **Teradata Vector Store (Teradata)** | You chose an empty built-in placeholder | **Edit** that card and fill it, or choose your own store |
| No **Search Mode** section in the repository dialog | The chosen store has no hybrid search (ChromaDB) | Choose Qdrant or Teradata |
| *Native BM25 not available — requires server-side chunking* | The Teradata repository was chunked by the platform | Re-create it with **Server-Side** chunking |
| A store's card reads **Restricted** — *Backend restricted by admin* | Your tier may not use it | Step 1 (administrator) |
| The Graph Stores tab reads *Knowledge Graph feature is disabled for your tier.* | **Knowledge Graph feature enabled** is off for your tier | Step 1 |
| **Backend Type** in **Add KG Backend** offers only SQLite | Neo4j is not allowed for your tier — by default the `user` tier has SQLite only | Step 1, or ask an administrator |
| Constructor: *Graph store backend 'neo4j' is not available for your tier* | The same rule, at build time | As above |
| Neo4j test fails with `bolt://localhost:7687` while Neo4j runs on your computer | The server runs in Docker; `localhost` is the container | Use the host's address |
| A graph appears empty after you changed an agent's **KG Backend** | The graph was built with **Use profile / system default** and is now read from the new store | Set **KG Backend** back; rebuild with an explicit store (step 7) |
| **Delete** on a vector store card ends with the banner *error* and the card stays | Repositories still use it — the server answers *Cannot delete: N collection(s) use this vector store: …* | Delete or move those repositories first (step 9) |
| Postgres sessions are not used; the log reads *falling back to file backend* | The DSN is missing or the database unreachable | Set `TDA_SESSION_PG_DSN`, check the network, restart |

## What you just used

- **Vector store** — where a knowledge repository's chunks and vectors live: ChromaDB in the server, Teradata
  Enterprise Vector Store, or Qdrant Cloud. Chosen per repository, for its life.
- **Server-side chunking and embedding** — Teradata cuts and embeds the files itself; the platform holds no
  embedding credentials (IAM pass-through on VantageCloud Lake).
- **Hybrid search** — vector similarity combined with keyword matching. Qdrant offers it for every repository;
  Teradata's native BM25 needs server-side chunking.
- **Graph store** — where a knowledge graph lives: SQLite with NetworkX in the server, or Neo4j. Chosen per
  graph, else per agent, else the default.
- **Governance** — the administrator's per-tier list of allowed stores; `admin` is never restricted.
- **Session store** — files by default, Postgres for several servers; chosen by environment at start.

Details: [Vector store abstraction](../../Architecture/VECTOR_STORE_ABSTRACTION_ARCHITECTURE.md),
[KG store abstraction](../../Architecture/KG_STORE_ABSTRACTION_ARCHITECTURE.md),
[Session architecture](../../Architecture/SESSION_ARCHITECTURE.md).

## Next

| Where to | Why |
|---|---|
| [Guide 06 · Create a knowledge repository and a Focus agent](06-create-a-knowledge-repository-and-a-focus-agent.md) | Point a Focus agent at the repository on Qdrant |
| [Guide 09 · Ground an agent with a knowledge graph](09-ground-an-agent-with-a-knowledge-graph.md) | Use the Neo4j graph to ground @FIT |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Move agents with their repositories to another store |
| [Guide 32 · Upgrade a deployment safely](32-upgrade-a-deployment-safely.md) | Back up the stores that live on the host — and the ones that do not |
| [Guide 29 · Users, tiers and single sign-on](29-users-tiers-and-single-sign-on.md) | The tiers the store governance applies to |

All guides are listed in the [how-to index](README.md).
