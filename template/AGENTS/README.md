# AGENTS — the governance layer

`INBOX`, `ISSUES`, `VIEWS`, `LOGS` and `PM` record **the work**. This folder
records **who is doing it**: which agents exist, what each one owns, what it
must not touch, and who it asks when something falls outside its remit.

That is what makes the claim in the top-level README true — that if AI
participates in prioritisation or operational flow, the participation is
reviewable the way code is reviewable. Without this folder you have a work
tracker. With it, every agent's remit is a diffable file.

## The pairing

Every workspace holds **an agent on the left and a surface on the right** — the
thing you watch while the agent works: a dashboard, the docs, a running app, an
emulator, an IDE. One agent in focus, one place to see the result. That pairing
is the point; the window manager is an implementation detail.

## Files

| File | What it is |
|---|---|
| `sessions.json` | Source of truth. One entry per window: where it runs, how it resumes, what it owns, who it asks. |
| `sessions.minimal.json` | Two agents and two surfaces. Start here if the full rig is too much. |
| `briefs/<peer>.md` | A session's standing brief, generated from its registry entry. Durable: survives restart and compaction. |
| `archive/<name>-<date>.md` | Handover written by a session as it was retired, so its context isn't lost. |
| `tasks/T-NNNN.json` | The task ledger: where each task came from, who holds it, what happened. Written by `task`. |
| `standards/*.md` | Rules the work itself must meet (a UI standard, a release checklist), shared by several agents. |

### Which file to start from

`sessions.json` is a **real 19-window rig** with the company and product names
removed. The generic role names are kept, because they're the part that
transfers: `pm`, `money`, `bugfix`, `seeding`, `analytics`, `release`,
`crawler`, `learn`, `control-centre`. The project names are placeholders.

It's there because the shape only becomes convincing at scale: you can see the
company layer asking `money` about budget, the product group routing through
`pm`, `bugfix` and `release` handing work to each other without going through
anyone, two projects on a second machine that *can't* be messaged, and a scratch
shell that deliberately does nothing.

Copy `sessions.minimal.json` over `sessions.json` if you'd rather begin with
two.

## Why briefs exist as files

`--append-system-prompt` is **silently ignored when combined with `--resume`** —
the flag is accepted, no error is raised, and the text never arrives. A charter
therefore reaches a session only on the launch that creates it; every morning
after that is a resume. So the durable copy of a remit is a file the session can
re-read.

Be honest about the limit: a brief is *read*, not injected. It informs an agent;
it does not constrain one. A real fix needs per-session auto-loaded context —
most plausibly a per-session working directory with its own `CLAUDE.md` and the
project repo attached via `--add-dir`.

## Routing

`asks` makes a boundary into a route. When `dev` hits a prioritisation question
it doesn't guess and it doesn't ask you — it asks `pm`, by name, using Claude
Code's own cross-session messaging. Keep every `asks` target a session that
actually has a `peer` name, or the route is decoration.

## Getting started

1. Replace the example entries with your own. Keep one agent and one surface
   per workspace.
2. Write `owns` and `not` for each agent. These two lines do most of the work.
3. Add `asks` only where a boundary is real — a route nobody uses is noise.
4. Generate the briefs, and check the result:

```bash
regen-briefs                    # write every brief from the registry
session-registry --brief        # every brief, flags a missing file
session-registry --peers <group>
workspace-doctor                # drift between the registry and reality
```

The tooling that reads this folder is `bin/` in the kernel repo (see
`docs/runtime.md`); this folder is just data, and stays readable without it.

## Fields

| Field | Meaning |
|---|---|
| `name` | Window name; the terminal's class becomes `kitty-<name>` |
| `workspace`, `side` | 0-based workspace, `L` or `R`. One agent and one surface per workspace |
| `dir`, `cmd` | Where the window starts and what it runs, verbatim (`resume-named <peer>` for an agent) |
| `type` | `kitty` (default) or `chrome` for a browser surface, with `url` |
| `match`, `match_value` | How the placer finds a browser window: `title` plus tokens, since browsers ignore a requested class |
| `peer` | The name other sessions message it by. No peer, no route |
| `group` | Sessions that may message each other directly |
| `owns`, `not`, `answers` | The remit. These three lines do most of the work |
| `asks` | `[{"for": "...", "session": "<name>"}]`: a boundary turned into a route |
| `brief` | Path of the standing brief, absolute or relative to the root |

A top-level `reporting_lines` string is optional: one sentence saying which
session each PM reports to and who holds the queue the owner clears. The
tooling ignores it; people read it.

## Tasks

`task` carries a request from the front door down to whoever does it and the
outcome back up the same chain, as files in `tasks/`. See `tasks/README.md`.
It is what makes "blocked is a report, not a stop" true: `task blocked` names
who to tell, and `workspace-doctor` puts every blocked task in front of
whoever runs it next.
