# 32 · Upgrade a deployment safely

> **Track 7 — Operating a deployment** · about 30 minutes · after [guide 01](01-zero-to-first-answer.md)

By the end of this guide you will have:

- read **which version** your deployment runs, and **what the next one changes**;
- a **backup of every piece of state** the deployment keeps — taken before you touched anything;
- **upgraded** it — from a Python checkout or with Docker Compose;
- read the **first start** after the upgrade: the automatic database backup, the schema ledger, the prompt
  sync — and what an upgrade never overwrites;
- **checked** the result with a known question, and know where the Trust Circle may move;
- a **rollback** you can run in five minutes if you need it.

```mermaid
flowchart LR
    A[1 · Read the version] --> B[2 · Read what changes]
    B --> C[3 · Back up]
    C --> D[4 · Upgrade]
    D --> E[5 · Read the first start]
    E --> F[6 · Check]
    F --> G[7 · Roll back — if needed]
    F --> H[8 · Refresh @UDERIA]
```

---

## The idea in one minute

An upgrade replaces the **code**. Everything the deployment has **learned and stored** stays where it is, and
the first start of the new code brings the database up to it:

| The upgrade replaces | The upgrade keeps |
|---|---|
| The code, the default prompt files, the bundled pack file on disk | Your database: users, credentials, agents, settings, prompts a person edited, prompt overrides |
| The database schema — new tables and columns, applied at the first start | Sessions, files, planner cases, skills, the vector store, keys |
| The default text of every prompt **no person edited** | The @UDERIA you have installed — it is never re-seeded |

There are no migration commands to run. Every start applies the schema files and the bootstrap's own
changes; before an upgrade changes an existing database, the platform takes a **backup** of it and refuses to
start if it cannot. Your job is the part the platform cannot do for you: a copy of the *whole* state, and a
way back.

---

## Before you start

- Administrator access to the host that runs the platform, and to the platform's `admin` account.
- How it was installed: **Path A** (Python) or **Path B** (Docker) of [guide 01](01-zero-to-first-answer.md),
  or Docker Compose as in [Docker Deployment](../DOCKER.md).
- Free disk space next to `tda_auth.db` of at least **1.1 ×** its size — the automatic upgrade backup checks
  for that before it copies.
- A quiet moment: the platform does not answer while the server restarts.

With the enterprise package installed beside the core, upgrade it to its build of the same release at
step 4, the way you installed it.

---

## Step 1 · Read the version you run

1. Open the user menu (your avatar, top right) → **Info**.
2. Under the brand, the dialog reads **Version …**.

The same value is the first line the server logs at start: `Uderia version: …`. Where it comes from depends
on how you run — the platform takes the first of these that is set:

| How you run | The dialog shows | Example |
|---|---|---|
| A Docker image built with the compose file | The stamp baked in at build time — the `UDERIA_VERSION` you passed, else the compose file's default | `v1.29` |
| A git checkout with release tags (the development repository) | `git describe --tags` — a tag, plus commits since and `-dirty` for local edits | `v1.29`, `v1.29-3-g0f91833` |
| A git checkout of the public core | Its repository carries no tags, so the abbreviated commit id. Read the release with `git log -1 --format=%s` | `Export of uderia v1.29` |
| No git, no stamp | The installed package's version | `1.29.0` |

**Checkpoint.** You can name your release — `v1.29` in the examples. Write it down: it is where a rollback
returns to.

## Step 2 · Read what the new release changes

Two documents travel with every release:

| Document | For | Read |
|---|---|---|
| [What's New](../../WHATS_NEW.md) | Users — the same list the welcome screen shows under **What's New** | What people will notice |
| [Changelog](../../CHANGELOG.md) | Operators — every change, newest first, with why and what was verified | The entries between your version and the new one |

Fetch the new code without applying it, and list what is coming:

```bash
git fetch origin
git log --oneline HEAD..origin/main
```

In the changelog entries, look for three things:

| Look for | Why |
|---|---|
| New environment variables | The compose file declares them under `environment:`; a Python deployment reads them from `.env`. A new switch off by default needs nothing; one you want on, you add |
| Changed defaults | A setting you relied on may now start differently |
| Schema changes | Expected — the first start applies them after its backup (step 5) |

**Checkpoint.** You know which releases you are crossing and whether any of them asks you to do something.

## Step 3 · Back up the whole state

The automatic backup at step 5 covers the main database only. Take your own copy of everything, with the
server **stopped** so the databases are consistent.

What the deployment keeps — the same list `Dockerfile.dockerignore` keeps out of every image:

| Path | Holds |
|---|---|
| `.env` | `SECRET_KEY` and `TDA_ENCRYPTION_KEY` — without the second, no stored credential and no file can be opened |
| `tda_keys/` | The JWT secret, the provenance signing key, the licence files |
| `tda_auth.db` | Users, encrypted credentials, agents and their settings, prompts, file metadata, the schema ledger |
| `tda_eval.db`, `tda_eval/` | Evaluation datasets, runs and scores |
| `tda_sessions/` | Every conversation |
| `tda_files/` | The **Platform local** file store |
| `tda_skills/` | Skills installed at runtime |
| `rag/` | Planner repository cases |
| `.chromadb_rag_cache/` | The local vector store (knowledge and planner repositories) |
| `marketplace_data/` | Content published to the marketplace from this deployment |
| `backups/` | The daily verified database copies |

**Path A — Python.** Stop the server, then, from the project root:

```bash
tar czf ../uderia-state-$(date +%Y%m%d-%H%M).tgz $(ls -d .env tda_keys tda_auth.db tda_eval.db tda_eval \
  tda_sessions tda_files tda_skills rag .chromadb_rag_cache marketplace_data backups 2>/dev/null)
```

**Path B — Docker.** If the compose file mounts these paths from the host, stop the container
(`docker compose stop`) and run the same `tar` in the host directory. If it mounts **nothing**, the state
lives inside the container and is **lost** when the new image replaces it — copy it out first, while the
container still exists:

```bash
mkdir -p ../uderia-state && for p in .env tda_keys tda_auth.db tda_eval.db tda_sessions tda_files tda_skills rag .chromadb_rag_cache; do
  docker cp uderia-v1-29:/app/$p ../uderia-state/ 2>/dev/null; done
```

(Use your container's name — `docker ps` shows it.) Then add the mounts to the compose file before step 4;
step 4 shows them.

> **State outside the host.** A Postgres session backend, an S3, Azure or Google Cloud file store, a Teradata
> or Qdrant vector store, a Neo4j graph store: back them up with their own tools. Files in a cloud store are
> encrypted under keys that `.env` and `tda_keys/` open — keep the two together.

> **A database copy without stopping.** An administrator can ask for a verified copy of `tda_auth.db` while
> the server runs: `POST /api/v1/admin/db-health/backup` writes `backups/db/tda_auth-<date>-<time>.db`. The
> platform takes the same copy every night at 02:30 UTC (the platform job **Database Backup**) and keeps
> seven (`TDA_DB_BACKUP_KEEP`). It covers `tda_auth.db` alone — not a replacement for the full copy above.

**Checkpoint.** The archive exists, and `tar tzf ../uderia-state-*.tgz | head` lists `.env`, `tda_keys/` and
`tda_auth.db`.

## Step 4 · Upgrade

Choose your path.

### Path A — Python

```bash
git status                      # local edits to tracked files would block the pull — commit or stash them
git pull
pip install -r requirements.txt # new or updated dependencies
pip install -e .                # links the new source into the environment
python -m trusted_data_agent.main
```

Run it in the environment the platform uses (`source venv/bin/activate`, or `conda activate uderia312`).

### Path B — Docker Compose

The compose file in the repository is the maintainer's, and you change it once, before your first upgrade:

| Change | Why |
|---|---|
| A `volumes:` block mounting the state of step 3 from the host | Without it, `up -d` with a new image starts from an empty database |
| `CORS_ALLOWED_ORIGINS` and `APP_BASE_URL` set to your own address | The browser origins allowed, and the base of every OAuth, SSO and connector callback |
| `privileged: true`, if present | Review whether your deployment needs it |

A `volumes:` block with the same mounts as [Docker Deployment](../DOCKER.md#initial-setup), relative to the
compose file:

```yaml
    volumes:
      - ./tda_auth.db:/app/tda_auth.db
      - ./tda_eval.db:/app/tda_eval.db
      - ./tda_sessions:/app/tda_sessions
      - ./tda_keys:/app/tda_keys
      - ./tda_files:/app/tda_files
      - ./tda_skills:/app/tda_skills
      - ./rag:/app/rag
      - ./.chromadb_rag_cache:/app/.chromadb_rag_cache
      - ./backups:/app/backups
      - ./.env:/app/.env
```

Create empty `tda_auth.db`, `tda_eval.db` and `.env` files first if they do not exist, so Docker mounts files
rather than directories. Then:

```bash
git pull
UDERIA_VERSION="$(git describe --tags)" docker compose build
docker compose up -d
docker compose logs -f
```

`UDERIA_VERSION` is the version the **Info** dialog will show. In a checkout without release tags — the
public core — leave it out and run `docker compose build`: the compose file's default names the release.
Each release renames the image and the container (`uderia-v1-29` → the next); the previous image stays on
the host until you remove it, which is what makes the Docker rollback in step 7 fast.

**Checkpoint.** The server answers on <http://localhost:5050> again (after about twenty seconds).

## Step 5 · Read the first start

Watch the log of the first start after the upgrade:

| Log line | Meaning |
|---|---|
| `Uderia version: …` | The new version is running |
| `schema_ledger: upgrade detected — backup taken: …/tda_auth.db.bak-<date>-<time>-upgrade` | The database is about to change; a consistent copy was taken first, beside `tda_auth.db` |
| `Default prompts: N seeded, N followed the release, N kept as a person edited them, N unchanged` | The prompt sync — only logged when a prompt was seeded or followed the release |
| `Embedding model ready in … s — knowledge retrieval is on` | Knowledge repositories can be searched |

What the first start does, and what it never does:

| It does | It never does |
|---|---|
| Decides whether this start is an upgrade: it fingerprints the schema files, the schema statements in the code and the release (`vMAJOR.MINOR`), and compares with the last start | Upgrade an existing database without a backup — unless you told it to (`TDA_SCHEMA_BACKUP`, below) |
| Takes the backup, keeps the newest three, and records the start in the `schema_ledger` table: version, fingerprint, backup, the resulting schema | Delete your daily backups in `backups/db/` |
| Applies the schema files and the bootstrap's own changes | Run a migration you have to call by hand — there is none |
| Seeds a prompt the database lacks; brings a prompt **no person edited** to the release's text, keeping the replaced text in the prompt's version history | Overwrite a prompt a person edited, or a prompt override |
| Loads the embedding model in the background | Install @UDERIA, or any bundled pack, a second time — not after an upgrade, not after a rebuilt image |

The backup is governed by one environment variable:

| `TDA_SCHEMA_BACKUP` | Effect |
|---|---|
| `required` *(default)* | No backup, no upgrade: the start stops with *The database schema is about to change and no backup could be taken (…). The start is refused so nothing is changed.* |
| `best_effort` | Upgrades anyway, with a warning |
| `off` | Upgrades without a backup |

In the public core the version is a commit id, so every pulled commit counts as an upgrade and gets its own
backup — the newest three are kept.

**Checkpoint.** You found the `Uderia version:` line with the new version, and — on a deployment that
already held data — the `backup taken` line with a file you can see beside `tda_auth.db`.

## Step 6 · Check the result

1. User menu → **Info**: **Version** names the new release.
2. The status endpoint, as in [guide 01](01-zero-to-first-answer.md#check-it-worked): `"isConfigured": true`
   and `"knowledge": {"state": "ready", …}`.
3. Ask a question with a known answer. With @FIT from [guide 04](04-build-your-first-data-agent.md):

   ```
   Who are our top three customers by total spend?
   ```

   | Customer | Total spend |
   |---|---|
   | Mikhail Smirnov | 6,999.00 |
   | Leo Taylor | 6,495.00 |
   | Peregrine Took | 5,999.99 |

   *(Values as of December 2026.)*
4. Open the **Trust Circle** ([guide 17](17-read-the-trust-circle.md)). On a signed and attested agent, the
   SIGNED station compares what runs with what was signed. If your upgrade also moved something its
   *deployment* half records — the LLM configuration, the tools the MCP server offers — SIGNED reads
   **changed**, and its Evidence names the drift. Re-attest after checking it was intended
   ([guide 18](18-sign-attest-and-activate.md), Part C).

**Checkpoint.** The version is new, the status is ready, and @FIT's figures match the table.

## Step 7 · Roll back — if you need to

Roll back the **code and the database together**: the new release may have added tables and columns the
older code was not written for.

**Path A — Python.**

```bash
# 1. Stop the server.
# 2. Return to the release you wrote down in step 1:
git log --oneline -10                   # public core: git log --oneline --grep "Export of uderia"
git checkout <the previous tag or commit>
pip install -r requirements.txt && pip install -e .
# 3. Put back the database the upgrade backed up:
mv tda_auth.db tda_auth.db.after-upgrade
for f in tda_auth.db-wal tda_auth.db-shm; do [ -f "$f" ] && mv "$f" "$f.after-upgrade"; done
cp tda_auth.db.bak-<date>-<time>-upgrade tda_auth.db
# 4. Start it.
python -m trusted_data_agent.main
```

**Path B — Docker.** Stop the container (`docker compose stop`), check out the previous release as above, put
the database back the same way in the mounted host directory, and run `docker compose up -d`: the older
compose file names the older image, which is still on the host. Check that your own compose edits —
the `volumes:` block above all — survived the checkout: a compose file without them starts from an empty
database.

The upgrade backup returns the database to the moment the upgrade started — what was written after it is
not in it. For everything else (sessions, files, keys), restore the archive of step 3. On the next start the
prompts no person edited follow the older release's text again.

**Checkpoint.** **Info** shows the release you wrote down, and step 6's question answers as before.

## Step 8 · Keep @UDERIA current

An upgrade brings a new documentation pack, but never touches the @UDERIA you have installed: until you
refresh it, it answers from the documentation of the release it came with. Refresh it in place, keeping its
id and its default status — [guide 34, step 9](34-get-help-from-uderia.md#step-9--keep-uderia-current-after-an-upgrade).

**Checkpoint.** Ask @UDERIA about a change the changelog names; it answers from the new documentation.

---

## Check it worked

- [ ] You wrote down the version you ran before the upgrade.
- [ ] A full state archive exists outside the project directory.
- [ ] The log shows `Uderia version:` with the new version and, on an existing database, `backup taken`.
- [ ] **Info** shows the new version; `/api/status` reads ready.
- [ ] @FIT's top-three answer matches step 6.
- [ ] @UDERIA has been refreshed.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The start stops with *The database schema is about to change and no backup could be taken (…)* | Not enough free space beside `tda_auth.db` (the copy needs 1.1 × its size), or the copy failed | Free space and start again. Only if you hold your own backup from step 3: `TDA_SCHEMA_BACKUP=best_effort` |
| `git pull` refuses: local changes would be overwritten | You edited a tracked file — often `docker-compose.yml` or `tda_config.json` | `git stash`, pull, then `git stash pop` and resolve |
| **Info** still shows the old version | Docker: the image was not rebuilt, or the container not recreated. Python: the old process still runs | `docker compose build` then `docker compose up -d`; or stop every old server process and start again |
| **Info** shows `-dirty` | Tracked files differ from the commit | `git status`; intended edits are fine, the suffix only reports them |
| **Info** shows a commit id, not a release | A public-core checkout — its repository carries no tags | Expected; `git log -1 --format=%s` names the release |
| After a Docker upgrade, every user and agent is gone and `admin` / `admin` signs in | The container had no volumes; the new one started from an empty database | Stop it, add the `volumes:` block (step 4), restore the state of step 3 into the mounted paths, start again |
| `ModuleNotFoundError` or `ImportError` at start | New dependencies not installed, or another environment active | Activate the environment; `pip install -r requirements.txt && pip install -e .` |
| LLM tests fail on credentials that worked before | `TDA_ENCRYPTION_KEY` does not reach the new process or container | Mount or copy the same `.env`; never generate a new key for an installation that holds credentials |
| A prompt still reads its old text after the upgrade | A person edited it, so the release keeps it | By design; with the enterprise package, compare it in **Administration** → **Prompts** |
| @UDERIA answers from older documentation | The installed pack is never refreshed by an upgrade | Step 8 |
| SIGNED reads **changed** after the upgrade | A recorded ingredient of the agent differs from what was signed or attested | Read the Evidence; re-sign or re-attest ([guide 18](18-sign-attest-and-activate.md)) |

## What you just used

- **Version** — one value per deployment, shown in **Info** and logged at start: a build stamp, else git,
  else the package version.
- **Schema ledger** — the record, in `tda_auth.db`, of what each start did to the database: version,
  fingerprint, backup, resulting schema.
- **Upgrade backup** — the consistent copy (`tda_auth.db.bak-…-upgrade`) the platform takes before it changes
  an existing database; the newest three are kept.
- **Prompt sync** — at every start, prompts no person edited follow the release; edited prompts and overrides
  are kept.
- **Bundled packs** — installed once, at the first start of a deployment; refreshed only when you do it.

## Next

| Where to | Why |
|---|---|
| [Guide 34 · Get help from @UDERIA](34-get-help-from-uderia.md) | Refresh the help agent after every upgrade |
| [Guide 18 · Sign, attest and activate](18-sign-attest-and-activate.md) | What to do when the Trust Circle reads **changed** |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | An answer that changed after the upgrade |
| [Docker Deployment](../DOCKER.md) | Volumes, secrets and the hardened profile for a container deployment |
| [Release process](../../RELEASE.md) | How a release is versioned and stamped |

All guides are listed in the [how-to index](README.md).
