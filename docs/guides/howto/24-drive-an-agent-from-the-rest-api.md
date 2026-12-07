# 24 · Drive an agent from the REST API

> **Track 6 — Integration and automation** · about 20 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- a long-lived **access token** for scripts, and know when a short-lived **JWT** is the better choice;
- asked **@FIT** a question from the command line — session, query, poll, answer;
- read the **answer text** and the **token counts** out of the task result;
- asked a **follow-up** in the same session;
- one **bash script** and one **Python script** you can copy, and know how to **revoke** the token.

```mermaid
flowchart LR
    A[1 · Copy @FIT's id] --> B[2 · Create a token]
    B --> C[3 · Open a session]
    C --> D[4 · Submit a question]
    D --> E[5 · Poll the task]
    E --> F[6 · Read the answer]
    F --> G[7 · Follow up]
    G --> H[8 · Script it]
```

---

## The idea in one minute

A REST turn is the same turn you run in **Reasoning** — same agent, same plan, same tools, same checks.
Only the delivery differs: the platform does not stream it to you, it runs it as a **background task**
that you poll.

```mermaid
sequenceDiagram
    participant S as Your script
    participant P as Uderia platform
    S->>P: POST /api/v1/sessions  {profile_id}
    P-->>S: 201 {session_id}
    S->>P: POST /api/v1/sessions/<session_id>/query  {prompt, profile_id}
    P-->>S: 202 {task_id, status_url}
    loop every few seconds
        S->>P: GET /api/v1/tasks/<task_id>
        P-->>S: {status: "processing", ...}
    end
    P-->>S: {status: "complete", result: {final_answer_text, ...}}
```

Three rules shape everything that follows:

| Rule | Consequence |
|---|---|
| `profile_id` selects the agent | Send it on **every** call. Without it the platform uses your *default* agent, not the session's |
| Only an **activated** agent answers over REST | An agent that is not activated is refused with `403` before anything runs |
| The prompt is sent as written | Never put `@FIT` in it — see step 4 |

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT** exists and its **Activate for Consumption**
  toggle is on.
- The platform runs at `http://localhost:5050` (otherwise, replace that address throughout).
- `curl` and `python3` on the machine that runs the scripts. The Python example in step 8 also needs
  `httpx` (`pip install httpx`; it is already installed wherever the Uderia platform is).

Everything in this guide is part of the public core.

---

## Step 1 · Copy @FIT's profile id

The API names an agent by its **profile id**, not by its tag.

1. Open **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **@FIT** card, press the small copy icon right of the purple tag (tooltip **Copy Profile ID**).

**Checkpoint.** A notification reads *Profile ID copied: profile-…*. Keep the id at hand.

> A script can also look the id up itself: `GET /api/v1/profiles` lists your agents (`id`, `tag`, …) and,
> in `active_for_consumption_profile_ids`, which of them are activated. The script in step 8 does exactly
> that, so the id never goes stale in a script.

## Step 2 · Create an access token

Every call carries a bearer token in the `Authorization` header. There are two kinds:

| | Access token | JWT |
|---|---|---|
| Looks like | `tda_` followed by 32 characters | a long `eyJ…` string |
| Get it from | **Anatomy** → **Advanced** → **Access Token Management** | `POST /api/v1/auth/login` with username and password |
| Lives | 30 days to 1 year, or **Never** expires — you choose (default 90 days) | 24 hours (`TDA_JWT_EXPIRY_HOURS`) |
| Revoke | one click, per token | no per-token revoke; it expires |
| Use for | scripts, schedulers, other systems | a quick manual test |

Create the access token:

1. Open **Anatomy** → the **Advanced** tab. Scroll to **Access Token Management**.
2. Press **Create Token**.
3. **Token Name**: `fit-script`. **Expiration**: keep **90 days**.
4. Press **Create Token**. The **Token Created!** dialog shows the token once.
5. Press **Copy**, then **Close**.

**Checkpoint.** The list shows a **fit-script** card with an **Active** badge, its first characters
(`tda_…`), **Last Used:** *Never* and **Uses:** *0*.

