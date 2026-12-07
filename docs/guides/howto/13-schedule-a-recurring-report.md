# 13 · Schedule a recurring report

> **Track 3 — Components in practice** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- checked that the deployment's scheduler is on, and switched on the **Task Scheduler** component for **@FIT**;
- asked @FIT, in plain words, to answer a question **every weekday at 08:00 UTC**;
- run the task **now**, read the run in its own session, and read its **run history**;
- chosen where results go — the session only, **Files**, **email** or a **webhook**;
- set the overlap policy, a token budget and the session context, then paused and deleted the task;
- done the same over the **REST API**.

```mermaid
flowchart LR
    A[1 · Check the deployment] --> B[2 · Switch on for @FIT]
    B --> C[3 · Ask for a schedule]
    C --> D[4 · Read the task list]
    D --> E[5 · Run it now]
    E --> F[6 · Run history]
    F --> G[7 · Where results go]
    G --> H[8 · Policies]
    H --> I[9 · Pause and delete]
    I --> J[10 · REST]
```

---

## The idea in one minute

A **scheduled task** is a question, an agent and a timer. When the timer fires, the question runs through the
**same pipeline** as a question you type — same agent, same model, same tools, same answer gates. Nothing
is special about a scheduled answer except that nobody asked for it at that moment.

```mermaid
flowchart LR
    T[Timer fires] --> O{Previous run still going?}
    O -- skip / queue / allow --> S[Session: new, or the pinned one]
    S --> P[Same pipeline as a typed question]
    P --> B{Over the token budget?}
    B -- no --> D[Delivery: session · Files · email · webhook]
    B -- yes --> E[Run recorded as Error, nothing delivered]
    D --> H[Run history]
    E --> H
```

Two switches must both be on:

| Switch | Who | Where |
|---|---|---|
| The deployment runs user tasks | Administrator | **Administration** → **Components** → **Task Scheduler** → **Profile Jobs** (on by default) |
| The agent may schedule | Agent owner | **Edit Profile** → **Capabilities** → **Component Configuration** → **Task Scheduler** (off for new agents) |

**All schedules are in UTC.**

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server
  **Uderia demo — read-only (fitness_db)**.
- For step 1, an administrator account (the `admin` of guide 01 will do).
- Optional, for email delivery in step 7: access to the server's environment variables (the operator).
- Optional, for step 10: an access token and @FIT's profile id ([guide 24](24-drive-an-agent-from-the-rest-api.md), steps 1–2).
- The Task Scheduler ships in the public core; nothing here needs the enterprise package.

---

## Step 1 · Check that the deployment runs scheduled tasks

As an administrator:

1. Open **Administration** → the **Components** tab → **Task Scheduler** in its left column.
2. Read the **Overview**:

   | You see | Means |
   |---|---|
   | **Quick Stats** → **Profile Jobs** · *N tasks · Enabled* | The engine runs; N is every job it holds, the deployment's own maintenance jobs included |
   | **Quick Stats** → **Profile Jobs** · *APScheduler not installed* | The scheduling library is missing — see *If something goes wrong* |
   | **Global Access** → **Profile Jobs enabled** (toggle on) | User-created tasks fire. Switching it off stops them for every user at once; tasks are kept |

3. The component itself must be available: under **Administration** → **Config** → **Features** →
   **Component Management**, **All components available** is the default. In **Selective** mode,
   **Task Scheduler** must stay checked. The **Users** tab of the Task Scheduler page can withhold it from
   one user (*Per-user access to user-created scheduled tasks*).

**Checkpoint.** **Profile Jobs enabled** is on.

> **Platform Jobs** beside it are the deployment's own maintenance jobs (quota resets, database backup,
> price sync, knowledge-repository sync). They have their own toggle and are not part of this guide.

## Step 2 · Switch on the Task Scheduler for @FIT

1. **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **@FIT** card: **More options** (⋯) → **Edit Profile**.
3. **Capabilities** → open **Component Configuration** → switch on **Task Scheduler**.
4. Press **Save Profile**.

**Checkpoint.** Reopen the dialog: the **Task Scheduler** row is on. The companion skill
**scheduler-expert**, which teaches cron syntax and the choice of policies, follows the component on
automatically.

> If you signed @FIT ([guide 18](18-sign-attest-and-activate.md)), its components are part of what was
> signed: this edit changes the agent, so sign it again.

## Step 3 · Ask for a schedule

In **Reasoning**, start a new session, choose **@FIT** and ask:

```
Every weekday at 8:00 UTC, run "Show the open service tickets by product type" for me.
Name the task Open tickets by product type, and use a new session for each run.
```

**Checkpoint.** The answer shows a confirmation card marked **Task Created**:

