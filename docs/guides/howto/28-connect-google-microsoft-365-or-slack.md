# 28 · Connect Google, Microsoft 365 or Slack accounts

> **Track 6 — Integration and automation** · about 30 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- installed the **Uderia Google** connector, entered the deployment's Google OAuth app and enabled it (administrator);
- connected **your own** Google account in a sign-in popup;
- switched the connector on for **@FIT**;
- asked @FIT to **email you** the open service tickets by product type, and read the two tool calls that did it;
- done the same with **Slack**, and know what differs for **Microsoft 365** (Outlook, Teams, SharePoint);
- limited which connectors @FIT may use when it runs on its own, and disconnected again.

```mermaid
flowchart LR
    A[1 · Set the address] --> B[2 · Install]
    B --> C[3 · OAuth app]
    C --> D[4 · Enable]
    D --> E[5 · Connect your account]
    E --> F[6 · On for @FIT]
    F --> G[7 · Ask]
    G --> H[8 · Slack]
    H --> I[9 · Microsoft 365]
    I --> J[10 · Scope]
    J --> K[11 · Disconnect]
```

---

## The idea in one minute

A **user connector** gives an agent tools that act in a person's own account — read and send mail, list
the calendar, post to a channel. Three parties each hold one switch:

| Who | Holds | Where | Stored |
|---|---|---|---|
| Administrator | The deployment's **OAuth app** for the provider (client ID and secret), and whether the connector is on at all | **Administration** → **Components** → **Connectors** | Once per connector, encrypted |
| Each user | **Their own account** — signed in through the provider's popup | **Components** → **Connectors** | Per user, encrypted; never shared with other users |
| Agent owner | Whether **this agent** gets the connector's tools | **Components** → **Connectors** → **Profile Assignment**, or **Edit Profile** → **Connectors** | Per agent |

When the agent calls a connector tool, the platform runs the connector with the **asking user's**
account. Two people asking the same agent send mail from two different mailboxes.

```mermaid
flowchart LR
    Q[Question to @FIT] --> P[Plan: query, then google__send_email]
    P --> T{Your Google account connected?}
    T -- yes --> R[Connector runs with your tokens]
    T -- no --> N[Card: Connect your Google account so the agent can continue.]
    N --> T
    R --> M[Mail sent from your Gmail]
```

The five user connectors:

| Connector | Connect button | Admin credentials | Tools the agent gets |
|---|---|---|---|
| **Uderia Google** | **Connect Google** | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | `google__read_emails`, `google__send_email`, `google__search_emails`, `google__list_calendar`, `google__create_event`, `google__get_contacts` |
| **Uderia Outlook** | **Connect Microsoft** | `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` | `outlook__read_emails`, `outlook__send_email`, `outlook__search_emails`, `outlook__list_calendar`, `outlook__create_event`, `outlook__get_contacts` |
| **Uderia Teams** | **Connect Microsoft** | `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` | `teams__list_teams`, `teams__list_channels`, `teams__get_messages`, `teams__send_message`, `teams__create_meeting` |
| **Uderia SharePoint** | **Connect Microsoft** | `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` | `sharepoint__list_sites`, `sharepoint__list_libraries`, `sharepoint__list_files`, `sharepoint__read_file`, `sharepoint__upload_file`, `sharepoint__search_files` |
| **Uderia Slack** | **Connect Slack** | `SLACK_CLIENT_ID`, `SLACK_CLIENT_SECRET` | `slack__list_channels`, `slack__get_messages`, `slack__send_message`, `slack__search_messages`, `slack__list_users` |

The prefix before `__` names the connector, so a tool name always says whose account it acts in.

> **Not the same as signing in with Google.** The Google sign-in button on the login page
> ([guide 29](29-users-tiers-and-single-sign-on.md)) proves who you are to the Uderia platform. A Google
> *connector* lets an agent act in your Gmail. They use different credentials and different switches.

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server
  **Uderia demo — read-only (fitness_db)**.
- An administrator account for steps 1–4 (the `admin` of guide 01 will do), and access to the server's
  environment variables for step 1 (the operator).
- A Google account, and permission to create an OAuth client in the Google Cloud Console.
- Optional: a Slack workspace where you may create an app (step 8); a Microsoft Entra (Azure) tenant where
  you may register an app (step 9).
- The connectors ship in the public core; nothing here needs the enterprise package.

---

## Step 1 · Set the deployment's address

The provider sends the browser back to the Uderia platform after sign-in. The platform builds that
**callback URL** from the environment variable `APP_BASE_URL`:

```
<APP_BASE_URL>/api/v1/connectors/<platform>/callback
```

| `<platform>` | Callback for `APP_BASE_URL=http://localhost:5050` (the default) |
|---|---|
| `google` | `http://localhost:5050/api/v1/connectors/google/callback` |
| `outlook` | `http://localhost:5050/api/v1/connectors/outlook/callback` |
| `teams` | `http://localhost:5050/api/v1/connectors/teams/callback` |
| `sharepoint` | `http://localhost:5050/api/v1/connectors/sharepoint/callback` |
| `slack` | `http://localhost:5050/api/v1/connectors/slack/callback` |

On a deployment people reach under another address, the operator sets `APP_BASE_URL` to exactly that
address — scheme, host and port, no trailing path — and restarts the server.

**Checkpoint.** The address in your browser's address bar starts with exactly the value of `APP_BASE_URL`.
(The setup box in step 3 prints the callback from the browser's address; the server sends the one built
from `APP_BASE_URL`. They must be the same.)

## Step 2 · Install the Google connector

As an administrator:

1. **Administration** → the **Components** tab → **Connectors** in its left column.
2. Press **Browse Registry**. The **Connector Registry** dialog opens on the built-in connectors.
3. Type `Google` in **Search connectors…** and press **Install** on **Uderia Google**.

**Checkpoint.** The notice *Uderia Google installed*; the dialog closes and **Platform Connectors** lists
**Uderia Google** with a **User** badge and **Disabled**. Its detail shows **Installed** and
**OAuth per user**, and the hint *Set OAuth credentials below, then enable this connector to make it
available to users.*

## Step 3 · Create the Google OAuth app and enter it

1. On the **Uderia Google** detail, press **OAuth Credentials**. The dialog **Uderia Google — Credentials**
   opens with a **Google Cloud Console setup** box.
2. In the Google Cloud Console, follow that box:

   | In the Google Cloud Console | Do |
   |---|---|
   | Project | Create one, or pick one |
   | APIs & Services → Library | Enable the **Gmail API** and the **Google Calendar API** |
   | APIs & Services → Credentials → Create → OAuth client ID | Type **Web application** |
   | Authorised redirect URIs | Add the `google` callback from step 1 — the setup box prints it |
   | OAuth consent screen | While the app is in testing, add every Google account that will connect as a test user |

3. Back in the dialog, paste **Google OAuth Client ID** and **Google OAuth Client Secret** — both together;
   a save replaces the stored pair — and press **Save encrypted**.

**Checkpoint.** The notice *Credentials saved (encrypted)*. The values are never shown again — the dialog
says *Stored encrypted. Never returned to the browser after saving.*

The connector asks Google for these scopes: `gmail.readonly`, `gmail.send`, `gmail.modify`,
`calendar.readonly`, `calendar.events`. Google shows them on the consent screen in step 5.

## Step 4 · Enable it and decide who gets it

1. On the **Uderia Google** detail, switch the toggle at the top right to **Enabled**.
2. **Access Governance** appears:

   | Switch | Default | Means |
   |---|---|---|
   | **Auto opt-in** | Off | *Active on all profiles by default* — every agent of every user gets the tools, unless opted out |
   | **User can opt out** | On | *Users may disable per profile*. Off together with Auto opt-in on: the connector is forced on every agent (**Admin-enforced**) |
   | **User selects tools** | Off | *Users may pick individual tools* per agent |

3. **Permitted Tools** reads *✓ All tools allowed*. Click a tool chip to withhold that tool from every agent
   (the counter then reads *N / 6 active*).

Leave **Auto opt-in** off: an agent should get a mailbox only when its owner asks for it.

**Checkpoint.** The card in the left list shows **Enabled** (green dot).

## Step 5 · Connect your own Google account

As any user — here, you:

1. Open **Components** → the **Connectors** tab. **Uderia Google** sits under **User Connectors** —
   *each user connects their own account*.
2. Select it. The detail shows **Google Account Connection** — *Connect your Google account to enable Gmail
   and Calendar tools.* — and the button **Connect Google**.
3. Press **Connect Google**. The button reads **Opening…** and a popup opens on Google's sign-in.
4. Choose the account, review the scopes, and allow.

**Checkpoint.** The popup shows **Google Account Connected** — *Connected as you@gmail.com. You can close
this window.* — and closes itself. The detail now reads **Google Account Connected** with your address and
a **Disconnect** button.

Google access tokens expire quickly; the platform keeps the refresh token (encrypted) and renews them
itself. You connect once.

## Step 6 · Switch the connector on for @FIT

Either place works, and the change is saved at once:

| Where | Do | You see |
|---|---|---|
| **Components** → **Connectors** → **Uderia Google** → **Profile Assignment** | Under **Optimize**, switch on the **FIT** row | The notice *Server enabled for profile* |
| **Edit Profile** for @FIT → **Connectors** (left column) | Switch on the **Uderia Google** card | The label **Enabled**, and its six tools with *— all tools active* |

In **Edit Profile** the toggle stays grey with **Not connected** until *you* have connected your account
(step 5). When the administrator allowed **User selects tools**, the card lists **Active Tools for this
Profile** with a checkbox per tool — untick `google__send_email` for an agent that may read mail but never
send it.

**Checkpoint.** The **FIT** row is on.

## Step 7 · Ask @FIT to email you the open tickets

In **Reasoning**, start a new session, choose **@FIT** and ask — with your own address:

```
Count the open service tickets by product type, then email the table to me at you@gmail.com
with the subject "Open service tickets by product type".
```

**Checkpoint.** In **Live Status**:

| Step | Reads |
|---|---|
| **Tool Surface** | `google__send_email` among the offered tools. If it was held, the agent finds it with TDA_FindTools and the step lists it under *Found by the model* |
| **Tool Execution Intent** → **Tool Execution Result** | First the SQL on `fitness_db` and its 12 rows; then `google__send_email` with `to`, `subject` and `body` |
| **Tool Execution Result** of the send | `{"sent": true, "message_id": "…"}` |

The answer says the mail was sent, and your inbox holds a plain-text mail **from your own Gmail account**
with the subject you asked for:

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

35 open tickets in total. *(Values as of December 2026.)* The mail is in your Gmail **Sent** folder too.

Every connector call is written to the audit log — who, which connector and tool, the arguments (secrets
redacted), the outcome and the duration.

**When you are not connected.** Had you skipped step 5, the turn stops before the send, and the answer
carries a card: *Connect your Google account so the agent can continue.* with a **Connect Google** button.
Complete the popup and the request continues. (The card comes from the **Needs Input** component, on for
agents made in the editor; without it, the agent tells you to connect under **Components** →
**Connectors**.)

**On a timer.** To send this every morning, schedule it with the Task Scheduler (guide 13). Either keep the
email request in the task's question, or create the task over REST with `"output_channel": "google_mail"` —
the run's answer is then mailed through your connected account with the subject
`[Uderia] Scheduled task: <task name>`, to `output_config.to_address`, or to your connected address when
none is given.

## Step 8 · The same with Slack

**Administrator.** Install **Uderia Slack** (step 2), then **OAuth Credentials** — the dialog's
**Slack App setup** box lists the work in Slack:

| At api.slack.com/apps | Do |
|---|---|
| Create New App → From scratch | In the workspace you will connect |
| OAuth & Permissions → Redirect URLs | Add the `slack` callback from step 1 |
| OAuth & Permissions → Scopes | The platform requests the bot scopes `channels:read`, `channels:history`, `chat:write`, `users:read`, `search:read`, `files:read` and the user scopes `identity.basic`, `identity.email` |
| Basic Information → App Credentials | Copy **Client ID** and **Client Secret** into **Slack App Client ID** and **Slack App Client Secret** → **Save encrypted** |

Then switch **Uderia Slack** to **Enabled**.

**User.** **Components** → **Connectors** → **Uderia Slack** → **Connect Slack**. The popup ends on
**Slack Account Connected**. Switch it on for **FIT** (step 6).

**Invite the app** into the channel it should post to — in Slack, `/invite @<your app name>` in that
channel. Then ask @FIT:

```
Count the open service tickets by product type and post the table to the #service channel in Slack.
```