> **Copy your token now.** The platform stores only a hash of it; it can never be shown again. Treat it like
> a password: whoever holds it acts as you. Keep it out of source code — the scripts below read it from an
> environment variable.

Put both values into your shell:

```bash
export UDERIA_URL="http://localhost:5050"
export UDERIA_TOKEN="tda_..."                 # the token from step 2
export FIT_PROFILE_ID="profile-..."           # the id from step 1
```

*Alternative — a JWT for a quick test:*

```bash
export UDERIA_TOKEN=$(curl -s -X POST "$UDERIA_URL/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<your password>"}' \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
```

## Step 3 · Open a session

A session is one conversation. It holds the history that lets a later question say *"those"*.

```bash
curl -s -X POST "$UDERIA_URL/api/v1/sessions" \
  -H "Authorization: Bearer $UDERIA_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"profile_id\": \"$FIT_PROFILE_ID\"}"
```

**Checkpoint.** The platform answers `201` with the new session's id:

```json
{"session_id": "…"}
```

The session also appears in the session list of **Reasoning**, if you have it open. Keep the id:

```bash
export SESSION_ID="…"
```

> **Why `profile_id` here too.** Without it the session is opened for your *default* agent — and is refused
> if that agent is not activated. (The star activates the agent it makes the default, and the UI will not
> deactivate the default; this bites when the default was set another way, for example over REST.) Naming the agent removes the guesswork.

## Step 4 · Submit a question

```bash
curl -s -X POST "$UDERIA_URL/api/v1/sessions/$SESSION_ID/query" \
  -H "Authorization: Bearer $UDERIA_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"prompt\": \"How many sales were recorded in 2023, and what was their total amount?\",
       \"profile_id\": \"$FIT_PROFILE_ID\"}"
```

**Checkpoint.** The platform answers `202` at once — the turn now runs in the background:

```json
{"status_url": "/api/v1/tasks/…", "task_id": "…"}
```

```bash
export TASK_ID="…"
```

> **Never write `@FIT` in the prompt.** In the chat, the question box removes a leading `@TAG` and turns it
> into the agent choice. The REST API does neither: `profile_id` alone selects the agent, and the prompt is
> taken exactly as sent. A tag left in it does not choose @FIT — the turn runs on whichever agent
> `profile_id` (or your default) names — and the text `@FIT …` is stored as the question, embedded for
> retrieval (so a different set of stored examples comes back) and shown in the chat beside the agent's own
> badge. Send the bare question.

## Step 5 · Poll the task

```bash
curl -s "$UDERIA_URL/api/v1/tasks/$TASK_ID" -H "Authorization: Bearer $UDERIA_TOKEN" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])'
```

Repeat every few seconds until the status is final:

| `status` | Meaning | Final? |
|---|---|---|
| `pending` | Accepted, not started | no |
| `processing` | The turn is running | no |
| `complete` | The turn produced an answer | yes |
| `error` | The turn stopped without an answer; `result.error` says why | yes |
| `cancelled` | Someone cancelled it (`POST /api/v1/tasks/<task_id>/cancel`) | yes |

**Checkpoint.** After a few seconds to a minute — depending on the model — the status reads `complete`.

> A finished task is kept for 24 hours (`TDA_TASK_RETENTION_HOURS`), then a poll returns `404`. The answer
> itself stays in the session.

## Step 6 · Read the answer and the token counts

The task is a JSON object. The parts you need:

```text
{
  "task_id": "…",
  "session_id": "…",
  "status": "complete",
  "result": {
    "final_answer_text": "…",     the answer as plain text
    "final_answer": "…",          the same answer as HTML, as the chat shows it
    "turn_id": 1,                 the turn's number in the session
    "turn_input_tokens": …,       tokens sent to the LLM in this turn
    "turn_output_tokens": …,      tokens received
    "duration_ms": …,
    "collected_data": …,          the rows the tools returned
    "execution_trace": [ … ],     every tool call, with its arguments
    "checks": …                   the answer checks that ran
  },
  "events": [ … ],                the same steps Live Status shows, in order
  "intermediate_data": [ … ]      each successful tool result: {tool_name, data}
}
```

