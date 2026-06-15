---
name: systems-thinking
description: >-
  Apply systems-thinking abstractions (stocks, flows, feedback loops, delays, limiting
  factors, leverage points) to model a software, IT, or infrastructure system in order to
  find the real bottleneck and explain emergent/"surfacing" behavior. Use this skill
  whenever the user is reasoning about WHY a system behaves the way it does over time
  rather than just what one component does — e.g. performance debugging, latency or
  throughput problems, capacity planning, autoscaling that flaps, retry storms, cascading
  or metastable failures, queue buildup, "we added more hardware and it didn't help,"
  noisy-neighbor effects, SLO erosion, or any post-mortem asking "what structure produced
  this pattern?" Trigger it even when the user doesn't say "systems thinking" — if they're
  locating a moving bottleneck, understanding oscillation or feedback, or deciding where to
  intervene, this applies. The worked example is AI model inference serving, but the method
  generalizes to any system with accumulations and rates.
---

# Systems Thinking for Software & IT Systems

Distilled from Donella Meadows, *Thinking in Systems: A Primer* (2008). The purpose of
this skill is to give you a reusable vocabulary and procedure for **modeling an IT system
as stocks and flows connected by feedback loops**, so you can (1) locate the *limiting
factor* (the true bottleneck, which moves as you optimize) and (2) explain *surfacing
behavior* — why the system grows, oscillates, plateaus, or collapses over time.

The single most important idea: **structure is the source of behavior.** A spike in p99
latency is an *event*; latency creeping up all week is a *behavior*; the queue + delayed
autoscaler + retry loop that produces both is the *structure*. Fixes that target events
(restart the box) don't last. Fixes that target structure do.

## The Iceberg: events → behavior → structure

Always push the analysis down these three levels. Most debugging stops at the top, which
has almost no predictive or explanatory value.

| Level | In an IT system | What it tells you |
|-------|-----------------|-------------------|
| **Events** (tip of iceberg) | A log line, an alert, an OOM kill, a single 5xx | What happened, once. Hooks attention; weak predictive value. |
| **Behavior** (over time) | Latency trend, throughput plateau, periodic oscillation, error-rate ramp | The *pattern*. Long-term behavior is a clue to the underlying structure. |
| **Structure** (the why) | The stocks, flows, and feedback loops that *generate* the behavior | The leverage. Change structure → change behavior permanently. |

When you encounter a problem, the first move is **look for the time graph**, not the single
event. The shape of the curve over time tells you which structure is at work (see
`references/named-concepts.md` → "Reading behavior shapes").

## Core abstractions (the vocabulary)

You'll model every system out of these primitives. Brief definitions here; full glossary +
principles in `references/abstractions.md`.

- **Stock** — an accumulation that builds up over time and that you can measure at a single
  instant. The *memory* of the system's history. In inference: queue depth, KV-cache
  occupancy, in-flight batch, VRAM used, warm replicas. Stocks change *slowly* and act as
  buffers/delays/shock absorbers, which is exactly why systems have momentum and lag.
- **Flow** — a *rate*: material/information entering or leaving a stock per unit time.
  Inflows and outflows. In inference: request arrival rate (in), completion/token
  throughput (out), KV eviction rate, replica spin-up rate.
- **Feedback loop** — a closed chain: stock level → a decision/rule/physical law → a flow
  → back to the same stock. Two kinds:
  - **Balancing (negative)** loop: goal-seeking, stabilizing. Source of stability *and* of
    resistance to change. E.g. autoscaler watches queue depth and adds replicas;
    backpressure / admission control sheds load to hold latency.
  - **Reinforcing (positive)** loop: self-amplifying — exponential growth or runaway
    collapse. Vicious/virtuous cycles. E.g. timeouts → retries → more load → more timeouts
    (a retry storm / metastable failure).
- **Delay** — lag between a change and its effect. *Delays in balancing loops cause
  oscillation.* In inference: cold-start (loading weights), autoscaler reaction lag, metric
  scrape interval, batch-formation window. Changing a delay's length can change behavior
  more than any parameter tweak.
