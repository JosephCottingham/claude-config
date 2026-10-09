# Context checklist

Walk each area during step 3. Mark it `known`, `assumed`, or `unknown`. For each area, the
"Architecture signal" line says how the answer moves the design. The probes are starting
points. Rewrite them with the real names, numbers, and systems from the task.

## 1. Intent

Architecture signal: decides what gets built at all.

- Who is the primary user? Who else touches it (operators, auditors, downstream teams)?
- What problem happens today without it? What does the user do instead?
- Why now? What changed: a deadline, an incident, a customer, a reorg?
- What does success look like, with a number? What would make this a failure?
- What is explicitly out of scope, including things that look adjacent?

## 2. System boundaries and ownership

Architecture signal: the number of deployable units, and who can change them.

- Is this a new service, a module in an existing service, a library, a job, or a script?
- Which team owns it in production? Who is paged when it breaks?
- Who else must approve changes to it (platform, security, data governance)?
- Must it deploy independently of the systems around it?

## 3. Scale and load shape

Architecture signal: sync vs. async, one node vs. many, storage engine choice.

- Order of magnitude of users, requests, events, or jobs: today and in 12 months.
- Load shape: steady, daily batch, bursty, seasonal, or event-driven spikes?
- Latency budget: interactive (<200ms), near real time (seconds), or batch (hours)?
- What happens if the estimate is 10x low? Is that a redesign or a config change?

## 4. Data

Architecture signal: schema, storage engine, migrations, retention, consistency model.

- What are the core entities and their relationships? Which data already exists, and where?
- Volume and growth: rows, bytes, or objects per day?
- Consistency: can readers see stale data? For how long? Are there money or inventory
  invariants that demand transactions?
- Lifecycle: retention period, deletion requirements, archival, backups, restore time.
- Is this system the source of truth, or a copy of another system's data?

## 5. Integrations and contracts

Architecture signal: public API shape, coupling, failure isolation.

- Which external systems does it call or receive calls from? Who owns each one?
- Are those contracts stable, versioned, rate-limited, or flaky?
- Who consumes what this system produces? Can they tolerate breaking changes?
- What happens to this system when a dependency is down: fail, queue, or degrade?

## 6. Compliance, security, and tenancy

Architecture signal: isolation boundaries, encryption, audit trail, hosting region.

- What is the most sensitive data involved (PII, PHI, payment data, secrets, model weights)?
- Which regimes apply (GDPR, HIPAA, SOC 2, PCI, FedRAMP, internal policy), or none?
- Data residency: must data stay in a region or account?
- Tenancy: single tenant, shared multi-tenant, or isolated per customer?
- Authentication and authorization model: who can do what, and how is it proven?
- Audit: must actions be attributable and retained?

## 7. Lifespan and reversibility

Architecture signal: how much to invest in flexibility vs. speed.

- Is this a prototype, a pilot, or a system expected to run for years?
- Which decisions must stay reversible? Which are acceptable to lock in?
- Is there a planned replacement or migration that this must not block?

## 8. Budget, deadline, and team

Architecture signal: build vs. buy, managed vs. self-hosted, technology choice.

- What is the binding constraint: money, calendar time, or people?
- A hard deadline? What happens if it slips?
- Cloud cost ceiling, or a cost-per-unit target?
- What languages, frameworks, and cloud services does the team already run well?
- Is there an existing platform, vendor, or contract the design must use?

## 9. Operations

Architecture signal: observability hooks, deploy strategy, failure handling.

- Uptime or SLO expectation, and what an outage costs.
- How does it deploy, and how does it roll back?
- What must be observable: metrics, logs, traces, alerts? Who watches them?
- What is the acceptable data loss on failure (RPO) and recovery time (RTO)?

## 10. Greenfield extras

Use only in greenfield mode, where no code answers these.

- Language and framework preference, or constraints from the team or the org.
- Hosting target: a specific cloud account, on-prem, edge, or local only.
- Repo layout: a new repo, or a package inside an existing monorepo.
- Build, test, and CI expectations from the start.
