# Worked Example: AI Model Inference Serving as a System

A complete walk-through applying the method in `SKILL.md` to an LLM inference serving stack.
Use it as a template — the same nine steps work for a database, a message queue, a CI farm,
a CDN, or a microservice mesh.

The system: incoming requests → a scheduler that forms batches → GPU workers that do
*prefill* (process the prompt) then *decode* (generate tokens one step at a time) using a
**KV cache** in VRAM → responses out. An autoscaler adds/removes replicas. Clients retry on
timeout.

---

## Step 1 — Boundary & purpose

We want to explain a recurring **behavior**: under a traffic ramp, p99 latency is flat, then
hits a knee and explodes, the queue grows without bound, error rate climbs, and adding
replicas "doesn't help fast enough." Boundary: from the client retry logic down to GPU
memory; we treat the network fabric and the model weights as given.

## Step 2 — Time graph first

Pull the curves: arrival rate (ramping), queue depth (flat then exponential), p99 latency
(flat → knee → explosion), GPU memory (rising to a ceiling), goodput (rising then
*collapsing*), retry rate (spiking after latency crosses the client timeout). The
shapes already suggest: a **nonlinear knee** (queueing near saturation) plus a **reinforcing
collapse loop** (retries) plus a **delayed balancing loop** (autoscaler lag).

## Step 3 — Stocks (what accumulates)

| Stock | What it is | Why it matters |
|-------|-----------|----------------|
| **Request queue depth** | Pending requests not yet scheduled | Buffer that absorbs bursts; its growth *is* the early-warning signal. |
| **In-flight batch / active sequences** | Requests currently decoding | Concurrency level; bounded by memory. |
| **KV-cache occupancy (VRAM)** | Attention cache for active sequences | Hard ceiling; long contexts × concurrency fill it. |
| **Warm replicas** | Loaded, ready-to-serve workers | Capacity stock; changes slowly (cold start). |
| **Client-side outstanding requests** | Requests clients are waiting on | Feeds the retry loop when they time out. |

Stocks change *slowly* and carry momentum: a full queue can't drain instantly even at max
throughput; warm capacity can't appear instantly because flows (weight loading) take time.

## Step 4 — Flows (rates in/out of each stock)

- Queue: **inflow** = arrival rate (+ retries); **outflow** = scheduling rate into batches.
- In-flight batch: inflow = scheduled requests; outflow = completed sequences.
- KV cache: inflow = tokens allocated as sequences run; outflow = freed on completion or
  **eviction/preemption**.
- Warm replicas: inflow = spin-up rate (gated by cold start); outflow = scale-down rate.
- Outstanding client requests: inflow = sends; outflow = successful responses **or
  timeouts**.

Remember the bathtub corollary: you can lower the queue stock by *reducing inflow* (admission
control / load-shedding), not only by raising scheduling throughput.

The stock-and-flow plumbing so far (solid = material flow, dotted = signal, circles =
sources/sinks outside the boundary):

```mermaid
flowchart LR
    clients(( )) -->|arrival + retries| Q["Queue depth (stock)"]
    Q -->|scheduling rate| B["In-flight batch (stock)"]
    B -->|completion rate| done(( ))
    B -.->|allocates per token| KV["KV-cache occupancy (stock)"]
    KV -.->|free on completion / evict| freed(( ))
    pool["Warm replicas (stock)"] -.->|sets| Q
    spin(( )) ==>|spin-up: cold-start delay| pool
    pool -->|scale-down| spin
```

## Step 5 — Feedback loops

**Balancing loops (stabilizing):**
- *Autoscaler:* high queue depth → add replicas → higher scheduling throughput → queue
  falls. Goal-seeking, but **delayed** (see step 6).
- *Admission control / backpressure:* high queue/latency → reject or shed load → inflow
  falls → latency holds. This is the loop you usually need to *strengthen*.

**Reinforcing loops (amplifying / destructive):**
- *Retry storm (metastable failure):* latency crosses client timeout → clients retry →
  arrival rate rises → queue grows → latency rises further → more timeouts → more retries.
  Once triggered it sustains itself even after the original trigger is gone — the signature
  of metastable failure.
- *KV-cache thrash:* memory pressure → preempt/evict running sequences → those sequences
  must recompute prefill when resumed → more compute demand → more pressure.

As causal-loop diagrams (`+` same direction, `-` opposite; an all-`+` loop is reinforcing):

```mermaid
flowchart TD
    Lat["p99 latency"] -->|+| TO["client timeouts"]
    TO -->|+| Retry["retry rate"]
    Retry -->|+| Arr["arrival rate"]
    Arr -->|+| Q["queue depth"]
    Q -->|+| Lat
    %% R1: retry-storm reinforcing loop -> metastable collapse
```

```mermaid
flowchart TD
    Q["queue depth"] -->|+| Add["replicas added"]
    Add ==>|+ (cold-start delay)| Thru["scheduling throughput"]
    Thru -->|-| Q
    %% B1: autoscaler balancing loop; the delay makes it overshoot and flap
```