**Checkpoint.** **Live Status** shows `slack__list_channels` (to find the channel's ID), then
`slack__send_message` with `channel_id` and `message`; its result reads `"sent": true`. The table — the same
12 rows, 35 tickets — appears in `#service`, posted by your app.

## Step 9 · Microsoft 365: Outlook, Teams and SharePoint

The three Microsoft connectors work like Google, with three differences:

| Difference | Do |
|---|---|
| **One app registration, three connectors** | Register one app in the Azure portal (*Supported account types*: any organisational directory and personal Microsoft accounts) and add **all three** callbacks from step 1 as Web redirect URIs. Each connector keeps its own credentials: enter the same **Azure App (Client) ID** and **Azure Client Secret** under **OAuth Credentials** on **each** of the three cards |
| **Permissions per connector** | Delegated API permissions, as each card's setup box lists them — Outlook: Mail.Read, Mail.Send, Mail.ReadWrite, Calendars.ReadWrite, Contacts.Read, User.Read · Teams: Team.ReadBasic.All, Channel.ReadBasic.All, ChannelMessage.Read.All, ChannelMessage.Send, OnlineMeetings.ReadWrite, User.Read · SharePoint: Files.Read.All, Files.ReadWrite.All, Sites.Read.All, Sites.ReadWrite.All, User.Read |
| **Connect per connector** | Each card has its own **Connect Microsoft** button and keeps its own sign-in. Connect each one you switch on for an agent |

**One organisation only.** By default the connectors accept any Microsoft account (tenant `common`). To
accept only your organisation's accounts, an administrator sets the tenant per connector over REST — the
screen has no field for it. `config` is sent as a JSON **string**:

```bash
curl -s -X PUT "$UDERIA_URL/api/v1/platform-connectors/uderia-outlook" \
  -H "Authorization: Bearer $ADMIN_TOKEN" -H "Content-Type: application/json" \
  -d '{"config": "{\"AZURE_TENANT_ID\": \"<your tenant id>\"}"}'
```

Repeat for `uderia-teams` and `uderia-sharepoint`.

**Checkpoint.** After **Connect Microsoft** on **Uderia Outlook**, the popup reads **Outlook Account
Connected**, and asking @FIT to *email the table to me at you@example.com* calls `outlook__send_email`.

## Step 10 · Limit the connectors @FIT may use on its own

An agent also runs without you watching — as an expert of a Coordinate agent, as a scheduled task, as a flow
node, or through an MCP call. For those runs, narrow what it may reach:

1. **Edit Profile** for @FIT → **Trust** → **Agent Authority**.
2. **Allowed connectors**: `uderia-google`
3. Press **Save Profile**.

| Field | Effect on runs on its own |
|---|---|
| **Allowed connectors** blank | Every connector the agent has is allowed |
| `uderia-google` | Only the Google connector; a call to any other is refused with *connector 'uderia-slack' is not in this agent's allow-list* |
| **Allow autonomous action** off | The agent may not act on its own at all |

Interactive questions — you asking @FIT in **Reasoning** — are not affected. **Agent Authority** is not
part of an agent's signature ([guide 18](18-sign-attest-and-activate.md)): this edit does not require a new
signing.

**Checkpoint.** Reopen the dialog: **Allowed connectors** reads `uderia-google`.

## Step 11 · Disconnect, switch off, remove

| Who | Do | Result |
|---|---|---|
| You | **Components** → **Connectors** → **Uderia Google** → **Disconnect** → confirm *Disconnect your Google account? Its tools will stop working.* | The detail returns to **Connect Google**. For **Google** and **Slack** the token is also revoked at the provider. For the **Microsoft** connectors the platform deletes it, but does not revoke it — remove the app's access in your Microsoft account as well |
| Agent owner | Switch the **FIT** row off (step 6) | @FIT no longer gets the tools; your account stays connected for other agents |
| Administrator | Switch the connector to **Disabled** | Its tools vanish from every agent at once; settings and connected accounts are kept |
| Administrator | **Remove** → confirm *Remove "Uderia Google"? This will clear all profile assignments for this connector.* | The connector is uninstalled and its tools leave every agent. Users' connected accounts stay stored until each user disconnects — ask them to disconnect first |

**Checkpoint.** After **Disconnect**, the question of step 7 stops at the *Connect your Google account*
card again.

---

## The same over the REST API

With `UDERIA_URL`, `UDERIA_TOKEN` and `FIT_PROFILE_ID` set as in [guide 24](24-drive-an-agent-from-the-rest-api.md):

| Method | Path | Does |
|---|---|---|
| `GET` | `/api/v1/connectors/<platform>/status` | `{"connected": true, "email": "…", "configured": true}` for the caller |
| `GET` | `/api/v1/connectors/<platform>/auth` | `{"auth_url": "…"}` — open it in a browser to connect |
| `DELETE` | `/api/v1/connectors/<platform>/connection` | Disconnect (and revoke, for Google and Slack) |
| `PUT` | `/api/v1/profiles/<profile id>/connector-settings/<connector id>` | `{"opted_in": 1}` switches the connector on for the agent, `0` off; `"user_tools": [...]` narrows its tools when allowed |
| `GET` | `/api/v1/platform-connectors` | The installed connectors and their governance |

`<platform>` is `google`, `outlook`, `teams`, `sharepoint` or `slack`; the connector id is `uderia-<platform>`.

```bash
curl -s -X PUT "$UDERIA_URL/api/v1/profiles/$FIT_PROFILE_ID/connector-settings/uderia-google" \
  -H "Authorization: Bearer $UDERIA_TOKEN" -H "Content-Type: application/json" -d '{"opted_in": 1}'
# {"profile_id": "...", "server_id": "uderia-google", "status": "updated"}
```

---

## Check it worked

- [ ] **Uderia Google** is installed and **Enabled** under **Administration** → **Components** → **Connectors**.
- [ ] **Components** → **Connectors** → **Uderia Google** reads **Google Account Connected** with your address.
- [ ] The **FIT** row under **Profile Assignment** is on.
- [ ] @FIT's turn called `google__send_email`, and the result read `"sent": true`.
- [ ] Your inbox holds the table: 12 product types, 35 open tickets.
- [ ] (Slack) the same table appeared in the channel.
- [ ] **Allowed connectors** on @FIT reads `uderia-google`.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| Google's page says *redirect_uri_mismatch* (Microsoft and Slack name the redirect URI too) | The callback the server sent is not registered at the provider — usually `APP_BASE_URL` differs from the address you use | Step 1, then register exactly that callback (step 3) |
| The card reads *Admin must configure OAuth credentials in the Connectors admin panel…* | No client ID and secret stored | Step 3 |
| *Could not start Google authorization: Popup was blocked. Please allow popups for this site and try again.* | The browser blocked the popup | Allow popups for the site and press **Connect Google** again |
| The popup reads **Google Authorization Failed** — *Google authorization denied: access_denied* | You declined; or the Google app is in testing and your account is not a test user | Step 3, *OAuth consent screen* |
| The popup reads *Token exchange failed. Check server logs.* | A wrong client secret; or the server restarted (or another server process answered) between **Connect** and the callback — a pending sign-in is held in memory for 10 minutes | Check the secret (step 3), then press **Connect Google** again |
| **Components** → **Connectors** reads *No platform servers available*, or Uderia Google is missing | The administrator has not enabled it | Step 4 |
| In **Edit Profile** the toggle is grey and reads **Not connected** | Your own account is not connected | Step 5 |
| @FIT answers but sends nothing, or says it cannot send mail | The connector is not on for @FIT, or the administrator withheld `send_email` under **Permitted Tools** | Steps 6 and 4 |
| The send's result reads `{"error": "No module named 'googleapiclient'"}` | The server's Python environment lacks the Google client libraries the connector uses | The operator installs `google-auth`, `google-auth-oauthlib` and `google-api-python-client` and restarts |
| A Slack send fails with *Slack API error: not_in_channel* | The app is not a member of the channel | `/invite @<your app name>` in the channel (step 8) |
| A Microsoft sign-in refuses your account | The app registration or `AZURE_TENANT_ID` admits another tenant only | Step 9 |
| A scheduled or Coordinate run is refused: *connector '…' is not in this agent's allow-list* | **Allowed connectors** excludes it | Add the connector id (step 10) |

## What you just used

- **User connector** — a connector that acts in each user's own account (Google, Outlook, Teams, SharePoint,
  Slack), as opposed to a **platform connector** (web, files, browser, shell) that runs on credentials the
  administrator shares with everyone.