- `Task "Open tickets by product type" scheduled — Weekdays at 8:00 AM (UTC) · runs in new session`
- the schedule again, *Weekdays at 8:00 AM (UTC)*, and up to five chips with the next runs;
- **View in Canvas**, which opens the task list (step 4).

@FIT stored the cron expression `0 8 * * 1-5` and your question word for word.

| If you write | The agent schedules |
|---|---|
| *every weekday at 8:00 UTC* | `0 8 * * 1-5` |
| *every day at 9:00 UTC* | `0 9 * * *` (*Daily at 9:00 AM (UTC)*) |
| *every Monday at 9:00 UTC* | `0 9 * * 1` (*Weekly on Mon at 9:00 AM (UTC)*) |
| *every hour* | `0 * * * *` (*Every hour (on the hour)*) |
| *every 30 minutes* | `interval:30m` (*Every 30 minutes*) — also `interval:2h`, `interval:1d`, `interval:300s` |

> **Convert your local time.** 08:00 in Berlin is 07:00 UTC in winter and 06:00 UTC in summer. Ask for
> the UTC time you mean; a fixed UTC time moves against your clock when daylight saving changes.

If you leave out the session part, @FIT may ask whether each run should start a **new** session or run in
**this** one — step 8 explains the difference.

## Step 4 · Read the task list

Press **View in Canvas** on the card, or ask:

```
Show my scheduled tasks.
```

**Checkpoint.** The **Task Scheduler** panel opens beside the chat with one card:

| On the card | Reads |
|---|---|
| Status | **Active** (green dot); **Paused** or **Failed** otherwise |
| Name and schedule | **Open tickets by product type** · *Weekdays at 8:00 AM (UTC)* |
| Question | *Show the open service tickets by product type* |
| Badges | **new session** (or **current session**), and the delivery channel when one is set |
| **Next (UTC)** | The next five runs, as chips |
| Buttons | **Run here** · **Background** · **Pause** · **Delete**, and *never run* until the first run |

The same tasks, with a form to edit every field, are under **Components** → the **Task Scheduler** card →
the **Jobs** tab → **Profile Jobs** (**New Task** creates one without a conversation).

## Step 5 · Run it now

On the card, press **Background**.

**Checkpoint.** The button reads **Triggered**. A new session appears in the sidebar with a purple left
edge and the line *Scheduled task: Open tickets by product type*. Open it:

- the question carries a **Scheduled** tag beside *You*;
- the answer lists the open tickets per product type:

| Product type | Open tickets |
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

35 open tickets in total. *(Values as of December 2026.)*

Two other ways to start a run:

| How | What happens |
|---|---|
| Ask @FIT: *"Run the Open tickets by product type task now."* | A card marked **Task Triggered**: `Task "…" triggered — run ID …` |
| **Run here** on the card | The panel closes and the question is asked in *your current* chat, as if you typed it. This is not a scheduled run and does not appear in the run history |

**Background** and the conversation start a run even while the task is paused.

## Step 6 · Read the run history

Ask:

```
Show the run history of the Open tickets by product type task.
```

**Checkpoint.** A card marked **Run History**, and the panel switches to the history: **← All Tasks**, then
one entry per run — its status (**Success**, **Error**, **Skipped**, …), start time, duration and the
beginning of the answer. **← All Tasks** returns to the cards.

In **Components** → **Task Scheduler** → **Jobs** → **Profile Jobs**, select the task and press
**Load history** under **Recent Runs** for the same list.

## Step 7 · Choose where the results go

| Channel | Ask @FIT, for example | Setup | What arrives |
|---|---|---|---|
| *None* (default) | — | — | The answer in the run's session only |
| **Files** | *"Change the Open tickets by product type task to keep each run in Files."* | None | Each successful run's answer and tables, kept as one series under the task — a history you can compare and download ([guide 16](16-work-with-files-and-file-stores.md)) |
| **Email** | *"…send each run by email to ops@example.com."* | The operator configures an email provider (below) | Subject `[Uderia] Scheduled task: <task name>`; the body is the first 500 characters of the answer, plus the names of kept files |
| **Webhook** | *"…post each run to https://hooks.example.com/uderia with bearer token …"* | A URL that accepts a JSON `POST` | `task_id`, `task_name`, `session_id`, `result`, `files`, `completed_at` |

**Checkpoint.** A card marked **Task Updated**; the task card carries the channel as a badge (`files`,
`email`, `webhook`).

Email and webhook can keep the run in Files as well — ask for both. For a full table, prefer Files: an email
carries only the beginning of the answer and names the kept files instead of attaching them.

**Email provider (operator).** Set these in the server's environment and restart:

