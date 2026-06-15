# Named Concepts

Named ideas worth invoking by name when modeling. Each is stated, sourced to the principle
behind it, then mapped to IT/inference.

## Liebig's Law of the Minimum (the limiting factor)

The concept of a limiting factor is based on **Justus von Liebig's "law of the minimum."**
Liebig observed of grain: it doesn't matter how much nitrogen is available if what's short
is phosphorus, and adding phosphorus does no good if the problem is low potassium.
Generalized: *bread won't rise without yeast no matter how much flour; a company can't run
without energy no matter how many customers, or without customers no matter how much
energy.*

> At any given time, the input that is most important to a system is the one that is most
> limiting.

**The trap:** the concept is "simple and widely misunderstood." People pour more of an
*abundant* factor onto a system and expect improvement. Rich countries transfer capital to
poor ones and wonder why growth doesn't follow — never considering capital wasn't the
limiting factor.

**IT/inference mapping:** at any instant an inference workload is bound by exactly one
resource — compute (FLOPs, prefill/large-batch), memory bandwidth (decode), KV-cache
capacity (long contexts/high concurrency), interconnect/network (tensor or pipeline
parallel), or host CPU (tokenization, sampling, scheduling). Adding GPUs to a
memory-bandwidth-bound decode does nothing. **Find the one saturated resource before
spending on any other.**

## Shifting limits / layers of limits

Every growing entity is "surrounded by layers of limits," and crucially, **growth itself
changes what is limiting.**

> Insight comes not only from recognizing which factor is limiting, but from seeing that
> growth itself depletes or enhances limits and therefore changes what is limiting.

Meadows' Forrester corporate-growth example: a young company hires great salespeople →
orders outrun the factory → *production capacity* is now limiting → expand plants → hire
fast, under-train → *labor skill* is now limiting → invest in training → quality improves,
orders pour in → the *order/record-keeping system* clogs. The limit keeps moving.

**IT/inference mapping:** this is exactly "we optimized X and the bottleneck moved to Y."
Fix compute → memory bandwidth limits → fix that → KV-cache capacity limits → fix that →
network/interconnect limits → fix that → host-side scheduling limits. **Model the
*sequence* of limits, not a single one.** "Whenever one factor ceases to be limiting,
growth occurs, and the growth changes the relative scarcity of factors until another
becomes limiting."

## The Iceberg: events, behavior, structure

Three levels of seeing a system:
- **Events** — moment-by-moment outputs ("the black box of the system"). Spectacular, hook
  emotion, but have "almost no predictive or explanatory value." Event-event analysis
  ("latency spiked because a node died") gives no power to predict or change the system.
- **Behavior over time** — the system's performance: growth, stagnation, decline,
  oscillation, randomness, evolution. Long-term behavior is a clue to underlying structure.
- **Structure** — the interlocking stocks, flows, and feedback loops. Structure determines
  what behaviors are *latent* in the system.

A systems thinker constantly moves between **structure (stock/flow/feedback diagrams)** and
**behavior (time graphs)**. The Slinky: the hand releasing it is the *event*, the
oscillation is the *behavior*, the helical coil is the *structure* that made oscillation
possible.

## Reading behavior shapes (behavior → suspect structure)

Use the shape of the time graph to guess the structure before you dig:

| Behavior shape over time | Likely structure |
|--------------------------|------------------|
| Exponential growth | A dominant **reinforcing loop** (retry amplification, cache stampede). |
| Approach to a plateau / S-curve | A reinforcing loop running into a **balancing loop** / a limit. |
| Decline toward a goal, then steady | A **balancing loop** seeking its goal. |
| Oscillation / flapping | A **balancing loop with a delay** (autoscaler reaction lag, slow metrics). |
| Sudden knee then explosion | **Nonlinearity** — utilization approaching 1 (queueing). |
| Slow erosion of a target | **Drift to low performance** (eroding-goals reinforcing loop). |
| Runaway collapse | A **reinforcing loop in the destructive direction** (metastable failure). |

## Bounded rationality

> The logic that leads to decisions or actions that make sense within one part of a system
> but are not reasonable within a broader context.

Actors do the locally rational thing with the information and incentives they have. Most
"irrational" system behavior is rational actors trapped in a bad structure. **IT mapping:**
each client retrying aggressively is individually sensible; collectively it's a retry storm.
Each tenant maximizing its cache use is sensible; collectively it's a tragedy of the
commons. Fix the structure/incentives, not the actors.

## Suboptimization

A subsystem's goals dominating at the expense of the whole. **IT mapping:** a team
optimizing its own service's latency by aggressive retries or by hoarding shared GPU
capacity, degrading global goodput. Optimizing one microservice in isolation can pessimize
the mesh.

## Dynamic equilibrium & stocks as buffers

A stock holds steady only when total inflow equals total outflow. Stocks change slowly and
act as **delays, buffers, shock absorbers, ballast, momentum.** You can adjust flows (the
faucet/drain) abruptly, but the stock level changes only gradually — "a stock takes time to
change because flows take time to flow." This momentum is both a hazard (you can't drain a
full queue instantly) and a stabilizer (a buffer absorbs bursts; warm capacity smooths cold
starts).

Corollary that people miss: **you can raise a stock by lowering its outflow**, not only by
raising inflow. To grow available headroom you can cut waste/eviction, not only add
hardware — "more than one way to fill a bathtub."

## Constraints worth remembering

- Nothing grows forever in a finite environment: every exponential needs a balancing loop
  somewhere, or it ends in collapse.
- Stock-limited vs flow-limited: a fixed pool (a connection limit, total VRAM) is
  stock-limited; a regenerating capacity (tokens/sec, recharge of a rate budget) is
  flow-limited. Manage them differently.
- A quantity growing exponentially toward a limit reaches it surprisingly fast — capacity
  that "looks fine" can saturate in one more doubling.
