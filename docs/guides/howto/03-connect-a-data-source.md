# 03 · Connect a data source

> **Track 1 — Getting started** · about 10 minutes · after [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- a **tested connection** to a live Teradata database through an MCP server — the public, read-only
  Uderia demo, already in your configuration;
- an understanding of what a connection gives an agent: **tools**, **prompts**, and the boundary that
  keeps them safe;
- the know-how to add **your own** MCP server, remote or local.

The next guide, [04 · Build your first data agent](04-build-your-first-data-agent.md), puts this
connection to work.

---

## The idea in one minute

An agent never talks to a database directly. It talks to an **MCP server** — a service that speaks the
Model Context Protocol — and the server offers **tools** (callable functions such as *list the tables of a
database* or *run this read-only query*) and **prompts** (ready-made multi-step workflows).

```mermaid
flowchart LR
    U[Agent on the Uderia platform] -- tool call --> M[MCP server]
    M -- SQL as the server's DB account --> D[(Database)]
    D -- rows --> M -- result --> U
```

Two consequences shape everything that follows:

- **The server decides what exists.** An agent can only call the tools its server offers.
- **The database account decides what is allowed.** The server runs every statement as *its own*
  database identity. Whatever that account may not do, no agent can do through it — which is why the
  demo is safe to share: its account can only read.

In the configuration screens, MCP servers are **user-configured data sources** (Anatomy → MCP Servers).
They are distinct from *platform connectors* — browser, files, web search, mail — which an administrator
governs under Components → Connectors.

---

## Before you start

- Guide 01 done: you can sign in and have one LLM configuration that passes its test.
- Outbound access from the machine running the platform to `uderia.com`, port **8888**.

---

## Part A — The demo database

### Step 1 · Find the connection

Open **Anatomy** → **MCP Servers**. Your account starts with one card:

| Field | Value |
|---|---|
| Name | **Uderia demo — read-only (fitness_db)** |
| Transport | HTTP (Streamable HTTP) |
| Host · Port · Path | `uderia.com` · `8888` · `/mcp` |

It is the connection every starter agent in your configuration uses.

### Step 2 · Test it

Press **Test** on the card.

**Checkpoint.** The card reads **Connection successful! Found 47 tools.** (The exact number may change
as the demo server evolves; any count above zero means the connection works.)

The test opens a real MCP session — the same one an agent uses — and asks the server for its catalog.

### Step 3 · See what it offers

The demo is a stock [Teradata MCP server](https://github.com/Teradata/teradata-mcp-server) in front of a
small retail database for a fitness-equipment shop, `fitness_db`. Its five business tables:

| Table | What it holds |
|---|---|
| `Customers` | 100 customers: name, contact, city, state, registration date |
| `Products` | 100 products: name, type (treadmill, rower, wearable …), brand, price, stock |
| `Sales` | 100 sales in 2023: customer, date, total, salesperson |
| `SaleDetails` | 103 line items of those sales: product, quantity, unit price |
| `ServiceTickets` | 100 support tickets: product, issue, status (Open · In Progress · Closed) |

Two further tables in the database (`UDERIA_ACT_Customers`, `campaign_scratch`) belong to the platform's own test campaigns; ignore them.

Its tools come in families, named by prefix:

| Prefix | Family | Examples |
|---|---|---|
| `base_` | Discover and query | `base_databaseList`, `base_tableList`, `base_columnDescription`, `base_readQuery` |
| `qlty_` | Data quality | `qlty_missingValues`, `qlty_univariateStatistics`, `qlty_distinctCategories` |
| `dba_` | Administration | `dba_databaseSpace`, `dba_tableSqlList`, `dba_resusageSummary` |
| `sec_` | Permissions | `sec_userDbPermissions`, `sec_userRoles` |
| `graph_` | Lineage and dependencies | `graph_traceLineage`, `graph_findRootObjects` |
| `plot_` | Server-side charts | `plot_line_chart`, `plot_pie_chart` |

…and twelve prompts, among them `base_tableBusinessDesc` (describe a table in business terms) and
`qlty_databaseQuality` (a quality report for a whole database).

You will see the full catalog in the **Resource Panel** once an agent that uses this server is running —
that is the first step of guide 04.

> **Read-only, by account.** The demo server's database account holds no write rights, and the server
> exposes no write tool. A question like *"delete the closed tickets"* fails at the database, whatever an
> agent plans. That is the boundary to reproduce on your own servers: grant the MCP server's account only
> what its agents should be able to do.

---

## Part B — Your own MCP server

Skip this part if the demo is all you need for now.

### Option 1 · A remote server (HTTP or SSE)

Use this for a server that runs as a service — for example your own Teradata MCP server (follow its
README to start it; note the host, port and path it listens on).

1. **Anatomy** → **MCP Servers** → **+ Add Server**.
2. Choose the **Transport Type**:
   - **HTTP** — Streamable HTTP, the current MCP transport; path usually `/mcp`.
   - **SSE** — the legacy streaming transport; path usually `/sse`.
3. Fill in **Server Name**, **Host**, **Port** and **Path**.
4. Press **Add**, then **Test** on the new card.

**Checkpoint.** *Connection successful! Found N tools.*

> The connection is made to `http://<host>:<port><path>`. For a server that only answers HTTPS, put a local
> proxy or port in front of it.

### Option 2 · A local server (STDIO), by import

A STDIO server is a program the platform starts as a subprocess — useful for local tools. The **+ Add Server**
dialog offers HTTP and SSE only; a STDIO server is added by **import**.

As a zero-infrastructure example, the reference *time* server (it needs [`uv`](https://docs.astral.sh/uv/) on
the machine running the platform):

1. **Anatomy** → **MCP Servers** → **Import from server.json**.
2. Paste:

   ```json
   {
     "mcpServers": {
       "time": {
         "command": "uvx",
         "args": ["mcp-server-time", "--local-timezone=Europe/Berlin"],
         "env": {}
       }
     }
   }
   ```

3. Press **Import Server**, then **Test** on the new card.

This is the Claude Desktop format, so you can paste the `mcpServers` block of an existing
`claude_desktop_config.json` as it is. The official MCP registry format (`server.json`) is accepted too; the
[User Guide](../USER_GUIDE.md#mcp-server-import-capability) shows both.

> **When a server's catalog changes later.** An Optimize agent plans from the snapshot of its server's
> tools taken when it was classified. After a server gains or loses a tool, press **Classification** →
> **Reclassify** on the agent's card so it sees the change —
> [guide 27](27-add-a-tool-without-forking-the-mcp-server.md) walks through it.

---

## Check it worked

- [ ] The demo card reads *Connection successful! Found … tools.*
- [ ] You can name the five business tables of `fitness_db` and two tool families.
- [ ] You can explain why no agent can write through the demo connection.
- [ ] *(Part B)* Your own server's card passes its test.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `Connection failed: Cannot reach server at uderia.com:8888` | Outbound port 8888 is blocked (common on corporate networks) | Allow it, or run the platform from a network that does; check with `curl -I http://uderia.com:8888/mcp/` from the same machine |
| The test passes but finds 0 tools | The server answered but exposes nothing to this client | Check the server's own configuration and logs |
| `Connection test failed: … Check if command is installed and executable` | A STDIO command (`uvx`, `npx`, `python`) is not on the platform's `PATH` | Install it for the account that runs the platform; in Docker, install it in the image |
| Your server works in a browser but not here | Wrong transport or path: `/mcp` is Streamable HTTP, `/sse` is SSE | Edit the card, switch the transport tab, test again |
| Your server is HTTPS-only | The client connects over plain HTTP | Expose it through a local proxy or an internal HTTP port |
| Deleting a server warns about collections or archives sessions | Planner repositories and past sessions refer to the server | Expected: the platform shows what the deletion affects before it happens |

## What you just used

- **MCP server** — the boundary between agents and a system: it decides *which tools exist*; its account
  decides *what is permitted*.
- **Tools** and **prompts** — the server's catalog. An agent's own configuration narrows it further (guide 04).
- **Transports** — Streamable HTTP for services, SSE for older servers, STDIO for local programs.

## Next

| Where to | Why |
|---|---|
| [04 · Build your first data agent](04-build-your-first-data-agent.md) | Turn this connection into an Optimize agent that answers questions about `fitness_db` |
| [Multi-source agents](../../Architecture/MULTI_SOURCE_ARCHITECTURE.md) | One agent, several servers — and the rules that keep their results apart |

All guides are listed in the [how-to index](README.md).
