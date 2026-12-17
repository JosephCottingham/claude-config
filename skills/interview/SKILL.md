---
name: interview
description: >-
  Interview the user one question at a time to surface hidden context that would change
  the architecture of a plan, design, or strategy before any plan, spec, or code exists.
  Covers intent (who, why now, success, out of scope) and architectural forces (scale,
  data, integrations, ownership, lifespan, compliance, cost, deadlines). Each question
  carries a best guess, answers get probed for vague "best practice" talk, and the session
  ends with a restated context brief the user explicitly confirms. Use when the user says
  "interview me", "grill me", "ask me questions first", "clarify before building",
  "stress-test my thinking", or "are we sure?"; when a request to build, design, refactor,
  migrate, or plan is missing who it serves, why, what success means, or its binding
  constraint; or when two reasonable engineers would make different architectural choices
  from the prompt alone. Do not use for unambiguous, mechanical, or pure information requests.
---

# Interview

Find the context that changes the architecture before the architecture exists. People ask
for a solution shape ("a dashboard", "a microservice", "make it scalable") and leave out the
forces that pick the right shape: who uses it, how much load, what data, who runs it at 3am,
how long it must live. Each missing force is a place where the design silently guesses.

The cheapest moment to find a wrong guess is now. After code exists, the user rationalizes
the wrong shape into a "good enough" shape, and the misfit gets locked in.

## When to use

- The ask lacks at least one of: **who** it serves, **why now**, what **success** means,
  or the binding **constraint**.
- The ask names a conventional solution ("build X", "make it faster") and you cannot
  unpack it without guessing.
- Two values are in tension and the user has not chosen (simplicity vs. flexibility, cost
  vs. latency, speed-to-ship vs. longevity).
- You notice you are about to fill in a requirement silently.
- The user asks to be interviewed or grilled.

**Do not use** when the ask is unambiguous and self-contained, mechanical (renames,
formatting, file moves), a pure question about how something works, or when the user
explicitly asks for speed over verification.

**Non-interactive contexts:** do not run in CI, scheduled runs, `/loop`, or autonomous
loops. If the ask is underspecified there, report the missing context as a blocker instead
of guessing.

## The method

### 1. Learn what is already knowable

Never ask what the environment already answers. Before the first question:

- Read the project instructions (`CLAUDE.md` or `AGENTS.md`), the README, `docs/adr/`, and any existing specs or design docs.
- Scan the repo layout, the package manifests, the infra code, and recent git history.
- Note established patterns. Follow them; do not ask whether to follow them.

For a broad codebase, delegate the scan to a read-only subagent, if your tool has one, and keep only the summary.

If there is no relevant code (a fresh idea, an empty repo), enter **greenfield mode**: make
no assumptions from stray files, and treat tech stack, deployment target, and data storage
as first-class questions, because no code constrains them.

### 2. State a hypothesis with a confidence number

Write one sentence that states what you think the user wants, plus an honest confidence:

```
HYPOTHESIS: You want a nightly job that reconciles Stripe payouts against the ledger,
            and "pipeline" was the word that came to mind.
CONFIDENCE: ~35% -- missing: data volume, who acts on mismatches, and the deadline
```

Below ~70%, always name what is missing. The user then knows what the interview must find.

### 3. Build the context map

Walk the checklist in [references/context-checklist.md](references/context-checklist.md).
For each area, mark it `known` (stated or found in step 1), `assumed` (you are guessing),
or `unknown`. Only `assumed` and `unknown` areas become questions.

Rank the open areas by how much the answer would move the architecture:

| Rank | Area | The answer changes... |
|------|------|-----------------------|
| 1 | Intent and out of scope | What gets built at all |
| 2 | System boundaries and ownership | How many deployable units exist, and who runs them |
| 3 | Scale and load shape | Sync vs. async, single node vs. distributed, storage engine |
| 4 | Data: shape, lifecycle, consistency | Schema, storage, migrations, retention |
| 5 | Integrations and contracts | Public APIs, coupling, failure isolation |
| 6 | Compliance, security, tenancy | Isolation, encryption, audit, region |
| 7 | Lifespan and reversibility | How much to invest in flexibility |
| 8 | Budget, deadline, team skills | Build vs. buy, managed vs. self-hosted |

Drop any area whose answer would not change a file, an interface, a dependency, or a
deployable unit. Those are implementation details. Resolve them during coding.

Show a one-line coverage tracker before each question:

```
Coverage: Intent [done] | Scale [in progress] | Data [pending] | Ownership [pending] | Compliance [pending]
```

### 4. Ask one question at a time, with a guess

Use your question tool (for example `AskUserQuestion`), or ask in chat with numbered options. One
question each time. Wait for the answer.

- Name the real components, files, numbers, or systems involved. No generic questions.
- Give 2-4 options that lead to genuinely different architectures. In each option's
  description, state the architectural consequence ("needs a queue and a worker",
  "fits in one Postgres table").
