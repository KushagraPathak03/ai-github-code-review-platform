# Architecture

A Next.js UI calls the versioned FastAPI API. The initial local review endpoint is stateless and returns deterministic findings for a single Python file. The planned GitHub workflow separates the API process from workers that fetch immutable commit snapshots and dispatch isolated analyzer jobs.

PostgreSQL will own tenant-scoped state. Redis will broker worker delivery. Workers must claim a durable job before processing and use head SHA and review configuration revision in the idempotency key. GitHub write operations require explicit authorization and a fresh head check.

Planned data relationships are organization to memberships, installations and repositories. A repository has branches, commit snapshots, pull requests and review configurations. Each review job binds a pull request, commit and configuration revision. A review has findings, execution records and usage. Finding feedback is scoped to the review's organization. Repository chunks and embeddings belong to an immutable snapshot. Enforce tenant membership in queries and tenant ownership in foreign keys.

The local implementation keeps source in request memory. This avoids storing code before identity, consent and retention controls are implemented. Future model integrations will receive bounded context after source filtering and policy checks. Treat model outputs as untrusted and verify their locations before persistence or publication.
