# tasks/ — the ledger

One JSON file per task, written by the `task` command (`bin/task`). A task
carries where it came from (`chain`), who holds it now (`owner`), and what
happened (`history`, `report`). Nothing here is edited by hand.

Why files: a session's launch-time instructions do not survive a resume, so
anything a restarted session must know about work in flight has to be on disk.
And the digest the owner sees (`task digest`) is derived from these files, so
the count cannot drift from what the ledger says.

```
task new "<what>" --to <peer>     dispatch
task mine                         what is dispatched to me
task done <id> "<outcome>"        report back up the chain
task blocked <id> "<why + need>"  blocked is a report, not a stop
task status                       in flight / blocked / done today
task digest                       the one line the owner sees
```

Commit the `T-*.json` files; they are the record. `.digest-seen` is local.
