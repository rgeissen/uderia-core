# 29 · Users, tiers and single sign-on

> **Track 7 — Operating a deployment** · about 20 minutes · after [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- a second account, **analyst**, on the **user** tier, that can sign in at once;
- signed in as that account and seen what a user-tier account sees — and what it does not;
- moved the account to the **developer** tier and back, and know what each tier adds;
- decided which views each tier sees, under **Panes**;
- know how self-registration, email verification and password rules work;
- know what single sign-on (OIDC, SAML, Google and GitHub sign-in) offers, and that it ships with the
  enterprise package.

```mermaid
flowchart LR
    A[1 · Create analyst] --> B[2 · Sign in as analyst]
    B --> C[3 · Give analyst an agent]
    C --> D[4 · Change the tier]
    D --> E[5 · Set pane visibility]
    E --> F[6 · Registration and passwords]
    F --> G[7 · Single sign-on — enterprise]
```

---

## The idea in one minute

Every account owns its own configuration. A **tier** decides what the account may *reach* on the
platform; it never gives one account another account's agents, keys or sessions.

| Tier | Meant for | Reaches by default |
|---|---|---|
| **user** | People who ask questions | Reasoning, Anatomy, Trust, Ontology, Marketplace — their own sessions and configuration only |
| **developer** | People who build and tune agents | Everything a user reaches, plus Awareness, Intelligence and Components; can look at **every** user's sessions |
| **admin** | People who run the deployment | Everything, plus Administration; exempt from consumption limits |

```mermaid
flowchart TB
    subgraph Per account
        P[Agents · LLM keys · MCP servers · sessions]
    end
    T[Tier] -->|which views and features| V[What the account reaches]
    P --> V
```

Two words that sound alike, kept apart in this guide:

| Word | Means |
|---|---|
| **Tier** | user · developer · admin — set per account under **Administration** → **Users** |
| **Consumption profile** | Free · Pro · Enterprise · Unlimited — the account's usage limits ([guide 30](30-quotas-rate-limits-and-cost-tracking.md)). Not an agent profile |

---

## Before you start

- [Guide 01](01-zero-to-first-answer.md): the platform runs and you are signed in as **admin** with your own
  password. Only an admin-tier account sees **Administration**.
- An API key for one LLM provider that the new account may use (step 3). It can be the same key you
  used in guide 01; each account stores its own copy.

**Distribution.** Local accounts, tiers, panes, self-registration and email verification (steps 1–6) are
part of the public core. **Identity federation** — OIDC and SAML single sign-on, and the Google and GitHub
sign-in buttons — ships with the **enterprise package** (licence entitlement `enterprise-identity`).
Without it, the **SSO** tab does not appear under **Administration** and the sign-in page offers
username and password only; a public-core reader stops after step 6.

---

## Step 1 · Create the analyst account

1. In the sidebar, open **Administration**. The **Users** tab opens on its **User Tiers** sub-tab.
2. Press **Create User**.
3. Fill in the **Create User** dialog:

   | Field | Value |
   |---|---|
   | **Username** | `analyst` |
   | **Email** | an address you control, for example `analyst@example.com` |
   | **Display Name** | `Analyst` (optional) |
   | **Password** | a strong password — at least 8 characters, with an upper-case letter, a lower-case letter and a digit |
   | **Profile Tier** | **User** |
   | **Mark email as verified (admin vouches)** | **on** |

4. Press **Save**.

**Checkpoint.** A notice reads *User created successfully*. The table lists **analyst** with the tier badge
**USER**, the consumption profile **Unlimited** and the status **Active**, and the **User Tier** count
below the table went up by one.

> **Why tick *Mark email as verified*.** An account whose email is not verified cannot sign in: the
> sign-in page answers *Email not verified. Please check your email for a verification link.* The link is
> sent only by a configured email service (step 6). Ticking the box says you vouch for the address, and the
> account can sign in at once. Admin-tier accounts sign in without a verified email.

> The dialog also shows a **Consumption Profile** field. It is not saved with the account — assign the
> consumption profile in the table row instead ([guide 30](30-quotas-rate-limits-and-cost-tracking.md),
> step 2).

## Step 2 · Sign in as analyst and look around

1. Open the user menu (your avatar, top right) → **Logout**.
2. On the sign-in page, enter `analyst` and the password, then press **Sign In**.

**Checkpoint.** You are signed in as **analyst**. Compare with what admin sees:

| Where | analyst (user tier) sees | Why |
|---|---|---|
| Sidebar | **Reasoning**; **Anatomy**, **Trust**, **Ontology**; **Marketplace** — no **Awareness**, **Intelligence**, **Components** or **Administration** | Pane visibility for the user tier (step 5) |
| Welcome screen | The button reads **Configure Application** | analyst has no default agent yet |
| **Anatomy** → **LLMs** | Nine LLM configurations, none with a key | Copied from the starter configuration on the first sign-in; admin's keys are admin's |
| **Anatomy** → **Agent Profiles** | The eight starter agents — @IDEAT, @OPTIM, @FOCUS, @COORD and @IDGGT, @OPGGT, @FOGGT, @COGGT | The same starter set every new account gets |
| **Anatomy** → **MCP Servers** | **Uderia demo — read-only (fitness_db)** | Part of the starter configuration |
| Missing | @UDERIA, @FIT, @DESK and anything else admin built | Agents, repositories and sessions belong to the account that made them |

On the first sign-in the platform copies the starter configuration (`tda_config.json`, read-only) into the
new account: the MCP server, the nine keyless LLM configurations and the eight starter agents. It never
copies another account's configuration.

> **@UDERIA is not seeded for analyst.** The bundled documentation assistant is installed once, for the
> first admin. Every other account installs it from the agent pack —
> [guide 34](34-get-help-from-uderia.md), step 8. To hand analyst an agent you built, such as @FIT, export
> it as a pack and install it in analyst's account ([guide 22](22-export-import-and-republish-an-agent-pack.md)),
> or publish it to the **Marketplace**.

## Step 3 · Give analyst a working agent

Still signed in as **analyst**:

1. **Anatomy** → **LLMs**. On the card for your provider, press **Edit**, paste the key, press **Update**,
   then **Test** ([guide 01](01-zero-to-first-answer.md), step 6).
2. **Anatomy** → **Agent Profiles** → **Optimize**. Press the **star** on the starter agent that uses that
   LLM configuration — **@OPTIM** for **OpenRouter - Llama 4 Scout**, **@OPGGT** for **Google - Gemini
   Flash Lite**. If you keyed another provider, edit the agent first and choose your configuration under
   **LLM Configuration**.
3. Open **Reasoning**, press **Start Reasoning** and ask:

   ```
   How many customers are there?
   ```

**Checkpoint.** The LLM card reads **✓ Credentials valid**, the star is yellow, and the answer says
**100** customers. *(Value as of December 2026.)*

Sign out and sign back in as **admin**. Open **Reasoning**: analyst's session is not in admin's session
list. Sessions are stored per account.

## Step 4 · Change analyst's tier

As **admin**:

1. **Administration** → **Users** → **User Tiers**.
2. In analyst's row, change the **Change User Tier** select (the first select under **Actions**) from
   **User** to **Developer**.

**Checkpoint.** A notice reads *User tier updated to developer*; the tier badge reads **DEVELOPER**, and
the **Developer Tier** count went up by one.

Sign in as analyst again (or reload analyst's page). The sidebar now also shows **Awareness**,
**Intelligence** and **Components**. In **Awareness**, a developer gets the **All Users' Sessions**
switch and the **System Performance** tab — the developer tier can read every account's sessions.

Set analyst back to **User** before you continue: [guide 30](30-quotas-rate-limits-and-cost-tracking.md)
needs a user-tier account, because limits never apply to an admin.

| Action in the row | Control | Notes |
|---|---|---|
| Change the tier | **Change User Tier** select | Disabled in your own row — no admin can change their own tier |
| Assign a consumption profile | **Assign Consumption Profile** select | [Guide 30](30-quotas-rate-limits-and-cost-tracking.md) |
| Edit name, email or password | **Edit User** (pencil) | Leave **Password** empty to keep the current one |
| Block sign-in | **Deactivate User** → confirm in **Deactivate User** | The account's data stays; **Activate User** reverses it |

The **admin** tier also sets the account's administrator flag: an admin account is exempt from every
consumption limit and signs in without a verified email.

## Step 5 · Decide which tiers see which views

1. **Administration** → **Panes**.
2. The **Pane Visibility Configuration** table lists every sidebar view under its group, with one switch
   per tier: **User**, **Developer**, **Admin**.

The defaults:

| Pane | User | Developer | Admin |
|---|---|---|---|
| Reasoning | on | on | on |
| Anatomy | on | on | on |
| Trust | on | on | on |
| Awareness | — | on | on |
| Ontology | on | on | on |
| Intelligence | — | on | on |
| Components | — | on | on |
| Marketplace | on | on | on |
| Administration | — | — | on (**Protected**) |

A switch takes effect at once (*Pane visibility updated for user tier*); the account sees the change on its
next page load. **Administration** carries the **Protected** badge: its **Admin** switch cannot be turned
off. **Reset to Defaults** restores the table above.

**Checkpoint.** Switch **Marketplace** off for **User**, reload analyst's page: **Marketplace** is gone
from analyst's sidebar. Switch it back on.

> A pane hides a view; it is not the only control. Administration's routes refuse any account that is
> not admin-tier, and the **Features** tab (**Feature-to-Tier Configuration**) records the minimum tier
> per feature — for example `view_all_sessions` at developer, `create_users` at admin.

## Step 6 · Self-registration, email verification and passwords

The sign-in page always offers **Create one now**, which opens the registration page (**Create Account**).
What happens to an account made there:

| Stage | What happens |
|---|---|
| Register | The password must pass the password rules below; the account is created on the **user** tier, not verified |
| Verification email | Sent only when an email service is configured: `EMAIL_PROVIDER` = `smtp`, `sendgrid` or `aws_ses` with its settings ([Email setup](../../OAuth/EMAIL_SETUP.md)) |
| Sign in before verifying | Refused: *Email not verified. Please check your email for a verification link.* The sign-in page can resend the link |
| Limits | Registrations per address are rate-limited — 3 per hour by default (**Administration** → **Config** → **Security** → **Rate Limiting**, [guide 30](30-quotas-rate-limits-and-cost-tracking.md)) |

There is no switch that turns the registration page off. Without an email service, a self-registered
account can never verify, so it can never sign in; create the accounts people need yourself, with
**Mark email as verified** (step 1).

**Password rules**

| Rule | Value | Where it applies |
|---|---|---|
| Minimum length | 8 characters — change with `TDA_PASSWORD_MIN_LENGTH` | Registration, **Change Password** |
| Character classes | at least one upper-case letter, one lower-case letter and one digit | Registration, **Change Password** |
| Failed sign-ins | after 5 failures the account is locked for 15 minutes (`TDA_MAX_LOGIN_ATTEMPTS`, `TDA_LOCKOUT_DURATION_MINUTES`) | Sign-in |

A password an admin types into **Create User** or **Edit User** is not checked against the character
classes — choose a strong one; the user can change it from the user menu → **Change Password**. An admin
can lift a lockout early with `POST /api/v1/admin/users/<user_id>/unlock`.

**Checkpoint.** Signed in as analyst, open the user menu → **Change Password**, enter the current
password and `password1` twice as the new one. The platform refuses it: *New password does not meet
requirements* (the API response lists the rule it broke: *Password must contain at least one uppercase
letter*).

## Step 7 · Federate sign-in (enterprise package)

*Skip this step on the public core: the **SSO** tab and the sign-in buttons are not present.*

With the enterprise package entitled, **Administration** shows an **SSO** tab with three panels:

| Panel | For | You enter |
|---|---|---|
| **OIDC Providers** → **Add OIDC Provider** | Okta, Azure AD, Keycloak, Auth0, Google Workspace, Ping and other OpenID Connect providers | **Name**, **Issuer URL**, **Client ID**, **Client Secret**, **Scopes**, the claims (**Email claim**, **Name claim**, **Groups claim**, **Subject claim**), **Group → Tier Mapping**, **Default tier**, **Enabled**, **Auto-provision users** |
| **SAML 2.0** → **Add SAML Provider** | ADFS, Shibboleth, Okta SAML and other SAML identity providers | The IdP's metadata or its SSO URL and **IdP Signing Certificate (PEM)**, **Default Tier**, **Group → Tier Mapping**, **Provider enabled**, **Auto-provision new users** |
| **SSO Users** | Accounts the providers created | Their IdP groups and current tier; re-apply the mapping without waiting for the next sign-in |

How the two mappings work:

| Concept | Behaviour |
|---|---|
| **Group → Tier Mapping** | One line per group: `GroupName=tier`, for example `Admins=admin` and `Developers=developer`. The highest tier any of the user's groups maps to wins; no match gives the **Default tier** (`user` unless you change it) |
| Re-sync | The mapping is applied again at **every** sign-in, so a group change at the IdP changes the tier at the next sign-in |
| **Auto-provision** (just-in-time) | On: a person's first sign-in creates their account and copies the starter configuration, as in step 2. Off: only people who already have an account can sign in |
| Redirect / metadata | OIDC: register `{base_url}/api/v1/auth/sso/callback/{id}` as the redirect URI. SAML: give the IdP the SP metadata from `/api/v1/auth/saml/{id}/metadata` |

The sign-in page then shows one button per enabled provider — its **Button label**, or *Sign in with*
followed by its name.

**Google and GitHub sign-in** are configured by environment variables, not in the UI:
`OAUTH_GOOGLE_CLIENT_ID` / `OAUTH_GOOGLE_CLIENT_SECRET` and `OAUTH_GITHUB_CLIENT_ID` /
`OAUTH_GITHUB_CLIENT_SECRET`. A person who signs in this way for the first time gets a new **user**-tier
account; the address in `ADMIN_EMAIL` gets the admin tier. Setup, callback URLs and provider consoles:
[OAuth documentation](../../OAuth/README.md).

**Checkpoint.** With a provider saved and **Enabled**, the sign-in page shows its button, and the first
sign-in through it adds the person to the **Users** table with the tier the mapping gave.

---

## Check it worked

- [ ] **analyst** is listed under **Administration** → **Users**, tier **USER**, status **Active**.
- [ ] Signed in as analyst, the sidebar showed no **Administration**, **Awareness**, **Intelligence** or
      **Components**.
- [ ] analyst has its own starter agents and LLM configurations, and no @UDERIA or @FIT.
- [ ] analyst's question was answered by analyst's own agent; admin does not see that session.
- [ ] As **developer**, analyst saw **Awareness**, **Intelligence** and **Components**; analyst is back on
      **User**.
- [ ] Switching a pane off under **Panes** removed it from analyst's sidebar.
- [ ] **Change Password** refused `password1`.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| *Email not verified. Please check your email for a verification link.* | The account was created without **Mark email as verified**, or registered itself, and no email arrived | Configure an email service, then ask the person to request a new link from the sign-in page; or deactivate the account and create one with a new username, ticking the box (the UI cannot verify an existing account) |
| *Username already exists* / *Email already exists* | An active account uses it | Choose another, or deactivate the other account |
| *Account is inactive. Please contact support.* | The account was deactivated | **Activate User** in its row |
| *Account temporarily locked due to too many failed attempts. Try again in … minutes.* | 5 failed sign-ins | Wait 15 minutes, or `POST /api/v1/admin/users/<user_id>/unlock` |
| The **Change User Tier** select is greyed out | It is your own row | Another admin changes your tier |
| A tier change does not show | The page was loaded before the change | Reload the page or sign in again |
| analyst's welcome button reads **Configure Application** | analyst has no default agent | Step 3 |
| analyst's **Test** fails on an LLM card | analyst's copy has no key | Each account keys its own LLM configurations (step 3) |
| No @UDERIA for analyst | It is installed for the first admin only | [Guide 34](34-get-help-from-uderia.md), step 8 |
| No **SSO** tab, no Google or GitHub button | Public core, or the licence does not entitle `enterprise-identity` | Local accounts only (steps 1–6) |
| The registration page creates accounts nobody verifies | Registration is always open; without an email service those accounts never sign in | Configure an email service, or ignore them; registrations per address are rate-limited |

## What you just used

- **Account** — a local user: username, email, password, tier, consumption profile, status.
- **Tier** — user · developer · admin: which views and features the account reaches.
- **Pane visibility** — per tier, which sidebar views appear (**Administration** → **Panes**).
- **Starter configuration** — `tda_config.json`, copied into each account on its first sign-in; never
  another account's configuration.
- **Per-account isolation** — agents, LLM keys, MCP servers, repositories and sessions belong to one
  account; sharing goes through agent packs or the Marketplace.
- **Email verification** — required before a non-admin account signs in; an admin can vouch for an address.
- **Identity federation** — OIDC, SAML, Google and GitHub sign-in with group-to-tier mapping and
  just-in-time accounts; enterprise package.

## Next

| Where to | Why |
|---|---|
| [Guide 30 · Quotas, rate limits and cost tracking](30-quotas-rate-limits-and-cost-tracking.md) | Give analyst the Free consumption profile, hit a limit, and price a model |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Hand an agent you built to another account |
| [Guide 34 · Get help from @UDERIA](34-get-help-from-uderia.md) | Install @UDERIA for analyst |
| [Guide 24 · Drive an agent from the REST API](24-drive-an-agent-from-the-rest-api.md) | Every account can create its own access tokens |
| [Profile tier system](../../FeatureProfile/PROFILE_TIER_SYSTEM.md) | The tier model in depth |
| [Security architecture](../../Architecture/SECURITY_ARCHITECTURE.md) | Identity, secrets and data isolation for the whole deployment |

All guides are listed in the [how-to index](README.md).
