# 16 · Work with files and file stores

> **Track 3 — Components in practice** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- **attached a CSV** of your own to a question and had **@FIT** compare it with the live prices in `fitness_db`;
- **kept** the answer's table and the attachment in **Files**, and found them again in the **Files** panel,
  with where each came from;
- **downloaded** a kept file through the one governed exit, in the format you chose;
- switched on **the agent's own Files tool**, so @FIT can find, read and save files itself;
- *as an administrator:* seen where files are stored, how stores, encryption, quotas and capacity are
  governed, and how to bind an agent to a store.

```mermaid
flowchart LR
    A[1 · Check @FIT] --> B[2 · Make a CSV]
    B --> C[3 · Attach and ask]
    C --> D[4 · Read the trace]
    D --> E[5 · Keep]
    E --> F[6 · Find and download]
    F --> G[7 · The agent's own tool]
    G --> H[8 · Stores and capacity]
```

---

## The idea in one minute

**Files** is a builtin component. Everything a conversation produces that is a *file* lives there: a table,
chart or answer you **kept**, a file an agent **saved**, an export, and **every attachment** you add to a
question. Three bindings decide what happens to a file:

| Question | Decided by |
|---|---|
| Who sees, downloads and deletes it | **You** — the user who owns it |
| Where its bytes live | **The agent of the turn** — its file store, else the administrator's default store, else **Platform local** |
| Where it came from | **The conversation and turn** — the agent, the model, the question and the answer's evidence are copied onto the file |

Two lifetimes keep things tidy:

| Lifetime | What | When it goes |
|---|---|---|
| *Deleted with the conversation* | An attachment you did not keep | When its conversation is deleted |
| *Kept* | Anything you pressed **Keep** on, or an agent saved | Only when you delete it — it then waits in **Recently deleted** before it is purged |

Every file is **encrypted at rest** by default: each file has its own key, and the store sees only
ciphertext under an opaque name. The only way a file leaves the platform is **Download**, which the
administrator's policy governs.

Files is on for every agent. What is **off** by default is the agent's own tool, `TDA_Files`: you keep files
*from* an agent's answers, and the agent cannot see them until you switch the tool on (step 7).

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server
  **Uderia demo — read-only (fitness_db)**.
- A plain-text editor, or a shell, to write a three-line CSV file.

Everything in this guide works in the public core, the cloud stores in step 8 included. Only **external key
managers** (AWS KMS, Azure Key Vault, Google Cloud KMS, HashiCorp Vault) need the enterprise package; without
it the platform's own key wraps every file.

---

## Step 1 · Check that Files is on for @FIT

1. **Anatomy** → **Agent Profiles** → **Optimize** → on the **@FIT** card, **More options** (⋯) → **Edit Profile**.
2. Open **Capabilities** → **Component Configuration**. Find **Files**: its toggle is on. An agent made in
   the editor starts with Files on.
3. Under the Files row, leave the second toggle — *The agent can list, read and save files itself
   (TDA_Files)* — **off** for now. You switch it on in step 7.
4. Open **AI Stack** → **Provider Configuration** → **File Store**. Leave **Default — Platform local**.
5. Press **Save Profile** (or close the dialog if you changed nothing).

**Checkpoint.** The note under **File Store** reads *New files from this agent are stored in **Platform
local**, encrypted. Files already kept stay where they are.*

## Step 2 · Write a small price list

Create a file called `price_changes.csv` with exactly these lines:

```csv
ProductName,NewPrice
Endurance 720 E Elliptical,1049.00
Commercial 1750 Treadmill,1799.00
Concept2 Model D Rower,900.00
```

From a shell:

```bash
printf 'ProductName,NewPrice\nEndurance 720 E Elliptical,1049.00\nCommercial 1750 Treadmill,1799.00\nConcept2 Model D Rower,900.00\n' > price_changes.csv
```

**Checkpoint.** The file has four lines: a header and three products.

## Step 3 · Attach it to a question

1. **Reasoning** → start a new session. Type `@` and choose **@FIT**.
2. Press the **paperclip** (*Attach files to your message*) at the left of the question box. With Files on
   for the agent, a menu opens: **From your computer…** and **From Files…**. Choose **From your computer…**
   and pick `price_changes.csv`. (You can also drop the file on the question box.)
