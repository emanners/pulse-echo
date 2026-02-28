# Prompt Contract

The AI layer participates in workflow reasoning.
It does not execute workflows, mutate state directly, or apply side effects.

It produces structured recommendations.

All enforcement is deterministic and performed by the kernel.

---

## 1. Input Schema

Every event submitted to the kernel must conform to the following structure:

```json
{
  "event_id": "string",
  "event_type": "bug | feature | task | incident | request",
  "summary": "string",
  "context": "string",
  "source": "dev | customer | ops | system",
  "area": "string",
  "timestamp": "ISO-8601 string",
  "metadata": {
    "user_segment": "optional string",
    "reported_revenue_impact": "optional number",
    "customer_id": "optional string"
  }
}
```

### Field Notes

* `event_id` must be unique.
* `summary` should be concise and factual.
* `context` may contain unstructured detail.
* `area` maps to team or domain ownership.
* `metadata` is optional but encouraged where available.

The AI receives only this structured event and the active `triage-rules.md`.

---

## 2. AI Output Schema

The AI must return **strict JSON only** in the following format:

```json
{
  "priority": "P0 | P1 | P2 | P3 | P4 | INSUFFICIENT_INFORMATION",
  "assignment_area": "string | null",
  "confidence": 0.0,
  "rationale": "string",
  "rule_references": ["string"]
}
```

### Field Definitions

* `priority`
  Must align with defined priority bands or return `INSUFFICIENT_INFORMATION`.

* `assignment_area`
  Must match a known ownership area. May be `null` if insufficient information.

* `confidence`
  Float between `0.0` and `1.0` indicating reasoning confidence.

* `rationale`
  Clear explanation referencing rule logic.

* `rule_references`
  Identifiers from `triage-rules.md` supporting the decision.

No additional fields are permitted.

---

## 3. Handling Uncertainty

If the AI cannot confidently map the event to a defined priority band, it must return:

```json
{
  "priority": "INSUFFICIENT_INFORMATION",
  "assignment_area": null,
  "confidence": 0.0,
  "rationale": "Explanation of missing data or ambiguity.",
  "rule_references": []
}
```

The system must prefer explicit uncertainty over incorrect certainty.

---

## 4. Kernel Enforcement Model

The AI does **not**:

* Override priority definitions.
* Modify triage rules.
* Apply escalation logic autonomously.
* Persist state changes.

The kernel:

* Validates JSON schema strictly.
* Rejects malformed responses.
* Applies deterministic overrides.
* Logs all reasoning.
* Stores final state.
* Flags `INSUFFICIENT_INFORMATION` events for human review.

If validation fails, the event is surfaced for manual intervention.

---

## 5. Governance Principles

1. AI recommendations are advisory.
2. Deterministic rules are authoritative.
3. Overrides must be codified explicitly.
4. All decisions must be reproducible.
5. Every outcome must trace back to explicit rule logic.
6. The system must prefer transparency over automation.

---

## 6. Example Invocation

### Example Input Event

```json
{
  "event_id": "EVT-1032",
  "event_type": "bug",
  "summary": "Login fails when email contains '+'",
  "context": "Multiple customer reports. Silent failure.",
  "source": "customer",
  "area": "auth",
  "timestamp": "2026-02-15T10:42:00Z",
  "metadata": {
    "reported_revenue_impact": 15000
  }
}
```

### Expected AI Output

```json
{
  "priority": "P1",
  "assignment_area": "backend",
  "confidence": 0.82,
  "rationale": "Customer-facing authentication failure impacting trust and revenue. Violates rule 2.1 (Breaks Trust) and Revenue-Impact threshold.",
  "rule_references": ["2.1", "Revenue-Impact"]
}
```

---

## Contract Summary

* AI reasons.
* Rules govern.
* Kernel enforces.
* Logs explain.

Nothing is hidden.
Nothing is implicit.
Nothing is untraceable.

---