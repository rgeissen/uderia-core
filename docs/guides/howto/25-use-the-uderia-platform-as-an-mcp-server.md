# 25 · Use the Uderia platform as an MCP server

> **Track 6 — Integration and automation** · about 20 minutes · after [guide 24](24-drive-an-agent-from-the-rest-api.md)

By the end of this guide you will have:

- started the platform's **MCP server** and seen which **tools** it offers your token;
- asked **@FIT** a question through the **`ask_profile`** tool — first from a terminal, then from **Claude Desktop**;
- the same connection for **VS Code**, over STDIO or over HTTP;
- chosen the **tool surface** a consumer sees, and know how to switch the connection off again.

```mermaid
flowchart LR
    A[1 · Check activation] --> B[2 · Create a token]
    B --> C[3 · Find the Python]
    C --> D[4 · Test from a terminal]
    D --> E[5 · Connect Claude Desktop]
    E --> F[6 · Ask @FIT]
    F --> G[7 · VS Code]
    G --> H[8 · Narrow and revoke]
```

---

## The idea in one minute

The Uderia platform usually *consumes* MCP servers: it calls the demo database's tools. It can also *be*
an MCP server: another assistant — Claude Desktop, VS Code, your own agent — then calls one of your
agents as a tool, and gets back the answer that agent's full pipeline produced, with the same checks a
chat or REST turn gets.

The MCP server is a small separate process. It holds no logic of its own: each tool call becomes the
REST calls of [guide 24](24-drive-an-agent-from-the-rest-api.md) — session, query, poll — made with
**your access token**.

```mermaid
sequenceDiagram
    participant C as MCP client (Claude Desktop, VS Code)
    participant M as Uderia MCP server
    participant P as Uderia platform (REST)
    C->>M: ask_profile(prompt, profile="FIT")
    M->>P: GET /api/v1/profiles  (tag FIT → profile id)
    M->>P: POST /api/v1/sessions
    M->>P: POST /api/v1/sessions/<id>/query  {prompt, profile_id}
    loop every 2 seconds, up to 180 seconds
        M->>P: GET /api/v1/tasks/<task_id>
    end
    P-->>M: final_answer_text
    M-->>C: the answer as text
```

Four facts follow from that design:

| Fact | Consequence |
|---|---|
| Every call runs as the **token's user** | The client sees that user's agents and nothing else; quotas and answer checks apply as for any REST turn |
| The **activation firewall** applies | `ask_profile` reaches only activated agents — and it opens each session for your **default** agent, so that one must be activated too |
| Each `ask_profile` call opens a **new session** | The agent does not remember the previous call. Put the context into the question |
| The **tool surface** is clamped to the token's tier | A `user`-tier token never sees developer or admin tools, whatever the launch option says |

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and is activated.
- [Guide 24](24-drive-an-agent-from-the-rest-api.md): you know how to create an access token.
- The platform runs at `http://localhost:5050`, and you run the MCP server **on the same machine, from the
  Python environment the platform was installed into** (`pip install -r requirements.txt` and
  `pip install -e .` bring the `fastmcp` and `mcp` packages it needs). Another address works too: set it in
  `UDERIA_BASE_URL` below.
- Claude Desktop, or VS Code with an MCP-capable chat, for steps 5–7. Step 4 needs neither.

Everything in this guide is part of the public core. Two of the tools you will see — `list_data_products`
and `query_data_product` — serve signed data products, which need the OBDA-READ component of the
enterprise package; elsewhere they return an error. `ask_profile` does not depend on them.

---

## Step 1 · Check that @FIT and your default agent are activated

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **@FIT** card, the **Activate for Consumption** toggle is on.
3. Find your **default** agent — the card with the filled star — and check that its toggle is on as well.
   A default set with the star is always activated; one set another way, for example over REST, may not be.

**Checkpoint.** Both toggles are on. Typing `@` in the question box of **Reasoning** lists both agents.

> **Why the default matters here.** `ask_profile` opens its session *without* naming an agent, so the
> platform checks the session against your default agent. Only then does it send the question with @FIT's
> `profile_id`. An unactivated default stops the call before @FIT is asked.

## Step 2 · Create an access token for the MCP client

1. **Anatomy** → **Advanced** → **Access Token Management** → **Create Token**.
2. **Token Name**: `mcp-desktop`. **Expiration**: keep **90 days**. Press **Create Token**.
3. In the **Token Created!** dialog press **Copy**, then **Close**.

**Checkpoint.** An **Active** card named **mcp-desktop** is in the list.

