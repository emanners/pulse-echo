# The runtime

`template/` is files. This is what reads them: a dozen small scripts in
`bin/`, one job each, that together turn a registry of sessions into a desk
that comes up every morning, a set of briefs that stay current, and a task
chain where nothing is left sitting in a terminal nobody is looking at.

They are plain Python and bash. There is no daemon, no database and no
service: every script reads `project/AGENTS/` and stops.

The specification they implement is [`recipe.md`](recipe.md); its opening
table says which sections are built and which are still design.

## Install

```bash
git clone https://github.com/emanners/pulse-echo
export PATH="$PATH:$PWD/pulse-echo/bin"          # in your shell rc
export PULSE_OWNER="Your Name"                   # optional; default "the owner"
cd ~/code/your-project && pulse-root --set .     # or export PULSE_ROOT=~/code/your-project
```

`PULSE_OWNER` is the person the agents work for. It appears in every charter
("you are the `pm` session in Your Name's multi-agent workspace"), in the
reporting section of every brief, and `task digest` treats a blocked task whose
report names that person as a decision waiting for them.

Everything finds the project root the same way: `$PULSE_ROOT` if set, else the
nearest ancestor of the current directory holding `project/AGENTS/sessions.json`,
else the path in `~/.config/pulse-echo/root`. The root is the directory that
*contains* `project/`.

## The pieces

### Registry
`session-registry` reads `project/AGENTS/sessions.json` and prints it in the
shape each consumer needs: `--launch` for the launcher, `--placement` for the
placer, `--peers` for an agent deciding who to route a task to, `--brief` for
where a remit lives on disk, `--list` for you.

`register-session <name>` adds an entry with sensible defaults (current
directory, `resume-named <name>`, peer = name, brief path, first free slot) and
updates in place when the name exists. `--remove` takes it out.

### Briefs and charters
A session's charter (`pulse-charter <name>`) is the role text appended to its
system prompt when it is *created*. Claude Code keeps that text on every later
resume and ignores a new one passed with `--resume`, so the charter is fixed at
birth. The brief (`regen-briefs`) is the same information as a file the session
can re-read, kept current from the registry. A brief that does not carry the
generator's marker is left alone, so a project can hand-write one.

### Resume by name
`resume-named <name>` resolves a Claude session by the name set with
`claude --name`, not by "most recently touched" (`claude --continue` takes
whichever conversation in the directory was used last, which is wrong as soon
as two agents share a checkout). Several sessions can carry one name because
compaction can spawn a new session reusing it; the newest wins. No session yet:
a new one is created under the name with its charter.

### Launch and place
`morning` launches every registry entry: a terminal window per agent (kitty by
default, class `kitty-<name>`), a browser app window per surface, then runs
`morning-place` and `workspace-doctor`. `launch-group <group>` does the same for
one group and the surfaces that share its workspaces. `new-session <name>`
registers, writes the brief, and opens one window with its charter.

`morning-place` is the one desktop-specific piece: it uses GNOME's Window Calls
extension over DBus to move each window to its workspace, either one per
monitor (desk) or the pair tiled on the primary screen (mobile). On another
desktop it prints a note and exits; you place windows yourself.

Machine-specific work that must happen before windows open (waking a wireless
keyboard, mounting a drive) goes in `~/.config/pulse-echo/pre-morning`, which
`morning` runs in the background if it exists. Keep it out of the scripts.

### Doctor
`workspace-doctor` checks the registry against reality: slot collisions,
malformed routes, missing directories and brief files, named sessions that
were used recently but are not registered (they vanish at the next reboot),
windows whose Claude has exited, two sessions running under one name, windows
whose transcript is silently not being saved, shared checkouts behind their
upstream, blocked tasks, and tasks in flight that nobody has touched for days.
Exit 1 when anything needs attention. `morning` runs it quietly at the end.

### Tasks
`task` is the ledger: `new --to <peer>` dispatches, `mine` lists what reached
you, `done`/`blocked` report back to the dispatcher (printed for you), `adopt`
records work the owner started directly so it still surfaces, `status` is the
board and `digest` the one line the owner sees. Files live in
`project/AGENTS/tasks/`; see the README there.

### Stage
`stage <file>` is how an agent hands the owner something to run. It refuses to
overwrite a staged script the owner has not run yet, and `stage --run` runs
the pending one and keeps it if it fails. Agents stage; only a human runs.

### Knowledge
`absorb-index` rebuilds `<project>/docs/knowledge/INDEX.md` from the notes'
own frontmatter. The notes are written by the `absorb` skill
(`skills/absorb/SKILL.md`, symlink it into `~/.claude/skills/`). The index is
derived, never hand-edited, the same contract as the PM views.

## Rules these scripts encode

Each exists because something broke.

- **Strip `CLAUDE_CODE_*` before spawning a session.** A window that inherits
  `CLAUDE_CODE_CHILD_SESSION` runs normally and saves no transcript; the
  conversation dies with the window. `morning`, `new-session` and
  `launch-group` strip them. `resume-named` must not: it runs in place inside
  an already-clean window. `workspace-doctor` reports a window running that way.
- **Resolve by name, never `claude --continue`.** Several conversations share
  a directory, and `--continue` takes whichever was touched last.
- **`--append-system-prompt` is honoured once, at creation.** Anything a
  session must know after a restart belongs in its brief file, not a flag.
- **A brief is read, not injected.** It informs an agent; it does not constrain
  one. Say so in the brief, and do not promise more.
- **Blocked is a report, not a stop.** `task blocked` names who to tell and the
  agent moves on. The doctor surfaces every blocked task.
- **Derived files are never hand-edited.** Briefs, the task digest, the
  knowledge index: edit the source and regenerate.
- **Register or lose it.** A session that is not in the registry does not come
  back after a reboot. The doctor names any recently used one that is missing.
- **A staged command is never silently replaced.**
- **Keep machine-specific steps out of shared scripts.** Bluetooth, keyboards,
  mounts: `pre-morning` hook, not `morning`.

## Not included

A few scripts from the workspace this was extracted from stayed behind on
purpose: they encode one company's routines (a cadence checker for briefs, a
front-door routing table, an availability flag the owner sets), and generic
versions would be guesses. If a shape proves general it will be added.
