# 12 · From a chart to a dashboard tile

> **Track 3 — Components in practice** · about 25 minutes · after [guide 04](04-build-your-first-data-agent.md)

By the end of this guide you will have:

- asked **@FIT** for charts and chosen the **chart type** that fits each question;
- **kept** a chart in **Files** as a picture and its data;
- switched on the **Dashboard** component for @FIT;
- **pinned** a chart from the conversation to a dashboard of your own, and arranged its tiles;
- **refreshed** a tile, and read which of the three refresh paths it takes;
- asked @FIT to **build a dashboard** of several tiles.

```mermaid
flowchart LR
    A[1 · Ask for a chart] --> B[2 · Pick the type]
    B --> C[3 · Keep it]
    C --> D[4 · Switch on Dashboard]
    D --> E[5 · Pin it]
    E --> F[6 · Arrange tiles]
    F --> G[7 · Refresh]
    G --> H[8 · Let the agent build one]
```

---

## The idea in one minute

Two components share the work:

| Component | Tool the agent calls | What it gives you |
|---|---|---|
| **Data Visualization** | `TDA_Charting` | A chart inside the answer, drawn from the rows the agent fetched. **On for new agents.** |
| **Dashboard** | `TDA_Dashboard` | Dashboards that outlive the conversation, made of **tiles** you pin from answers. **Off for new agents.** |

The agent decides *that* a result deserves a chart, *which* type and *which* columns. The component does the
rest: it repairs the column mapping, sorts and cuts the rows, orders a time axis, and draws the chart.

A **tile** is not a screenshot. It stores the chart *and* how to fetch its data again:

```mermaid
flowchart LR
    Q[Your question] --> T[Turn: SQL + rows]
    T --> C[Chart in the answer]
    C -- Pin to dashboard --> TL[Tile: chart spec + data + source]
    TL -- refresh --> R{Refresh path}
    R -- one data tool --> M[Re-run that tool, no LLM]
    R -- otherwise --> L[Ask the agent again]
```

---

## Before you start

- [Guide 04](04-build-your-first-data-agent.md): **@FIT**, an activated Optimize agent on the demo server
  **Uderia demo — read-only (fitness_db)**.
- Permission to edit @FIT (you made it, so you have it).
- Both components ship in the public core; nothing here needs the enterprise package.

---

## Step 1 · Ask for a chart

1. Open **Reasoning** and start a new session.
2. Choose **@FIT** in the question box (type `@`) and ask:

   ```
   Show the 2023 revenue per month from Sales as a line chart.
   ```

**Checkpoint.** The answer carries a **Chart** row with a line through eleven points — the demo sales run
from January to November 2023:

| Month | Revenue |
|---|---|
| Jan | 3,297.00 |
| Feb | 5,588.89 |
| Mar | 7,110.93 |
| Apr | 14,414.94 |
| May | 5,117.87 |
| Jun | 6,426.96 |
| Jul | 11,356.88 |
| Aug | 8,569.97 |
| Sep | 8,736.91 |
| Oct | 15,116.94 |
| Nov | 5,063.86 |

The year totals **90,801.15** over 100 sales; October is the peak, January the low. *(Values as of
December 2026.)*

In **Live Status**, the chart step usually reads **Plan Optimization** · *Component Fast-Path (chart):
bypassing tactical LLM. Resolved 11 data rows …* — the plan already settled the chart, so no model call was
spent choosing its arguments.

## Step 2 · Pick the chart type that fits the question

Data Visualization knows 17 types. These cover most questions:

| The question is… | Ask for | Example on `fitness_db` |
|---|---|---|
| How did it change over time? | `line` (or `area` for volume) | Revenue per month (step 1) |
| How do categories compare? | `bar` / `column` | Open tickets by product type |
| What is the share of each part? | `pie` (up to about six slices), `treemap` for more | Tickets by status |
| Is one figure related to another? | `scatter` | Price against stock per product |
| How is one figure spread? | `histogram`, `boxplot` | Distribution of sale amounts |
| Two figures on different scales | `dualaxes` | Revenue and number of sales per month |

The rest: `waterfall`, `funnel`, `radar`, `rose`, `heatmap`, `gauge`, `wordcloud`. Name the type in your
question when you care; otherwise the agent picks one.

Try a comparison:

```
Chart the open service tickets by product type as a bar chart.
```

**Checkpoint.** Twelve bars, highest first:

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

35 tickets are **Open** in all, beside 24 **In Progress** and 41 **Closed**.

> **When a chart is the wrong answer.** Three rows, or one figure, read better as a table or a sentence;
> the agent's charting skill says so, and it may answer without a chart. Ask *"as a bar chart"* when you
> want one anyway.

## Step 3 · Keep a chart in Files

Under the chart, in the row's footer, press **Keep**.

**Checkpoint.** The button reads **Kept · Open**. Two files were kept: the chart as a **PNG** and its data as a
**CSV**. **Kept · Open** opens them in the Files panel.

Files is on for every agent, so **Keep** is there without any setup. What else Files does is in
[guide 16](16-work-with-files-and-file-stores.md).

