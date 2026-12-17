# bin/ — the runtime

The scripts that run a PulseEcho workspace: launch the registered sessions,
place their windows, keep the registry honest, and carry tasks up and down the
chain. `template/` is the data; this is what reads it. Full description and
the rules these scripts encode: [`docs/runtime.md`](../docs/runtime.md).

```bash
export PATH="$PATH:/path/to/pulse-echo/bin"
export PULSE_OWNER="Your Name"        # appears in charters, briefs and the task digest
pulse-root --set ~/code/your-project  # or run from inside it, or set PULSE_ROOT
```

| Script | What it does |
|---|---|
| `pulse-root` | Where the project root is (`$PULSE_ROOT`, nearest `project/AGENTS/sessions.json`, or `~/.config/pulse-echo/root`) |
| `session-registry` | Read the registry: `--list`, `--peers`, `--brief`, `--launch`, `--chrome`, `--placement` |
| `register-session` | Add, update or remove a registry entry |
| `regen-briefs` | Write every session's standing brief from the registry; skips hand-written ones |
| `pulse-charter` | The role text a session gets on creation |
| `resume-named` | Resume a Claude session by name, never "most recently touched" |
| `new-session` | Register, launch and place a new named session |
| `archive-session` | Make a session write its own handover, then unregister it |
| `morning` | Bring the whole desk up from the registry |
| `launch-group` | Open one group's windows without relaunching everything |
| `morning-place` | Put each window on its workspace (GNOME + Window Calls; a no-op elsewhere) |
| `workspace-doctor` | Check the registry against reality; runs at the end of `morning` |
| `task` | The task ledger: dispatch, report back up the chain, status, digest |
| `stage` | Hand the owner a runnable script; refuses to discard one they have not run |
| `absorb-index` | Rebuild a project's `docs/knowledge/INDEX.md` from its notes' frontmatter |

Requirements: Python 3.8+, bash, Claude Code. `morning`/`launch-group`/`new-session`
open kitty windows by default (`PULSE_TERMINAL` for another terminal) and
Chrome app windows (`PULSE_BROWSER`). `morning-place` needs GNOME with the
Window Calls extension; everything else is desktop-agnostic.
