# 27 · Add a tool without forking the MCP server

> **Track 6 — Integration and automation** · about 30 minutes · after [guide 03](03-connect-a-data-source.md)

By the end of this guide you will have:

- a **custom tool**, `fitness_openTicketsByType`, defined in one YAML file you keep under version control;
- that file **mounted read-only** into your own Teradata MCP server, which registers it as a tool at start;
- **@FIT** calling the new tool to answer *"How many open service tickets are there per product type?"*;
- the three rules that keep a customisation like this safe and durable.

```mermaid
flowchart LR
    A[1 · Write the YAML] --> B[2 · Mount it with CONFIG_DIR] --> C[3 · Restart and Test]
    C --> D[4 · Point @FIT at the server] --> E[5 · Reclassify] --> F[6 · Ask @FIT]
```

---

## The idea in one minute

The [Teradata MCP server](https://github.com/Teradata/teradata-mcp-server) has its own extension point:
at start it reads every file named `*_objects.yml` in its **configuration directory** (`CONFIG_DIR`) and
registers each entry of `type: tool` as an MCP tool. The SQL lives in the YAML; no Python, no change to the
server's code, no fork.

```mermaid
flowchart LR
    G[Your repository<br/>mcp-objects/fitness_objects.yml] -- mounted read-only --> S[MCP server container<br/>CONFIG_DIR=/config]
    S -- registers at start --> T[fitness_openTicketsByType]
    T -- SQL as the server's DB account --> D[(Database)]
    P[Agent on the Uderia platform] -- tool call --> T
```

Two facts decide how you use it:

| Fact | Consequence |
|---|---|
| A YAML tool runs through the same handler as `base_readQuery`, and that handler applies **no statement-type check** | The tool's name and description are conventions, not guards. A YAML tool can run `DELETE` as easily as `SELECT`. |
| The server runs every statement as **its own database account** | The account is the real boundary. A tool can do only what that account may do. |

The YAML format is upstream's: see
[Customizing the MCP Server](https://github.com/Teradata/teradata-mcp-server/blob/main/docs/server_guide/CUSTOMIZING.md)
(section *Custom Objects Implementation Details*).

---

## Before you start

- Guide 03 done, **Part B, Option 1**: you run **your own** Teradata MCP server (Docker Compose, as in
  upstream's quickstart) and its card on **Anatomy** → **MCP Servers** passes **Test**.
  The public demo server cannot be changed: you need a server whose configuration is yours.
- The database behind it holds `fitness_db` (tables `Products` and `ServiceTickets`). If it does not,
  point the SQL in step 1 at one of your own tables; every other step stays the same.
- The server's database account — the one in its `DATABASE_URI` — may **only read** `fitness_db`.
  Ask your DBA for `SELECT` rights and nothing more; that is what makes the tool safe (see *The three rules*).
- Guide 04 done: you have **@FIT**, an activated Optimize agent with **Tools in context** on
  **Relevant per turn**.
- Everything in this guide is in the public core; no enterprise package is needed.

---

## Step 1 · Write the tool

In the repository that holds your MCP server's `docker-compose.yml`, create a directory `mcp-objects/` and
in it a file `fitness_objects.yml`. The name must end in `_objects.yml`, or the server ignores it.

```yaml
fitness_openTicketsByType:
  type: tool
  description: >-
    Count the open service tickets in fitness_db per product type, most first.
    Use for questions about open, unresolved support tickets by product type.
    Read-only; takes no arguments.
  sql: |
    SELECT p.ProductType, COUNT(*) AS OpenTickets
    FROM fitness_db.ServiceTickets t
    JOIN fitness_db.Products p ON p.ProductID = t.ProductID
    WHERE t.Status = 'Open'
    GROUP BY p.ProductType
    ORDER BY OpenTickets DESC, p.ProductType
```

| Key | Required | What it does |
|---|---|---|
| top-level name | yes | Becomes the tool's name. Agents and the Uderia platform's tool ranking read it — name it after what it answers. |
| `type` | yes | `tool`. (Upstream also supports `prompt`, `cube` and `glossary`.) |
| `sql` | yes | The statement the tool runs. |
| `description` | no | What the model reads when it chooses a tool. Say what the tool answers and when to use it. |
| `parameters` | no | One entry per argument: `description`, optional `default`, optional `type_hint` (default `str`). |

**Arguments, if you need them.** Write a value placeholder as `:name` in the SQL and declare it under
`parameters` — the server binds it as a value:

```yaml
  sql: |
    SELECT p.ProductType, COUNT(*) AS Tickets
    FROM fitness_db.ServiceTickets t
    JOIN fitness_db.Products p ON p.ProductID = t.ProductID
    WHERE t.Status = :status
    GROUP BY p.ProductType
  parameters:
    status:
      description: "Ticket status: Open, In Progress or Closed."
      default: Open
```

Avoid `{name}` placeholders unless you mean them: when the SQL contains `{`, the server pastes the argument
into the SQL text instead of binding it. That is meant for identifiers (table names), not for values.

**Checkpoint.** `mcp-objects/fitness_objects.yml` exists and is committed with the rest of your server
configuration.

## Step 2 · Mount the directory into the server

Add two lines to the MCP server's service in `docker-compose.yml` — a read-only volume and `CONFIG_DIR`.
Shown on the service from upstream's `docker-compose.yml`; keep your own values:

```yaml
services:
  teradata-mcp-server:
    image: teradata-mcp-server:latest
    environment:
      - DATABASE_URI=${DATABASE_URI}
      - LOGMECH=TD2
      - MCP_TRANSPORT=streamable-http
      - MCP_PATH=/mcp/
      - MCP_HOST=0.0.0.0
      - MCP_PORT=8001
      - PROFILE=${PROFILE}
      - CONFIG_DIR=/config              # new: where the server looks for *_objects.yml
    volumes:
      - ./mcp-objects:/config:ro        # new: your directory, read-only
    ports:
      - "${PORT:-8001}:8001"
```

The `:ro` matters: the container can read the tool definitions but never change them. The only way to
change a tool is to change the file in your repository.

**Checkpoint.** `docker compose config` prints the service with the `/config` volume and `CONFIG_DIR=/config`.

## Step 3 · Restart the server and test the connection

1. Recreate the container so it picks up the new volume and variable:

   ```bash
   docker compose up -d teradata-mcp-server
   ```

   (Later edits to the YAML alone need only `docker compose restart teradata-mcp-server` — tools are
   registered at start.)
2. Check the server's log:

   ```bash
   docker compose logs teradata-mcp-server | grep "custom object files"
   ```

   It reads *Found 1 custom object files in config directory: ['fitness_objects.yml']*.
3. In the Uderia platform: **Anatomy** → **MCP Servers** → **Test** on your server's card.

**Checkpoint.** The card reads **Connection successful! Found N tools.** — one more than before this guide.

## Step 4 · Point @FIT at your server and enable the tool

@FIT was built on the demo server. Bind it to yours (skip item 2 if it already uses your server).

1. **Anatomy** → **Agent Profiles** → **Optimize** → @FIT's **More options** ⋯ → **Edit Profile**.
2. **Data sources** → **MCP server**: choose your server.
3. **Resources** → **MCP Tools & Prompts**: the lists load live from the server. Find
   `fitness_openTicketsByType` under **Available Tools** and make sure it is checked.
   - If every tool was checked when you last saved, the agent keeps *all* tools, and new ones arrive
     checked.
   - If you narrowed the list ([guide 10](10-control-what-the-agent-sees.md)), the agent keeps exactly the
     tools you checked — a new tool arrives **unchecked**. Check it, or press **Check All**.
4. Press **Save Profile**.

**Checkpoint.** Reopening **Edit Profile** shows `fitness_openTicketsByType` checked. If you changed the
server, the card shows **Reclassification Recommended**.

## Step 5 · Reclassify the agent

An Optimize agent does not ask the server for its catalog on every turn: it uses the catalog captured when
it was last **classified**. A tool added to the server later is not in that snapshot until you reclassify.

1. On @FIT's card press **Classification** → **Reclassify**. (The item is greyed out while the agent is not
   activated, or while it inherits its classification from another agent.)
2. Wait for the card to finish.

**Checkpoint.** The card reads **✓ Reclassification completed successfully**, and **Classification** →
**Show Results** lists `fitness_openTicketsByType`.

> **Signed agent?** If you signed @FIT ([guide 18](18-sign-attest-and-activate.md)), its tool catalog is part
> of what the deployment half covers: SIGNED now reads **changed**, and the drift line names the new tool.
> Use **Re-attest this deployment**, as guide 18 describes.

## Step 6 · Ask @FIT

Open a new session and ask:

```
@FIT How many open service tickets are there per product type?
```

Watch **Live Status**:

| Step | What you see |
|---|---|
| **Tool Surface** | `fitness_openTicketsByType` among the offered tools: its name shares *open*, *ticket* and *type* with the question |
| **Tool Execution Intent** | The call to `fitness_openTicketsByType`, with no SQL argument — the SQL lives on the server |
| **Tool Execution Result** | The rows below |

The data of `fitness_db` (as of December 2026) — 35 open tickets across 12 product types:

| ProductType | OpenTickets |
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

**Checkpoint.** The answer names **Stationary Bike** with **7** open tickets as the largest group, and the
counts add up to 35.

The planner may still choose `base_readQuery` and write the SQL itself — the custom tool is an offer, not
an order. If it does, sharpen the tool's `description` (step 1), restart the server, and reclassify.

---

## The three rules

| Rule | Why |
|---|---|
| **Never commit a customisation into a fork of the server.** Keep the YAML in *your* repository and mount it. | Upstream's code and your tools never touch the same files. A fork kept free of your changes updates by fast-forward; a fork carrying them must be merged on every upstream release. |
| **Never edit objects inside a running container.** Change the file, then restart. | A tool edited in place exists in no repository: nobody reviews it, and the next rebuild deletes it without a trace. |
| **Grant per endpoint, and let the database account decide.** | Several server endpoints may run one image. An endpoint that does not mount the directory does not *forbid* the tool — the tool does not exist there. Within an endpoint, the account in `DATABASE_URI` decides what any tool may do; give each endpoint the account its tools need, and no more. |

The third rule follows from *The idea in one minute*: a YAML tool has no statement-type check, so a
read-only promise is kept by the account, not by the tool's name.

---

## Check it worked

- [ ] `mcp-objects/fitness_objects.yml` is in your repository and mounted read-only at `/config`.
- [ ] The server log names `fitness_objects.yml`; the server card's **Test** finds one tool more.
- [ ] @FIT has `fitness_openTicketsByType` checked and reclassified without error.
- [ ] @FIT's answer: Stationary Bike 7, 35 open tickets in total, through `fitness_openTicketsByType`.
- [ ] The server's database account can read `fitness_db` and cannot write.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The log has no *custom object files* line; the tool count is unchanged | The file name does not end in `_objects.yml`, `CONFIG_DIR` is not set, or the volume path is wrong | Rename the file; run `docker compose exec teradata-mcp-server ls /config` and compare |
| The file is found, but the tool is still missing | The server runs with a `PROFILE` whose tool patterns do not match `fitness_…` — YAML tools are filtered by the profile too | Run without `PROFILE` (all tools), or add a `profiles.yml` to the same directory with a profile listing `fitness_.*` next to your other patterns, and set `PROFILE` to it |
| The log reports *Failed to load YAML from …* | A YAML syntax error, usually indentation under `sql: \|` | Fix the file; the error names it |
| **Test** finds the tool, but @FIT never offers it | The agent's classification is older than the tool | Step 5 — **Classification** → **Reclassify** |
| **Reclassify** is greyed out | @FIT is not activated, or it inherits its classification | Activate it, or turn off **Inherit Classification** in the same menu |
| The tool is in **Show Results** but not among @FIT's enabled tools | You narrowed @FIT's tools earlier; the new tool is unchecked | Step 4, item 3 |
| The call fails with a database permission error | The server's account may not read `fitness_db` | Ask the DBA for `SELECT` on `fitness_db` — and only that |
| A parameter arrives as text in the SQL | The SQL contains `{…}`, so the server substitutes text instead of binding | Use `:name` for values |

## What you just used

- **`CONFIG_DIR`** — the Teradata MCP server's configuration directory; every `*_objects.yml` in it is read
  at start.
- **Custom object** — a YAML entry the server registers by its key: `tool`, `prompt`, `cube` or `glossary`.
- **Bind parameter** — `:name` in the SQL, filled as a value; `{name}` is text substitution.
- **Classification** — the catalog snapshot an Optimize agent plans with; **Reclassify** refreshes it.
- **The database account** — the boundary: what it may not do, no tool on that server can do.

## Next

| Where to | Why |
|---|---|
| [10 · Control what the agent sees](10-control-what-the-agent-sees.md) | Narrow @FIT's tools to the ones it needs, and deny the rest |
| [18 · Sign, attest and activate](18-sign-attest-and-activate.md) | Record @FIT's new make-up in its signature |
| [25 · Use the Uderia platform as an MCP server](25-use-the-uderia-platform-as-an-mcp-server.md) | The other direction: offer your agents as tools to other MCP clients |
| [Multi-source agents](../../Architecture/MULTI_SOURCE_ARCHITECTURE.md) | Keep the demo server and add yours as a second source of the same agent |

All guides are listed in the [how-to index](README.md).
