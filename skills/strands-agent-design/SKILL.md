---
name: strands-agent-design
description: Guidelines for designing and building agents with the Strands Agents SDK. Use when creating, reviewing, or refactoring a Strands agent, tool, sub-agent, graph, or prompt. Covers versioned Jinja prompts, Pydantic structured output, state, deterministic graph routing, sub-agents and handoffs, agent construction, testing. Trigger phrases include "build a strands agent", "add a sub-agent", "strands graph", "agent prompt", "structured output", "/strands-agent-design".
---

# Strands Agent Design

Use this skill when you create, extend, review, or audit an agent built on the
Strands Agents SDK. It pairs with the `python-architecture` skill. That skill
owns layout, dependency injection, and package structure. This skill owns what
is specific to agents.

**Evidence base.** The guidelines come from the agents in our own repos
(`fao`, `DHS-CBP-Unissant`, `metadata-harmonization`, `uhg-claims`,
`Speech-To-Speech-Exploration`, `HS-One`, `QuickGen-LLM-Eval`,
`arcyber-genaiic`). Not every repo is good. Each guideline names the repo that
shows the pattern done well and the repos that show the failure.

**API caveat.** Strands changes quickly. Our repos pin `1.61.1` in some places
and `>=1.29.0` in others. The code samples in this skill were checked against
Strands `1.70.0`. Before you copy a sample, check the names and signatures
against the version pinned in the project. Pin one version per repo.

**Status of each guideline.** Guidelines 2, 3, and 6 are proven in our code.
Guidelines 4, 5 and 7 are proven in one or two repos only. Where a pattern is
not used by any of our repos, the text says "untested here". The API exists in
Strands 1.70.0, but no repo of ours has run it.

---

## How to use this skill

1. Read the agent code you are working on.
2. Walk each guideline and compare it to the current state.
3. For an `implement` task, follow the guidelines. For a `review` or `explore`
   task, report each gap and stop.
4. Use the checklist at the end as the gap report format.

---

## Guideline 1 — Choose the smallest control structure

Pick the least powerful structure that solves the problem. Move up only when
the lower level fails.

| Need | Use | Seen in |
|------|-----|---------|
| One task, one model call, typed result | A single `Agent` call with a structured output model | arcyber, QuickGen, S2S |
| The model must pick among actions | A single `Agent` with tools | DHS-CBP search agent, HS-One |
| A specialist task inside a larger one | A sub-agent exposed as a tool (Guideline 6) | Tellus `delegate_research`, DHS-CBP |
| The steps are known and must run in a fixed order or branch on data | A graph (Guideline 5) | metadata-harmonization, uhg-claims |
| Peers must take over the conversation from each other | Swarm and handoffs. Untested here. | none |

### Rules

- If you can write the steps as ordinary Python, write them as Python. Call the
  model only at the steps that need judgment.
