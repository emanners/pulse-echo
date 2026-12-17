# PulseEcho

This isn’t an AI platform.

It is a lightweight, self-hosted workflow kernel you can read, modify, and own.

Prompts live in plain files.
Business rules are explicit and versioned.
Decisions are logged with rationale.
Nothing is hidden behind dashboards or proprietary engines.

Workflows should be understandable.
Rules should be inspectable.
Decisions should be traceable.

If AI participates in prioritisation or operational flow, that participation should be reviewable in the same way code is reviewable.

This kernel is intentionally small — small enough to understand in an afternoon, clear enough that you could rewrite it yourself if you chose to.

That is deliberate.

AI should not feel mysterious.
It should feel structured, governed, and owned.

---

## Get started

You can be running in under 30 minutes.

**1. Copy the template into your repo**

```bash
cp -r template/ your-project/project/
```

This gives you the full folder structure: inbox, issues, views, logs, PM rules
and `AGENTS/` — the registry of which agents exist and what each one owns.

**2. Define your triage rules**

Open `project/PM/triage-rules.md` and fill in your priority bands, guiding principles, and user segments.

Or take the shortcut — paste `project/PM/setup-interview.md` into a claude/codex session. It will interview you one question at a time and write the file for you. Takes about 15 minutes.

**3. Tell your dev agent to write to the inbox**

Add this instruction to your `claude/codex.md` or agent system prompt:

> When you encounter a bug, task, or idea during your work, append a structured entry to `project/INBOX/dev-notes.md` using the format in that file.

**4. Run the PM agent**

Open a new claude/codex Code session. Paste the contents of `project/PM/pm-agent-prompt.md` as context, then say:

```
process the inbox
```

The agent reads every unprocessed entry, deduplicates, triages against your rules, creates issues, regenerates views, and writes a log explaining every decision.

**5. Check your priorities**

```
what are my priorities today
```

That's it.

---

## How it works

Two agents. One inbox.

The **dev agent** appends raw notes to `INBOX/dev-notes.md` as it works — bugs spotted, tasks identified, ideas surfaced. No context switching, no ticket creation, just an append.

The **PM agent** processes the inbox on demand. It applies your triage rules, manages the issue lifecycle, and produces human-readable views. Every decision is logged with rationale.

```
Dev agent → INBOX/dev-notes.md → PM agent → ISSUES/issues.json → VIEWS/
```

The human provides intent. The agents handle structure.

### Two agents become ten

That pattern holds for two agents. Past that, "the dev agent" and "the PM agent"
stop being single things: you end up with several long-lived sessions, and
without a record of who owns what they drift into each other's work.

`AGENTS/sessions.json` is that record. One entry per session: where it runs, how
it resumes, what it **owns**, what is **not** its remit, and who it **asks** when
a question falls outside that. The `asks` edges turn a boundary into a route —
when the dev session hits a prioritisation question it doesn't guess, it asks
`pm` by name over Claude Code's own cross-session messaging.

```
AGENTS/sessions.json  →  who exists, what each owns, who asks whom
AGENTS/briefs/*.md    →  each session's standing brief (durable)
AGENTS/archive/       →  handover written by a session as it was retired
```

Each workspace pairs **an agent with a surface** — the thing you watch while the
agent works: a dashboard, the docs, a running app, an emulator. One agent in
focus, one place to see the result.

A note worth knowing before you build on this: `--append-system-prompt` is
**silently ignored when combined with `--resume`**. A role prompt therefore
reaches a session only on the launch that creates it, and every later launch is
a resume. That is why a remit lives in a file the session can re-read, not only
in a flag. Be honest about what that buys: a brief *informs* an agent, it does
not constrain one. See `template/AGENTS/README.md`.

---

## Checking it still reflects reality

File-based memory degrades quietly. Inbox entries go untriaged, views drift from
`issues.json`, closed work is never archived, and none of it announces itself.

```bash
project/PM/pulse-doctor            # from your repo root
project/PM/pulse-doctor --quiet    # only problems, for a launcher or cron
```

It checks issues against the statuses **your own** `PM/rules.md` declares,
flags open P0/P1 items nobody has touched, P2 items with no metric, inbox
entries never processed, views older than the data, view references to issues
that no longer exist, and whether the project sits on storage that keeps old
versions. Exit code 1 when something needs attention.

Run against a real 427-issue project it found a status outside the declared set,
five stalled P1s, 27% of issues closed but never archived, and two stale views —
none of which anyone had noticed.

---

## Running it

The scripts that turn the registry into a working desk live in `bin/`: launch
every registered session into its own window, place the windows, resume each
Claude session by name, regenerate the briefs, check the registry against
reality, and carry tasks down the chain and outcomes back up it.

```bash
export PATH="$PATH:/path/to/pulse-echo/bin"
export PULSE_OWNER="Your Name"
cd your-project && pulse-root --set .
regen-briefs            # briefs from the registry
morning                 # the whole desk, placed, then workspace-doctor
task status             # the board
```

Plain Python and bash, no daemon. Window placement is GNOME-only (it uses the
Window Calls extension); everything else runs anywhere Claude Code does. The
full description and the rules the scripts encode are in
[`docs/runtime.md`](docs/runtime.md). The specification the runtime is built
to, and the parts it does not yet cover, are in [`docs/recipe.md`](docs/recipe.md).

The runtime was extracted from a private workspace where it has been in use
since November 2026. It arrived here in two commits on 17 December; the history
before that is the framework it grew from.

---

## Tests

```
python3 tests/test_task.py
```

Standard library only. The tests run `bin/task` against a throwaway project
root and check exit codes, routing and the ledger files. `workspace-doctor` and
the launch scripts are not yet covered.

---

## What's in this repo

```
template/        Drop-in folder structure — copy this into your project
template/AGENTS/ The agent registry: who exists, what each owns, who asks whom; tasks and standards
template/PM/     Rules, the setup interview, and pulse-doctor
bin/             The runtime: launch, place, resume by name, briefs, doctor, tasks, stage
tests/           Tests for the task ledger
skills/absorb/   The knowledge-capture skill for Claude Code (pairs with bin/absorb-index)
docs/            How the kernel works (prompt contract, audit log format, the runtime, the recipe)
examples/        A worked triage-rules.md you can use as a starting point
```
