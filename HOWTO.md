# HOW TO — Set up and run BR Agent

> A local agent for product requests on your board. It runs on your machine,
> ships with no company or personal data, and asks you for every connection detail
> the first time it starts.

---

## 1 · What you need

| Requirement | Note |
|---|---|
| **Python 3.9+** | check with `python3 --version` |
| **Claude Code CLI** | the analysis engine — `npm i -g @anthropic-ai/claude-code`, then `claude` → `/login` once |
| **A board account** | any process — the work item types are read from the board and mapped in Setup |
| **A Personal Access Token** | scope: **Work Items (Read, write & manage)** + **Identity (Read)** |

There is **no API key**. The agent talks to the Claude Code CLI you are already signed
in to, so there is no second subscription and nothing to paste.

---

## 2 · Start it

Download the ZIP (or `git clone`), then:

- **macOS / Linux** — double-click **`START.command`**
- **Windows** — double-click **`START.bat`**

The launcher builds a private `venv`, installs the dependencies, starts the server and
opens `http://127.0.0.1:8765` in your browser. First run takes a few seconds; after that
it is instant. Nothing is installed system-wide.

> **First double-click shows a warning — that is expected.** The launcher is an unsigned script
> downloaded from the internet.
> **macOS** ("Apple could not verify START.command…"): press **Done** → ** Settings → Privacy &
> Security** → scroll down → **Open Anyway** → enter your password → **Open**. Once only.
> **Windows** ("Windows protected your PC"): **More info → Run anyway**. Once only.

The first start also puts a **BR Agent** shortcut on your desktop: double-click it next time — it
starts the agent, or just opens the panel if it is already running. To stop or restart, use the
**⏻** button top right in the panel (Restart · Shut down), or close the Terminal window.

Prefer a terminal?

```bash
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py            # a port can be passed: python3 app.py 9000
```

To stop: the **⏻** button in the panel → **Shut down**, or `Ctrl+C` in the Terminal (`./stop.sh` if you started it with `./start.sh`).

---

## 3 · First-run setup

On the first run **Settings** slides in from the right with two steps. It stays open until
both are done — closing it early just tells you why it is required. Nothing else opens by
itself (the query editor included). Later, everything lives in **⚙ Settings**; the header's
**Setup** button jumps to its Connection tab.

### Step 1 · Connect

**Claude Code CLI**
Press **Test connection**. If the CLI is not on your PATH yet the window shows the exact
one-time install (Node.js → `npm i -g @anthropic-ai/claude-code` → `claude` → `/login`).
Pick the **model** here as well — this is the model every analysis will use.

**Your board**
Fill in **Organization**, **Project**, and paste your **Personal Access Token**, then
press **Save & verify**. The token is checked immediately and written to a local `.env`.

### Step 2 · Your workflow
Every board names its work item types differently — a *Business Request*, an *IT Request*,
a plain *Ticket*, a Scrum *Product Backlog Item*. So nothing is assumed: once the board is
connected, the window reads the types **and their states** from it and asks which one plays
which part of the flow:

| Step | Role | Example |
|---|---|---|
| 1 | what counts as a request (one or more types) | Business Request, IT Request |
| 6 | the work item opened per team — fast track | Improvement |
| 6 | project mode: an umbrella, and one per team under it | Epic → Feature |
| 7 | stories and tasks underneath | User Story · Task |
| 8 | states that mean "in production" | Prod Check |
| 9 | states that mean "done" | Done, Closed |

It pre-selects a guess from the type names; check it and press **Save workflow**. You can
change it later in **⚙️ Settings → Workflow**.

Both steps must be done before the agent can work. Everything is remembered across
restarts; `.env` is gitignored and never leaves your machine.

---

## 4 · Run a request

1. Press **+ Analyze**: type one request's ID, or switch to **Board query** and save a WIQL
   that brings many in. Everything tracked lives under **Requests**, bottom right.
2. Pick a request. Step 1 reads it, drafts the 8-section Decision Pack and turns the
   gaps into questions.
3. Walk the nine steps. The agent does the mechanical parts; it stops and asks you at
   the points that need a human decision.

---

## 5 · Work item mode (step 6)

After the scope is approved you choose, per request:

- **Improvement** — one independent Improvement per selected team (fast track).
- **Epic + Feature** — one Epic from the request; a Feature per team linked under it.
  US/Task tracking and the closure rule then run per Feature.

The team owner field is free text: `jane.doe` or `jane.doe@example.com`. A full
e-mail is used as-is; a short handle is completed with `ORG_EMAIL_DOMAIN`, resolved via
identity search, and if that fails the work item is created unassigned rather than
breaking the flow.

---

## 6 · If something is off

| Symptom | Fix |
|---|---|
| A red badge in the header | Click it — Settings opens on the step that is missing |
| Analysis fails with a CLI error | In a terminal: `claude -p "hello"`. If that fails, re-run `claude` → `/login` |
| `Model ... is invalid` | Set the model back to **Default** in Setup |
| `HTTP 404 (projects)` | Organization/Project are wrong — fix them in Setup |
| `401 — invalid token` | The token expired — create a new one and paste it in Setup |
| `Work Items 401` | The token lacks **Work Items (Read, write & manage)** |
| Assignee stays empty | Use the owner's full e-mail, or set `ORG_EMAIL_DOMAIN` in `.env` |
| Corporate TLS interception | Add `ADO_VERIFY_TLS=0` to `.env` |
| Work items not created | Check **Settings → Workflow**: the types picked for step 6 must exist on your board |
| A request is dropped from the list | Its type is not ticked under *What counts as a request* in **Settings → Workflow** |
| Browser did not open | Double-click the shortcut again, or open the **Panel link** printed in the terminal (it carries the access key). `OPEN_BROWSER=0` stops it trying |
| "Open BR Agent from its shortcut" | That tab has no access key — open the panel with the shortcut or the printed Panel link |
| "Port 8765 is used by another program" | Something else holds the port, so BR Agent will not open it. Close that program, or start on another port: `./START.command 8766` (Windows: `START.bat 8766`) |

Detailed usage: the **📖 Guide** button inside the panel (`/guide`).