```mermaid
flowchart TD
    Lat["latency / load"] -->|+| Shed["admission control sheds load"]
    Shed -->|-| Arr["effective arrival rate"]
    Arr -->|+| Lat
    %% B2: backpressure balancing loop -> defends the SLO (the loop to strengthen)
```

## Step 6 — Delays

- **Cold start:** loading weights into a new replica — the autoscaler's corrective action
  lands minutes after it's needed.
- **Metric/scrape + decision interval:** the autoscaler acts on stale load.
- **Batch-formation window:** waiting to fill a batch adds latency at low load.

A delay inside the balancing (autoscaler) loop is the textbook cause of **oscillation /
flapping**: scale up late → overshoot → scale down → under-provision → repeat. Shortening
these delays (warm pools, faster signals) often beats retuning thresholds — leverage point
9.

## Step 7 — Limiting factor, and what it shifts to (Liebig + shifting limits)

At any instant exactly one resource is limiting:
1. **Compute-bound** — large batches and long prompts (prefill) saturate FLOPs.
2. Relieve compute (more/faster GPUs) → **memory-bandwidth-bound** — decode is dominated by
   streaming weights/KV per token.
3. Relieve bandwidth → **KV-cache-capacity-bound** — long contexts × high concurrency fill
   VRAM; you start evicting.
4. Relieve KV capacity (paging, quantized cache) → **interconnect/network-bound** — tensor
   or pipeline parallel traffic dominates.
5. Relieve interconnect → **host-CPU-bound** — tokenization, sampling, scheduling,
   serialization.

This is the whole point: **"we added GPUs and it didn't get faster" because the limit had
already shifted** off compute. Model the *sequence* and instrument enough to see which limit
is active *now*. Pouring on a non-limiting resource buys nothing (law of the minimum).

## Step 8 — Match the traps

- **Escalation** → the retry storm. Fix by breaking the reinforcing loop (retry budgets,
  circuit breakers, jittered backoff, request coalescing) and adding a balancing loop
  (load-shed early).
- **Shifting the burden to the intervenor** → masking an inefficiency with permanent
  overprovisioning, so the real fix never happens and you can't run lean.
- **Seeking the wrong goal** → optimizing GPU utilization % (effort) instead of goodput
  within SLO (result).
- **Drift to low performance** → quietly accepting each latency regression as the new SLO.
- **Tragedy of the commons / success to the successful** → shared cluster where the heaviest
  tenant crowds out the rest; fix with fair-share scheduling and per-tenant caps.
- **Rule beating** → hitting a latency SLO by returning empty/partial responses.

## Step 9 — Choose leverage points (where to intervene)

From weakest to strongest, the candidate fixes:
- **(12) Numbers:** bump batch size / replica count / timeouts — small, temporary relief.
- **(11) Buffers:** resize the queue or KV cache — trades latency for stability.
- **(10) Structure:** adopt continuous (in-flight) batching, paged KV cache, or disaggregate
  prefill from decode — large, durable gains.
- **(9) Delays:** warm pools to cut cold start; faster autoscaler signals — stops flapping.
- **(8) Balancing loops:** stronger admission control / backpressure to defend the SLO.
- **(7) Reinforcing loops:** retry budgets + circuit breakers to kill the retry storm —
  often the single highest-impact change because it removes the collapse mode.
- **(6) Information flows:** scale on queue depth + arrival rate (not CPU%); expose goodput
  and per-tenant cost — cheap and high-leverage.
- **(5) Rules:** SLOs, fair-share scheduling, priority classes, retry-budget policy.
- **(3) Goals:** retarget the system to goodput-within-SLO instead of raw utilization.
- **(2) Paradigm:** stop treating "more hardware" as the universal fix; treat the bottleneck
  as structural and *moving*, and design for the next limit.

**Verify direction** before acting on the strong points: e.g. enlarging the queue buffer
(11) when the real problem is autoscaler delay (9) makes latency *worse*, not better —
classic "high leverage, wrong direction."

---

## Transfer template (any IT system)

Swap the nouns and the same model holds:

| Inference | Database | Message queue | CI farm |
|-----------|----------|---------------|---------|
| Queue depth | Connection/lock wait queue | Topic backlog | Pending jobs |
| KV cache (VRAM) | Buffer pool / cache | In-memory broker storage | Build cache / disk |
| Warm replicas | Read replicas / pool size | Consumer instances | Runners |
| Retry storm | Connection-storm / lock convoy | Redelivery storm | Re-queued flaky jobs |
| Compute→bandwidth→KV→net limit shift | CPU→IO→lock→buffer-pool shift | Producer→broker→consumer shift | CPU→IO→license/runner shift |

The constants change; the **structure — stocks, flows, feedback, delays, the shifting
limit — does not.** That's the payoff of modeling at the structure level.
