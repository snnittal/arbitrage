# Live Collection Plan

**Status:** Planning only. This document does not approve or enable external data collection. The current prototype remains local and synthetic; no live connector or outbound request is implemented.

## 1. Objective and governing principles

If separately approved, live collection would supply time-stamped retail-offer and completed-sale observations for informational assessment. Each source must be assessed and approved independently before its connector is configured or run.

- Prefer official APIs, licensed data feeds, or partner-provided exports with documented rights for the intended purpose.
- Public accessibility alone is not proof of permission to automate access, retain data, or redistribute it. Review applicable source terms, license, privacy requirements, and contractual limits for the exact method and fields.
- Do not access login-restricted or otherwise restricted areas, bypass access controls, evade rate limits, solve CAPTCHAs, spoof identities, or defeat technical safeguards. If permitted access is unclear, do not collect.
- A source's robots instructions may be relevant operational guidance, but are not a substitute for authorization, contractual rights, or legal review.
- Collect only the minimum fields required for product identity, offer economics, comparable completed sales, freshness, and provenance. Do not collect buyer/seller identities, account details, payment data, credentials, or unrelated browsing data.
- Stop or disable a connector if its terms, authorization, scope, or access behavior is unclear or changes.

## 2. Source qualification and approval record

Create a reviewed source record before writing a source adapter. Required fields:

| Field | What must be recorded |
|---|---|
| Source identity | Stable source ID, provider/operator, business contact, and data owner. |
| Access basis | Official API/feed/export, agreement or license reference, documentation URL/version, reviewer, approval date, and next review/expiry date. |
| Permitted purpose | Explicitly allowed data use, display, analysis, caching, retention, derived output, and any redistribution restrictions. |
| Scope | Authorized products/categories, geography, endpoints/datasets, fields, frequency, volume/quota, and approved access method. |
| Prohibited scope | Disallowed categories, restricted pages, personal data, fields, endpoints, or use cases. |
| Operational limits | Published rate limits, pagination rules, attribution requirements, freshness guarantees, and required handling of deletions/corrections. |
| Data lifecycle | Raw/normalized retention periods, storage rights, deletion obligations, and process for termination or permission changes. |
| Security owner | Credential owner, secret-storage mechanism, connector maintainer, and incident contact. |

Approval is fail-closed: a missing, expired, conflicting, or unreviewed item means the source stays disabled. Any meaningful change to terms, fields, endpoints, categories, or access method requires re-review.

## 3. Source onboarding stages

### Stage 0: Qualify, do not connect

1. List potential providers and their documented APIs, licensed feeds, or partnership options.
2. Verify the proposed access method and intended use with the source documentation and applicable terms. Escalate unresolved rights questions to an appropriate reviewer.
3. Confirm that completed-sale evidence, required product attributes, geographic coverage, retention, and derived reporting are permitted.
4. Complete the source record above and approve a narrowly bounded source scope.
5. Reject the source if viable access depends on bypassing controls, collecting unnecessary personal data, or terms that prohibit the intended analysis.

### Stage 1: Contract and fixture integration

1. Map only approved source fields into the existing Product, RetailOffer, and ResaleComp contracts.
2. Build an adapter against a provider sandbox or provider-approved sample export where available.
3. Preserve source evidence references and timestamps; distinguish completed sales from asking listings.
4. Add sanitized, permission-compatible contract fixtures. Do not store credentials or personal data in fixtures.
5. Verify the adapter cannot expand its host, endpoint, category, geography, or field scope through input data.

### Stage 2: Bounded authorized pilot

1. Enable one approved source, one narrow category, and one authorized geography.
2. Use conservative request frequency and concurrency, staying within the stricter of documented limits and the written source agreement.
3. Monitor freshness, schema changes, missing fields, error rates, quota use, match ambiguity, and data cost.
4. Compare a reviewed sample to source records and confirm evidence and retention handling.
5. Keep decision outputs in review mode; do not make automated transactions or market claims.

### Stage 3: Expand only by review

Add each source, endpoint, field, category, geography, or materially higher collection volume through a new source-scope review. Do not treat approval for one source as approval for another.

## 4. Connector and runtime controls