Use one token per client. Then the client's calls are visible per token (**Last Used**, **Uses**), and you
can cut one client off without touching the others.

## Step 3 · Find the Python that runs the platform

An MCP client starts the server as a subprocess, often without your shell's `PATH`. Give it the full path
of the Python interpreter of the platform's environment. With that environment activated:

```bash
python -c "import sys, trusted_data_agent; print(sys.executable)"
```

**Checkpoint.** One line with a full path, for example
`/Users/you/miniconda3/envs/uderia312/bin/python` or `/Users/you/uderia/venv/bin/python`. A
`ModuleNotFoundError` means this is not the platform's environment: activate the right one, or run
`pip install -e .` in the platform folder.

Keep the path and the token at hand:

```bash
export UDERIA_PYTHON="/full/path/to/python"     # from this step
export UDERIA_ACCESS_TOKEN="tda_..."            # from step 2
export UDERIA_BASE_URL="http://localhost:5050"
```

## Step 4 · Test the MCP server from a terminal

Before a desktop client is involved, talk to the server with a few lines of Python. The script starts the
server exactly as Claude Desktop will (STDIO), lists its tools and asks @FIT one question.

Save as `mcp_check.py`:

```python
"""mcp_check.py — start the Uderia MCP server over STDIO, list its tools, ask @FIT one question."""
import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

QUESTION = "How many service tickets are there per status (open, in progress, closed)?"


async def main() -> None:
    server = StdioServerParameters(command=sys.executable,
                                   args=["-m", "trusted_data_agent.mcp_server"],
                                   env=dict(os.environ))
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("tools:", [t.name for t in tools.tools])
            result = await session.call_tool("ask_profile", {"profile": "FIT", "prompt": QUESTION})
            print("error:" if result.isError else "answer:", result.content[0].text)


asyncio.run(main())
```

Run it with the platform's Python:

```bash
"$UDERIA_PYTHON" mcp_check.py
```

**Checkpoint.** First the server's own start-up line, then the tool list, then — after the turn ran, a few
seconds to a minute — @FIT's answer:

```text
Uderia MCP server → http://localhost:5050 | profile=all clamped to token tier 'admin' | tools: [...] (transport=stdio)
tools: ['ask_profile', 'list_profiles', 'list_data_products', 'query_data_product', ...]
answer: ... 35 open, 24 in progress and 41 closed ...
```

The answer gives **35** open, **24** in progress and **41** closed tickets — **100** in total. *(Values as of
December 2026.)* How many tools you see depends on your tier — see step 8. Open **Reasoning**: the turn is
there in a new session, its question tagged **Rest Call**, with the full trace in Live Status.

> **Read the start-up line.** At start the server asks the platform which tier the token has (`GET
> /api/v1/auth/me`) and clamps the tool list to it. If the platform is not reachable at that moment, the
> server falls back to the `user` tools — and keeps them for its whole life. Start the platform first; after
> a wrong start, restart the client.

## Step 5 · Connect Claude Desktop

Claude Desktop reads its MCP servers from `claude_desktop_config.json` (in Claude Desktop:
**Settings** → **Developer** → **Edit Config**). The file lives at
`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS and
`%APPDATA%\Claude\claude_desktop_config.json` on Windows.

Add an entry under `mcpServers` — keep any entries already there:

```json
{
  "mcpServers": {
    "uderia": {
      "command": "/full/path/to/python",
      "args": ["-m", "trusted_data_agent.mcp_server", "--profile", "user"],
      "env": {
        "UDERIA_ACCESS_TOKEN": "tda_...",
        "UDERIA_BASE_URL": "http://localhost:5050"
      }
    }
  }
}
```

| Key | Value |
|---|---|
| `command` | The full path from step 3 |
| `args` | Runs the server module. `--profile user` offers the four consumer tools — enough to ask agents (step 8 explains the others) |
| `UDERIA_ACCESS_TOKEN` | The token from step 2. Required: without it every tool call fails |
| `UDERIA_BASE_URL` | The platform's address. Default `http://localhost:5050` |

Save the file and restart Claude Desktop completely (quit it, not only close the window).

**Checkpoint.** Claude Desktop lists a server **uderia** with four tools: `ask_profile`, `list_profiles`,
`list_data_products`, `query_data_product`.

> The token now sits in a plain file in your home folder. Treat that file like the token: it acts as you.

## Step 6 · Ask @FIT through ask_profile

In a new Claude Desktop chat, write:

```text
Use the uderia ask_profile tool with profile FIT to find out how many service tickets
there are per status, and tell me what you got back.
```