- Do not put routing rules in a prompt when a deterministic rule exists.
  HS-One routes with prose in the system prompt ("anteriors go to imaging,
  NEVER navigate"). The model can ignore that. Put such a rule in code.
- "LLM proposes, code verifies." Every model output that feeds a decision gets
  a deterministic check after it (Guideline 3).

---

## Guideline 2 — Prompts are versioned files rendered with Jinja

A prompt is a reviewable asset. It lives in a file, has a version, and is
rendered by one shared loader.

### What good looks like

Layout (from the DHS-CBP version directories plus the Tellus Jinja loader):

Prompts live inside the package that owns the agent, at
`packages/<name>/src/<name>/prompts/`. They ship with the code, so the
version in a trace always matches the code that rendered it. Declare the
directory as package data in `pyproject.toml` so it is installed.

```
packages/<name>/src/<name>/prompts/   # default location, inside the package
  entity_extraction/               # one directory per task
    v1/
      system.md.j2
      user.md.j2
      schema.json                  # optional
    v2/
      system.md.j2
      user.md.j2
  _partials/                       # shared fragments, included with {% include %}
    safety_rules.md.j2
```

Loader, as a class with injected configuration:

```python
class PromptConfig(BaseModel):
    root: Path
    name: str
    version: str                   # "v2", never "latest"


class PromptManager:
    def __init__(self, config: PromptConfig) -> None:
        self._dir = config.root / config.name / config.version
        self._env = Environment(
            loader=FileSystemLoader([self._dir, config.root / "_partials"]),
            undefined=StrictUndefined,   # a missing variable raises
            autoescape=False,            # prompts are plain text, not HTML
            trim_blocks=True,
            lstrip_blocks=True,
        )

    @property
    def version(self) -> str:
        return self._dir.name

    def render(self, template: str, **variables: object) -> str:
        return self._env.get_template(template).render(**variables)
```

Usage:

```python
prompts = PromptManager(PromptConfig(root=Path(__file__).parent / "prompts", name="entity_extraction", version="v2"))
system = prompts.render("system.md.j2", current_date=today, taxonomy=taxonomy)
agent = Agent(model=model, system_prompt=system, trace_attributes={"prompt_version": prompts.version})
```

### Dynamic values come from code

A value that can change, or that more than one place uses, does not go in the
prompt text. Examples are class labels, a taxonomy, thresholds, limits, product
names, and supported languages. Define it once in code, and render it with
Jinja.

- Use a `StrEnum` when the set is fixed at release.
- Use a Pydantic `BaseModel` when an entry has more than a name, such as a class
  and its description. This also applies to a fixed set.
- Use a catalog class to hold those entries. Inject them from code,
  configuration, or a database.

```python
class Label(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)


class LabelCatalog:
    def __init__(self, labels: Sequence[Label]) -> None:
        self.labels = tuple(labels)

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(label.name for label in self.labels)

    def output_model(self) -> type[BaseModel]:
        return create_model("Classification", label=(Literal[self.names], ...))
```

The template loops over the catalog:

```
Put the ticket in one of these classes:
{% for label in labels %}
- {{ label.name }}: {{ label.description }}
{% endfor %}
```

One object feeds the prompt and the output model:

```python
system = prompts.render("system.md.j2", labels=catalog.labels)
result = agent(ticket, structured_output_model=catalog.output_model())
```

To add a class, change the catalog only. The prompt and the validation then
change together.

### Rules

- One directory per task, one subdirectory per version. Never edit a released
  version in place when the change alters behavior. Add `v3`.
- The version comes from configuration, not from a constant in the agent code.
  This lets an eval run `v2` and `v3` side by side.
- Record the prompt name and version in `trace_attributes` and in every eval
  result. Without that, you cannot say which prompt produced a result.
- Use Jinja only. Do not mix `str.format`, f-strings, and Jinja. DHS-CBP
  switches between Jinja and `str.format` and gets different failure behavior.
  agrovoc-tagger uses `.format` on text with literal braces and must escape
  them.
- Use `StrictUndefined`. A missing variable must raise, not render empty.
- Set `autoescape=False`. Tellus sets `autoescape=True`, which HTML-escapes
  `<` and `&` in persona text, memories, and tags such as `<critical_rules>`.
- Build the Jinja `Environment` once. Tellus builds a new one on every request
  and its `TTLCache` never serves `.j2` files.
- Pass dynamic values at render time. Never evaluate `date.today()` or read the
  environment at import time. A warm Lambda keeps a stale date
  (`fao` `backend/agent/src/system_prompt.py`).
- Use `{% if flag %}` blocks for feature flags and optional context. Do not
  keep two copies of a prompt that differ by one section.
- Do not return a default prompt when a template is missing. Raise a typed
  error. Tellus returns "You are a helpful assistant." and hides the fault.
- Derive a new version by copying the directory, not by string replacement.
  agrovoc-tagger builds `v3` with `.replace()` on `v2` and raises when the
  base text changes.
- The eval runner and production use the same `PromptManager`. Tellus copied
  the loader into the eval runner and the two drifted (date format, a
  hard-coded flag).
- Keep a long inline prompt out of Python. first-street returns a 160-line
  f-string from a function.
- Do not type a list, a label, or a limit into a template when code also uses it.
  Pass it from the enum, the catalog, or the settings object.
- A change to these values changes behavior without a new prompt version. Record
  a catalog version or a hash of the values in `trace_attributes` and in eval
  results.

### Common violations

- A prompt chosen by an environment variable read at import time (HS-One).
- Prompt text duplicated between production and eval code.
- A class list typed into the prompt and typed again in the output model.
- Two prompt mechanisms in one repo (files, a dict, and inline constants).

---

## Guideline 3 — Structured output uses Pydantic models

Every model call that produces data for code returns a Pydantic model. Do not
parse JSON out of free text.

### What good looks like

Models live next to the code that owns the contract, or in the `shared`
package when two packages use them. Fields carry descriptions, because the
model reads them.

```python
class Fact(BaseModel):
    claim: str = Field(description="One checkable statement. No opinion.")
    source_ids: list[str] = Field(description="IDs copied from tool results only.")


class ResearchResult(BaseModel):
    facts: list[Fact]
    gaps: list[str] = Field(default_factory=list)
```

Call:

```python
result = agent(prompt, structured_output_model=ResearchResult)
research = result.structured_output          # a ResearchResult
```

Validators that correct the model. The error text is an instruction, because
Strands feeds the validation error back to the model for a retry
(agrovoc-tagger):

```python
def build_output_model(candidates: tuple[str, ...]) -> type[BaseModel]:
    CodeType = Literal[candidates]           # the model can only choose a listed code

    class Pick(BaseModel):
        code: CodeType
        label: str

        @model_validator(mode="after")
        def label_matches_code(self) -> "Pick":
            if LABELS[self.code] != self.label:
                raise ValueError(
                    f"The label of {self.code} is '{LABELS[self.code]}'. "
                    "Copy the code and its label from the same line."
                )
            return self

    return Pick
```

Then a deterministic verifier after the call (`keep_seen_ids` in Tellus drops
any ID that never appeared in the sub-agent's own tool results).

### Rules

- Use `structured_output_model=` on the call. Do not hand-write "return JSON"
  into the prompt and parse the reply. `chunk-enricher` does this and it
  diverges from every other repo.
- Constrain with types first: `Literal`, `Enum`, bounded numbers. Then add
  validators. Then add a deterministic verifier in code.
- Write validator error messages as instructions to the model.
- Put a `Field(description=...)` on every field the model fills.
- Define a **failure contract** and use it in every agent in the repo. Today
  the repos disagree: QuickGen raises, arcyber invents a benign label, S2S
  returns an empty string and logs. Use a typed result:

```python
@dataclass(frozen=True)
class AgentOutcome(Generic[T]):
    value: T | None
    error: str | None
    attempts: int
    usage: Usage
```

- Never fabricate a value when the call fails. arcyber returns a fabricated
  "benign" label on failure and the data looks valid.
- Never swallow exceptions in a batch loop without recording them. S2S hid a
  `MaxTokensReachedException` on 12 of 108 payloads.
- Retry with a **fresh agent** per attempt. An agent cannot run two calls at
  once and it keeps the failed history.
- Classify failures by exception type, not by message text. agrovoc-tagger
  matches strings such as `"ValidationException" in error`. That breaks when
  the SDK changes its text. Do not retry quota or credential errors.
- Add a hint to a retry that says what failed. A blind retry with the same
  prompt (`describer.py`) rarely helps.
- Bound every loop with `limits={"turns": N}` on the call. `limits` also
  accepts `total_tokens`, `output_tokens`, and `structured_output_attempts`.
  State the limit in code, not only in the prompt (`MAX_SEARCHES` in Tellus is
  a sentence in the prompt and nothing enforces it).
- Handle `StrandsStructuredOutputException` (`strands.types.exceptions
  .StructuredOutputException`) and `MaxTokensReachedException` by type. A
  limit can also end the call with a stop reason such as `limit_turns` and no
  `structured_output`, so test `isinstance(result.structured_output, Model)`.
- Sum token usage across all attempts and return it.
- Narrow the type with `isinstance(out, Model)`. Do not scatter
  `# type: ignore[assignment]`.

### Common violations

- The same model class copied into the eval runner (Tellus `ResearchResult`).
- A model class defined inline in a script (`SyntheticBatch`).
- Structured output and tools mixed with no plan for what happens when the
  tool budget ends. `describer.py` handles this by calling a fresh agent with
  no tools. Copy that approach.

---

## Guideline 4 — State has three scopes and a typed accessor

State has three homes. Use the narrowest one that works. Do not invent a
fourth.

| Scope | Where it lives | Holds | Example |
|-------|----------------|-------|---------|
| Request or graph | `invocation_state` | One typed object for the current run | metadata-harmonization `ProcessorState` |
| Agent | `agent.state` | Small JSON-serializable values the agent and its tools share | DHS-CBP image context, sub-agent settings |
| Tool construction | Closure or constructor argument | Clients, sinks, budgets, connections | S2S `CaptureSink`, `describer.build_tools` |

### What good looks like

A typed accessor over the state keys, so no string literal repeats:

```python
class SearchState:
    """Typed view over agent.state. The only code that knows the key names."""
    _RESULTS = "search_results"
    _IMAGE = "image_context"

    def __init__(self, agent: Agent) -> None:
        self._state = agent.state

    def store_results(self, rows: list[dict]) -> None:
        self._state.set(self._RESULTS, rows)

    def take_results(self) -> list[dict]:
        rows = self._state.get(self._RESULTS) or []
        self._state.delete(self._RESULTS)         # read and clear
        return rows
```

A tool that writes a large result to state and returns a short summary
(DHS-CBP `search_executor`). The model never has to copy the full records back
out, so it cannot corrupt them:

```python
@tool(context=True, typed_input=True)      # typed_input delivers a SearchFilters instance
def run_search(filters: SearchFilters, tool_context: ToolContext) -> str:
    rows = backend.search(filters)
    SearchState(tool_context.agent).store_results(rows)
    return f"Found {len(rows)} results. They are stored. Write a one-line summary."
```

A closure for tools that need a client or a budget:

```python
def build_tools(sink: CaptureSink, budget: ReadBudget) -> list[AgentTool]:
    @tool
    def read_page(page: int) -> str:
        if not budget.take():
            return "The read budget is spent. Describe the item now."
        return sink.capture(load_page(page))
    return [read_page]
```

### Rules

- Put values in `agent.state` only if they are JSON-serializable. Put
  clients, connections, and open handles in a closure.
- Keep configuration and temporary results apart. DHS-CBP stores both in the
  same `agent.state` namespace. Use a prefix or two accessors.
- Wrap every state key in one accessor class. Do not repeat key strings in
  tools and handlers.
- Pass the typed object through the graph with `invocation_state`
  (metadata-harmonization). Give each branch its own fields. A shared
  `current_stage` field cannot describe two parallel branches.
- Do not use module-level globals for state. `prompt_optimizer/tools.py`,
  `optimize_pipeline.py`, and the Tellus eval runner use `global` counters.
  They break under concurrency.
- Do not build a `contextvars` grab-bag. Tellus has a class named `ToolContext`
  (it clashes with the Strands name) that gathers unrelated fields such as
  `delegate_research_calls` and `processor_results`. If you need per-turn
  counters, put them in a small class with one purpose and inject it.
- Key tool results by a stable ID (`toolUseId`). Do not key by tool name.
  Parallel calls to the same tool collide.
- Do not read private SDK attributes with `getattr` (`_loop`,
  `_event_queue`). `tool_context.tool_use["toolUseId"]`, `.agent`, and
  `.invocation_state` are public. Tellus wrongly treats `tool_use` as private.
  If the SDK lacks a public hook, wrap the private access in one adapter class
  and document the SDK version.

### Conversation history

- Build a **fresh agent for each independent item**. Strands keeps
  `agent.messages`. arcyber classifies every record with one agent, so each
  label sees all earlier records. QuickGen reuses one judge per thread and the
  history grows. S2S builds a fresh agent per record and is correct.
- For a real conversation, use a session manager (`strands.session` offers
  `SessionManager`, `RepositorySessionManager`) and a conversation manager.
  `fpmis-knowledge-agent` builds a fresh agent each turn with
  `AgentCoreMemorySessionManager` (from the AgentCore package, not the core
  SDK) and `SlidingWindowConversationManager(window_size=40)`, and
  builds it in `asyncio.to_thread` because construction blocks on a memory
  read. This is the model to copy.
- A sliding window drops context with no summary. Decide that on purpose.
- Long-term memory is not agent state. Recall it before the call and render it
  into the prompt (Tellus). Write it after the call.

---

## Guideline 5 — Use a graph when routing must be deterministic

Use a graph when the steps are known, when order matters for correctness or
audit, or when a branch depends on data and not on model judgment.

### What good looks like

metadata-harmonization builds a Strands `GraphBuilder` with fixed stages and a
configuration-selected branch. uhg-claims runs a workflow spec through its own
runner, and each node can call the model for one bounded step
(`llm_reason`). The pattern is: **code owns the control flow, the model owns
single steps.**

```python
from strands.multiagent import GraphBuilder
from strands.multiagent.graph import GraphState


def needs_validation(graph_state: GraphState, *, invocation_state: dict[str, object]) -> bool:
    state = invocation_state["state"]
    if not isinstance(state, ProcessorState):
        raise TypeError("Expected ProcessorState")
    return state.needs_validation


# Each node is an Agent (or another multi-agent) built with its own
# structured_output_model, for example structured_output_model=ValidationResult.
builder = GraphBuilder()
builder.add_node(align_agent, "align")
builder.add_node(resolve_agent, "resolve")
builder.add_node(validate_agent, "validate")
builder.add_edge("align", "resolve")
builder.add_edge("resolve", "validate", condition=needs_validation)
builder.set_entry_point("align")
builder.set_max_node_executions(max_executions=10)   # hard cap
builder.set_execution_timeout(timeout=60.0)          # seconds, whole graph
builder.set_node_timeout(timeout=30.0)               # seconds, per node
graph = builder.build()

result = graph(task, invocation_state={"state": ProcessorState(...)})
```

### Rules

- One node has one job and one output model. Return a Pydantic model from each
  node (Guideline 3).
- Write conditions as small named functions over the typed state. Test them
  without a model.
- Do the cheap deterministic work in plain Python nodes or before the graph.
  Fetch context in code and render it into the prompt. In Tellus the prefetch
  step exists only in the eval branch, so eval and production differ. Put such
  a step in the one shared path.
- Validate the graph when you build it. In metadata-harmonization an enabled
  name that is not in `node_map` silently gets no node. Raise on an unknown
  name.
- Make the model path and the code path both visible in the graph. Do not hide
  a branch inside a node body.
- Set `set_max_node_executions`, `set_execution_timeout`, and
  `set_node_timeout`. A graph with a cycle needs a hard cap.
- A condition receives `GraphState` first and may take `invocation_state` as a
  keyword. Pass the typed application state through `invocation_state`.
- A custom runner is acceptable when the workflow is data (a spec file) and
  non-engineers edit it. uhg-claims does this. Then keep one registry of
  component types and test each component alone.
- Human escalation is a node, not a prompt instruction (`human_escalate` in
  uhg-claims).
- Keep the graph definition in one module that the eval and the production
  code both import.

### Common violations

- Routing by prompt text with no code fallback (HS-One "Routing:" section).
- Graph construction code that differs between production and eval.

---

## Guideline 6 — Sub-agents are tools with a strict contract

The default way to use a specialist is **an agent exposed as a tool**. The
parent keeps control. The child does one task and returns a typed result.

### What good looks like

Tellus `delegate_research` is the best example. Its properties are the
contract:

```python
@tool(context=True)
async def delegate_research(task: str, tool_context: ToolContext, known: str | None = None) -> str:
    try:
        sub_agent = agent_factory(parent=tool_context.agent)   # injected; see rules below
        result = await asyncio.wait_for(
            sub_agent.invoke_async(
                build_prompt(task, known),
                structured_output_model=ResearchResult,
                invocation_context=tool_context.invocation_context,   # joins request usage and limits
                limits={"turns": MAX_TURNS},
            ),
            timeout=TIMEOUT_SECONDS,
        )
        research = result.structured_output
        if not isinstance(research, ResearchResult):
            return "The research returned no usable result. Research this task yourself."
        return verify(research, sub_agent.messages).model_dump_json()
    except TimeoutError:
        return "The research timed out. Research this task yourself."
    except Exception:
        logger.exception("The research sub-agent failed")
        return "The research failed. Research this task yourself."
```

The factory builds the child:

```python
def make_research_agent(parent: Agent) -> Agent:
    return Agent(
        name="research_sub_agent",
        model=parent.model,                       # same model, same guardrail
        tools=research_tools(),                   # does NOT include delegate_research
        system_prompt=prompts.render("system.md.j2", ...),
        callback_handler=None,
        trace_attributes={**parent.trace_attributes, "sub_agent": "research"},
    )
```

### Rules

- **Fresh agent for every call.** Parallel calls then do not share history.
- **No recursion.** The child's tool list excludes the delegating tool.
- **Named agent and joined trace.** Give the child a name and extend the
  parent's `trace_attributes`.
- **Reuse the parent's model** or build the child from the same model factory.
  This keeps guardrails and model settings. The Tellus eval copy builds its own
  model and drifts.
- **Timeout and per-turn cap**, both in code.
- **Failure returns an instruction.** On every failure, return a string that
  tells the parent what to do next. Never let an exception escape the tool.
- **Roll up usage.** Forward `tool_context.invocation_context` to the child so
  request usage and limits are shared. Tellus rolls usage up by hand in a
  `finally` block because it does not do this. Read totals from
  `result.metrics.accumulated_usage`.
- **Verify before return.** Run the deterministic verifier on the child's
  output.
- **Pass narrow inputs.** Pass strings or small models in. Do not pass the
  parent's whole history.
- **Keep the type across the boundary.** Tellus returns a JSON string and the
  parent re-parses it. Prefer returning the typed result when the SDK allows
  it, or return `model_dump_json()` and document the schema in the tool
  docstring.
- **Inject the child factory.** Tellus builds the child inside the tool body,
  so tests must patch `Agent`. Take an `agent_factory` argument and pass a fake
  in tests.
- **Use `Agent.as_tool()` first.** Strands 1.70.0 has
  `Agent(tools=[child.as_tool()])`. It accepts `name`, `description`,
  `preserve_context`, and `delegate`. It shares request usage and limits and
  wraps typed output as JSON. It has **no timeout argument** and no failure
  string contract. Hand-write the tool (the sample above) when you need a
  timeout, a per-turn cap, a verifier, or an instruction-style failure message.
  Untested here: no repo of ours calls `as_tool()` yet. Spike it before you
  rely on it.
- A child agent per concern: DHS-CBP builds a query-parser child with a
  structured output model. That is a good narrow child. It rebuilds the model
  on every call and gets its settings through a string key in the parent's
  state. Build the model once and inject it.

### Handoffs and Swarm (untested here)

No repo of ours uses `Swarm` or `handoff_to_agent`. Strands 1.70.0 provides
them: `Swarm(nodes=[a, b], entry_point=a)` installs a
`handoff_to_agent(agent_name, message, context=None)` tool on each node. Use
them only when peers must take over the conversation from each other and no
single orchestrator can hold the task. Handoff routing is the model's choice,
so it is not deterministic. If the route must be deterministic, use a graph
(Guideline 5). Before you adopt a swarm:

1. Write down why agents-as-tools or a graph is not enough.
2. Build a small spike and test it with a scripted fake model.
3. Add the pattern to this skill with an example from the spike.

---

## Guideline 7 — Build agents in one place

Construction is a concern. Keep it in a factory that the composition root
wires.

### Shared building blocks live in each repo's `shared` package

Two pieces recur in every agent repo and carry no domain logic. Put them in
that repo's `shared` package (see `python-architecture` Guideline 3). Do not
create a cross-repo "agent kit" package. Use the same names and layout in
every repo so a reader finds them in the same place.

| Piece | Module in `shared` | Holds |
|-------|--------------------|-------|
| Prompt manager | `shared/prompts.py` | `PromptConfig`, `PromptManager` (Guideline 2) |
| Model factory | `shared/models.py` | One function or class that builds `BedrockModel` from a typed config |

`shared` keeps its rule of depending only on `pydantic`, light utilities, and
the Strands SDK. The prompt directories stay inside the package that owns the
agent. Only the loader is shared.

The failure contract (`AgentOutcome`) and the retry logic stay with the
agent that uses them. They depend on what each agent returns, so a shared
version would not fit every repo. Copy the pattern from Guideline 3, not the
code.

### Rules

- **One model factory per repo.** The same `BedrockModel(...)` setup appears
  in six places in `fao` and in every other repo, each with different
  retries, timeouts, and sampling settings. The factory takes a typed
  config: model ID, region, retry mode, read timeout, temperature, guardrail.
- **Handle model differences in the factory.** Some models reject
  `temperature`. S2S and first-street handle this with ad hoc checks
  (`"opus-4-7" not in model`). Put that table in the factory.
- **Model IDs and regions come from configuration.** Do not hard-code them.
- **No clients or models at import time.** `JUDGE_MODEL = BedrockModel(...)`
  at module level makes import slow and tests hard.
- **No `callback_handler` surprises.** The default handler prints to stdout.
  Set `callback_handler=None` for programmatic agents.
- **Guardrails fail closed.** If the guardrail configuration is incomplete,
  raise. Tellus warns and builds an unguarded model.
- **No side effects in a factory.** Demo `build_agent` calls
  `setup_telemetry()`. Call telemetry setup once in the composition root, and
  make it idempotent.
- **No function-local imports in the construction path** to dodge a cycle.
  Fix the layering (see `python-architecture` Guideline 5).
- **One class per concern.** `fao` `agent.py` has about 1000 lines that mix
  construction, usage parsing, tool events, tracing, and streaming. Split
  them.
- **Single-phase initialization.** Do not set attributes to `None` and fill
  them later (Tellus `BaseTaskHandler`). Pass dependencies to `__init__`.
- **Do not register tools twice.** Tellus has a registry and a hand-written
  `get_tools()` list. Pick one source.
- **Pin one Strands version** across a repo and across Lambdas.

---

## Guideline 8 — Tools are small, typed, and async-safe

### Rules

- Type every argument. Use `Literal` or `Enum` for closed sets. Do not repeat
  the allowed values in the docstring as prose, because they drift from the
  type.
- Return a Pydantic model or a short string. HS-One returns Pydantic results.
- Write the docstring for the model. State when to use the tool and when not
  to.
- Use `async def` for a tool that calls async code. Do not wrap
  `asyncio.run` in a `ThreadPoolExecutor` (`find_document`, `search_agrovoc`,
  `update_report` do this).
- A tool does its work. Do not make a tool that does nothing and relies on the
  streaming layer to do the real work (`update_report`).
- Create clients in an adapter class and inject them. Do not keep a module
  global `boto3` client in a tool module (`search_knowledge_base.py`).
- Build per-request tools in a closure (Guideline 4). Filter the tool list by
  context, as `get_tools_for_context` does in HS-One.
- A budgeted tool answers in words when the budget ends. Say what the model
  must do next.
- Do not add a UI-only parameter such as `label` to every tool. It costs
  tokens on every call and couples the schema to the UI. Derive the label from
  the arguments.
- Share tool implementations between agents. HS-One re-implements `navigate`
  and `imaging` in a second agent. Pass the side-effect (an emitter) as a
  parameter instead.
- Connect an MCP client per request only if you also close it. Prefer one
  managed client.

---

## Guideline 9 — Observability and hooks

### Rules

- Use OpenTelemetry through the Strands telemetry setup. Do not hand-roll a
  tracer. HS-One writes JSON lines and first-street writes its own S3 trace.
- Call the setup once, idempotently, in the composition root
  (`demo_agent/telemetry.py` is the model).
- Put these in `trace_attributes` on every agent: prompt name and version,
  model ID, task name, request or session ID. Child agents extend the
  parent's.
- Use a hook for cross-cutting behavior such as audit logging and event
  translation. Implement `HookProvider.register_hooks(registry, **kwargs)`,
  call `registry.add_callback(EventType, callback)`, and register with
  `Agent(hooks=[provider])` or `agent.add_hook(provider)`. No repo of ours uses
  hooks. Tellus spreads this logic across a 700-line streaming wrapper. Treat
  the first hook you write as a spike and add the pattern to this skill.
- Set up telemetry with `StrandsTelemetry().setup_otlp_exporter()`. Call
  `Agent.cleanup()` to release MCP clients when an agent is done.
- Translate Strands events into your own event model in one adapter
  (`fpmis` `_events`). Do not leak SDK event shapes into the API layer.
- Use the Strands result API to read usage (`result.metrics.accumulated_usage`)
  and tool calls (`result.metrics.tool_metrics`). Do not walk
  `hasattr` and `isinstance` ladders over the result object. Read the whole
  message history, not only the last message, when you collect a trajectory
  (the Tellus eval wrapper reads only the final message).

---

## Guideline 10 — Test agents without a model

### Rules

- Test the Pydantic output models with no model. Assert the schema lists
  exactly the allowed values and that each validator rejects bad input
  (`test_strands_tagger.py`).
- Inject a scripted `FakeAgent` that returns canned results or raises. Name the
  tests by behavior ("a_label_that_belongs_to_another_code_is_rejected").
- Test retry classification, the failure contract, usage roll-up, the timeout
  path, the recursion guard, and the per-turn cap (Tellus
  `test_delegate_research.py`).
- Test prompt rendering: every template renders with `StrictUndefined` for
  each flag combination, and the output contains the required sections. Do not
  assert on wording.
- Test graph conditions and graph construction with no model.
- Evals use the **production** factory, loader, tool list, and graph. An eval
  that rebuilds any of them measures a different system.
- Put a stagger or rate limit in the eval harness configuration. Do not
  `sleep(random())` inside the agent task.
- Keep an eval dataset and a judge separate from the agent code. Create the
  judge model once, in a factory, not at import time.

---

## Audit checklist

Mark each item **PASS**, **PARTIAL**, **FAIL**, or **N/A**.

1. [ ] The control structure is the smallest that works (single call, tools,
       sub-agent, graph).
2. [ ] No routing rule that must hold lives only in a prompt.
3. [ ] Prompts are files, one directory per task, one subdirectory per
       version.
4. [ ] One Jinja loader renders every prompt, with `StrictUndefined` and
       `autoescape=False`.
5. [ ] The prompt version comes from configuration and appears in
       `trace_attributes` and in eval results.
6. [ ] No prompt value is computed at import time. No default prompt hides a
       missing template.
7. [ ] Changeable and shared values come from an enum, a catalog class, or settings.
       The same source builds the prompt and the output model.
8. [ ] Eval and production share one prompt loader.
9. [ ] Every model call that feeds code uses a Pydantic
       `structured_output_model`.
10. [ ] Output models use constrained types, field descriptions, and
       validators with instruction-style messages.
11. [ ] A deterministic verifier runs after each model output that drives a
        decision.
12. [ ] One failure contract is used everywhere. No fabricated values. No
        swallowed batch errors.
13. [ ] Retries use a fresh agent, classify by exception type, include a hint,
        and sum usage.
14. [ ] Every loop has a limit enforced in code.
15. [ ] State lives in `invocation_state`, `agent.state`, or a closure, and
        nowhere else.
16. [ ] State keys are wrapped in one typed accessor.
17. [ ] No module-level mutable globals and no contextvar grab-bag.
18. [ ] Independent items use a fresh agent. Conversations use a session
        manager and a conversation manager.
19. [ ] Fixed-order or data-dependent routing uses a graph with named
        condition functions.
20. [ ] Graph construction validates node names and sets execution limits.
21. [ ] Eval and production build the same graph.
22. [ ] Each sub-agent is a fresh, named agent with no recursion, a timeout, a
        per-turn cap, and usage roll-up.
23. [ ] Sub-agent failures return an instruction to the parent. No exception
        escapes the tool.
24. [ ] Sub-agent factories are injected, not built in the tool body.
25. [ ] One model factory builds every `BedrockModel`. No model, client, or
        telemetry is created at import time.
26. [ ] Guardrails fail closed.
27. [ ] One Strands version is pinned across the repo.
28. [ ] Tools are typed, async where needed, and registered from one source.
29. [ ] Telemetry is set up once, and `trace_attributes` carry the prompt
        version and model.
30. [ ] Agents are tested with a fake agent, schema tests, prompt render tests,
        and graph tests, all without a model.
31. [ ] No code reads private SDK attributes.

---

## Reference repos

| Repo | What to copy | What not to copy |
|------|--------------|------------------|
| `fao` agrovoc-tagger | `Literal` plus validators with corrective messages, error-classified retry with a fresh agent, `FakeAgent` tests, the versioned prompt dict idea | `.replace()` version derivation, string-matched error classes |
| `fao` Tellus | Jinja layout with partials and personas, `delegate_research` sub-agent contract, `keep_seen_ids` verifier | Cache-bypassing loader, `autoescape=True`, contextvar grab-bag, eval copies of production code |
| `fao` fpmis-knowledge-agent | Fresh agent per turn with session and conversation managers | No summarization on window drop |
| `fao` describer | Closure tools with a read budget | Blind retry |
| `DHS-CBP-Unissant` | Versioned prompt directories, `PromptManager`, `ToolContext` plus `agent.state` with read-and-clear, narrow child agents | Mixed Jinja and `str.format`, child model rebuilt per call, config passed by string key |
| `metadata-harmonization` | `GraphBuilder` with typed `invocation_state` | Shared `current_stage`, unknown names silently dropped |
| `uhg-claims` | Spec-driven runner with bounded `llm_reason` nodes, closure tools over `ClaimState` | Private string keys for the decision |
| `Speech-To-Speech-Exploration` | Fresh agent per record, `CaptureSink` closure tools, generator then verifier then recoverer | Silent per-record failure |
| `arcyber-genaiic` | Schema validators against a catalog | Single agent reused across records, fabricated fallback label |
| `HS-One` | Per-context tool filtering, grounding line in the context block | Import-time prompt loading, prompt-only routing, private SDK access |

---

## Open questions (not yet backed by our code)

- Swarm and `handoff_to_agent`. The API exists in 1.70.0. No repo uses it.
- `HookProvider` for audit and event translation. The API exists. No repo uses
  it.
- `Agent.as_tool()` against the hand-written sub-agent tool: does it meet the
  timeout, cap, and failure-string needs with a wrapper?
Add each one to this skill after a spike proves it.