| `EMAIL_PROVIDER` | Also set |
|---|---|
| `smtp` | `SMTP_HOST`, `SMTP_PORT` (default `587`), `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL` |
| `sendgrid` | `SENDGRID_API_KEY`, `SENDGRID_FROM_EMAIL` |
| `aws_ses` | `AWS_SES_REGION` (default `us-east-1`), `AWS_SES_FROM_EMAIL` |

A delivery that fails is logged on the server; the run itself still reads **Success**.

> **Gmail.** A fourth channel, `google_mail`, sends through the user's connected Google account. The agent
> does not offer it; set it over REST (step 10) with `"output_channel": "google_mail"`. It needs the
> administrator's Google sign-in app and your account connected ([Guide 28](28-connect-google-microsoft-365-or-slack.md) · Connect Google, Microsoft 365
> or Slack accounts).

## Step 8 · Set the policies

| Setting | Values | Choose |
|---|---|---|
| **Session context** | **new** (default) — a fresh session per run, no history · **current** — every run in the conversation where you created the task, with its history | *new* for a report that stands alone; *current* to continue a line of work |
| **Overlap policy** | **skip** (default) — a run that fires while the previous one is still going is recorded as **Skipped** · **queue** — it waits up to 5 minutes for the previous run, then runs · **allow** — both run | *skip* for reports; *allow* only for questions that can safely run twice at once |
| **Token budget per run** | A number, or none | A run that uses more tokens is recorded as **Error** (*Token budget exceeded (… > …)*) and nothing is delivered. The run is not stopped midway: the budget is checked when it ends |

Ask, for example:

```
Set the token budget of the Open tickets by product type task to 30000 tokens per run.
```

The **Jobs** form (step 4) edits **Overlap Policy** and **Max Tokens per Run** directly. The session context is
fixed when the task is created by conversation: to run a task inside a conversation, ask for it there with
*"run it in this session"*.

**Checkpoint.** A card marked **Task Updated**.

## Step 9 · Pause, resume and delete

| Do | Where | Result |
|---|---|---|
| Pause | **Pause** on the card, or ask *"Pause the Open tickets by product type task."* | Card reads **Paused**; no more timed runs (**Background** still works); the card for the conversation reads **Task Paused** |
| Resume | **Resume** on the card, or ask to enable it | **Active** again; the conversation card reads **Task Enabled** |
| Delete | **Delete** on the card → confirm *Delete "Open tickets by product type"? This cannot be undone.* — or ask to delete it | The card disappears; the conversation card reads **Task Deleted**. The run history goes with it |

**Checkpoint.** After deleting, *"Show my scheduled tasks"* reports **0 scheduled tasks**, and the panel says
*No scheduled tasks yet.*

## Step 10 · The same over the REST API

With `UDERIA_URL`, `UDERIA_TOKEN` and `FIT_PROFILE_ID` set as in [guide 24](24-drive-an-agent-from-the-rest-api.md):

```bash
# Is the engine running?
curl -s "$UDERIA_URL/api/v1/scheduler/status" -H "Authorization: Bearer $UDERIA_TOKEN"
# {"globally_enabled": true, "job_count": <every job the engine holds>, "running": true}

# Create the task
TASK_ID=$(curl -s -X POST "$UDERIA_URL/api/v1/scheduled-tasks" \
  -H "Authorization: Bearer $UDERIA_TOKEN" -H "Content-Type: application/json" \
  -d "{\"name\": \"Open tickets by product type\",
       \"profile_id\": \"$FIT_PROFILE_ID\",
       \"prompt\": \"Show the open service tickets by product type\",
       \"schedule\": \"0 8 * * 1-5\",
       \"output_channel\": \"files\",
       \"overlap_policy\": \"skip\",
       \"max_tokens_per_run\": 30000}" \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['task']['id'])")

# Run it now, then read its runs
curl -s -X POST "$UDERIA_URL/api/v1/scheduled-tasks/$TASK_ID/run-now" -H "Authorization: Bearer $UDERIA_TOKEN"
# {"status": "triggered", "task_id": "sched-..."}
curl -s "$UDERIA_URL/api/v1/scheduled-tasks/$TASK_ID/runs?limit=5" -H "Authorization: Bearer $UDERIA_TOKEN"

# Pause, then delete
curl -s -X PUT "$UDERIA_URL/api/v1/scheduled-tasks/$TASK_ID" -H "Authorization: Bearer $UDERIA_TOKEN" \
  -H "Content-Type: application/json" -d '{"enabled": false}'
curl -s -X DELETE "$UDERIA_URL/api/v1/scheduled-tasks/$TASK_ID" -H "Authorization: Bearer $UDERIA_TOKEN"
```