- **Off by default:** the ordinary CLI and all tests use local files. Live mode must require explicit configuration for an approved source; no implicit network fallback is permitted.
- **Allowlisted access:** each connector uses fixed, reviewed hosts and endpoints from its source record. User-supplied manifest values cannot define arbitrary URLs or redirect destinations.
- **Least privilege:** use provider-issued, read-only credentials only when required. Store secrets in an approved secret manager; never place them in source, fixture files, reports, command history, or logs.
- **Bounded requests:** use the documented method and protocol, connection/read timeouts, response-size and page-count limits, and low concurrency. Follow source pagination and attribution requirements.
- **Rate-limit behavior:** obey documented limits and `Retry-After` where provided. On denial, repeated throttling, authentication failure, unexpected redirect, or policy response, stop the affected connector and require review; do not retry in a way that circumvents the signal.
- **No bypasses:** no CAPTCHA handling, identity rotation, header spoofing, proxy rotation, access-control circumvention, or scraping of restricted content.
- **Network boundary:** live connectors should be isolated from evaluation/reporting code. Enforce an outbound host allowlist at the runtime boundary; local fixture processing must remain possible with networking disabled.
- **Kill switch:** a global live-collection disable and a per-source disable must stop new requests immediately. Permission expiry, schema surprises, or repeated policy/network errors should fail closed.

## 5. Data contract and provenance

For every accepted observation, retain only authorized fields and attach:

- `source_id` and source-record/terms version;
- collection timestamp and source observation/sale timestamp, with timezone semantics documented;
- source record ID or evidence locator, where permitted;
- normalized schema version and transformation version;
- response or record hash when allowed and useful for integrity checks;
- currency, geography, condition, variant, bundle quantity, and shipping representation needed for comparability;
- data-quality state and explicit missingness.

Raw payload retention is optional and must be justified by the source agreement. Prefer storing normalized records and an approved evidence reference. If raw payload retention is not authorized, do not keep page copies or response bodies. Apply source-specific deletion and correction requirements to derived and cached records as well as raw records.

## 6. Testing and release gates

Before enabling any source:

1. Source approval record is complete, current, and reviewed.
2. Adapter contract tests use only authorized fixtures or sandbox data.
3. Offline tests prove local evaluation makes no outbound calls.
4. Default-deny tests prove absent/expired approval and unknown sources are rejected.
5. Scope tests prove only approved hosts, endpoints, methods, categories, geography, and fields are used.
6. Privacy tests prove forbidden personal, payment, account, and credential fields are dropped or cause a visible failure.
7. Error tests cover timeouts, quota/throttle responses, authentication failures, redirects, schema drift, duplicate records, and partial data; the failure behavior is to stop safely and surface a reason.
8. Retention, deletion, attribution, and evidence-link behavior match the written source rights.
9. A human reviewer approves the pilot results and the operational runbook before any scheduled collection is considered.

Live data quality metrics should include source coverage, age/freshness, field completeness, duplicate rate, match confidence/unknown rate, source errors, throttling, request volume, and cost. These describe collection quality; they do not prove opportunity profitability.

## 7. Operations and incident response

- Keep an auditable per-source run log with timestamps, source version, record counts, outcome counts, and errors; never log secrets or unnecessary personal data.
- Alert on terms/approval expiry, unexpected response shape, access denials, rate limiting, unusual volume, and stale feeds.
- On any permission concern, unexpected access restriction, accidental personal-data capture, or source complaint: stop the connector, preserve the minimal operational record, quarantine affected data, notify the designated owner, and review deletion/notification duties.
- Resume only after the source owner and reviewer confirm the issue is resolved and approval remains valid.
- Maintain a documented disable procedure and test it before a live pilot.

## 8. Decisions required before any live implementation

- Which provider(s) have an official API, licensed feed, or partner agreement suitable for this purpose?
- What written terms permit collection, retention, analysis, caching, derived reporting, and customer display?
- Which product categories, countries, fields, and update frequency are explicitly in scope?
- What completed-sale data is available, and what are its licensing and comparability limitations?
- What are each source's quotas, attribution duties, service limits, and data-deletion requirements?
- Who approves the source record, owns the credentials, handles incidents, and reviews continued permission?
- What storage, retention, deletion, and deployment environment are allowed by the source rights?

Until these questions are answered and a source record is approved, continue to use original synthetic fixtures only. This plan does not itself authorize or schedule live collection.