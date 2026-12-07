# 26 · Automate with n8n, Airflow or Flowise

> **Track 6 — Integration and automation** · about 40 minutes · after [guide 24](24-drive-an-agent-from-the-rest-api.md)

By the end of this guide you will have:

- a base URL and an access token that a workflow tool can use — also from inside a Docker container;
- **n8n** asking **@FIT** a question with the imported *Uderia Simple Query* workflow, polling until the
  answer is there;
- **Airflow** running a list of questions against @FIT in one session with the `tda_00_execute_questions` DAG;
- **Flowise** answering in its chat window through the *TDA Conversation* agent flow;
- a list of what each shipped template still gets wrong, and the setting that fixes it.

```mermaid
flowchart LR
    A[1 · Token, id, address] --> B[2 · n8n]
    A --> C[3 · Airflow]
    A --> D[4 · Flowise]
    B --> E[5 · Clean up]
    C --> E
    D --> E
```

You need only the tool you use: do step 1, then step 2, 3 or 4.

---

## The idea in one minute

All three tools speak the REST contract of [guide 24](24-drive-an-agent-from-the-rest-api.md) — nothing
else. The templates differ only in where the three calls live:

```mermaid
sequenceDiagram
    participant W as Workflow tool
    participant P as Uderia platform
    W->>P: POST /api/v1/sessions  {profile_id}
    P-->>W: 201 {session_id}
    W->>P: POST /api/v1/sessions/<session_id>/query  {prompt, profile_id}
    P-->>W: 202 {task_id, status_url}
    loop until status is complete, error or cancelled
        W->>P: GET /api/v1/tasks/<task_id>
    end
    P-->>W: {status, result: {final_answer_text, ...}}
```

| Tool | Template | The three calls live in | Good for |
|---|---|---|---|
| n8n | `docs/n8n/workflows/simple-query-ultraclean.json` | three **HTTP Request** nodes | Chaining an answer into mail, chat or a database |
| Airflow | `docs/Airflow/scripts/tda_00_execute_questions.py` | three Python tasks | A batch of questions inside an existing data pipeline |
| Flowise | `docs/Flowise/scripts/TDA Conversation Agents.json` | one **Custom Function** node | A chat front end of your own |

Three rules from guide 24 decide whether a template works:

| Rule | What breaks without it |
|---|---|
| Send `profile_id` on **every** call — session and query | The session falls back to your *default* agent and is refused if that one is not activated |
| Only **activated** agents answer over REST | `403` with `profile_not_activated` before anything runs |
| Never put `@FIT` in the prompt | The tag does not select the agent over REST; it is stored as part of the question |

None of the shipped templates puts a tag into the prompt. Several do not send `profile_id` when they open
the session — each step below says what to set.

> **Inside the platform?** A recurring question needs no external tool:
> [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) runs it with the Task
> Scheduler, and [Guide 14 · Build a flow](14-build-a-flow.md) chains agents visually. Use n8n, Airflow or
> Flowise when the answer must travel on into systems they already connect.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and its **Activate for Consumption** toggle is on.
- Your **default** agent (the filled star in **Anatomy** → **Agent Profiles**) is activated too — some
  templates open their sessions for it.
- [Guide 24](24-drive-an-agent-from-the-rest-api.md): you know how to create an access token and copy a
  profile id.
- A running n8n, Airflow 3, or Flowise with Agentflow V2 — whichever you use. The Airflow DAG imports
  `airflow.sdk` and needs Airflow 3; the Flowise file uses Agentflow V2's **Start** and **Custom Function** nodes.

Everything on the Uderia side of this guide is part of the public core.

---

## Step 1 · Prepare the token, the id and the address

1. **Token.** **Anatomy** → **Advanced** → **Access Token Management** → **Create Token**. Create one token
   per tool — `n8n`, `airflow`, `flowise` — so you can revoke one without the others. Copy each in the
   **Token Created!** dialog; it is shown once.
2. **Profile id.** **Anatomy** → **Agent Profiles** → **Optimize** → the copy icon on the **@FIT** card
   (**Copy Profile ID**).
3. **Address.** Pick the base URL the *tool* uses to reach the platform:

   | Where the tool runs | Base URL |
   |---|---|
   | On the same machine, not in a container | `http://localhost:5050` |
   | In a container, platform on the host (Docker Desktop) | `http://host.docker.internal:5050` |
   | In a container, platform on the host (Linux) | the host's address, for example `http://192.168.1.100:5050` |
   | In a container on the same Docker network as the platform's container | `http://<container name>:5050`, for example `http://uderia-v1-29:5050` |
   | Anywhere else | the address your reverse proxy publishes, for example `https://uderia.example.com` |

   Inside a container, `localhost` is the container itself, not your machine. A platform started with
   `python -m trusted_data_agent.main` listens on `127.0.0.1` only; for a container on the host to reach
   it, start it with `--host 0.0.0.0` — and keep port 5050 closed to networks you do not trust. The
   platform's own `docker-compose.yml` already listens on `0.0.0.0` and publishes port 5050.

