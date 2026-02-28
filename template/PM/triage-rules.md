# PM Triage Ruleset & Backlog Management

> **Fill this in for your project.** These rules govern every priority decision the PM agent makes.
> The more specific you are, the better the agent performs. Start rough and refine over time.
>
> **Shortcut:** Run the setup interview in `PM/setup-interview.md` — it'll ask you questions
> one at a time and generate this file for you.

---

## 1. Guiding Principles

> Override rules that apply before any priority decision. Add 2–5 principles that reflect
> what you actually believe about your project right now.

### 1.1 [Name your first principle]

> What is the most important constraint or rule for your project at this stage?

[Your principle here]

### 1.2 [Name your second principle]

> What rule prevents you from building the wrong thing?

[Your principle here]

### 1.3 [Name your third principle — optional]

[Your principle here]

---

## 2. Priority Band Definitions

> Define what qualifies for each band in your context. Give concrete examples.

### P0 — Survival (Do this week)

Examples in your project:
- [e.g. responding to an active sales conversation]
- [e.g. a grant deadline this week]

**Rule:** Nothing stays P0 more than 7 days without action.

### P1 — Blocking / Trust Issues

Examples in your project:
- [e.g. core feature not working for a % of users]
- [e.g. data shown to users is wrong]

**Rule:** P1 items must be resolved or have a workaround within the current sprint.

### P2 — Validation & Activation

Examples in your project:
- [e.g. analytics to measure a key funnel step]
- [e.g. UX improvement based on user feedback]

**Rule:** P2 items must have a hypothesis and success metric.

### P3 — Infrastructure & Growth Prep

Examples in your project:
- [e.g. refactoring a messy module]
- [e.g. improving CI/CD pipeline]

**Rule:** Done when P0–P2 queues are clear, or when unblocking a higher item.

### P4 — Deferred / Exploratory

Examples in your project:
- [e.g. a feature no user has asked for yet]
- [e.g. something blocked on external approval]

**Rule:** Review monthly. Promote when blocker removed or demand validated.
Delete after 60 days with no movement.

---

## 3. Segment-Aware Prioritization

> Who are your users? Different segments may need different things.

| Segment | Primary Need | Secondary Need | Notes |
|---------|-------------|----------------|-------|
| [Segment A] | | | |
| [Segment B] | | | |

---

## 4. Tension Resolution Framework

> When two valid priorities conflict, what wins?

### [Tension 1: e.g. New Features vs Bug Fixes]

| Situation | Prioritize | Rationale |
|-----------|------------|-----------|
| [Condition] | [Which] | [Why] |

---

## 5. Triage Process

### Step 1: Categorize
- Bug | Feature | Improvement | Chore | Discovery

### Step 2: Check for Duplicates

### Step 3: Priority Decision Tree
```
Revenue/runway? → P0
Breaks core functionality or trust? → P1
Validates hypothesis or increases activation? → P2
Growth prep or debt reduction? → P3
Everything else → P4
```

### Step 4: Add Context
Every issue needs: Why / Who / Metric / Effort

---

## 6. Backlog Hygiene

### Weekly (Mondays)
- [ ] All P0 items still P0?
- [ ] P1 bugs older than 2 weeks?
- [ ] P2 items without a success metric?
- [ ] P4 items with blockers now removed?

### Monthly (First Monday)
- [ ] Delete P4 items 60+ days with no movement
- [ ] User segments shifted?
- [ ] Any sell-then-build items now have commitment?
- [ ] Backlog balance healthy?

---

## 7. Quick Reference Card

**Daily questions:**
1. [Your daily check #1]
2. [Your daily check #2]

**Before building anything:**
1. Is there a committed user/partner?
2. What's the hypothesis?
3. How will I measure success?
