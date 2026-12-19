# Promotional Arbitrage Intelligence: Conceptual Architecture

**Status:** Architecture for the owner-approved local synthetic prototype. Live data access and external-source integration are not authorized by this scope.

## 1. Architectural summary

The proposed MVP is a deterministic, local pipeline that consumes versioned synthetic snapshots and emits explainable opportunity assessments and rejection reports. It is an intelligence/reporting tool only: it does not acquire goods, create listings, contact retailers or marketplaces, or act on recommendations.

```text
Local synthetic manifest
  -> input validation and source/scope gate
  -> normalization and evidence preservation
  -> product comparability
  -> eligibility and transferability gate
  -> acquisition-cost model
  -> completed-sale valuation
  -> freshness and risk assessment
  -> transparent ranking
  -> JSON/CSV report, explanation, and review record
  -> time-aware historical evaluation
```

The MVP should begin with CSV/JSON fixtures and files. Proposed implementation technologies are Python 3.12, Pydantic for input validation, `Decimal` for money, pytest for tests, and YAML/JSON for versioned assumptions and rules. A dataframe library or database is optional and should be selected only if it materially simplifies a measured need. No paid API or LLM is required.

## 2. Components and ownership boundaries

| Component | Responsibility | Must not do |
|---|---|---|
| Manifest and scope gate | Validate local manifest, approved categories, input provenance, and local-only mode; reject disallowed scope. | Fetch URLs, follow arbitrary redirects, bypass access controls, or broaden source scope implicitly. |
| Offer/sale ingestion | Parse local snapshots and preserve original evidence references and timestamps. | Scrape live sites or rewrite source evidence. |
| Normalization | Normalize identifiers, variants, conditions, bundle quantities, currency, dates, and shipping representation. | Hide missing values or coerce incompatible currencies/conditions. |
| Identity matcher | Establish exact/confident product comparability and provide match evidence. | Force ambiguous identity, condition, or quantity matches. |
| Eligibility/terms | Assign eligible, rejected, or unknown based on explicit offer and transferability evidence. | Optimize around restrictions or infer permission from missing terms. |
| Cost engine | Itemize acquisition outlay and resale costs using decimal arithmetic; calculate profit, return on cost, and break-even. | Double-count discounts/costs or treat estimates as realized returns. |
| Valuation | Estimate conservative low/base/high resale scenarios from recent comparable completed sales. | Treat asking prices as completed sales or assert an uncalibrated resale probability. |
| Risk and ranking | Apply freshness, evidence, uncertainty, liquidity proxy, and configurable rank criteria. | Rank rejected/unknown cases as valid or conceal a failing factor. |
| Reporting/review | Emit comparable evidence, assumptions, reason codes, run metadata, and human review status. | Make purchases, listings, or unsupported market claims. |
| Historical evaluation | Re-run dated snapshots with only information available as of each decision time. | Use future observations or infer sales from listing counts. |

## 3. Core data flow and decision states

1. A local manifest identifies fixture files, snapshot timestamps, source labels, and schema/rule versions.
2. Parsers validate records and retain evidence references. Invalid records fail visibly and are counted.
3. Normalization produces comparable typed values without discarding the original values.
4. Identity and terms gates produce explicit `eligible`, `rejected`, or `unknown` states with reason codes. Only eligible, comparable cases continue to ranking.
5. The economics path calculates each cost separately, derives sale scenarios from completed comparable sales, and computes low/base/high outcomes.
6. Freshness and risk rules add explicit flags. Configurable criteria sort the eligible set; all rejected and unknown records remain visible in reports but outside valid rankings.
7. A run record captures timestamps, source/rule/assumption versions, state counts, and a stable output hash. Review decisions are stored separately from source facts.

## 4. Economics model

All monetary operations use exact decimal values and a single currency per comparison.

```text
acquisition cost = item price - permitted discount
                 + acquisition tax + inbound shipping
                 + other mandatory upfront costs

net resale proceeds = estimated realized sale price
                     - marketplace fees - outbound shipping
                     - handling - expected return/reserve costs

estimated net profit = net resale proceeds - acquisition cost
                      - remaining mandatory costs - holding cost

return on acquisition cost = estimated net profit / acquisition cost
                             (only when acquisition cost > 0)
```

Break-even resale value must account for price-dependent fees. Every input is separately sourced and versioned; any cost already included in an input is not added again. Unknown mandatory costs or terms block actionable classification. Low/base/high are scenarios, not guarantees. Valuation must show sale count, time window, range, and evidence limitations.

## 5. Conceptual threat model and safeguards

| Risk / trust boundary | Failure mode | Required mitigation |
|---|---|---|
| Scope and authorization | Prototype or future connector exceeds the owner-approved prototype scope or a separately approved source/category scope. | Local synthetic fixtures only in MVP. Default deny, explicit manifests, scope tests. Document permissible scope and obtain separate authorization before any future collection. |
| External source boundary | Connector accesses restricted pages/endpoints, follows disallowed redirects, or bypasses controls. | No external connector in MVP. Any later source adapter requires separate approval and documented permissible scope; no CAPTCHA workarounds, spoofing, or access-control bypass. |
| Offer terms | Conditional, personal, non-transferable, expired, or otherwise restricted discount is incorrectly treated as usable. | Explicit terms model; missing proof yields unknown, explicit restriction yields rejected; neither can rank as valid. |
| Product evidence | Variant, condition, quantity, or geography mismatch creates fictitious spread. | Conservative matching; require comparable completed sales; ambiguous records remain unknown. |
| Economic model | Fees, tax, shipping, returns, or holding costs are omitted or counted twice. | Itemized `Decimal` accounting, explicit assumptions, arithmetic tests, sensitivity cases, and break-even calculation. |
| Time and market change | Stale prices or future observations inflate the apparent opportunity. | Timestamp/expiry checks, freshness flags, immutable snapshots, and no-look-ahead historical evaluation. |
| Input/report integrity | Malformed files or unsafe values corrupt decisions or outputs. | Schema validation, safe CSV/JSON handling, bounded local inputs, and deterministic failure reporting. |
| Privacy/secrets | Personal, payment, account, or credential data enters the prototype. | Prohibit those fields; synthetic fixtures only; do not collect credentials or buyer identities. |
| Decision misuse | A scenario is presented as guaranteed profit or used to justify prohibited activity. | Clear scenario labels, downside and uncertainty, explicit rejection reasons, no transaction controls, documented limitations. |
| Crowding proxy | Listing counts are misread as completed demand and lead to overconfident liquidity claims. | Use only permitted aggregate observations; label proxies; never infer sales volume from listing counts. |

## 6. Operational constraints

- Local/offline operation is the default and only MVP mode.
- Configuration, assumptions, source fixtures, and generated reports are versioned separately.
- Reports distinguish observed input facts from modeled estimates and human review decisions.
- No real buyer identifiers, payment details, credentials, purchases, or live prospect data are part of the prototype.
- The later commercial/data-access stage is not included in this architecture approval and requires separate authorization.

## 7. Assumptions and unresolved design choices

- Python 3.12, Pydantic, pytest, and decimal arithmetic are proposed, not fixed dependencies.
- Start file-based; adopt SQLite/DuckDB only if reproducibility or report queries require it.
- Keep interfaces small: typed normalized records in, typed assessments out, with versioned config passed explicitly.
- Thresholds and valuation methodology are configuration, not hard-coded policy. Their values require review and synthetic calibration before implementation.
- A web dashboard is deferred; a local CLI and machine-readable reports are the first interface.