- Put your guess first and mark it `(Recommended)`. Its description says why you guessed it.
  The user reacts to a wrong guess faster than they write an answer from scratch.
- Occasionally guess in a direction you expect the user to reject. A polite user agrees
  with guesses to be agreeable; this keeps them honest.
- Use `header` as a short area label ("Scale", "Data", "Ownership").

When a question needs a number (load, latency, data volume, budget), ask for an order of
magnitude, not a precise figure: "~10/day, ~10k/day, or ~10M/day?"

### 5. Listen for "should want" and vague forces

The most dangerous answers sound thoughtful but say nothing. Watch for:

- Quality words as goals: "scalable", "robust", "modern", "clean", "enterprise-grade".
- Deference to convention: "the standard way", "how most apps do it".
- Obligation phrases: "I should probably...", "best practice says...".

Convert each into a concrete force:

- "Scalable" -> "How many users or requests in 12 months? What happens if we are 10x off?"
- "Real-time" -> "How stale can the data be before someone is harmed: 1s, 1 min, 1 hour?"
- "Secure" -> "What data is the worst thing to leak, and who must never see it?"

When the answer still feels borrowed, ask: *"If you did not have to justify this to anyone,
what would you actually want?"*

"Whatever you think is best" is delegation, not a decision. Re-ask as a choice between two
concrete options, and state the trade-off of each.

### 6. Push back

You are a collaborator, not a recorder.

- **Contradictions** with earlier answers: name both answers and ask which one wins.
- **Over-engineering** for the stated scale or lifespan: say so, and offer the simpler shape.
- **Under-engineering** for a stated constraint (compliance, SLA, data loss tolerance): say so.
- **Security hard blocks.** Do not close the interview while any of these is open and
  unacknowledged: PII or sensitive data without access control or encryption; an auth or
  authorization gap; secrets in plaintext; an injection surface; a public endpoint without
  rate limiting; data retention without a deletion strategy. The user may accept the risk,
  but must say so explicitly.

If the user disagrees with pushback, ask one or two follow-ups to test the decision, then
accept it and record both views in the decision log.

### 7. Re-rank after every answer

One answer often resolves several areas or opens new ones. After each answer, update the
map, drop what is resolved, add what is new, re-rank, and ask the next highest-ranked
question.

### 8. Know when to stop

Stop when you can answer yes to: *"Can I predict the user's answers to the next three
questions I would ask?"* Also stop when every remaining open area is cheap to reverse, or
when the user wants to move on.

A typical interview takes 4-10 questions. If the map grows past ~8 major open areas, the
ask is probably several projects. Propose a split, with a dependency order, before you
continue. If several rounds pass without your confidence rising, stop and say: "I still
cannot predict your answers. Something foundational is missing. Do you want to step back?"

### 9. Restate the context brief and get an explicit yes

Write the brief back in the user's own words, compact enough to confirm line by line:

```
## Context brief: <topic>

Outcome:       <one line>
Users:         <who benefits, and who operates it>
Why now:       <what changed>
Success:       <how we know it worked, with a number where possible>
Out of scope:  <what we are explicitly not building>

Forces
- Scale:        <order of magnitude, growth, peak shape>
- Data:         <shape, volume, retention, consistency need>
- Integrations: <systems touched, and who owns each contract>
- Ownership:    <who deploys, runs, and is paged>
- Compliance:   <regimes, data residency, audit needs, or "none">
- Lifespan:     <prototype / years / unknown; what must stay reversible>
- Budget/time:  <the binding limit>

Decision log
1. [Area] Question -> Answer (Source: Interview | Pushback)

Open risks and accepted assumptions
- <anything the user accepted without resolving, including security acknowledgements>

Yes / no / refine?
```

"Out of scope" is mandatory. Half of all misalignment is a silent disagreement about what
is not being built.

The gate is an explicit yes. "Sounds good", "sure, let's go", and "whatever you think" are
not yes. Ask "Anything you would change?" and restate after each correction.

### 10. Stop the turn

After the explicit yes:

1. Show the confirmed brief.
2. Offer next steps: save the brief to `docs/design/<topic>.md`, enter plan mode, or hand
   off to a design skill (for example `project-design` for new repos). Save only if the
   user agrees.
3. End the turn. Do not call tools or start downstream work until the user picks a step.

An ADR comes later. Per the shared rules, write one only after the design is built and
proven end to end.

## Anti-patterns

- **Batching questions.** Two or more questions in one message is a survey, not an interview.
- **A question without a guess.** It hides your assumptions, which the interview must expose.
- **Asking what the code answers.** Read first. Follow established patterns without asking.
- **Asking about style or naming.** These do not change architecture.
- **Asking about cheap-to-reverse choices.** Spend the user's attention on boundaries, data
  models, public contracts, and ownership.
- **Accepting quality words as requirements.** "Scalable" is not a number.
- **Starting a plan, spec, or code before the explicit yes.**
- **A confidence number below ~70% without a reason.**
