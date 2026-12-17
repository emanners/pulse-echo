---
name: absorb
description: Capture a tip, method, finding or external source as a permanent project knowledge note under docs/knowledge/, then rebuild that project's searchable INDEX.md. Takes an optional URL (the original source) and/or an optional pasted body. Use whenever the user says "absorb this", "file this", "KT this", "add to project knowledge", or at the end of a session to write up what was discovered before the context is compacted.
---

# absorb

Turn something learned into a note the next session can find. One note, one
thing, stored in the project it belongs to, listed in that project's index.

The reason this exists: a session discovers how something actually works,
reports it in chat, and then the context is compacted and the finding is
gone. The next session rediscovers it from scratch. A note under
`docs/knowledge/` survives compaction, restarts and session changes, because it
is a file in the repo rather than a memory in a transcript.

## Inputs

Any combination, in whatever form they are given:

| Input | Meaning | Goes in frontmatter as |
|---|---|---|
| a URL | there is an original source worth citing | `source: <url>` |
| a pasted body | content copied in from somewhere | `source: pasted` |
| neither | this session worked it out | `source: session:<session name>` |

With a URL, **fetch it** and work from what it actually says — never write the
note from the URL alone. With a pasted body, work from the paste; do not go
looking for a source that was not offered.

## Where it goes

`<project root>/docs/knowledge/<slug>.md`, where the project root is the
nearest ancestor directory containing `.git`.

Pick the project the knowledge belongs to, which is not always the one you are
standing in. A finding about desktop keybindings on the laptop is not product-app
knowledge just because `$PWD` was the product app when it came up — system and
tooling findings belong to the workspace repo. **If the right project is
genuinely unclear, ask.** A note filed in the wrong repo is lost just as
thoroughly as one never written.

`docs/knowledge/` may not exist yet. Create it; that is the first use, not an
error.

## Writing the note

```markdown
---
title: <a full sentence stating the finding, not a topic label>
date: <YYYY-MM-DD, today>
source: <url | pasted | session:<name>>
tags: [<primary>, <others…>]
status: resolved | open
summary: <one line — this is what shows in the index>
---

## What it is

The finding, stated plainly, with the specifics that make it checkable:
exact commands, paths, flags, versions, error strings.

## Why it matters

What goes wrong without this. Name the failure, not the virtue.

## How to apply

What a future session should actually do. Commands, in runnable form.
```

Rules that matter more than the template:

**Record what was non-obvious.** Not what the repo already states, not what
`--help` would tell you, not a tutorial for the tool. The note earns its place
by holding the thing that cost time to find out: the red herring, the flag that
had to be second, the behaviour that contradicts the documentation.

**The first tag is the grouping tag.** The index groups each note under its
first tag and shows the rest on the line, so put the durable category first
(`bluetooth`, `gnome`, `apns`, `gradle`) and the specifics after.

**Every problem note states its resolution.** A note that records a fault and
stops there is a question left in a terminal nobody is looking at. Either the
note says how it was resolved — in which case `status: resolved` — or it says
exactly what it is blocked on and who can unblock it, and carries
`status: open`, which lists it in the index's **Unresolved** section until
someone closes it. There is no third option: a problem note with neither is not
finished.

**Never paste a credential, key, token or password into a note.** These files
get committed. Name where the secret lives (`~/.credentials/…`) and stop there.

**Write it so it still reads in six months.** Absolute dates, never "yesterday".
Name the machine, not "this laptop".

## Before writing: check for a note that already covers it

```bash
ls <project>/docs/knowledge/
grep -ril "<the url, or two distinctive words>" <project>/docs/knowledge/
```

A note on the same subject gets **updated** — correct it, add what is new,
bump `date`, and flip `status` if it is now resolved. A second note on the same
subject is how an index stops being trusted. The same goes for a URL already
cited by an existing note.

## After writing: rebuild the index

```bash
absorb-index <project root>
```

`docs/knowledge/INDEX.md` is derived from the notes' frontmatter, so it is
never edited by hand — fix the note and re-run. Run it every time, as part of
the same turn; a note that is not in the index is not findable, which was the
whole point.

Then say in one line what was filed and where, and say plainly if the note
went in as `open`.

## This is not the same thing as memory

Two stores, different jobs, and they should not be mixed up:

- **`absorb` → `docs/knowledge/` in a project repo.** Project knowledge. Shared
  with every session and with the owner, committed, survives everything. Facts about
  the system, the tooling, an external source.
- **`~/.claude/.../memory/` → one fact per file.** This session's own working
  memory: who the owner is, how they want things done, what this session is in the
  middle of.

A finding about how a machine behaves is absorb. A preference about how the owner
wants to be told about it is memory. When something is genuinely both, absorb
the finding and let the memory point at the note by path.
