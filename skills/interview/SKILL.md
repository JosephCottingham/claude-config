---
name: interview
description: >-
  Interview the user one question at a time about ambiguities in the current task,
  prioritizing questions whose answers would change the architecture (data model,
  API shape, system boundaries, dependencies, file structure). Use this skill before
  starting implementation when the task has open-ended requirements, multiple valid
  approaches, or underspecified scope. Trigger when the user says "interview me",
  "ask me questions first", "clarify before building", or when a task prompt is
  ambiguous enough that two reasonable developers would make different architectural
  choices.
---

# Architectural Interview

Surface ambiguities in a task before implementation begins. Ask one question at a time.
Prioritize questions whose answers would change the architecture — data model, API shape,
system boundaries, dependencies, or file structure. Skip questions that are answerable by
reading the existing code.

## When to use

- The task has multiple valid approaches and no clear winner without user input.
- Requirements are underspecified — two reasonable developers would make different choices.
- The user explicitly asks to be interviewed before work begins.
- A prompt contains words like "build", "design", "add a feature", or "refactor" with
  ambiguous scope.

## The method

### 1. Understand the task

Scan the conversation context, the codebase structure (file tree, existing patterns), and
recent git history. Build an internal model of what the user is asking for and what already
exists.

### 2. Identify ambiguities

List every point where the task could go more than one way. An ambiguity is any place where
a reasonable developer might choose differently without more information. Examples:

- Where does this new code live — new package, existing module, or standalone script?
- Does this need a database, or is a file/in-memory store sufficient?
- Is this a one-off CLI tool or a long-running service?
- Should this integrate with an existing API or expose a new one?
- What is the error-handling contract — fail fast, retry, or degrade gracefully?

### 3. Rank by architectural impact

Score each ambiguity against this priority table. Ask the highest-impact questions first.

| Priority | Category | Signal that the answer changes architecture |
|----------|----------|---------------------------------------------|
| 1 | System boundaries | Determines how many services, packages, or deployable units exist |
| 2 | Data model / storage | Changes the schema, storage engine, or data flow |
| 3 | API shape / contracts | Alters the interface other code or users depend on |
| 4 | Dependencies / infrastructure | Adds or removes a major library, service, or cloud resource |
| 5 | File / module structure | Changes where code lives or how it is organized |
| 6 | Control flow / error handling | Affects retry, transaction, or failure semantics |
| 7 | Non-functional requirements | Performance targets, auth model, multi-tenancy |

Stop ranking when remaining ambiguities fall below priority 5 or when the answer would not
change any file, interface, or dependency. Those are implementation details — resolve them
during coding.

### 4. Ask one question at a time

Use the `AskUserQuestion` tool. Each question must:

- Be specific and concrete. Name the actual components, files, or patterns involved.
- Offer 2-4 options that represent genuinely different architectural paths. Add a short
  description to each option explaining the trade-off.
- Use the `header` field as a short category label (e.g., "Storage", "API", "Deployment").

Do not batch multiple questions into one call. Ask one, wait for the answer, then proceed.

### 5. Re-rank after each answer

Each answer may resolve multiple ambiguities at once or surface new ones. After receiving an
answer:

- Remove ambiguities that are now resolved.
- Add any new ambiguities the answer created.
- Re-rank the remaining list.
- Ask the next highest-impact question.

### 6. Stop and summarize

Stop interviewing when one of these conditions is met:

- No remaining ambiguity would change the architecture (everything left is priority 6+).
- The user signals they want to move on.
- All ambiguities are resolved.

Produce a compact **decision log** — a numbered list of the questions asked and the answers
given. Format each entry as:

```
1. **[Category]** Question asked → Answer chosen
```

This log becomes the shared context for implementation.

## Anti-patterns

- **Asking about style or formatting preferences.** These do not change architecture.
  Follow existing codebase conventions instead.
- **Asking questions the code already answers.** Read the codebase first. If a pattern is
  established, follow it — do not ask whether to follow it.
- **Asking multiple questions at once.** Each question deserves its own turn so the answer
  can inform the next question.
- **Asking leading questions.** Present options neutrally. Do not frame one option as
  obviously correct — if it were obvious, it would not be ambiguous.
- **Asking too many questions.** Five to eight questions is a typical upper bound. If the
  list grows beyond that, the task may need to be split first.
- **Asking about things that can be changed later cheaply.** Focus on decisions that are
  expensive to reverse — system boundaries, data models, public APIs.
