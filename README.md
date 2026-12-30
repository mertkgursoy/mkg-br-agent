# BR Agent

**A local agent that runs a product request end to end on your board.**
Open a request, and the agent reads it, asks the business team the missing questions,
drafts the scope, collects the approval, opens the work items for each team, chases the
user stories, watches for production, and closes the loop — stopping only at the points
where a human should actually decide.

It runs entirely on your machine. The analysis engine is the **Claude Code CLI you are
already signed in to**: no API key to manage, nothing to paste, no second subscription.

```
double-click START.command (macOS) or START.bat (Windows)
→ the browser opens → Settings slides in from the right: connect, map your workflow → done
```

Single-file Python backend (`app.py`, stdlib `ThreadingHTTPServer`) + single-file
vanilla-JS frontend (`static/index.html`). No database, no framework, no build step.

## What it does

- **Tracks many requests at once**, driven by a board query you control
- **Reads the whole request** — description, selected fields, and attachments (PDF / DOCX / TXT, tables included); images are transcribed through the CLI
- **Writes an 8-section Decision Pack** and turns every gap into a question
- **Asks before it proposes** — step 1 sends the business team the questions only; the scope goes out for approval at steps 4–5, once the answers are in
- **Runs the Q&A loop for you** — posts the questions with an @mention, polls for replies, and sends polite reminders inside working hours (with a hard cap)
- **Takes the scope through approval**, then fans the work out: one Improvement per team, or an Epic with a Feature per team
- **Chases US/Tasks weekly**, watches for prod-check, invites QA, and closes the request with a summary
- **Keeps the decisions human** — replies, final scope, team selection, fan-out mode and closure are all confirmed by you

## One engine, on purpose

There is **no API key, no SDK, and no offline imitation mode**. Every analysis goes
through the local Claude Code CLI. If the CLI is not reachable, the agent says so and
stops — it will not quietly hand you a Decision Pack that it filled in with keyword
matching. A wrong scope document is more expensive than a missing one.

## Quality, measured — not assumed

This is an **agentic workflow**, on purpose: the nine steps, the waits and the reminders are
plain code; the model is used where language is the work (reading the request, writing the
questions and the Decision Pack). The flow is predictable and every decision stays with a person.
Around the one model call sit three things that make it trustworthy:

- **A contract on every analysis.** `parse_analysis()` turns the Markdown into a structured object and
  `validate_analysis()` checks it: the questions are there, the Decision Pack is there, and **no link
  appears that was not in the request data** (the tool does no web lookups, so such a link is invented).
  A failed check gets one repair round; a second failure stops the step with the reason in the panel.
  Softer findings (a missing groundedness table, fewer sections than the template) are shown to the PM
  as quality notes on step 1 and never block.
- **Evals.** `evals/cases/` holds fictional requests with what a good analysis must do: the gaps it must
  ask about, the contradictions it must catch, what it must never write (including a prompt-injection
  case). `python3 scripts/eval_analysis.py --live` runs them through your CLI and scores them;
  `--selftest` checks the scorer itself. Run it before and after every prompt change.
- **A call log.** Every CLI call adds one line to `logs/llm-calls.jsonl` (0600, gitignored): which step,
  how long, how big, which prompt version, ok or not — never the request text or the answer.
  Settings → Data shows the last calls with p50/p95 timings. Clear everything also deletes it.

## Install