4. **Test from where the tool runs** (inside its container, if it has one):

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' "<base URL>/api/v1/auth/me" \
     -H "Authorization: Bearer tda_..."
   ```

**Checkpoint.** `200`. A `401` is a token problem; a connection error or a timeout is an address problem.

## Step 2 · n8n — the Simple Query workflow

The shipped workflow **Uderia Simple Query** (`simple-query-ultraclean.json`, seven nodes) opens a session,
submits the question, waits eight seconds and fetches the task once. The steps below add what it lacks:
the token, `profile_id` on the session, and a loop that waits for the answer.

### 2a · Import

1. In n8n: open a new workflow → the **⋮** menu (top right) → **Import from File** →
   `docs/n8n/workflows/simple-query-ultraclean.json`.

**Checkpoint.** The editor shows **Manual Trigger** → **Set Config** → **Prepare Prompt** →
**Create Session** → **Submit Query** → **Wait** → **Get Result**.

Use the *ultraclean* file. The other JSON files in that folder are earlier versions; the n8n notes
([IMPORT_STATUS](../../n8n/IMPORT_STATUS.md)) record that the complex ones fail to open after import.

### 2b · Credential

Create one credential and attach it to the three HTTP Request nodes **Create Session**, **Submit Query** and
**Get Result**: in each node set **Authentication** to the generic credential type **Header Auth**, and
create (once) a credential named `Uderia API Token` with

| Field | Value |
|---|---|
| Name | `Authorization` |
| Value | `Bearer tda_...` — the word `Bearer`, one space, the token |

### 2c · Settings

| Node | Field | Set to |
|---|---|---|
| **Set Config** | `profile_id` | @FIT's id. If the field is missing after import, add it (type String) |
| **Set Config** | `query` | `How many service tickets are there per status (open, in progress, closed)?` |
| **Create Session** | URL | `<base URL>/api/v1/sessions` (the template says `https://tda.uderia.com`) |
| **Create Session** | Send Body → JSON | `{{ { "profile_id": $json.profile_id } }}` (the template sends no body) |
| **Submit Query** | URL | `<base URL>/api/v1/sessions/{{ $json.session_id }}/query` |
| **Get Result** | URL | `<base URL>/api/v1/tasks/{{ $json.task_id }}` |

**Submit Query** already sends the output of **Prepare Prompt** — `{prompt, profile_id}` — as its body;
leave it as it is.

### 2d · Wait for the answer

One eight-second wait is too short for most Optimize turns: **Get Result** then shows `"status":
"processing"`. Add a loop:

1. After **Get Result**, add an **If** node with one boolean condition:
   `{{ ['pending', 'processing'].includes($json.status) }}` *is true*.
2. Connect the If node's **true** output back to **Wait**.
3. Leave the **false** output for what follows — it carries the finished task.

The loop works because each task object carries its own `task_id`, which **Get Result** reads. Build the
loop in the editor; the n8n notes record that importing workflows with loops failed.

### 2e · Run

Press **Execute Workflow**.

**Checkpoint.** The nodes turn green; the loop runs until the If node's **false** output fires. Its data
holds `"status": "complete"` and `result.final_answer_text` with **35** open, **24** in progress and
**41** closed tickets — **100** in total. *(Values as of December 2026.)* In **Reasoning** a new session
holds the turn, the question tagged **Rest Call**.

To use the answer downstream, read `result.final_answer_text` (plain text) or `result.final_answer`
(HTML); `result.turn_input_tokens` and `result.turn_output_tokens` carry the token counts.

### The other two n8n templates

| Template | Change before you use it |
|---|---|
| `scheduled-report-ultraclean.json` (**Daily at 8 AM**) | Neither request sends `profile_id`: add the Create Session body from 2c, and put `"profile_id"` into the JSON of **Submit Report Query** beside `"prompt"`. Replace the prompt — it asks about inventory below 10 units. Add the loop from 2d after **Get Report** |
| `slack-integration-ultraclean.json` (webhook `uderia-slack`) | The same `profile_id` changes. The body of **Submit Query** is built by pasting the Slack text into a JSON string, which breaks on a quotation mark: use `{{ { "prompt": $('Parse Slack Command').item.json.prompt, "profile_id": "<FIT id>" } }}`. The webhook answers only after the turn, while Slack expects a slash command's reply within three seconds — reply at once and post the answer later to the `responseUrl` the parse node keeps |

## Step 3 · Airflow — the question-list DAG

The DAG `tda_00_execute_questions` reads `questions.txt`, opens one session, and asks the questions one
after another in that session — so a later question can build on an earlier one.

