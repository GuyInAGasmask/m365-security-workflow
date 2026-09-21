# GitHub Issues integration

The demonstration uses a **local GitHub Issues mock** persisted in SQLite. Mock ticket numbers are not remote issue URLs. A real GitHub REST adapter is implemented and tested with injected HTTP responses. No actual GitHub issue was created, no user was messaged, and no ServiceNow instance was accessed.

Issue bodies include the full fingerprint, control/service, separate severity/priority, aggregate affected resource, detection date, expected state, observed status, impact, remediation, rollback, verification procedure, assessment ID, lifecycle state and private evidence hashes. Raw provider JSON and free-text observed configuration are not copied into tickets. Authorized reviewers resolve hashes in the protected evidence store. Common secret patterns are redacted on export.

Each issue has `<!-- m365sec:FULL_FINGERPRINT -->`. The adapter enumerates open and closed issues with pagination, ignores pull requests, rejects duplicate markers, updates a match, and reopens the same issue after recurrence. Each pass is bounded to 100 pages; exceeding this fails safely. No text search or eventually consistent search index is used as the deduplication authority. Existing issue bodies are owned by this integration; reviewer comments should be placed in issue comments, because synchronization replaces the issue body.

The local CLI lock prevents concurrent writers using the same store. **Separate stores/processes on different machines are not coordinated.** Use one designated writer per repository, or add a distributed lock before production. API pagination is not a transactional snapshot; strict distributed exactly-once behavior is not claimed.

## Ambiguous creation

Before POST, the adapter persists pending intent. It never retries POST automatically, because a timeout/500 could occur after GitHub created the issue. On the next attempt it searches the remote marker first. If a matching issue exists, it reconciles and updates. If it does not, pending intent blocks another POST. This favors avoiding duplicates over automatic recovery.

An authorized operator must inspect the private repository and API outcome, then either create/recover the single issue with the original marker or resolve the local pending record through a reviewed database repair after establishing that no issue exists. There is intentionally no blind `--force-create` switch. Back up the store before manual repair and append a recovery event through `Store.event` with the operator/change reference. A definite 4xx POST failure also leaves pending intent; repair is required after fixing permission or validation issues.

## Failure policy

GET and idempotent PATCH use at most four attempts, exponential waits of 1, 2 and 4 seconds when no Retry-After is supplied, and a per-wait cap of 60 seconds. Numeric and HTTP-date Retry-After are honored; a longer delay causes deferral, never an early retry. 401 and ordinary 403 are not retried. GitHub 403 with Retry-After is treated as secondary throttling. 5xx and timeouts are bounded. Response bodies and authorization headers never appear in exception text. Redirects are rejected to avoid unintended credential forwarding; changed repository URLs need explicit reconfiguration.

These retries apply to the Python adapter and injected collection demonstrations, not to ScubaGear's internal Microsoft API calls. Import completeness depends on ScubaGear results plus the operator-reviewed collector error profile.