**Requirements:** Python 3.9+ and the [Claude Code CLI](https://claude.com/claude-code)
(`npm i -g @anthropic-ai/claude-code`, then `claude` → `/login` once).

### The short way

Download the ZIP (or `git clone`), then:

| | |
|---|---|
| **macOS / Linux** | double-click **`START.command`** |
| **Windows** | double-click **`START.bat`** |

The launcher creates a private `venv`, installs the handful of dependencies, starts the
server and opens the panel in your browser. Nothing is installed system-wide. First run
takes a few seconds; after that it is instant.

> **First double-click shows a warning — that is expected.** The launcher is an unsigned script
> downloaded from the internet.
> **macOS** ("Apple could not verify START.command…"): press **Done** → ** Settings → Privacy &
> Security** → scroll down → **Open Anyway** → enter your password → **Open**. Once only.
> **Windows** ("Windows protected your PC"): **More info → Run anyway**. Once only.

The first start also puts a **BR Agent** shortcut on your desktop: double-click it next time — it
starts the agent, or just opens the panel if it is already running. To stop or restart, use the
**⏻** button top right in the panel (Restart · Shut down), or close the Terminal window.

### The manual way

```bash
git clone https://github.com/mertkgursoy/mkg-br-agent.git && cd mkg-br-agent
python3 -m venv venv && source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py                                      # default port 8765, Ctrl+C to stop
```

Helper scripts (macOS/Linux): `./run.sh` (foreground) · `./start.sh` (background) ·
`./stop.sh` · `./restart.sh` · `./logs.sh`. Pass a port to any of them: `./run.sh 9000`.

> **macOS note:** if the folder sits on your Desktop and you get `Operation not permitted`,
> either grant Terminal access under **System Settings → Privacy & Security → Files and
> Folders**, or move the project somewhere like `~/br-agent/`.

## First run

The panel opens and **Settings** slides in from the right with a two-step setup. It stays
open until both steps are done — nothing else opens by itself, not even the query editor.

**Step 1 · Connect**

- **Claude Code CLI** — press *Test connection*. If it is missing, the window shows the
   one-line install and the `/login` step. Pick the model you want here too.
- **Your board** — organization, project, and a Personal Access Token with
   *Work Items (Read, write & manage)* + *Identity (Read)*.
**Step 2 · Your workflow** — the work item types are read from your board, and you pick which
   one is a request (step 1), which is opened per team (step 6, or an umbrella + one per
   team under it), which are stories and tasks (step 7), and which states mean *in
   production* and *done* (steps 8–9). A "Ticket" works as well as a "Business Request".

Then press **+ Analyze** — one request by ID, or a board query for many. The connection is written to a local `.env` and remembered. Everything is reachable later
from **⚙ Settings** (Connection · Workflow · Comments · Automation · Analysis · Data); the header's
**Setup** button jumps straight to Connection. Then paste a board query (or a single request ID) and go.

Step-by-step setup guide: **[HOWTO.md](HOWTO.md)**  ·  How to test it, case by case: **[TESTING.md](TESTING.md)** ([Türkçe](TESTING.tr.md))

Want the short version first? With the server running, `http://127.0.0.1:8765/deck` is a
ten-slide presentation of what this is and why it is built this way — the same file is
[static/deck.html](static/deck.html), openable straight from disk.

## Configuration (`.env`)

| Variable | Required | Description |
|---|---|---|
| `AZURE_PAT` | ✅ | Azure DevOps Personal Access Token — **Work Items (Read, write & manage)** + **Identity (Read)** scopes |
| `AZURE_ORG` | ✅ | Azure DevOps organization name (`dev.azure.com/<org>`) |
| `AZURE_PROJECT` | ✅ | Team project name |
| `ORG_EMAIL_DOMAIN` | — | `jane.doe` team-owner handles expand to `jane.doe@<domain>` (default `example.com`) |
| `BRANDS` | — | Comma-separated brand names to detect in request text, e.g. `BrandA,BrandB` |
| `PM_NAME` | — | Display name used for the PM in generated comments (default `PM`) |
| `ADO_VERIFY_TLS` | — | Set `0` if you are behind corporate TLS interception (default `1`) |
| `CLAUDE_CLI_PATH` | — | Full path to the `claude` executable, if it is not on `PATH` (nvm, Windows npm shims) |

Optionally set `PLATFORM_CONTEXT` in `.env` to a short description of your platforms/brands —
it is injected into the AI prompts (the built-in default is a neutral example).

## How it works

1. **Track** — a WIQL query (panel ⚙️) selects the requests to manage; each gets its own tracker.
2. **Analyze** — the request description + readable attachments are analyzed by the local Claude Code CLI and mapped onto an 8-section **Decision Pack** template (fully editable in the panel). If the CLI is unreachable the step fails loudly instead of guessing.
3. **Ask** — missing sections become questions posted as an ADO comment with an @mention; the agent polls for replies and reminds politely (working hours, max-reminder cap).
4. **Scope & approve** — answers are merged into the Decision Pack; the chosen business owner approves via comment.
5. **Fan out** — pick the work-item mode (Improvement, or Epic + Features under it); one work item per selected team is created (attachments copied, owner assigned); US/Task creation is then tracked with weekly reminders.
6. **Close** — when all improvements hit prod-check states, the agent asks the requester to verify, then the request is closed.

All runtime state (settings, Decision Pack template, per-request scope docs, team roster, and the
requests being tracked with their analyses) persists to `settings.json`, so a restart picks up where
it left off without re-running any analysis. The file is **gitignored**, since it accumulates data
from your board.

## Analysis engine — Prompt Template v2 (final)

Step-1 analysis runs on a hardened prompt pipeline designed for **groundedness**
(no hallucinated content) and complete, structured output:

- **Output structure — 4 fixed sections, in order:** `❓ QUESTIONS` (questions for
  the business team) → `⚠️ DETECTED CONTRADICTIONS` (contradictions between
  sources, each with a clarification question) → `📋 MISSING FIELDS` (fields
  awaiting info) → `📄 DECISION PACK` (every template section pre-filled from
  Request data).
- **Core reliability rules (fixed, non-removable):** every prompt carries a
  `CORE RELIABILITY RULES` block enforcing groundedness-first sourcing,
  skepticism toward model world-knowledge, source-conflict reporting, inline
  citations (`(ADO: field)`, `(Comment: author date)`, `(Attachment: doc §)`), explicit
  "cannot verify" admissions and strict number/date/name discipline. External
  URLs/web sources are **forbidden** — the tool does no web verification, so any
  URL not present in the request data is treated as a hallucination. The block is a
  code constant re-injected at prompt-build time: even a fully custom prompt
  template or an emptied PM rules list cannot remove it.
- **Input pipeline:** Request description + selected request fields + **DOCX attachments
  including tables** (extracted in document order as `📊 TABLE:` markdown
  tables) + **ADO work item comments** (chronological, author + date,
  toggleable in Analysis Settings) + **image content** (images are written to a
  temp file and transcribed by the CLI's own Read tool, then appended to the
  prompt as text; per-image manual PM notes as a last resort).
- **Flow (§ Workflow) contract:** every step must match
  `^\d+\. \*\*Actor\*\* → \*\*System\*\* → description(≥15 chars)$`. A defensive
  parser (mirrored in Python and JS) merges malformed/broken steps into their
  predecessor and renumbers — a truncated step like `3. Sistem →` can never
  render in the panel or ADO.
- **Diagrams:** the model emits exactly one `mermaid` flowchart under
  `### Flow Diagram` (rendered in-panel via mermaid.js with a *Download PNG*
  button; shown as a code block in ADO). Additionally
  `scripts/swimlane_export.py` (matplotlib, optional) draws a horizontal
  swimlane PNG per analysis — a pastel lane per actor, white step boxes, solid
  arrows = progress, dashed = condition/return, Request ID + title in the header —
  saved under `out/` and served at `/api/br/<id>/swimlane.png`.
- **Groundedness table:** the Decision Pack ends with
  `### 📊 APPENDIX: Groundedness & Confidence Assessment` — a
  `| claim | source | score 1-10 | status |` table. Every 💡 (AI-inferred) value
  **must** have a row; score 1-2 means "cannot verify — asked the business team".

**Verification** — `scripts/test_analysis_pipeline.py` asserts all of the above
offline (DOCX tables, parser merging, prompt content, splitters, table/mermaid
rendering, swimlane PNG) and, with `--live <BR_ID>`, against a real analyzed request:

1. core reliability block present even with empty PM rules,
2. attachment tables reach the prompt as markdown and no false "tables are
   empty" question is generated,
3. the 4 output sections appear in order,
4. every §10 flow step matches the strict regex (no broken steps),
5. exactly one mermaid block + swimlane PNG produced,
6. every 💡 value backed by a groundedness-table row,
7. no fabricated URLs / external sources anywhere in the output.

## Helper CLI scripts

```bash
python3 scripts/swimlane_export.py steps.json out.png "Title"   # standalone swimlane PNG
python3 scripts/test_analysis_pipeline.py [--live <BR_ID>]      # pipeline test suite
```

## Requirements

- Python 3.9+
- An Azure DevOps project, any process — work item types and states are read from it and mapped in Settings → Workflow
- [Claude Code CLI](https://claude.com/claude-code), signed in (`claude` → `/login`) — this is the analysis engine

## Security notes

- Never commit `.env` — it holds your PAT. `.gitignore` already covers it. The app writes `.env`
  and `settings.json` readable by your user only (0600). The PAT is shown masked (last 4 only).
- `settings.json` may contain names/emails and work-item content from your organization; it is gitignored too.
- TLS verification for ADO calls is **on** by default (`ADO_VERIFY_TLS=1`).
- The panel binds to **localhost only** by default (`BIND_HOST=127.0.0.1`) — it can create/update
  work items with your PAT, so it is never exposed to the network unless you explicitly set
  `BIND_HOST=0.0.0.0` in `.env` (do this only on a trusted network, and list the names other
  machines use in `ALLOWED_HOSTS`).
- **Only your own panel tab can use it.** Every API call must carry a random access key that lives in
  `.br-agent-key` (0600, gitignored). A new key is made on every start, so a key that leaked earlier
  stops working; a restart from the panel keeps the key and the port. The launcher opens `http://127.0.0.1:8765/#k=…`; the `#` part never
  leaves the browser, and the panel keeps the key in that origin's storage. So other programs and other
  accounts on the same computer get `401`, even though they can reach the port. If something else is
  already listening on the port, the launcher does not open it: it only trusts a server that proves it
  holds the same key. A tab opened without the key shows *"Open BR Agent from its shortcut"* — never a
  login form.
- The panel is opened at `127.0.0.1`, not `localhost`. On many systems `localhost` resolves to the IPv6
  address `::1` first, and another account could be listening there.
- **Other websites cannot drive it.** Every API call must also carry a header only the panel sends, and
  cross-site requests are refused (CSRF). The `Host` header is checked, so a hostile page cannot
  rebind its own domain to `127.0.0.1` (DNS rebinding). Pages are sent with a strict
  Content-Security-Policy, `X-Frame-Options: DENY` and `nosniff`.
- **Request text is untrusted.** Descriptions, comments and attachments are written by other people
  and go into every prompt. So the Claude Code CLI runs with **no tools, no MCP servers and no saved
  session**, from an empty temp folder — it can only read the prompt and write text. The image
  pre-call gets the Read tool alone, and is denied your home folder and the app folder.
- **The PAT only goes to your organization.** Attachments and inline images are downloaded with the
  PAT only when the URL is an `https` attachment URL of your own organization; any other link in a
  description is skipped.
- Model output **and** board text (titles, names, team names, links) is HTML-escaped before it is posted
  to the board or shown in the panel. Values in the panel's click handlers are passed as escaped JSON,
  and diagrams are drawn only for flowcharts, without HTML labels.
- The prompt is sent to the Claude Code CLI on **stdin**, never as a command-line argument. Request text
  therefore never passes through a shell, which matters for the `claude.cmd` shim on Windows.
- Workflow state comes from the agent's own records. For example, the board saying "Approved Decision
  Pack" does not skip the questions or the sign-off.
- Everything the app writes (`out/`, `logs/`, settings, the key) is private to your user, also when
  you start it by hand with `python3 app.py`. On Windows, where file modes do not limit access, the
  first start gives the app folder an owner-only ACL; keep the folder inside your user profile.
- Workflow state comes from the agent's own record of what it posted and created (kept in
  `settings.json`): a comment or a linked work item that someone else made, even with the agent's
  marker text in it, never moves a request forward.
- After the panel has opened, every API call carries the key in a request header — never in an API
  URL — so it does not end up in download records or file metadata (for example the swimlane PNG).
- No telemetry. Network calls go to your board's REST API, plus one pinned, integrity-checked
  script (mermaid, from jsDelivr) loaded by the panel for diagrams. The analysis runs through the
  Claude Code CLI already installed on your machine.

## License

[MIT](LICENSE)