3. A chip with the file name appears above the box. Ask:

   ```
   Compare the new prices in the attached file with the current prices in fitness_db. Show product, current price, new price, the change and the change in percent.
   ```

**Checkpoint.** The answer holds a table like this:

| Product | Current price | New price | Change | Change % |
|---|---|---|---|---|
| Endurance 720 E Elliptical | 999.00 | 1,049.00 | +50.00 | +5.0 % |
| Commercial 1750 Treadmill | 1,899.00 | 1,799.00 | −100.00 | −5.3 % |
| Concept2 Model D Rower | 900.00 | 900.00 | 0.00 | 0.0 % |

*(Current prices as of December 2026.)* The new prices come from your file; the current ones from the
database.

What the platform accepts as an attachment:

| | |
|---|---|
| Types | `.pdf` `.txt` `.docx` `.md` · images `.jpg` `.jpeg` `.png` `.gif` `.webp` · tables `.csv` `.tsv` `.xlsx` |
| Size | Up to 50 MB per file, up to 5 files per message |
| A table | Read as a table: the model sees a header line `[N rows · M columns]` and the rows, at most 500 rows — longer tables say how many are shown |
| Storage | Encrypted in the agent's store, listed in Files under **Uploads**, deleted with the conversation unless you keep it |

## Step 4 · Read how the file was used

Open the **Live Status** panel for the turn:

| You see | What happened |
|---|---|
| **Tool Execution Intent** | The SQL @FIT ran — it names the three products from your file, for example in a `WHERE ProductName IN (…)` |
| **Tool Execution Result** | The three current prices |
| **Context Window Assembly** | The attachment's text took a share of the context window, beside the conversation and the tools |