- **Limiting factor** — at any given moment, *one* input is the bottleneck; adding more of
  any other input does nothing. Based on **Liebig's Law of the Minimum** (see below). The
  limit *shifts* as the system grows or as you optimize — this is **shifting dominance**.
- **Nonlinearity** — cause and effect are not proportional. Latency vs. utilization is the
  canonical example: nearly flat, then a sharp knee, then it explodes as utilization → 1.
- **Resilience / self-organization / hierarchy** — ability to recover from perturbation;
  to restructure/learn; subsystems nested into larger systems. Managing only for
  throughput while ignoring resilience is a classic mistake.

## Two named concepts you will reach for constantly

1. **Liebig's Law of the Minimum** (the limiting factor). Justus von Liebig: it doesn't
   matter how much nitrogen a crop has if what's short is phosphorus; adding phosphorus is
   useless if potassium is the limit. **At any given time, the input most important to a
   system is the one that is most limiting.** This is *the* bottleneck principle. In
   inference, a request is compute-bound *or* memory-bandwidth-bound *or*
   KV-cache-capacity-bound *or* network/interconnect-bound *or* CPU(tokenize/sample)-bound
   at any moment — and pouring on the non-limiting resource buys nothing.

2. **Shifting limits / layers of limits.** Every growing entity is "surrounded by layers of
   limits," and *growth itself changes what is limiting.* Knock down one bottleneck and the
   next one surfaces. "Insight comes not only from recognizing which factor is limiting, but
   from seeing that growth itself depletes or enhances limits and therefore changes what is
   limiting." This is why "we added more GPUs and it didn't get faster" happens — the limit
   had already moved.

More named concepts (bounded rationality, suboptimization, dynamic equilibrium, the
tragedy of the commons, etc.) are in `references/named-concepts.md`.

## The method: how to model an IT system

Work through these steps. **Write the intermediate model down as a Mermaid diagram** (see
"Drawing the model" below) — externalizing the structure is most of the value, and Mermaid
renders inline in markdown so the reader sees the boxes-and-arrows directly instead of a
prose description.

1. **Set the boundary and purpose.** "There are no separate systems; the world is a
   continuum." Where you draw the boundary depends on the question. State what you're trying
   to explain (the behavior) before modeling.
2. **Get the time graph first.** Pull the behavior-over-time data for the symptom. Is it
   growth, decline, oscillation, a plateau, a sudden knee? The shape names the suspect
   structure.
3. **Inventory the stocks.** What accumulates? (Queues, caches, in-flight work, memory,
   connections, warm capacity.) Stocks are where momentum and delay live.
4. **Inventory the flows in and out of each stock.** Rates, not levels. Remember: a stock
   rises whenever inflow > outflow — and you can lower a stock by *reducing outflow* (e.g.
   shedding load) just as well as by raising inflow.
5. **Find the feedback loops.** For each stock, what reads its level and changes a flow?
   Label each loop balancing or reinforcing. Reinforcing loops explain blowups and
   collapses; balancing loops explain stability and oscillation.
6. **Mark the delays.** Where is there lag between a change and its effect? A delay inside a
   balancing loop is the usual cause of oscillation/flapping.
7. **Find the limiting factor — then ask what it shifts to.** Which single resource is
   saturated *now*? If you relieved it, what becomes limiting next? Sketch the *sequence* of
   limits, not just the current one (Liebig + shifting dominance).
8. **Check for system traps.** Match the behavior against the archetypes in
   `references/system-traps.md` (retry-storm escalation, shifting the burden to
   overprovisioning, seeking the wrong goal like raw GPU%, drift to low performance / SLO
   erosion, tragedy of the commons on shared clusters, rule-beating on SLOs).
9. **Choose a leverage point.** Decide *where* to intervene using the 12 leverage points in
   `references/leverage-points.md`. Resist the reflex to tune numbers (lowest leverage);
   higher leverage lives in delays, loop strength, information flows, rules, goals, and
   paradigms. Watch the counterintuitive trap: high-leverage points are easy to push in the
   **wrong** direction.

## Drawing the model with Mermaid

Represent the model as a Mermaid diagram in markdown so it renders inline and is far easier
to read than prose. Mermaid has no native stock-and-flow notation, so use these conventions:

- **Stocks** → rectangles `["Queue depth"]`. Optionally tag with `(stock)`.
- **Sources / sinks** (Meadows' "clouds", the parts outside the boundary) → circles `(( ))`.
- **Flows** → labeled arrows naming the *rate*: `-->|arrival rate|`. Material/physical flows
  use solid arrows `-->`; information/signal links use dotted arrows `-.->`.
- **Polarity** on a feedback link → put `+` (same direction) or `-` (opposite direction) in
  the edge label, e.g. `-->|+|` / `-->|-|`.
- **Delays** → mark the edge, e.g. `-->|+ (delay)|` or a thick arrow `==>`.
- **Name each loop** with a `%%` comment or a caption: `R` = reinforcing, `B` = balancing.

Two diagram types, used together:

**1. Stock-and-flow diagram** — the physical plumbing (what accumulates, what flows):

```mermaid
flowchart LR
    src(( )) -->|arrival rate| Q["Queue depth (stock)"]
    Q -->|scheduling rate| B["In-flight batch (stock)"]
    B -->|completion rate| sink(( ))
    B -.->|allocates| KV["KV-cache occupancy (stock)"]
    KV -.->|eviction / free| sink2(( ))
```

**2. Causal-loop diagram (CLD)** — the feedback structure (what drives the behavior). Label
polarities and name the loop:

```mermaid
flowchart TD
    Lat["p99 latency"] -->|+| TO["client timeouts"]
    TO -->|+| Retry["retry rate"]
    Retry -->|+| Arr["arrival rate"]
    Arr -->|+| Q["queue depth"]
    Q -->|+| Lat
    %% R: retry-storm reinforcing loop (every + -> runaway growth)
```

A balancing loop reads the same way but contains an odd number of `-` links and seeks a
goal; if it also contains a delay it will oscillate:

```mermaid
flowchart TD
    Q["queue depth"] -->|+| Add["replicas added"]
    Add ==>|+ (cold-start delay)| Thru["scheduling throughput"]
    Thru -->|-| Q
    %% B: autoscaler balancing loop; delay on Add->Thru -> flapping
```

Rule of thumb: draw the **stock-and-flow** diagram during steps 3–4, then overlay the
**causal-loop** diagram during steps 5–6. Keep separate CLDs for each loop you find rather
than one tangled "spaghetti-and-meatball" diagram.

## Worked example

A full end-to-end model of **AI model inference serving** as a system — stocks, flows,
loops, the shifting compute→memory-bandwidth→KV-cache→network limit, the metastable retry
failure, and where to intervene — is in `references/ai-inference-example.md`. Read it for a
concrete template you can adapt to any other IT system (databases, message queues, CI
pipelines, CDN, microservice meshes).

## Reference files

Read these as needed; don't load them all upfront.

- `references/abstractions.md` — full glossary and the summary of systems principles.
- `references/named-concepts.md` — Liebig's law, shifting limits, bounded rationality,
  suboptimization, dynamic equilibrium, reading behavior shapes, and other named ideas.
- `references/system-traps.md` — the eight system archetypes ("traps") with the escape
  ("the way out"), each mapped to an IT failure mode.
- `references/leverage-points.md` — the 12 places to intervene, in increasing order of
  effectiveness, mapped to inference/IT interventions.
- `references/ai-inference-example.md` — the full worked model of AI inference serving.

## Principles to keep in mind while modeling

- A system is more than the sum of its parts; the least obvious part (its *purpose/goal*)
  is often the most crucial determinant of behavior.
- Systems with similar feedback structure produce similar behavior — a retry storm in a web
  tier and a thundering-herd cache stampede are the *same* structure.
- The information a feedback loop delivers can only affect *future* behavior; it can't
  correct the action that already drove the current state. Design for the delay.
- Beware **bounded rationality**: a decision that's locally sensible for one
  service/team/actor can be wrong for the whole system. Most "dumb" system behavior is
  rational actors inside a bad structure.
- Don't confuse **effort with result** (seeking the wrong goal). High GPU utilization is
  effort; useful tokens delivered within SLO (goodput) is result.
