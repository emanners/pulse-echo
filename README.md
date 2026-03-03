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

This gives you the full folder structure: inbox, issues, views, logs, and PM rules.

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

---

## What's in this repo

```
template/        Drop-in folder structure — copy this into your project
docs/            How the kernel works (prompt contract, audit log format)
examples/        A worked triage-rules.md you can use as a starting point
```