## Step 4 · Switch on the Dashboard component for @FIT

1. **Anatomy** → **Agent Profiles** → the **Optimize** tab.
2. On the **@FIT** card, press **More options** (⋯) → **Edit Profile**.
3. In the left column, choose **Capabilities**, and open **Component Configuration**.
4. Switch on **Dashboard**. Its row carries an **exclusive** mark (*Enabling this disables: Data
   Visualization*), and the dialog unchecks **Data Visualization** as you switch Dashboard on.
5. Press **Save Profile**.

What the save does to Data Visualization depends on whether its row carried the **Auto** mark:

| Data Visualization row before the edit | After the save |
|---|---|
| **Auto** (the platform held the switch — @FIT from guide 04, if you never touched it) | Stays **on**: an Auto row stores no setting, so @FIT keeps both components |
| Yours (no Auto mark, **Reset to default** shown) | **Off**: @FIT now draws charts through Dashboard alone |

Either way works for this guide — step 5 covers both.

**Checkpoint.** Reopen **Edit Profile** → **Capabilities**: the **Dashboard** row is on.

> If the Dashboard row reads **Disabled globally**, an administrator has withheld the component: it is
> switched on again under **Administration** → **Components** → **Dashboard** (**Enabled globally**), or
> under **Administration** → **Config** → **Features** → **Component Management**.
>
> If you signed @FIT ([guide 18](18-sign-attest-and-activate.md)), its components are part of what was
> signed: this edit changes the agent, so sign it again.

## Step 5 · Pin the chart to a new dashboard

Go back to the session of step 1. Charts drawn before the edit take the new act when the session is loaded
again: click the session in the sidebar. A chart can arrive in one of two forms; both pin in two clicks.

**A · A Chart row (Data Visualization).** Its footer now reads **Pin to dashboard** beside **Keep**.

1. Under the monthly revenue chart, press **Pin to dashboard**. The **Add to Dashboard** dialog opens.
2. With no dashboard yet, it says *No dashboards yet*. Press **Create new dashboard**, enter
   `Fitness Overview`, confirm.
3. With **Fitness Overview** selected, press **Add to Dashboard**.

**B · An auto viz card (Dashboard).** Ask a new chart question. When @FIT answers with a card marked
**auto viz**, its footer holds a dashboard list, **New**, **Pin**, and an icon to open the selected
dashboard.

1. Press **New**, type `Fitness Overview`, press **Create & Add**.
2. For the next chart, pick **Fitness Overview** in the list and press **Pin**. The card's mark turns to
   **Pinned**.

**Checkpoint.** A toast reads **Pinned to dashboard** (or *Created “Fitness Overview” and pinned*), and the
dashboard opens in a panel beside the chat. Its header names **Fitness Overview**; the tile shows the
monthly revenue line, the **FIT** tag, and **Just now**.

Tables pin too: every answer table has **Pin to dashboard** beside **Copy table** while Dashboard is on for
the agent that answered.

## Step 6 · Arrange the tiles

Pin the open-tickets bar chart of step 2 as well, then use the panel header:

| Control (hover for its name) | Does |
|---|---|
| Dashboard name ▾ (**Switch dashboard**) | Lists your dashboards; **Create new dashboard** at the end |
| **Chat to add a new tile** (+) | Puts the cursor in the question box |
| **Refresh all tiles** | Refreshes every tile (step 7) |
| **Save a snapshot of this dashboard to Files (PDF)** | One PDF with every tile and its refresh time |
| **Edit layout** | Edit mode: *drag tiles to reorder, drag grip to resize, click title to rename*; **Reset sizes** |
| **Fullscreen dashboard** · **Close dashboard panel** | |

The grid has **12 columns**; each row is about 80 px high. A pinned chart starts **6 columns × 4 rows** (two
side by side), a pinned table **12 × 4**. A new tile goes into the first free space.

Each tile's **More options** (⋮) menu: **Refresh tile**, **Rename**, **Edit query**, **Duplicate**,
**Remove tile**.

**Checkpoint.** Two tiles side by side; after **Edit layout** you can drag the bar chart to the left and
resize it with the grip at its lower right corner. Leave edit mode with the same button.

To come back later: **Components** → the **Dashboard** card → the **Dashboards** tab lists every dashboard
with **Open Canvas**, **Set as Default**, rename and delete, and **New Dashboard**.

## Step 7 · Refresh a tile, and read its path

Tiles refresh **when you ask** — by their own button, **Refresh tile**, or **Refresh all tiles**. The refresh
button tells you which path the tile takes:

| Button | Tooltip | Path | What runs |
|---|---|---|---|
| Bolt | *Refresh data directly (no LLM)* | **1 · Tool replay** | The turn that produced the chart called one data tool; that tool runs again with the same arguments (for @FIT, the same SQL), and the stored chart is redrawn with the new rows |
| Circular arrow | *Re-run query* | **2 · Chart re-run** (chart tiles) | The tile's question goes to its agent again, with the instruction to return only the chart |
| Circular arrow | *Re-run query* | **3 · Answer re-run** (tables and the rest) | The question runs again and the tile takes the visual or table from the new answer |