### 3a · Install

Copy both files into your Airflow `dags` folder, side by side:

- `docs/Airflow/scripts/tda_00_execute_questions.py`
- `docs/Airflow/scripts/questions.txt`

Replace the contents of `questions.txt` (one question per line; `#` starts a comment):

```text
# @FIT — sales of the demo database
How many sales were recorded in 2023, and what was their total amount?
Which month had the highest total?
```

### 3b · Connection and Variables

| Airflow item | Key | Value |
|---|---|---|
| Connection (**Admin** → **Connections**) | Connection Id `tda_api_conn` | **Host**: the full base URL with its scheme, for example `http://localhost:5050`. The DAG uses the Host field as typed and adds `/api/v1/…` |
| Variable (**Admin** → **Variables**) | `tda_api_key` | the access token — required |
| Variable | `tda_profile_id` | @FIT's id — sent as `profile_id` with every question |
| Variable | `tda_session_id` | leave unset: each run opens a new session. Set it to an existing session id to continue that session across runs |

The DAG opens its session **without** `profile_id`, so it is checked against your default agent: keep the
default activated (it is, if you set it with the star). With `tda_session_id` set, no session is opened.

### 3c · Run

Wait until the scheduler has parsed the DAG (the questions are read at parse time), then trigger
`tda_00_execute_questions`. It has no schedule of its own (`schedule=None`); add one when it works.

**Checkpoint.** The run shows `get_api_key` → `get_or_create_session` → `submit_Q1` → `wait_for_Q1` →
`submit_Q2` → `wait_for_Q2`, all green. The log of `wait_for_Q1` ends with `RESULT:` and the task result:
its `final_answer_text` gives **100** sales totalling **90,801.15**; `wait_for_Q2` names **October** with
**15,116.94**. *(Values as of December 2026.)* Both turns are in one session in **Reasoning**.

| Know this | Why |
|---|---|
| `wait_for_Q…` fails on status `error` or `cancelled` | The task raises *TDA Task failed with status: …*; the reason is in **Reasoning**, or in `result.error` |
| The poll has no time limit | A stuck turn holds its worker. Set an Airflow `execution_timeout`, or cancel the turn (`POST /api/v1/tasks/<task_id>/cancel`) |
| The session and submit tasks print each request's headers to the task log | The `Authorization` header is among them. Airflow normally masks the values of Variables whose names look secret, such as `tda_api_key` — check one log before you share logs, and use a token made for Airflow alone |

## Step 4 · Flowise — the TDA Conversation agent flow

The flow has four nodes: **Start** → **TDA Request** (session, query, poll every 2 seconds for up to 12
minutes) → **Response Extractor** → **Formatter**, which writes the chat reply.

### 4a · Import

