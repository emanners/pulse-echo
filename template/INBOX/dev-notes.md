# Dev Notes Inbox

Written to by your **dev agent** (Claude Code, Codex, or similar).
Read and processed by your **PM agent**.

Rules:
- Append only — never delete or reorder entries
- Dev agent writes entries here as it discovers bugs, tasks, or ideas during coding sessions
- PM agent marks each entry "✓ processed" when handled
- You can also append entries manually

---

## Entry Format

```
---
### BUG
- summary: One-line description
- context: What you know — reproduction steps, frequency, user impact
- suspected area: File, module, or service
- severity: unknown | low | medium | high | critical
- source: dev | customer | ops
- date: YYYY-MM-DD
---
```

Use `### TASK` for concrete tasks, `### FEATURE` for new capabilities, `### NOTE` for observations.

---