| Method | Path | Does |
|---|---|---|
| `GET` | `/api/v1/scheduled-tasks` | Your tasks (`?profile_id=` for one agent's), each with its schedule in words and next runs |
| `POST` | `/api/v1/scheduled-tasks` | Create. Requires `name`, `profile_id`, `prompt`, `schedule`; optional `output_channel`, `output_config`, `overlap_policy`, `max_tokens_per_run` |
| `GET` · `PUT` · `DELETE` | `/api/v1/scheduled-tasks/<id>` | Read · change (`"enabled": false` pauses) · delete |
| `GET` | `/api/v1/scheduled-tasks/<id>/runs` | Run history (`?limit=`, default 20, at most 100) |
| `POST` | `/api/v1/scheduled-tasks/<id>/run-now` | Run once now |
| `GET` | `/api/v1/scheduler/status` | `running`, `globally_enabled`, `job_count` |

`output_config` carries the channel's settings: `{"to_address": "…"}` for email, `{"webhook_url": "…",
"bearer_token": "…"}` for a webhook, and `"keep_in_files": true` beside either. A task created over REST
always starts a new session per run. When the component is withheld from you, the create call answers
`403` with `"code": "component_not_available"`.

**Checkpoint.** `run-now` answers `"status": "triggered"`. `/runs` lists the run as `"running"`, and as
`"success"` once @FIT has answered.

---

## Check it worked

- [ ] **Profile Jobs enabled** is on (administrator).
- [ ] @FIT's **Task Scheduler** component is on.
- [ ] Asking in plain words produced a **Task Created** card with *Weekdays at 8:00 AM (UTC)*.
- [ ] **Background** started a run in a new session, tagged **Scheduled**, listing 35 open tickets.
- [ ] The run history lists that run as **Success**.
- [ ] A delivery channel shows on the card as a badge.
- [ ] Pausing turned the card to **Paused**; deleting removed it.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| @FIT answers the question instead of scheduling it | The Task Scheduler is off for @FIT | Step 2 |
| The Task Scheduler row reads **Disabled globally**, or REST answers `component_not_available` | An administrator withheld the component | Step 1, item 3 |
| *APScheduler not installed* in **Quick Stats**; `"running": false` | The scheduling library is missing from the server's environment | Install the requirements again (`pip install -r requirements.txt`; it lists `apscheduler`) and restart |
| Tasks exist but never fire | **Profile Jobs** is switched off | Step 1 |
| The run came an hour early or late | The schedule is UTC | Convert your local time (step 3) |
| A run was missed while the server was down | Missed runs are not caught up after a restart; a run more than 60 seconds late is dropped | Press **Background** to run it once |
| The card shows no **Next (UTC)** row | The schedule could not be read | Ask @FIT to change the schedule, or correct it in the **Jobs** form — the field shows the schedule in words as you type |
| A run reads **Skipped** | The previous run was still going (overlap policy *skip*) | Expected; choose *queue* if no run may be missed (step 8) |
| A run reads **Error** with *Token budget exceeded* | The run used more tokens than its budget | Raise the budget, or narrow the question |
| No email arrives, but the run reads **Success** | No email provider configured, or delivery failed | Step 7, *Email provider*; the server log names the failure |
| The new run's session does not appear while you watch | The live notice was missed (it is sent only to an open page) | Reload the page; the session is there |

## What you just used

- **Task Scheduler** (`TDA_Scheduler`) — the component that creates, lists, changes, runs and deletes
  scheduled tasks from a conversation; its companion skill **scheduler-expert** carries cron and policy
  judgement.
- **Scheduled task** — a question, an agent, a schedule (cron or `interval:`), all in UTC; it runs through
  the same pipeline as a typed question.
- **Profile Jobs** — the deployment switch for user tasks; **Platform Jobs** are the deployment's own.
- **Session context**, **overlap policy**, **token budget** — the three policies of a task.
- **Delivery channels** — none, Files, email, webhook (and Gmail over REST).
- **Scheduled** — the tag on a question that a timer, not a person, asked.

## Next

| Where to | Why |
|---|---|
| [Guide 12 · From a chart to a dashboard tile](12-from-a-chart-to-a-dashboard-tile.md) | Keep the same figures on a dashboard you refresh by hand |
| [Guide 16 · Work with files and file stores](16-work-with-files-and-file-stores.md) | Find, compare and download the series of kept runs |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Tokens, sessions and polling for the REST calls of step 10 |
| [Guide 14 · Build a flow](14-build-a-flow.md) | Schedule a whole flow: a task whose question is *Execute flow <flow id>* |

All guides are listed in the [how-to index](README.md).