> **Attachments as verified sources (deployment switch).** When the administrator starts the platform with
> `TDA_ATTACHMENT_SOURCES=1` (in `.env`, or the compose file's environment), the platform reads an
> attachment itself and vouches for it: the chip reads **read · CSV · 1 table · 3 rows** as soon as the
> upload returns and **used as source · CSV · 1 table · 3 rows** after the turn, Live Status shows a step
> **Attachments Read as Sources**, the grounding check holds the answer to the file, and the compute tool can
> work on its rows. Per agent, **Trust** → **Attachment Sources** adds one option: *Transcribe unreadable
> images with the model* — recorded as *unverified*. The switch is off by default; without it the file still
> reaches the model as in step 3.

## Step 5 · Keep the result and the attachment

1. Under the answer's table, in the row of acts, press **Keep**.
2. In the question bubble above, the attachment chip carries its own **Keep** (*Deleted with the
   conversation unless you keep it*). Press it.

**Checkpoint.** The table's button now reads **Kept · Open**, and a line says *Kept as …csv.* The chip reads
**Kept** (*Kept in Files — it stays when the conversation is deleted*).

| You can keep | With | What becomes a file |
|---|---|---|
| A table in an answer | **Keep** under the table | A CSV, built by the server from the stored answer |
| A chart | **Keep** under the chart | Two files: the chart as PNG and its data as CSV |
| The whole answer | **Keep answer** in the answer's action row | The answer as Markdown |
| An attachment | **Keep** on its chip | The same file — its lifetime changes, nothing is copied |

Keeping the same content twice is recognised: the platform offers the existing file first, with
**Keep another copy** if you really want a second one. The **Keep** acts appear only when Files is on for
the agent that answered.

## Step 6 · Find a file again, and take it out

1. Open the **Workspace** in the **Resource Panel**. Its **Files** section lists your eight newest
   files; press **All files (N) →**. The **Files** panel opens.
2. Narrow the list with the search box (*Search files*) or the chips: **All**, **Tables**, **Documents**,
   **Images**, **Exports**, **Uploads**, **Recently deleted**.
3. Select the kept table. The detail shows a preview and **Where this came from**: **Conversation**,
   **Turn** (with your question), **Agent**, **Model**, **Evidence** and **Stored in**. **Used in** lists the
   turns that read the file.
4. Press **Download** — the button names the default format. The arrow beside it lists the others:

   | File | Download as |
   |---|---|
   | A table | **CSV** (*UTF-8, opens cleanly in Excel; formulas neutralised*) or **XLSX** |
   | A document | **Markdown**, **DOCX** or **PDF** |
   | Anything else | As kept |

   With evidence recorded for the answer, **With evidence (zip)** adds *the file and the evidence of its
   answer, verifiable offline*.

**Checkpoint.** The CSV opens in your spreadsheet with the three rows of step 3.

Other acts in the detail: **Ask about this file** attaches it to the conversation, **Open in Canvas**,
**Add to knowledge** (a document into a knowledge repository), **Rename**, **Delete** (to **Recently
deleted**, with **Undo**). To attach a kept file to a *new* question, use the paperclip → **From Files…**:
*Anything you kept — attached by reference, no copy is made.*

The same list, without the preview, is in **Components** → **Files** → the **Files** tab: rename, keep,
download, delete and restore per file.

## Step 7 · Let @FIT use Files itself

1. **Edit Profile** on @FIT → **Capabilities** → **Component Configuration** → under **Files**, switch on
   *The agent can list, read and save files itself (TDA_Files)*. Press **Save Profile**.
2. Start a **new** session — the CSV is not attached here — and ask @FIT:

   ```
   Read price_changes.csv from my Files. Which product gets cheaper, and by how much?
   ```

**Checkpoint.** Live Status shows `TDA_Files` calls — `list` to find the file, then `read` — and the answer
names the **Commercial 1750 Treadmill**, **100.00** cheaper (from 1,899.00 to 1,799.00) once @FIT has
fetched the current price.

3. Ask:

   ```
   Save that comparison as price_review_2026-12.md in my Files.
   ```

**Checkpoint.** The Files panel lists `price_review_2026-12.md` under **Documents**, with **@FIT** as its agent.

What the switch gives the agent:

| Action | What it does |
|---|---|
| `list` | Finds a file by words of its name, its conversation or its question |
| `read` | Reads a kept file into the turn — a table as columns and rows, which the compute tool can combine with query results; a document as its text |
| `save` | Keeps something it produced in this turn: text it wrote (`.md`, `.csv`, `.json`, `.sql`, `.txt`), or a query result of the turn as CSV, without retyping its rows |

Switching the tool on also brings in its companion skill, **files-expert** (what is worth keeping, how to
name it); with the tool off the agent carries neither and pays no tokens for them. The switch is part of the
agent's signed configuration: on a signed agent it reads as a change, and needs a re-sign
([guide 18](18-sign-attest-and-activate.md), Part C).

## Step 8 · Stores, policy and capacity (administrator)

Everything here is under **Administration** → **Components** → **Files**. Beside **Overview** (the global
switch) and **Users** (per-user overrides) the component has four tabs of its own:

| Tab | What you decide |
|---|---|
| **Stores** | *Where files are stored.* **Add store** walks through **Backend** → **Connection** → **Encryption and capacity** → **Test connection** → **Save store** (offered only after a passing test, which writes, reads back and deletes one small object). Per store: **Test**, **Make default**, **Edit**, **Delete** (refused while it holds files). **Move files between stores** with **Count what would move** first |
| **Policy** | *Who may keep and download files*, per tier: **Keep files**, **Stores its agents may use**, **Downloads** (**Allowed** · **Except files from a data source** · **Off**), space per user. Globally: **Require encryption**, how long **Recently deleted** keeps files, **Largest file**, the warning threshold, the capacity of **Platform local** |
| **Keys** | *Who holds the key to every file*: the platform key, or — with the enterprise package — an external key manager; **Test**, then **Use for new files** |
| **Capacity** | Space per store, what the tiers' quotas promise against what is provisioned, per-user overrides, the largest consumers |

The backends, all in the public core:

| Backend | Where the bytes go | Credentials |
|---|---|---|
| **Local or mounted folder** | A folder on the host — **Platform local** is `tda_files/` (or `TDA_FILES_DIR`) | — |
| **S3-compatible** | A bucket on AWS or any S3-compatible endpoint | Access key and secret key, else the host's role |
| **Azure Blob Storage** | A container | Connection string, account key, SAS token, or the host's managed identity |
| **Google Cloud Storage** | A bucket | Service-account key, else the host's default credentials |

The defaults on a new deployment:

| Setting | Default |
|---|---|
| Keep files | On for `user` and `developer`; administrators are never gated |
| Stores a `user` or `developer` agent may use | **Platform local** only |
| Downloads | **Allowed** |
| Space per user | 1,024 MB (`user`), 5,120 MB (`developer`), no limit (`admin`) |
| Largest file | 50 MB |
| **Recently deleted** keeps files | 30 days |
| Warning | At 80 % of a store or a quota |
| Require encryption | On (locked on in hardened mode) |

**Binding an agent to a store** is the **File Store** field of step 1: it lists the stores your tier may
use. A change applies to *new* files only — a file is always read from the store it was written to; moving
existing files is the administrator's **Move files between stores**. The store is part of the agent's
*deployment* half: on an attested agent, changing it asks for a re-attest ([guide 18](18-sign-attest-and-activate.md), Part C).

**Checkpoint.** The **Stores** tab lists **Platform local** — *Always available*, **Default** while no other
store is the default, **Encrypted** — with the number of files it holds.

---

## Check it worked

- [ ] @FIT compared your CSV with the database and the figures match step 3.
- [ ] The answer's table reads **Kept · Open**, and the attachment chip reads **Kept**.
- [ ] The Files panel shows both, with **Where this came from** filled in.
- [ ] A download opened as CSV (or XLSX) on your machine.
- [ ] With the agent tool on, @FIT found `price_changes.csv` by itself and saved `price_review_2026-12.md`.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| The paperclip opens the file picker directly, with no menu | Files is off for the agent in the question box | Step 1; the attachment still works, only **From Files…** and **Keep** are missing |
| *Maximum 5 files per message.* or *File "…" exceeds 50MB limit.* | The upload limits | Split the files across questions |
| No **Keep** under the table | Files is off for the agent that answered, or the answer has no table | Step 1; ask for the result *as a table* |
| *This answer is not saved yet — try again in a moment.* | You pressed **Keep** while the turn was still being stored | Wait a second and press again |
| *Files is full (… of …). Delete files or ask an admin for more space.* | Your quota is used up | Empty **Recently deleted**, delete files, or ask for more space (**Capacity** tab) |
| *The store … is full …* | The store's provisioned capacity is reached | Administrator: raise its capacity, or move files to another store |
| *Downloads are off for your tier.* or *Downloads of files that came from a data source are off for your tier.* | The tier's download policy | Use the file in a conversation (**Ask about this file**), or ask the administrator (**Policy** tab) |
| *Keeping files is turned off for your tier.* | **Keep files** is off for your tier | Administrator: **Policy** tab |
| @FIT says it cannot see your files | The agent tool is off | Step 7 |
| The comparison mixes up products | The model matched names loosely | Read the SQL in **Tool Execution Intent**; ask again naming the column: *"match on ProductName"* |
| A cloud store reads *… is not installed on this deployment* | Its Python SDK is missing | `pip install` the package named in the message, restart |

## What you just used

- **Files** — the component that holds every kept result, saved file, export and attachment, encrypted, with
  where it came from.
- **Keep** — turns a part of an answer, or an attachment, into a kept file.
- **File store** — where the bytes live: Platform local, a mounted folder, S3, Azure Blob or Google Cloud
  Storage; chosen per agent, defaulting to the administrator's default store.
- **Download** — the one governed exit: the tier's policy decides, and every download is audited.
- **`TDA_Files`** — the agent's own `list` · `read` · `save`, off until you switch it on per agent.
- **Attachment sources** — the deployment switch that makes the platform read an attachment itself and hold
  the answer to it.

## Next

| Where to | Why |
|---|---|
| [Guide 18 · Sign, attest and activate](18-sign-attest-and-activate.md) | What the agent tool and the file store do to a signed agent |
| [Guide 22 · Export, import and republish an agent pack](22-export-import-and-republish-an-agent-pack.md) | Hand an agent — with its Files settings — to another account; the file store binding stays behind |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | When a comparison with an attached file comes out wrong |
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | Keep every run's answer in Files as a series |

All guides are listed in the [how-to index](README.md).
