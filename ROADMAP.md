# Implementation roadmap

| Phase | Acceptance gate |
| --- | --- |
| 1. Foundation | API and UI build and run, health endpoints respond, database migration round trip succeeds, and CI runs the same checks. |
| 2. Identity and GitHub | OAuth sessions expire and revoke. Tenant and role tests deny cross-workspace access. App installation and webhook processing work with mocked GitHub. |
| 3. Static review | Authorized PR snapshots feed bounded workers. Deterministic findings reference valid lines. Cancellation and retry tests pass. |
| 4. AI and retrieval | Commit-scoped retrieval enforces tenant boundaries. Structured findings pass evidence and budget gates. Versioned evaluations compare the requested baselines. |
| 5. PR automation | Duplicate deliveries converge on one job. Checks and authorized comments use current diff anchors and survive retries without duplication. |
| 6. Dashboard | Repository, review, finding, configuration, feedback, analytics, and assistant workflows pass browser tests with live API data. |
| 7. Hardening | Isolation, load, failure recovery, telemetry, cost measurement, backup and restore pass documented checks. |
| 8. Release | Approved environment passes migrations, health probes, smoke tests and rollback rehearsal. Record the release and verified URL. |
