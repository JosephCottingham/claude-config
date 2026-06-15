# System Traps (Archetypes) and the Way Out

Archetypes are common system structures that produce characteristic, recurring patterns of
trouble. When a behavior matches one of these, the *structure* is already half-diagnosed —
and Meadows gives an escape ("the way out") for each. Each trap below is followed by its IT
mapping.

## 1. Policy resistance

**Trap:** Multiple actors pull the system state toward different goals. Any effective new
policy pulls the state farther from someone else's goal and produces counter-effort.
Everyone expends effort maintaining a result no one likes.

**Way out:** Let go. Bring all actors in and redirect the energy from resistance toward
mutually satisfactory goals — or a larger goal everyone can pull toward together.

**IT mapping:** A rate limit on one service just pushes load into retries or a side channel;
a quota that one team games at another's expense. Align the actors/incentives instead of
escalating enforcement.

## 2. The tragedy of the commons

**Trap:** A shared resource where each user gets the full private benefit of use but shares
the cost of abuse with everyone. The feedback from resource condition to individual decision
is too weak, so the resource is overused until it's unavailable to all.

**Way out:** Educate users about the consequences, AND restore/strengthen the missing
feedback — by privatizing (each user feels their own impact) or by regulating access.

**IT mapping:** A shared GPU cluster, shared cache, shared connection pool, or shared
database where every tenant maximizes its own use and collectively starves the pool. Fix:
per-tenant quotas/fair-share scheduling (regulation) or chargeback/cost attribution
(restore the feedback link).

## 3. Drift to low performance

**Trap:** Performance standards are allowed to be influenced by *past* performance,
especially with a negative bias in perceiving it. This sets up a reinforcing loop of eroding
goals — the system drifts toward low performance.

**Way out:** Keep standards absolute; better, let them be pulled UP by the best actual
performance. Set up a drift toward *high* performance.

**IT mapping:** SLO erosion — "p99 has been 800ms lately, let's just make that the new
target." Each regression quietly becomes the baseline. Fix: anchor SLOs to an absolute
target (or to best-observed performance), not to a trailing average.

## 4. Escalation

**Trap:** Stock A's target is set by trying to surpass stock B, and vice versa — a
reinforcing loop into an arms race. Exponential, reaches extremes fast, and (since
exponentials can't run forever) is ultimately stopped by someone's collapse.

**Way out:** Best is to avoid it. If caught, refuse to compete (unilaterally disarm) to
break the reinforcing loop, or negotiate a new system with balancing loops to cap the
escalation.

**IT mapping:** Retry storms / metastable failure (timeouts → retries → load → more
timeouts); two autoscalers or two services scaling against each other; competing caches
invalidating each other. Fix: break the loop with retry budgets, circuit breakers, jittered
exponential backoff, and load-shedding — add the missing balancing loop.

## 5. Success to the successful

**Trap:** Winners of a competition are systematically rewarded with the means to win again.
A reinforcing loop where, unchecked, winners take all and losers are eliminated.

**Way out:** Diversification (losers can start a different game); strict limits on any one
winner's share (antitrust); level the playing field; design rewards that don't bias the next
round.

**IT mapping:** Noisy-neighbor — the heaviest tenant gets prioritized/cached/kept-warm,
which makes it faster, which gives it more traffic, which gets it more priority, starving
everyone else. Fix: fair-share scheduling, per-tenant caps, isolation.

## 6. Shifting the burden to the intervenor (dependence/addiction)

**Trap:** A solution relieves the *symptom* but not the underlying problem, and in doing so
lets the system's own problem-solving capacity atrophy. A destructive reinforcing loop:
more and more of the intervention is needed; the system becomes ever more dependent and ever
less able to maintain itself.

**Way out:** Avoid it. Beware symptom-relieving or signal-denying fixes. Shift focus from
short-term relief to long-term restructuring. If you're the intervenor, restore the
system's *own* capability and then remove yourself.

**IT mapping:** Masking a real inefficiency by throwing on more replicas / a bigger cache /
overprovisioned headroom, so the team stops fixing the root cause and the architecture can
no longer run lean. The "drug" (overprovisioning) hides the signal that would prompt the
real fix. Fix: solve the underlying inefficiency, then remove the crutch.

## 7. Rule beating

**Trap:** Rules to govern a system invite perverse behavior that gives the *appearance* of
obeying the rules or hitting the goals while actually distorting the system.

**Way out:** Redesign rules to release creativity toward the rules' *purpose*, not toward
beating them.

**IT mapping:** Gaming a latency SLO by returning fast empty/partial responses; hitting a
cache-hit-rate target by serving stale data; passing a health check while doing no useful
work. Fix: measure the outcome the rule was a proxy for.

## 8. Seeking the wrong goal

**Trap:** System behavior is highly sensitive to the goals of its feedback loops. If goals
are defined inaccurately or incompletely, the system will obediently produce a result no one
actually wanted.

**Way out:** Specify indicators and goals that reflect the real welfare of the system. **Be
especially careful not to confuse effort with result** — or you'll get a system that
produces effort, not result.

**IT mapping:** Optimizing raw GPU utilization % (effort) instead of useful tokens delivered
within SLO / goodput (result). Maximizing requests *accepted* rather than requests *served
successfully*. Fix: set the goal on the real outcome (goodput, successful completions within
latency budget).