Create a new agent flow in Flowise and load `docs/Flowise/scripts/TDA Conversation Agents.json` into it
(the flow's settings menu offers loading from a file).

**Checkpoint.** The canvas shows the four nodes in a row.

### 4b · Flow State

Open the **Start** node. Its Flow State holds four keys; set them all — the file ships with values from
another installation:

| Key | Shipped value | Set to |
|---|---|---|
| `baseUrl` | `http://localhost:5050` | your base URL from step 1 |
| `apiToken` | empty | the access token (`tda_...`), without `Bearer` — the flow adds it |
| `sessionId` | a session id of another installation | a session **you open for @FIT** — see below |
| `profileId` | `profile-1763993711628-vvbh23q09` | @FIT's id |

**Open the session yourself.** When `sessionId` is empty, **TDA Request** opens one with a JSON
`Content-Type` header but no body; the platform cannot read that request and answers `500`
*Failed to create session.* Open the session with one call instead — this also names @FIT, which the flow
would not:

```bash
curl -s -X POST "<base URL>/api/v1/sessions" \
  -H "Authorization: Bearer tda_..." -H "Content-Type: application/json" \
  -d '{"profile_id": "<FIT id>"}'
```

Put the returned `session_id` into `sessionId`. Every chat message now goes to that session, with
`profile_id` = @FIT's id — so a follow-up question knows the earlier ones.

*Alternative:* in your imported copy, give the session request in **TDA Request** a body — after
`headers: HEADERS` in the `POST /api/v1/sessions` call, add
`, body: JSON.stringify({ profile_id: $profileId })` — and leave `sessionId` empty. Each message then opens
its own session for @FIT.

### 4c · Chat

Save the flow, open its chat and ask:

```text
Which customer has the highest total purchase amount?
```

**Checkpoint.** The reply begins **Answer:** and names **Mikhail Smirnov** with **6,999.00** (a single
purchase), followed by **Key Observations** and **Synthesis** where the agent wrote them. *(Values as of
December 2026.)*

| Know this | Why |
|---|---|
| The reply is built from the turn's spoken-summary fields (`result.tts_payload`) | An Optimize turn that ends in a final report fills them. For other agents, or a turn without one, the reply is **empty**: in **Response Extractor**, use `result.final_answer_text` as `direct_answer` when `tts_payload` is missing |
| An error also shows as an empty reply | **TDA Request** returns `{error: "Error: …"}`, which the Formatter does not print. Open the execution details of **TDA Request** to read it |
| A session the flow opens is not kept | The flow does not write a new session id back to the Flow State, so with the alternative above each message starts afresh |

## Step 5 · Clean up

For every token you no longer need: **Anatomy** → **Advanced** → **Access Token Management** → **Revoke**.
A workflow that still uses it fails with `401` on its first call.

**Checkpoint.** The revoked cards show a **Revoked** badge.

---

## Check it worked

- [ ] `curl … /api/v1/auth/me` from where the tool runs answered `200`.
- [ ] n8n: the loop ended on `complete`; `result.final_answer_text` gave **35** / **24** / **41** tickets.
- [ ] Airflow: `wait_for_Q1` logged **100** sales and **90,801.15**; `wait_for_Q2` named **October**, in the same session.
- [ ] Flowise: the chat answered **Mikhail Smirnov**, **6,999.00**.
- [ ] Every turn appears in **Reasoning**, its question tagged **Rest Call**, run by @FIT.
- [ ] No prompt contains `@FIT`; `profile_id` carries the agent.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `401` `{"error": "Authentication required"}` | No `Authorization` header, a missing `Bearer `, or an expired or revoked token | n8n: check the credential's value; Airflow: `tda_api_key`; Flowise: `apiToken` without `Bearer` |
| `403` with `profile_not_activated` on **session** creation | The template opened the session without `profile_id`, and your default agent is not activated | n8n: add the Create Session body (2c). Airflow: activate the default agent, or make @FIT the default with the star |
| `403` with `profile_not_activated` on the **query** | @FIT is not activated | Switch on **Activate for Consumption** on its card |
| `403` with `profile_not_found` | The id is not one of the token user's agents — for example the Flowise file's shipped `profileId` | Copy @FIT's id again (step 1) |
| `400` *No default profile configured for this user. …* | The session was opened without `profile_id` and the token's user has no default agent | Send `profile_id`, or set a default with the star |
| `404` *Session '…' not found.* | A reused session id that does not exist for this user — Flowise's shipped `sessionId`, or a stale `tda_session_id` | Clear it |
| Connection refused, or a timeout | The tool cannot reach the base URL — `localhost` inside a container, or the platform listening on `127.0.0.1` | Step 1, the address table |
| n8n **Get Result** shows `"status": "processing"` | One fixed wait, no loop | Add the loop (2d) |
| The status ends `error`, `result.error` begins *Rate limit exceeded:* or *Token quota exceeded:* | The token user's consumption limit was reached | Wait, or ask an administrator: **Administration** → **Quotas** |
| The answer is about another database or agent | No `profile_id` on the query: the default agent answered | Set the profile id (n8n **Set Config**, Airflow `tda_profile_id`, Flowise `profileId`) |
| The question shows `@FIT` in **Reasoning** | A tag was typed into the prompt | Remove it; `profile_id` selects the agent |
| Flowise answers with nothing | An error, or a turn without `tts_payload` | Step 4c, the table |
| Flowise: **TDA Request** output reads *Session Create Failed: … Failed to create session.* | `sessionId` is empty, and the flow's session request has a JSON header but no body | Open the session yourself, or add the body (step 4b) |

## What you just used

- **Three-call pattern** — open a session, submit a question, poll the task until it is final; every tool here
  is a different place to put those calls.
- **Access token** — one per tool, revocable one by one.
- **`profile_id`** — the agent choice; sent with the session and with every question.
- **Base URL** — the platform's address *as the tool sees it*; inside a container that is not `localhost`.
- **Activation firewall** — only activated agents answer, the default agent included when a session is
  opened without `profile_id`.

## Next

| Where to | Why |
|---|---|
| [n8n integration notes](../../n8n/README.md) · [Airflow DAG](../../Airflow/Airflow.md) · [Flowise flow](../../Flowise/Flowise.md) | Node-by-node descriptions of the templates. Where they differ from this guide, this guide follows the code — see the gaps above |
| [REST API reference](../../RestAPI/restAPI.md) | Every endpoint the templates could call next, including `POST /api/v1/tasks/<task_id>/cancel` |
| [Guide 25 · Use the Uderia platform as an MCP server](25-use-the-uderia-platform-as-an-mcp-server.md) | Let an assistant call @FIT as a tool instead of a workflow |
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | The same recurring question, run by the platform itself |
| [Guide 30 · Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) | What automated turns cost, and how limits are set per user |

All guides are listed in the [how-to index](README.md).
