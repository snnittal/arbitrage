# Promotional Arbitrage Intelligence: Implementation Plan

**Status:** Plan for the owner-approved local synthetic prototype. External data access and commercial operation remain out of scope.

## 1. Proposed repository layout

```text
README.md
docs/
  requirements.md
  architecture.md
  implementation-plan.md
config/
  assumptions/
  rules/
fixtures/
  offers/
  completed_sales/
  labels/
  history/
src/arbitrage/
  schemas.py
  scope.py
  ingest.py
  normalize.py
  match.py
  terms.py
  cost.py
  valuation.py
  risk.py
  ranking.py
  report.py
  cli.py
tests/
  unit/
  integration/
  security/
examples/
reports/
```

The layout is provisional. Keep modules only where they establish a useful boundary; do not create a database, dashboard, or external connector for the synthetic MVP without a demonstrated need and separate approval where required.

## 2. Build sequence after clearance

### Stage A: Local foundation

1. Keep implementation within the owner-confirmed local synthetic scope; separate employment clearance is not required for this work.
2. Define typed schemas and versioned local input manifests.
3. Create original synthetic fixture generation and at least 40 labeled scenarios.
4. Implement validation, normalization, exact/confident product matching, and eligibility/transferability states.
5. Add fixtures for equivalent products, variant mismatch, stale/expired offers, conditional discounts, restricted transfer, missing evidence, and insufficient sale samples.

### Stage B: Economic engine

1. Implement itemized decimal cost accounting, discount handling, and price-dependent break-even calculations.
2. Estimate conservative low/base/high resale values from comparable completed sales only.
3. Add configurable uncertainty, freshness, risk flags, and transparent ranking.
4. Produce JSON/CSV candidate and rejection reports with provenance, evidence, assumptions, and reason codes.
5. Add CLI commands for `evaluate`, `explain`, and `report`.

### Stage C: Evaluation and hardening

1. Add deterministic unit, integration, and scope/security tests.
2. Add dated synthetic snapshots and time-aware backtests with no look-ahead.
3. Evaluate sensitivity to fees, resale values, returns, holding costs, stale data, and crowding proxies.
4. Measure runtime/memory on the synthetic corpus; document results and limitations rather than inventing performance goals.
5. Demonstrate that one fictional retailer source can be added by configuration or a documented adapter without changing economics logic.
6. Update the README with clean offline setup, demo, test, output, and limitation instructions.

### Stage D: Not included

External data access, commercial validation, partner feeds, and enterprise promotional-leakage prevention are outside this implementation plan. Each requires separate authorization and documented permissible scope. No transaction execution or inventory purchasing is planned.

## 3. Acceptance-test matrix

| Area | Representative tests | Exit condition |
|---|---|---|
| Local-only / default deny | Evaluate fixtures with network unavailable; assert no outbound request path; reject unapproved source/category declarations. | Offline synthetic demo runs; default-deny scope tests pass. |
| Schema and provenance | Missing/invalid fields, timestamps, currency, evidence references, malformed local records. | Errors are visible and counted; valid records retain source evidence and versions. |
| Identity and comparability | Exact identifiers; variant, bundle, quantity, condition, or geography mismatch; ambiguous identifiers. | Only exact/confident comparable pairs proceed; ambiguous/mismatched cases do not rank. |
| Eligibility and terms | Explicit transferable terms, explicit restriction, conditional discount, missing proof, expired offer. | Restricted is rejected; unclear is unknown; neither appears in valid ranking. |
| Cost arithmetic | Permitted discount, acquisition tax, shipping, mandatory costs, included-cost handling, fee schedule, zero/negative edge cases. | All labeled expected values match exact decimal results with no duplicate cost. |
| Valuation | Completed sale vs asking price, duplicates, stale comps, condition mismatch, low sample count, sale range. | Asking prices are excluded; sample size/window/range and uncertainty are reported. |
| Risk and ranking | Positive base with negative downside, negative margin, stale/unavailable offer, high dispersion, insufficient evidence. | Criteria and rank explanation are transparent; ineligible/unknown never rank as valid. |
| Break-even and scenarios | Price-dependent marketplace fees; low/base/high resale scenarios; sensitivity changes. | Break-even includes price-dependent costs; scenario outputs are reproducible and labeled estimates. |
| Reproducibility and history | Repeat identical run; change a rule version; replay dated snapshot with later observations present. | Equivalent inputs yield equivalent outputs; future observations cannot affect earlier run. |
| Reporting and review | Candidate, rejection, unknown, and unreviewed records; evidence and assumption versions. | Every assessment exposes provenance, cost lines, downside, dated assumptions, reasons, and review state. |
| Corpus quality | At least 40 labeled synthetic cases spanning required outcome types. | Report confusion matrix; achieve proposed >=90% adjudicated candidate precision and >=80% seeded valid-scenario recall, with unknown/unreviewed reported separately. |
| Source extensibility | Add one fictional retailer using config or documented adapter. | No economics-engine change is needed. |

## 4. Delivery gates

1. **Now:** local synthetic implementation is in scope. No live collection, deployment, purchases, or spending.
2. **Stage A boundary:** use original synthetic data and local files only; do not use employer devices, accounts, internal data, code, or proprietary resources.
3. **Before any later source integration:** separate documented authorization and permissible data scope; this is not implied by MVP clearance.
4. **Before calling MVP complete:** all acceptance gates pass, results and known limitations are documented, and no result is described as realized or guaranteed profit.

## 5. Completion reporting

The eventual implementation report should state the commit-independent inputs/configuration used, test commands and results, synthetic performance metrics and their limits, sample candidate and rejection outputs, any unverified acceptance criteria, and remaining risks. Never report fabricated live opportunities, market returns, customer demand, or pricing validation.