Claude calls `ask_profile` — most clients ask you to allow the call first — with arguments like these:

| Argument | Value | Meaning |
|---|---|---|
| `profile` | `FIT` | The agent's tag (a leading `@` is accepted) or its profile id. Without it, your default agent answers |
| `prompt` | the question | Sent as written — the MCP server passes the tag in `profile_id`, never in the prompt |

**Checkpoint.** The tool result is @FIT's answer text — **35** open, **24** in progress, **41** closed —
and Claude's reply repeats those figures. In **Reasoning**, a new session holds the turn. *(Values as of
December 2026.)*

Two more things the client can do with the same tools:

- **Find agents.** *"List the uderia profiles."* calls `list_profiles`; each entry carries `tag`, `id`,
  `type` and `description`. It lists every agent of the token's user, activated or not — only activated
  ones answer.
- **Answer a question back.** When an agent stops to ask something, the tool result ends with a line
  `[Needs input ir-…] <question> — answer with ask_profile(answer_to="ir-…", answer="…")`. Give Claude your
  answer; it calls `ask_profile` with `answer_to` and `answer`, and the agent continues the same turn.

> **A follow-up is a new question.** Each `ask_profile` call opens a new session, so @FIT does not know
> what the previous call asked. *"And which month had the highest sales total?"* works; *"Which of those
> is oldest?"* does not.

## Step 7 · Connect VS Code

VS Code reads MCP servers from `.vscode/mcp.json` in a workspace (or from your user configuration). This
entry starts the same STDIO server and asks for the token once, instead of storing it in the file:

```json
{
  "inputs": [
    { "id": "uderia-token", "type": "promptString", "description": "Uderia access token", "password": true }
  ],
  "servers": {
    "uderia": {
      "type": "stdio",
      "command": "/full/path/to/python",
      "args": ["-m", "trusted_data_agent.mcp_server", "--profile", "user"],
      "env": {
        "UDERIA_ACCESS_TOKEN": "${input:uderia-token}",
        "UDERIA_BASE_URL": "http://localhost:5050"
      }
    }
  }
}
```

Start the server from the file (VS Code offers **Start** above the entry), paste the token when asked,
then ask in the chat's agent mode as in step 6.

**Checkpoint.** The chat's tool list contains the four **uderia** tools, and the question from step 6
returns the same three figures.

### The HTTP alternative

A client that connects by URL — or several clients on one machine — can use the Streamable HTTP transport
instead. Start the server yourself:

```bash
UDERIA_ACCESS_TOKEN="tda_..." "$UDERIA_PYTHON" -m trusted_data_agent.mcp_server \
  --transport http --port 5055 --profile user
```

| Option | Default | Meaning |
|---|---|---|
| `--transport` | `stdio` | `stdio` or `http` |
| `--host` | `127.0.0.1` | The address the HTTP server listens on |
| `--port` | `5055` | Its port |
| `--profile` | `all` (or `UDERIA_MCP_PROFILE`) | The tool surface: `user`, `developer`, `admin`, `all` |

**Checkpoint.** The terminal shows the start-up line with `(transport=http)`, then
`Uvicorn running on http://127.0.0.1:5055`. The endpoint is `http://127.0.0.1:5055/mcp`; in VS Code:

```json
{ "servers": { "uderia": { "type": "http", "url": "http://127.0.0.1:5055/mcp" } } }
```

> **The HTTP endpoint has no sign-in of its own.** It carries the one token it was started with, so whoever
> reaches the port acts as you. Keep the default `--host 127.0.0.1`; never bind it to a shared network
> address.

## Step 8 · Choose the tool surface, and switch it off

The tools come in three tiers. `--profile` picks the highest tier offered; the token's own tier caps it.

| Tier | Tools |
|---|---|
| `user` | `ask_profile` · `list_profiles` · `list_data_products` · `query_data_product` |
| `developer` | the above, plus `list_knowledge_graphs` · `list_collections` · `list_sessions` · `get_my_usage` · `list_actions` · `perform_action` |
| `admin` | the above, plus `system_usage` · `list_user_usage` |

The surface is `min(--profile, the token's tier)`. An administrator's token tier is `admin`; otherwise it
is the user's tier. An unknown `--profile` value counts as `user`.

| Launched with | `user` token | `developer` token | `admin` token |
|---|---|---|---|
| `--profile user` | 4 tools | 4 tools | 4 tools |
| `--profile developer` | 4 | 10 | 10 |
| `--profile admin` or `all` | 4 | 10 | 12 |