- **OAuth app** — the client ID and secret the administrator registers once per provider; stored encrypted.
- **Callback URL** — `<APP_BASE_URL>/api/v1/connectors/<platform>/callback`, where the provider returns the
  browser after sign-in.
- **Connected account** — a user's own tokens, encrypted, renewed by the platform, revoked on **Disconnect**
  (Google, Slack).
- **Access Governance** — **Auto opt-in**, **User can opt out**, **User selects tools**, and **Permitted Tools**.
- **Profile Assignment** — the per-agent switch; tools appear as `<connector>__<tool>`.
- **Allowed connectors** — the agent's allow-list for runs on its own (**Trust** → **Agent Authority**).
- **Needs Input** — the card that stops a turn and asks you to connect, then continues it.

## Next

| Where to | Why |
|---|---|
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | Send the table every weekday morning, by tool call or the `google_mail` channel |
| [Guide 08 · Build a Coordinate agent](08-build-a-coordinate-agent.md) | Let a coordinator route "send this to the team" to an expert that holds the connector |
| [Guide 10 · Control what the agent sees](10-control-what-the-agent-sees.md) | How **Relevant per turn** offers or holds the connector's tools |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Tokens and polling for the REST calls above |
| [Guide 27 · Add a tool without forking the MCP server](27-add-a-tool-without-forking-the-mcp-server.md) | When the tool you need is not in any connector |

All guides are listed in the [how-to index](README.md).
