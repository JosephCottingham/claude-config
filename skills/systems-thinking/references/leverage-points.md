# Leverage Points: Places to Intervene in a System

Meadows' ranked list of *where* to push on a system, **in increasing order of
effectiveness** (12 = weakest, 1 = strongest). The deep lesson: people instinctively reach
for the *low-leverage* points (tweak a number) and avoid the *high-leverage* ones (goals,
paradigms) — and even when they find a high-leverage point, they often **push it in the
wrong direction.** "High leverage, wrong direction" is one of the most common ways
well-intentioned fixes backfire, so when you act on a strong leverage point, double-check
the sign of the effect.

Each point below is mapped to an inference/IT intervention.

---

**12. Numbers** — constants and parameters (subsidies, taxes, standards).
*IT:* batch size, timeout values, replica count, cache size, thread-pool size. Easy to
change, lowest leverage. Most tuning lives here and most tuning barely moves behavior.

**11. Buffers** — the sizes of stabilizing stocks relative to their flows.
*IT:* request-queue depth, KV-cache size, admission buffer, connection-pool size. A bigger
buffer adds stability but also adds latency and hides problems; too small and bursts cause
drops.

**10. Stock-and-flow structure** — the physical system and its nodes of intersection.
*IT:* the serving architecture itself — continuous/in-flight batching vs static batching,
disaggregated prefill/decode, paged KV cache, sharding/parallelism layout, the topology of
the service mesh. Powerful but usually expensive/slow to change.

**9. Delays** — lengths of time relative to rates of change.
*IT:* cold-start time (snapshotting, warm pools), autoscaler reaction lag, metric scrape
interval, batch-formation window, backoff timing. *A delay in a balancing loop causes
oscillation*, so shortening the autoscaler/metrics delay often stops flapping more
effectively than tuning thresholds.

**8. Balancing feedback loops** — the strength of the feedback relative to the impact it's
correcting.
*IT:* admission control / backpressure / load-shedding strength; how aggressively the
autoscaler responds. Strengthen the stabilizing loop so it can actually hold the SLO.

**7. Reinforcing feedback loops** — the strength of the gain of driving loops.
*IT:* the retry-amplification or cache-stampede loop. The intervention is usually to
*weaken* or interrupt it: retry budgets, circuit breakers, jittered backoff, request
coalescing/single-flight. Slowing a runaway loop is higher leverage than strengthening the
balancing loop that fights it.

**6. Information flows** — who does and does not have access to information.
*IT:* give the autoscaler the *right* signal (queue depth + arrival rate, not just CPU%);
surface goodput and per-tenant cost, not just utilization; propagate load/deadline info so
upstream can shed early. Restructuring *what is measured and who sees it* is high leverage
and often cheap.

**5. Rules** — incentives, punishments, constraints.
*IT:* SLOs, admission policies, fair-share scheduling, quotas, priority classes, retry
budgets as policy. The rules shape every actor's bounded-rational behavior.

**4. Self-organization** — the power to add, change, or evolve system structure.
*IT:* adaptive/continuous batching, learned or load-aware routing, autoscaling policies that
adapt their own parameters, systems that reconfigure topology under load. Building the
capacity to restructure beats any single fixed structure.

**3. Goals** — the purpose of the system.
*IT:* changing the optimization target from "maximize GPU utilization" to "maximize goodput
within the latency SLO," or from "accept all requests" to "serve successful requests." Reset
the goal and every lower-level loop realigns.

**2. Paradigms** — the mindset out of which the system's goals, structure, and rules arise.
*IT:* moving from "the fix is always more hardware" to "the bottleneck is structural and it
*shifts*; relieve the limiting factor and design for the next one." Or from "uptime above
all" to "graceful degradation and shed-load-early." The paradigm determines which
interventions are even considered.

**1. Transcending paradigms** — holding any single model loosely; staying flexible about
which framing to use. The willingness to recognize that no model (including this one) is the
final truth, and to switch frames as the system teaches you.

---

## How to use this list

1. Notice which leverage point your proposed fix sits at. If it's 12 or 11 (tuning a number,
   resizing a buffer), ask whether a higher point would solve it durably.
2. The cheapest *high* leverage point is usually **6 (information flows)** — fixing what the
   control loop senses — followed by **9 (delays)** and **7/8 (loop strength)**.
3. Before acting on points 1–4, verify the **direction**. High-leverage points are easy to
   push the wrong way (e.g. adding a buffer where you needed to *remove* a delay; raising a
   goal that triggers more rule-beating).
4. Pair leverage points with traps: a retry storm (escalation trap) is fixed at points 7–9;
   SLO erosion (drift to low performance) is fixed at point 3 (goals) and point 5 (rules);
   noisy-neighbor (success to the successful) is fixed at point 5 (fair-share rules).