To give one person a consumer view and yourself the builder view, add two entries — say `uderia-user` and
`uderia-admin` — each with its own token and `--profile`. The tool list is a convenience as much as a
limit: every call is still authorised by the platform, so a tool the token may not use fails there.

`perform_action` is the only tool that can change data: it performs a signed action (enterprise package),
always previewing first. Leave developer surfaces off for clients you do not fully control.

**To switch a client off**, revoke its token: **Anatomy** → **Advanced** → **Access Token Management** →
**Revoke** on the **mcp-desktop** card. Then remove the entry from the client's configuration.

**Checkpoint.** After **Revoke**, the next `ask_profile` call fails with
*unauthorized — the Uderia access token is missing, invalid, or expired*.

---

## Check it worked

- [ ] `mcp_check.py` printed the tool list and @FIT's answer: **35** open, **24** in progress, **41** closed.
- [ ] The start-up line named the tier you expected.
- [ ] Claude Desktop (or VS Code) listed the **uderia** tools and called `ask_profile` with `profile` `FIT`.
- [ ] The answer reached the client, and the turn is in **Reasoning** tagged **Rest Call**.
- [ ] With `--profile user`, only four tools were offered.
- [ ] After **Revoke**, the client was refused.

## If something goes wrong

Tool errors reach the client as text, usually beginning `Error calling tool 'ask_profile':`.

| Symptom | Cause | Fix |
|---|---|---|
| `UDERIA_ACCESS_TOKEN is not set.` | The client started the server without the token | Add `UDERIA_ACCESS_TOKEN` to the entry's `env` (step 5); restart the client |
| `unauthorized — the Uderia access token is missing, invalid, or expired` | Mistyped, expired or revoked token | Create a new token (step 2), replace it in the entry, restart the client |
| `… failed: All connection attempts failed` | The platform is not running, or `UDERIA_BASE_URL` points elsewhere | Start the platform; check the address |
| Only four tools, although you are an administrator | The platform was not reachable when the server started, so it fell back to `user` — or the entry says `--profile user` | Start the platform first, then restart the client; check `--profile` |
| `POST /api/v1/sessions → HTTP 403` with `profile_not_activated` | Your **default** agent is not activated | Activate it, or make an activated agent the default with the star (step 1) |
| `POST /api/v1/sessions/<id>/query → HTTP 403` with `profile_not_activated` | The agent you asked for is not activated | Switch on **Activate for Consumption** on its card |
| `no profile matches 'FIT' (available: …)` | No agent of the token's user has that tag | Use a tag from the list, or call `list_profiles` |
| `task … ended with status 'error'` | The turn stopped without an answer — for example a usage limit was reached | Open the session in **Reasoning**; for limits, ask an administrator (**Administration** → **Quotas**) |
| `task … did not complete within 180s` | The turn ran longer than the MCP server waits | The turn keeps running; read its answer in **Reasoning**. Ask a narrower question |
| The server does not appear in Claude Desktop | A JSON error in the file, or `command` is not a full path to the platform's Python | Validate the JSON; repeat step 3; read Claude Desktop's MCP log |
| `No module named trusted_data_agent` in the client's log | `command` points at a Python without the platform | Use the path from step 3 |

## What you just used

- **MCP server** — `python -m trusted_data_agent.mcp_server`: a separate process that offers your agents
  to MCP clients, over STDIO (the client starts it) or Streamable HTTP (`/mcp`).
- **`ask_profile`** — the tool that asks one agent one question: tag → profile id, new session, query, poll,
  answer text.
- **`UDERIA_ACCESS_TOKEN` · `UDERIA_BASE_URL`** — the token the server acts with, and the platform it calls.
- **Tool surface** — the tools a client sees: `--profile`, capped by the token's tier.
- **Activation firewall** — the same check as for REST: only activated agents answer.

## Next

| Where to | Why |
|---|---|
| [MCP server architecture](../../Architecture/MCP_SERVER_ARCHITECTURE.md) | How the facade works, the tests behind the tier gate, the current limits |
| [REST → MCP tier matrix](../../RestAPI/MCP_TIER_MATRIX.md) | Which REST reads may become tools at which tier |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | The REST calls behind every `ask_profile` — for follow-ups in one session |
| [Guide 26 · Automate with n8n, Airflow or Flowise](26-automate-with-n8n-airflow-or-flowise.md) | The same agent in a workflow tool or a scheduler |
| [Guide 19 · Set answer gates and posture modes](19-set-answer-gates-and-posture-modes.md) | The checks every answer passes before it reaches the client |

All guides are listed in the [how-to index](README.md).