Paths 2 and 3 use the model, cost tokens, and run in the conversation the tile came from — the refresh
appears there as a new turn. A refresh never blanks a tile: if a re-run yields no usable chart, the tile
keeps the one it had.

**Checkpoint.** The monthly revenue tile carries the bolt (one `base_readQuery` produced it). Press it: the
tile shows a loading shimmer, then the same eleven points, and its time reads **Just now**. *(The demo
database does not change, so the values stay as in step 1.)*

To change what a tile fetches, use **More options** → **Edit query** and write a question that stands on its
own — *"2023 revenue per month from Sales"*, not *"the data above"*.

## Step 8 · Let the agent build a dashboard

The companion skill **dashboard-expert** switches on with the Dashboard component; it teaches @FIT tile
sizes, layouts and titles. Ask:

```
Create a dashboard called Service Desk.
```

**Checkpoint.** The dashboard panel opens beside the chat on **Service Desk**, still empty
(*Dashboard is empty*).

Then add content, one question at a time:

```
Show the service tickets by status as a pie chart and pin it to the Service Desk dashboard.
```

```
Show the open service tickets by product type and pin it to the Service Desk dashboard.
```

**Checkpoint.** Each answer brings the chart for you to place — a **Chart** row with **Pin to dashboard**, or
an **auto viz** card with **Service Desk** in its list. The platform deliberately leaves the choice of
dashboard to you: when the agent tries to add a chart with its data directly, it is shown as a card instead.
After two pins, **Service Desk** holds a pie of **Closed 41 · Open 35 · In Progress 24** and the bar chart
of step 2.

Other things to ask: *"List my dashboards"*, *"Open the Fitness Overview dashboard"*, *"Refresh the Service
Desk dashboard"*, *"Delete the Service Desk dashboard"*.

---

## Check it worked

- [ ] @FIT drew a line chart of eleven months and a bar chart of twelve product types.
- [ ] **Keep** under a chart turned into **Kept · Open**.
- [ ] @FIT's **Dashboard** component is on.
- [ ] **Fitness Overview** holds at least two tiles, arranged side by side.
- [ ] A tile with the bolt refreshed and reads **Just now**.
- [ ] **Components** → **Dashboard** → **Dashboards** lists your dashboards.

## If something goes wrong

| Symptom | Cause | Fix |
|---|---|---|
| No **Pin to dashboard** under a chart or table | Dashboard is off for the agent that answered, or the answer was drawn before you switched it on | Step 4; then click the session in the sidebar to load it again |
| The Dashboard row reads **Disabled globally** | An administrator withheld the component | Step 4, the note |
| An answer with a table but no chart | The model answered in text | Ask again naming the type: *"as a bar chart"* |
| A pie with many thin slices | Too many categories for a pie | Ask for a bar chart or a treemap |
| **Failed to pin** or **Failed to add tile** | The server refused the tile — for example, the Dashboard component was withheld from you | Check step 4, the note; reload the page and pin again |
| A tile shows an error with **Retry** | Its re-run failed | Press **Retry**; if it fails again, **More options** → **Edit query** with a question that stands on its own |
| A tile never updates on its own | Expected: tiles refresh when you ask | Use the refresh button or **Refresh all tiles** |
| The snapshot button is missing | Files is not available to you | Ask an administrator ([guide 16](16-work-with-files-and-file-stores.md), administrator part) |

## What you just used

- **Data Visualization** (`TDA_Charting`) — the component that turns rows into one of 17 chart types; the
  **chart-expert** skill carries the judgement of when and which.
- **Dashboard** (`TDA_Dashboard`) — persistent dashboards of tiles, in a panel beside the chat; the
  **dashboard-expert** skill carries layout and sizing.
- **Pin to dashboard** — the footer act on every chart and table row while Dashboard is on for the agent.
- **Tile** — a stored chart plus its source: the question, the agent, the turn, and (when one data tool
  produced it) the tool call to replay.
- **Refresh paths** — tool replay (bolt, no LLM), chart re-run, answer re-run; never destructive.
- **exclusive** — the mark on Dashboard and Data Visualization: switching one on in the dialog unchecks
  the other.
- **Keep** — a chart kept in Files as PNG and CSV.

## Next

| Where to | Why |
|---|---|
| [Guide 13 · Schedule a recurring report](13-schedule-a-recurring-report.md) | Have @FIT run a question on a timer and keep every run |
| [Guide 16 · Work with files and file stores](16-work-with-files-and-file-stores.md) | Where kept charts and dashboard snapshots live, and who may download them |
| [Guide 10 · Control what the agent sees: tool surface, components, skills](10-control-what-the-agent-sees.md) | What each component costs per turn, and how companion skills follow them |
| [Guide 33 · Troubleshoot a bad answer](33-troubleshoot-a-bad-answer.md) | When a chart's figures look wrong: read the SQL behind it |

All guides are listed in the [how-to index](README.md).