```bash
curl -s "$UDERIA_URL/api/v1/tasks/$TASK_ID" -H "Authorization: Bearer $UDERIA_TOKEN" \
  | python3 -c '
import json, sys
r = json.load(sys.stdin)["result"]
print(r["final_answer_text"])
print("tokens in/out:", r["turn_input_tokens"], "/", r["turn_output_tokens"])'
```

**Checkpoint.** The answer says **100** sales with a total of **90,801.15**, followed by the token line.
*(Values as of December 2026. All demo sales are from 2023.)*

The `events` list also carries a `token_update` event after each LLM call; its `total_input` and
`total_output` are the session's running totals.

## Step 7 · Ask a follow-up in the same session

Reuse `SESSION_ID`; send `profile_id` again.

```bash
curl -s -X POST "$UDERIA_URL/api/v1/sessions/$SESSION_ID/query" \
  -H "Authorization: Bearer $UDERIA_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"prompt\": \"Which month had the highest total?\", \"profile_id\": \"$FIT_PROFILE_ID\"}"
```

Poll the new `task_id` as in step 5.

**Checkpoint.** The answer names **October**, with **15,116.94** from 10 sales, and `result.turn_id` is
`2`. April follows with 14,414.94. *(Values as of December 2026.)*

Open the session in **Reasoning**: both turns are there — each question carries a **Rest Call** tag — with
the full trace in Live Status.

## Step 8 · Script it

### Bash

Save as `ask-fit.sh`, then run `bash ask-fit.sh` — or pass your own questions:
`bash ask-fit.sh "first question" "follow-up"`. It needs only `curl` and `python3`, and finds @FIT's id
by its tag.

```bash
#!/usr/bin/env bash
# ask-fit.sh — ask an activated agent a question and a follow-up over the REST API.
set -euo pipefail

BASE="${UDERIA_URL:-http://localhost:5050}"
TOKEN="${UDERIA_TOKEN:?Set UDERIA_TOKEN to your access token (tda_...)}"
TAG="${AGENT_TAG:-FIT}"
Q1="${1:-How many sales were recorded in 2023, and what was their total amount?}"
Q2="${2:-Which month had the highest total?}"

# call METHOD PATH [JSON] — prints the response body; stops the script on HTTP 400 and above
call() {
  local args=(-sS -w '\n%{http_code}' -X "$1" "$BASE$2"
              -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json")
  if [ $# -ge 3 ]; then args+=(-d "$3"); fi
  local out code
  out=$(curl "${args[@]}")
  code=${out##*$'\n'}
  out=${out%$'\n'*}
  if [ "$code" -ge 400 ]; then
    echo "HTTP $code on $1 $2: $out" >&2
    exit 1
  fi
  printf '%s' "$out"
}

# 0 · the token is valid (401 otherwise)
call GET /api/v1/auth/me > /dev/null

# 1 · the agent's profile id, looked up by its tag (and refused if it is not activated)
profiles=$(call GET /api/v1/profiles)
PROFILE_ID=$(printf '%s' "$profiles" | python3 -c '
import json, sys
d = json.load(sys.stdin); tag = sys.argv[1].lstrip("@").upper()
p = next((p for p in d["profiles"] if (p.get("tag") or "").upper() == tag), None)
if p is None:
    sys.exit("No agent tagged @" + tag)
if p["id"] not in (d.get("active_for_consumption_profile_ids") or []):
    sys.exit("@" + tag + " is not activated: Anatomy > Agent Profiles > Activate for Consumption")
print(p["id"])' "$TAG")

# 2 · a session for that agent
resp=$(call POST /api/v1/sessions "{\"profile_id\": \"$PROFILE_ID\"}")
SESSION_ID=$(printf '%s' "$resp" | python3 -c 'import json,sys; print(json.load(sys.stdin)["session_id"])')
echo "Session $SESSION_ID on @$TAG" >&2

# 3 · ask: submit, poll until final, print the answer and the token counts
ask() {
  local body resp task_id task status deadline
  body=$(python3 -c 'import json,sys; print(json.dumps({"prompt": sys.argv[1], "profile_id": sys.argv[2]}))' \
         "$1" "$PROFILE_ID")
  resp=$(call POST "/api/v1/sessions/$SESSION_ID/query" "$body")
  task_id=$(printf '%s' "$resp" | python3 -c 'import json,sys; print(json.load(sys.stdin)["task_id"])')
  echo "Q: $1" >&2
  deadline=$((SECONDS + 600))
  while :; do
    task=$(call GET "/api/v1/tasks/$task_id")
    status=$(printf '%s' "$task" | python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])')
    case "$status" in complete|error|cancelled) break ;; esac
    if [ "$SECONDS" -ge "$deadline" ]; then echo "Gave up waiting for task $task_id" >&2; exit 1; fi
    sleep 3
  done
  printf '%s' "$task" | python3 -c '
import json, sys
t = json.load(sys.stdin); r = t.get("result") or {}
if t["status"] != "complete":
    sys.exit("Task " + t["status"] + ": " + str(r.get("error") or r.get("message")))
print(r.get("final_answer_text") or "")
print("[turn %s · tokens in/out %s / %s]\n" % (r.get("turn_id"), r.get("turn_input_tokens"), r.get("turn_output_tokens")))'
}

ask "$Q1"
ask "$Q2"
```

