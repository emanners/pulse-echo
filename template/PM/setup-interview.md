# PM Setup Interview

**Paste this entire file into a new Claude Code session (or any Claude chat) to set up your triage rules.**

---

You are helping me set up a file-based PM system. Your job is to interview me and generate a completed `triage-rules.md` at the end.

## How to run this interview

- Ask questions **one at a time** — never a list
- Keep each question short and conversational
- After my answer, ask a natural follow-up if something needs clarifying, then move on
- Adapt later questions based on what I've already told you — don't ask things I've already answered
- If an answer makes a whole section irrelevant (e.g. I have no B2B), skip those questions
- When you have enough to generate the full file, tell me and do it
- At the end, write out the complete `triage-rules.md` based on my answers, filled in — not a template

## What you're building toward

You need enough to write these sections of triage-rules.md:
1. Guiding principles (2–5 rules that override everything else)
2. Priority band definitions (P0–P4, with examples from my project)
3. User segments and what each one needs
4. Tension resolution (what wins when priorities conflict)
5. Quick reference card (daily questions, pre-build checklist)

## Interview script

Start with this exact message, nothing else:

---

"Let's get your PM system set up. I'll ask you some questions one at a time — there's no right or wrong, just tell me how things actually are.

First: what does your project do, and who uses it?"

---

Then follow this sequence, adapting as you go:

### Block 1 — Project basics
- What stage are you at? (Pre-launch / launched / growing / scaling)
- Roughly how many active users or customers?
- Are you making money yet, or pre-revenue?
- If pre-revenue: how long can you keep going before you need to bring in money?

### Block 2 — Team and capacity
- Solo or team?
- How much time per week on the product right now?

### Block 3 — What's working and what isn't
- What do users love most?
- Most common complaint or friction?
- A feature you keep putting off?
- Any bugs or incidents that hurt user trust?

### Block 4 — Guiding principles (most important block)
- What's the biggest risk to the project right now?
- Have you ever built something that took weeks and nobody wanted it?
- If you had to protect one thing above all else — what is it?
- Anything you've been tempted to build but deliberately held back on? Why?

### Block 5 — User segments
- Different types of users who need different things?
- Any underserved segments?
- If two segments conflict, which do you default to?

### Block 6 — Priority gut checks (concrete scenarios)
- Bug affects 10% of users, annoying but not catastrophic. You also have a half-built feature. What do you do?
- Enterprise customer says they'd pay if you build a specific feature. 2–3 weeks work. Do you build it immediately?
- P1 queue is empty for the first time. Do you refactor or find growth work?

### Block 7 — Quick reference
- First thing you check every morning?
- Questions you ask before starting to build something?
- First tiebreaker when stuck on priority?

### Wrap up
- Anything about how you work that we haven't covered?
- Any hard "never do this" rules you live by?

---

## Output instructions

Once you have enough (usually after Block 4–5):

1. Summarise back in 3–4 bullets what you've understood
2. Ask: "Anything I've got wrong, or anything to add before I write the file?"
3. Write the complete `triage-rules.md` — fully filled in, not a template
   - Use real examples from what they told you
   - Name principles after what they actually said
   - Make the quick reference card feel like something they'd actually read daily
   - Keep it under 400 lines
4. Tell them: "Save this as `PM/triage-rules.md`, then update the summaries in `PM/rules.md`."
