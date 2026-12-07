# 01 · From zero to a first answer

> **Track 1 — Getting started** · about 20 minutes · for anyone installing the Uderia platform for the first time

By the end of this guide you will have:

- the Uderia platform running on your machine, its secrets set before any credential is stored;
- the default `admin` account secured with your own password;
- one LLM configuration with a tested key;
- an answer from **@UDERIA**, the documentation assistant that ships with the platform.

You do not need a database or an MCP server for any of this. @UDERIA is a **Focus** agent: it answers from a
knowledge repository — the platform's own documentation, already embedded — so the only external service
it needs is an LLM. Connecting your data comes in [guide 03](03-connect-a-data-source.md).

```mermaid
flowchart LR
    A[1 · Get the code] --> B[2 · Install]
    B --> C[3 · Set secrets]
    C --> D[4 · Start]
    D --> E[5 · Secure admin]
    E --> F[6 · Key an LLM]
    F --> G[7 · Wire @UDERIA]
    G --> H[8 · Make it default]
    H --> I[9 · Ask]
```

---

## Before you start

| You need | Why | Check |
|---|---|---|
| **Python 3.12** — *or* Docker Engine with Compose v2 | The code uses 3.12-only APIs; an older Python fails at runtime, not at install | `python3.12 --version` · `docker --version` |
| **4 GB of free memory, 5 GB of disk** | One process holds the web server, the agents, the vector store and the embedding model | — |
| **An API key** for one provider: Google, Anthropic, OpenAI, Azure OpenAI, AWS Bedrock, OpenRouter, Friendli.AI, xAI or Celeris — *or* a local Ollama | Every agent reasons with an LLM | The provider's console |
| **Outbound HTTPS** to your provider, and to `huggingface.co` once | The embedding model (about 90 MB) downloads on the first start only | — |