**Checkpoint.** The script prints the session id, then each question with its answer — 100 sales and
90,801.15; then October — and a token line per turn.

### Python

The same flow with `httpx`. Save as `ask_fit.py` and run `python3 ask_fit.py`.

```python
"""ask_fit.py — ask an activated agent a question and a follow-up over the REST API."""
import os
import sys
import time

import httpx

BASE = os.environ.get("UDERIA_URL", "http://localhost:5050")
TOKEN = os.environ["UDERIA_TOKEN"]
PROFILE_ID = os.environ["FIT_PROFILE_ID"]

client = httpx.Client(base_url=BASE, timeout=60,
                      headers={"Authorization": f"Bearer {TOKEN}"})


def check(resp: httpx.Response) -> dict:
    if resp.status_code >= 400:
        sys.exit(f"HTTP {resp.status_code} on {resp.request.method} {resp.request.url.path}: {resp.text}")
    return resp.json()


def ask(session_id: str, question: str, timeout_s: int = 600) -> dict:
    task_id = check(client.post(f"/api/v1/sessions/{session_id}/query",
                                json={"prompt": question, "profile_id": PROFILE_ID}))["task_id"]
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        task = check(client.get(f"/api/v1/tasks/{task_id}"))
        if task["status"] in ("complete", "error", "cancelled"):
            return task
        time.sleep(3)
    sys.exit(f"Gave up waiting for task {task_id}")


session_id = check(client.post("/api/v1/sessions", json={"profile_id": PROFILE_ID}))["session_id"]

for question in ("How many sales were recorded in 2023, and what was their total amount?",
                 "Which month had the highest total?"):
    task = ask(session_id, question)
    result = task.get("result") or {}
    if task["status"] != "complete":
        sys.exit(f"Task {task['status']}: {result.get('error') or result.get('message')}")
    print(f"Q: {question}\n{result.get('final_answer_text')}")
    print(f"[turn {result.get('turn_id')} · tokens in/out "
          f"{result.get('turn_input_tokens')} / {result.get('turn_output_tokens')}]\n")
```

**Checkpoint.** The same two answers as the bash script.

## Step 9 · Revoke the token when you are done

1. **Anatomy** → **Advanced** → **Access Token Management**.
2. On the **fit-script** card, press **Revoke**, and confirm in the **Revoke Access Token** dialog.

**Checkpoint.** The card shows a **Revoked** badge and a **Revoked:** date. The token stays in the list as
an audit record, and it no longer signs you in: `POST /api/v1/sessions` with it answers `401`.

From a script: `GET /api/v1/auth/tokens` lists your tokens with their `id`;
`DELETE /api/v1/auth/tokens/<id>` revokes one.

---

## Check it worked

