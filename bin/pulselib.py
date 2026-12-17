"""Shared helpers for the PulseEcho runtime scripts in this directory.

Every script needs the same three things: where the project root is, the
session registry parsed, and the charter text for a named session. Keeping
them here means the scripts cannot disagree about any of them.

Root discovery, in order:
  1. $PULSE_ROOT, if set
  2. the nearest ancestor of the current directory holding project/AGENTS/sessions.json
  3. the path written in ~/.config/pulse-echo/root (one line)

The root is the directory that CONTAINS project/ — the same place the README
tells you to `cp -r template/ your-project/project/`.

Owner naming: the person the agents work for is `$PULSE_OWNER` (default
"the owner"). It appears in charters and briefs, and `task` treats a blocked
task whose report names the owner as a decision waiting for them.
"""
import json
import os
import re
import sys

OWNER = os.environ.get("PULSE_OWNER", "the owner")
# Short lower-case handle used as an actor id in the task ledger.
OWNER_ID = re.sub(r"[^a-z0-9]+", "-", OWNER.lower()).strip("-") or "owner"
CONFIG_DIR = os.path.expanduser("~/.config/pulse-echo")
MARKER = os.path.join("project", "AGENTS", "sessions.json")


def expand(p):
    return os.path.expandvars(os.path.expanduser(p or "~"))


def find_root(start=None):
    """Return the project root, or None if nothing identifies one."""
    env = os.environ.get("PULSE_ROOT")
    if env:
        return os.path.abspath(expand(env))
    p = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.exists(os.path.join(p, MARKER)):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    cfg = os.path.join(CONFIG_DIR, "root")
    if os.path.exists(cfg):
        line = open(cfg).read().strip()
        if line:
            return os.path.abspath(expand(line))
    return None


def root(required=True):
    r = find_root()
    if r is None and required:
        sys.stderr.write(
            "pulse-echo: no project root found.\n"
            f"  Set PULSE_ROOT, run from inside a project that has {MARKER},\n"
            f"  or write the path to {os.path.join(CONFIG_DIR, 'root')}\n")
        sys.exit(2)
    return r


def agents_dir(r=None):
    return os.path.join(r or root(), "project", "AGENTS")


def registry_path(r=None):
    return os.path.join(agents_dir(r), "sessions.json")


def load_registry(r=None):
    """The whole registry document (sessions plus any top-level notes)."""
    p = registry_path(r)
    if not os.path.exists(p):
        sys.stderr.write(f"pulse-echo: registry not found: {p}\n")
        sys.exit(2)
    with open(p) as f:
        return json.load(f)


def save_registry(doc, r=None):
    with open(registry_path(r), "w") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")


def sessions(r=None):
    return load_registry(r)["sessions"]


def resolve(path, r=None):
    """A registry path may be absolute, ~-relative, or relative to the root."""
    p = expand(path)
    if os.path.isabs(p):
        return p
    return os.path.join(r or root(), p)


def key_label(ws):
    """Workspace label. Convention: Super+1..9 reach workspaces 0-8 and Super+0
    reaches workspace 9; anything past that has no key and is reached through
    the overview. Change this if your desktop binds differently."""
    if ws < 9:
        return f"Super+{ws + 1}"
    if ws == 9:
        return "Super+0"
    return f"ws{ws} (no key)"


def find_session(S, want):
    """Match a registry entry by peer name, entry name, or resume target."""
    return next((s for s in S
                 if s.get("peer") == want or s["name"] == want
                 or s.get("cmd", "").endswith("resume-named " + want)), None)


def charter(S, want):
    """The role text appended to a session's system prompt on creation.

    It reaches the session once, at birth: Claude Code keeps the charter given
    when a session is created and ignores one passed on --resume (rechecked
    2026-11-04 on 2.1.317). Anything that changes belongs in the brief file.
    Returns "" when the session is not in the registry.
    """
    me = find_session(S, want)
    if not me:
        return ""
    by_name = {s["name"]: s for s in S}
    L = [f'WORKSPACE ROLE — you are the "{want}" session in {OWNER}\'s multi-agent workspace.']
    if me.get("owns"):
        L.append(f"YOU OWN: {me['owns']}")
    if me.get("not"):
        L.append(f"NOT YOURS: {me['not']}. Do not take this on — hand it to the session that owns it.")
    if me.get("answers"):
        L.append(f"YOU ANSWER: {me['answers']}")
    for a in me.get("asks", []):
        if not isinstance(a, dict) or "session" not in a:
            continue  # workspace-doctor reports malformed entries
        t = by_name.get(a["session"], {})
        addr = t.get("peer")
        who = f'the "{addr}" session' if addr else f"{a['session']} (not currently addressable)"
        L.append(f"ASK {who} for: {a['for']}")
    grp = me.get("group")
    if grp:
        peers = [s for s in S if s.get("group") == grp and s is not me and s.get("peer")]
        if peers:
            L.append("PEERS you can message directly: "
                     + ", ".join(f'"{p["peer"]}" ({p.get("owns", "")[:60]})' for p in peers))
        L.append(f"Run `session-registry --peers {grp}` to see who owns what.")
    if me.get("brief"):
        L.append(f"YOUR STANDING BRIEF: {me['brief']} — read it if you are unsure of "
                 "your remit. It is kept current; this prompt was fixed when the session "
                 "was created and is never updated.")
    L.append("If a request falls outside your remit, say so and route it to the owner "
             "rather than doing it yourself.")
    return "\n".join(L)


def strip_claude_env():
    """Drop the markers a parent Claude session leaves in the environment. A
    child that inherits CLAUDE_CODE_CHILD_SESSION runs normally and saves no
    transcript — the conversation then dies with its window."""
    for k in list(os.environ):
        if k.startswith("CLAUDE_CODE_") or k in ("CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT"):
            del os.environ[k]
