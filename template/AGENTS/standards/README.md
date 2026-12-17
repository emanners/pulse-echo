# standards/ — rules every agent's output must meet

One file per standard. A standard is a rule about the *work*, not about a
session's remit: a UI style every screen must follow, a tone every customer
message must keep, a checklist every release must pass. Remits live in
`sessions.json`; standards live here so several agents can be held to the same
one.

Write each as a short checklist an agent can apply and a reviewer can tick:

```markdown
# <Standard name>

Decided by <who>, <date>. Source: <where the rule came from, if anywhere>.

## What it rules out
- ...

## What to do instead
- ...

## How it is checked
- ...
```

Point a session at the standards it must follow from its `owns` or `answers`
text in the registry, so the brief carries the reference.