- [ ] An **Active** access token named **fit-script** was listed under **Access Token Management**.
- [ ] `POST /api/v1/sessions` answered `201` with a `session_id`.
- [ ] `POST …/query` answered `202` with a `task_id`; the task reached `complete`.
- [ ] The first answer gave **100** sales and **90,801.15**.
- [ ] The follow-up named **October** — the session carried the context.
- [ ] Both turns appear in **Reasoning**, each question tagged **Rest Call**.
- [ ] After **Revoke**, the token is refused with `401`.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `401` `{"error": "Authentication required"}` when opening a session | Missing, mistyped, expired or revoked token; or no `Bearer ` before it | Check the `Authorization: Bearer …` header; create a new token (step 2) |
| `403`, `"code": "profile_not_activated"` | The agent is not activated. The body names it: *Profile @FIT is not activated and cannot be used via the API. …* | Switch on **Activate for Consumption** on the card (guide 04, step 2). If it flips back off, a test failed |
| `403`, `"code": "profile_not_found"` | The `profile_id` is not one of *your* agents — a typo, or an id from another account | Copy the id again (step 1) |
| `403` although you never sent a `profile_id` | The call fell back to your default agent, which is not activated | Send `profile_id` on every call |
| `400` `{"error": "The 'prompt' field is required."}` | No `prompt` in the body — or the `Content-Type: application/json` header is missing, so the body was not read | Add the header; check the JSON |
| `404` *Session '…' not found.* | Wrong session id, a session of another user — or a token that is no longer valid, so the session is looked up for nobody | Use the id from step 3; check the token |
| `404` *Task '…' not found.* | The task id is wrong, or the task finished more than 24 hours ago | The answer is still in the session; open it in **Reasoning** |
| The answer is about the right data but the question shows `@FIT` in the chat | The tag was sent in the prompt | Remove it; `profile_id` selects the agent (step 4) |
| The status is `error` and `result.error` begins *Rate limit exceeded:* or *Token quota exceeded:* | Your consumption profile's limit was reached (administrators are exempt) | Wait, or ask an administrator: **Administration** → **Quotas** |
| `429` *Too many requests from this address. Retry in … seconds.* | Too many calls *without a valid token* from your address | Send the token; wait the `Retry-After` seconds. Limits: **Administration** → **Config** → **Security** → **Rate Limiting** |
| `429` from `/api/v1/auth/login` | Too many sign-ins | Wait; better, use an access token instead of signing in per run |
| The status is `complete` and `result.input_required` is `true` | The agent stopped to ask you something; the question is the answer text | Answer it in **Reasoning** |
| The status stays `processing` for minutes | A slow model or a long plan | Watch the turn live in **Reasoning**; stop it with `POST /api/v1/tasks/<task_id>/cancel` |
| Figures differ from this guide | The model chose a wrong query | Read `result.execution_trace` — the SQL is there — or open the turn in Live Status (guide 04, step 7) |

## What you just used

- **Access token** — a named, long-lived bearer credential (`tda_…`) for scripts; revocable one by one.
- **JWT** — the 24-hour token a sign-in returns; the web page uses one.
- **Session** — one conversation; its history is what makes a follow-up work.
- **Task** — one REST turn run in the background; you poll it until its status is final.
- **`profile_id`** — the only way to choose the agent over REST; the prompt is taken as written.
- **Activation firewall** — the check that refuses any agent not activated for consumption, before a turn
  starts.

## Next

| Where to | Why |
|---|---|
| [REST API reference](../../RestAPI/restAPI.md) | Every endpoint, including MCP prompt execution, extensions and skills per query |
| [Profile override over REST](../../RestAPI/PROFILE_OVERRIDE_FEATURE.md) | Mixing several agents in one session, and how each turn records its agent |
| [n8n](../../n8n/README.md) · [Airflow](../../Airflow/Airflow.md) · [Flowise](../../Flowise/Flowise.md) | Ready-made workflows built on these same three calls |
| [Guide 25 · Use the Uderia platform as an MCP server](25-use-the-uderia-platform-as-an-mcp-server.md) | Let another agent call @FIT as a tool |
| [Guide 26 · Automate with n8n, Airflow or Flowise](26-automate-with-n8n-airflow-or-flowise.md) | Put this script's flow into a scheduler or a workflow tool |
| [Guide 30 · Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) | What the token counts cost, and how limits are set per user |

All guides are listed in the [how-to index](README.md).