> **Tip.** If you have no preference, a Google Gemini key from [Google AI Studio](https://aistudio.google.com/app/apikey)
> needs the fewest steps: the platform ships a ready-made Gemini configuration that @UDERIA is already wired to,
> so steps 6 and 7 shrink to pasting the key.

Full sizing, every provider's credentials, and the command-line options are in the
[Installation and Setup Guide](../INSTALL.md). This guide takes the shortest path through it.

---

## Step 1 · Get the code

```bash
git clone https://github.com/rgeissen/uderia-core.git
cd uderia-core
```

Every command below runs from this directory.

## Step 2 · Install

Choose **one** path.

### Path A — Python (recommended for a first look)

```bash
python3.12 -m venv venv
source venv/bin/activate          # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                  # links the source into the environment — required
```

On macOS with conda, `bash maintenance/setup_python312_env.sh && conda activate uderia312` does all four
lines and verifies the result.

### Path B — Docker

```bash
docker build -t uderia:latest .
```

The image is about 3 GB; the first build takes a few minutes.

**Checkpoint.** Path A: `python -c "import trusted_data_agent"` prints nothing. Path B: `docker images uderia`
lists the image.

## Step 3 · Set the two secrets — before the first start

The platform reads two secrets from a `.env` file in the project root:

| Secret | What it protects | If missing |
|---|---|---|
| `SECRET_KEY` | Browser sessions (cookies, CSRF) | The server **refuses to start**: `ValueError: SECRET_KEY is not set` |
| `TDA_ENCRYPTION_KEY` | Every credential you store — the API key you enter in step 6 included | The platform falls back to a **public development key**, so your stored keys are only obfuscated |

Create both in one command:

```bash
python3 -c "import secrets; open('.env','w').write(f'SECRET_KEY={secrets.token_urlsafe(32)}\nTDA_ENCRYPTION_KEY={secrets.token_urlsafe(48)}\n'); print('.env written')"
```

> **Why now, and not later.** `TDA_ENCRYPTION_KEY` encrypts credentials as they are saved. Setting it *after*
> a key has been stored makes that key unreadable. On an installation that already holds credentials, never
> edit the value by hand — stop the server and run `python maintenance/rotate_encryption_key.py`.

Keep `.env` out of version control and out of images (the repository's ignore files already do both).

The third secret, the JWT signing key, needs no action: the first start generates a unique
`tda_keys/jwt_secret.key`.

## Step 4 · Start the server

**Path A**

```bash
python -m trusted_data_agent.main
```

**Path B**

```bash
docker run -d --name uderia -p 5050:5050 --env-file .env uderia:latest
docker logs -f uderia
```

> The `docker run` above is for a first look: the database lives inside the container and is lost when the
> container is removed. For a lasting deployment, follow [Docker Deployment](../DOCKER.md).

The server answers on <http://localhost:5050> after about twenty seconds. Two things then continue **in the
background**; watch the log for them:

| Log line | Meaning |
|---|---|
| `Loading the embedding model all-MiniLM-L6-v2 in the background — first start: downloading it once …` | The model that turns text into vectors is downloading (first start only) |
| `Embedding model ready in … s — knowledge retrieval is on` | Knowledge repositories can be searched |
| `Bundled pack 'Uderia Expert' installed for admin: … agent(s) in … s` | @UDERIA and its documentation repository are installed, vectors included — nothing is embedded on your machine |

**Checkpoint.** All three lines have appeared. The pack is seeded **once**: a later start, or a deployment
whose admin removed the pack, is never touched again.

> Running from the development repository rather than the public core? The bundled pack is not tracked
> there, so the third line does not appear; build the pack with `agent_packs/uderia_expert/build.py` or
> continue with any other Focus agent.

## Step 5 · Sign in and secure the admin account

1. Open <http://localhost:5050> and sign in as **`admin`** / **`admin`**.
2. Open the user menu (your avatar, top right) → **Change Password**.
3. Enter the current password and a new one: **at least 8 characters, with an upper-case letter, a
   lower-case letter and a digit**.

**Checkpoint.** Sign out and back in with the new password.

> Do this before anything else. The default credentials are public, and every account you create later is
> administered from this one.

## Step 6 · Give an LLM its key

Your account starts with one LLM configuration for each of the nine cloud providers — named, with a model
chosen, but without a key. (Ollama and MLX run locally and have no starter card; add theirs with
**+ Add Configuration**.)

1. In the left sidebar, open **Anatomy**, then the **LLMs** tab.
2. Find the card for your provider — for example **Google - Gemini Flash Lite** or **Anthropic - Haiku 4.5**
   — and press **Edit**.
3. Paste your key into the credential field. (Azure and AWS ask for more fields; see the
   [User Guide](../USER_GUIDE.md#step-2-configure-llm-providers).)
4. Optional: press the refresh icon beside **Model** to load the provider's current list. Recommended models
   are listed first, marked ★, then **All Models**; type in *Search models…* to find one by name.
5. Press **Update**, then press **Test** on the card.

**Checkpoint.** The card reads **✓ Credentials valid**.

> **Using a provider that has no card?** Press **+ Add Configuration** instead. The provider of an existing
> configuration cannot be changed after it is created — that is by design, because agents refer to the
> configuration, not to the key.

## Step 7 · Point @UDERIA at that LLM

An *agent* — called a **profile** in the configuration screens — combines an LLM with whatever the agent
works on. @UDERIA was installed with the LLM configuration that was active at the time, which on a fresh
install is **Google - Gemini Flash Lite**. If that is the one you keyed, skip to step 8.

1. In **Anatomy**, open the **Agent Profiles** tab, then the **Focus** tab (blue).
2. On the **@UDERIA** card, open **More options** (⋯) → **Edit Profile**.
3. Under **LLM Configuration**, choose the configuration you tested in step 6.
4. Press **Save Profile**.

**Checkpoint.** The @UDERIA card carries no yellow **No Knowledge Collections** warning — its documentation
repository is attached.

## Step 8 · Make @UDERIA your default agent

The default agent answers every question that does not name another one.

1. On the @UDERIA card, press the **star** (*Click to test and set as default*).
2. The platform first tests the agent — a real round trip to its LLM — and, if the test passes, makes it
   the default **and activates it**: the toggle under the star, **Activate for Consumption**, switches on.

**Checkpoint.** The star is yellow, the card has an orange border and the toggle under the star is on. The
LLMs tab now shows a **Default** badge on the configuration @UDERIA uses.

> **Activate for Consumption** is what makes an agent callable by `@TAG` in the chat and through the REST
> API. The default agent is always activated; other agents are activated with the toggle alone
> ([guide 04](04-build-your-first-data-agent.md), step 2; [guide 18](18-sign-attest-and-activate.md)).

## Step 9 · Ask your first question

1. Open **Reasoning** in the sidebar. The welcome button now reads **Start Reasoning** — press it.
2. Ask:

   ```
   What are the four agent classes, and when should I use each?
   ```

3. While it works, the **Live Status** panel on the right shows the knowledge retrieval: the documents the
   question matched and how much of the context window they used.

**Checkpoint.** The answer names **Ideate**, **Focus**, **Optimize** and **Coordinate**, and the token
counters in the header are above zero.

A few more questions worth asking @UDERIA right away:

```
How do I connect a Teradata MCP server?
What does the Trust Circle show, and how do I read it?
How do I keep an API key out of the browser when I automate with the REST API?
```

---

## Check it worked

- [ ] The server log shows *Embedding model ready* and *Bundled pack 'Uderia Expert' installed*.
- [ ] `admin` / `admin` no longer signs in.
- [ ] One LLM card reads **✓ Credentials valid**.
- [ ] @UDERIA has the yellow star.
- [ ] A question in Reasoning returns an answer drawn from the documentation.

The same state is visible to a script. Sign in, then read the status endpoint:

```bash
JWT=$(curl -s -X POST http://localhost:5050/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "<your new password>"}' | python3 -c "import json,sys; print(json.load(sys.stdin)['token'])")

curl -s http://localhost:5050/api/status -H "Authorization: Bearer $JWT" | python3 -m json.tool
```

Expect `"isConfigured": true` (a default agent exists) and `"knowledge": {"state": "ready", …}`.

---

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| `ValueError: SECRET_KEY is not set` | No `.env`, or the server was started from another directory | Run step 3 in the project root; start from the project root |
| `ModuleNotFoundError: trusted_data_agent` | The editable install is missing, or another environment is active | Activate the environment, then `pip install -e .` from the project root |
| Errors about unsupported syntax or missing standard-library names | Python older than 3.12 | Recreate the environment with `python3.12` |
| The header's knowledge lane stays on **Connecting**; `/api/status` reads `"state": "loading"` | The embedding model is still downloading | Wait for *Embedding model ready*; on a host without internet access, pre-populate `~/.cache/huggingface` and start with `--offline` |
| `"state": "failed"` | The download was blocked or interrupted | Read the error in the log, allow `huggingface.co`, restart |
| No @UDERIA card under **Focus** | The pack was not seeded: development checkout, or the admin removed it earlier | Look for `Bundled pack` lines in the log; the seed never repeats once recorded |
| **Test** shows `✗ …` on the LLM card | Wrong key, a model your account may not use, or no network route to the provider | Re-enter the key; refresh the model list and choose a Recommended model |
| The star's test fails | @UDERIA still points at an LLM configuration without a key | Step 7 |
| The welcome button still reads **Configure Application** | No default agent passed its test | Step 8; the line under the button names the reason the test failed |
| *New password does not meet requirements* | The new password breaks a rule | At least 8 characters, upper case, lower case and a digit |

Still stuck? Ask @UDERIA — or, before it works, read the [User Guide's troubleshooting section](../USER_GUIDE.md#troubleshooting).

---

## What you just used

- **Uderia** is a framework for trusted data agents; **the Uderia platform** is its runtime — the server, the
  interface and the REST API you just started.
- An **agent** (a *profile* in the configuration screens) binds an LLM to what it works on. Its **class**
  decides how it works: **Ideate** converses, **Focus** answers from knowledge repositories, **Optimize**
  plans and runs tools against your data, **Coordinate** routes a question to other agents.
- An **agent pack** bundles agents with their repositories so they install in one step — @UDERIA arrived as one.
- Your configuration is **yours**: LLM keys, agents and sessions are stored per user, and keys are encrypted
  with the key you set in step 3.

## Next

| Where to | Why |
|---|---|
| [Guide 34 · Get help from @UDERIA](34-get-help-from-uderia.md) | Get the most from the help agent you just used: good questions, its sources, its limits |
| [Guide 02 · Connect an LLM provider](02-connect-an-llm-provider.md) | Add a second provider, compare models on the same question |
| [Guide 03 · Connect a data source](03-connect-a-data-source.md) | Test the public demo database — the starting point for data agents |
| [Guide 04 · Build your first data agent](04-build-your-first-data-agent.md) | Build an Optimize agent and watch it plan, query and chart |
| [Guide 05 · Choose a profile class](05-choose-a-profile-class.md) | Decide between Ideate, Focus, Optimize and Coordinate for your own use case |
| [User Guide](../USER_GUIDE.md) | A tour of every view: Reasoning, Trust, Intelligence, Components, Marketplace, Anatomy |

All guides are listed in the [how-to index](README.md) — and, inside the platform, under the user menu →
**How-to guides**.
