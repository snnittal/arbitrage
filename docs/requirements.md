# Promotional Arbitrage Intelligence: Requirements

**Status:** Planning draft. Owner confirms separate employment clearance is not required for the local synthetic prototype; this is not authorization for live data access or commercial operation.

## 1. Purpose and scope

The product is an informational intelligence service that assesses whether an ordinary, unrestricted retail offer could have a plausible resale spread after known costs, evidence quality, freshness, and uncertainty are considered. It must distinguish an apparent discount from a defensible opportunity and explain rejections.

The first proposed prototype is local-only and uses original synthetic retail offers and completed-sale records. It does not collect live data, buy or list goods, hold inventory, or execute transactions. The initial proposed category is unrestricted household merchandise or small consumer-electronics accessories with simple, explicitly transferable offers. Telecom, subscription-linked, locked, age-restricted, financial, gambling, and restricted products or services are out of scope.

The owner has confirmed that separate employment clearance is not a prerequisite for this local synthetic prototype. Do not use employer devices, accounts, data, code, or other proprietary resources. This does not authorize live collection, external-source integrations, purchases, deployment, or commercial operation.

## 2. Users and primary workflow

Initial candidate users are professional or independent resellers and small wholesalers. Procurement teams and deal platforms are later validation candidates; an enterprise promotion-leakage product is explicitly later scope.

The intended workflow is: load a local, versioned fixture set; normalize offers and completed sales; establish product comparability and offer eligibility; calculate conservative resale economics; rank eligible candidates; inspect evidence, assumptions, and rejection reasons; then reproduce or backtest the assessment using a dated snapshot.

## 3. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Accept versioned local manifests and synthetic retail-offer and resale-sale snapshots in documented CSV or JSON formats. Fixture mode must not make outbound network requests. |
| FR-02 | Normalize product identity, variant, condition, bundle quantity, currency, timestamps, location context, shipping treatment, and offer terms while preserving source evidence references. |
| FR-03 | Match only exact or confidently comparable products, variants, quantities, and conditions using identifiers such as GTIN/UPC or manufacturer/model where available. Ambiguous matches must remain unknown, not be forced. |
| FR-04 | Apply an explicit eligibility and transferability gate. Explicit restrictions are rejected; missing or ambiguous eligibility, resale permission, offer validity, or mandatory terms are unknown and cannot enter valid rankings. |
| FR-05 | Accept completed-sale evidence for valuation; do not treat asking prices as realized sales. Exclude duplicate, stale, geographically or conditionally mismatched observations, and report sample size and window. |
| FR-06 | Calculate acquisition cost from item price, permitted discounts, acquisition tax, inbound shipping, and other mandatory upfront costs. Preserve line items, provenance, and currency. |
| FR-07 | Estimate low/base/high resale values and net proceeds, subtracting applicable marketplace fees, outbound shipping, handling, return reserve, and holding costs without double-counting. |
| FR-08 | Report low/base/high estimated profit, return on acquisition cost when defined, break-even resale value including price-dependent fees, capital requirement, evidence quality, uncertainty, freshness, and risk flags. Unknown mandatory costs or ineligible terms must prevent actionable classification. |
| FR-09 | Rank only eligible, comparable, sufficiently evidenced, current candidates. Use configurable criteria and transparent factors; rejected and unknown records must never be promoted by a hidden override. |
| FR-10 | Explain both plausible candidates and failed apparent opportunities with stable reason codes, comparable-sale evidence, cost breakdown, assumptions, and downside scenario. |
| FR-11 | Record run time, input/source and rule versions, assumption-set version, counts by decision state, and an output hash so identical versioned inputs can be reproduced. |
| FR-12 | Recompute historical snapshots using only information available at each simulated decision date. Model freshness and possible saturation from permitted aggregate observations without inferring sales from listing counts. |
| FR-13 | Provide a local CLI for evaluation, explanation, report generation, and historical backtesting. Output machine-readable CSV/JSON; a dashboard is optional and deferred until the engine is reliable. |
| FR-14 | Keep review decisions and assumptions versioned separately from source evidence. Do not store buyer identities, payment data, or credentials. |

## 4. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | **Safety and scope:** default-deny all external collection. The prototype uses original synthetic data only. No checkout, listing, credential collection, CAPTCHA workaround, access-control bypass, promotion stacking against terms, eligibility evasion, or transaction automation. |
| NFR-02 | **Offline operation:** clean setup and the complete synthetic demo work without credentials, paid APIs, or network access. Tests must verify no outbound calls in fixture mode. |
| NFR-03 | **Correctness:** use exact decimal arithmetic for money, explicit currency consistency, validated inputs, and deterministic rules. Never silently impute unknown eligibility or mandatory costs. |
| NFR-04 | **Auditability:** every result exposes evidence, assumptions, rule versions, component costs, reason codes, and provenance. Results are scenarios, not guaranteed or observed profit. |
| NFR-05 | **Reproducibility:** repeated runs with the same versioned inputs and assumptions produce equivalent outputs; historical runs avoid look-ahead. |
| NFR-06 | **Privacy and security:** no real purchaser identity, payment information, or secrets in fixtures, logs, or reports. Treat input files as untrusted and keep processing local. |
| NFR-07 | **Maintainability:** separate schemas, scope/terms, normalization/matching, economics, ranking, reporting, and evaluation so one new fictional source can be configured or adapted without changing the economics engine. |
| NFR-08 | **Evaluation integrity:** show unknowns and unreviewed cases separately; report confusion matrix, sample size, confidence limits where appropriate, assumptions, coverage, and missingness. Do not present synthetic benchmark performance as market performance. |

## 5. Business and product constraints

- This is decision support, not an autonomous purchasing/resale bot or an inventory-owning business.
- The product assesses legitimate retail goods and permitted offers only; it must not recommend action on obvious pricing mistakes, restricted promotions, or ambiguous terms.
- Do not claim validated customer demand, pricing, market size, or realized profits. SaaS/API is a business-model hypothesis only.
- Do not start commercial validation, external data access, or enterprise leakage-prevention work without separate authorization and documented permissible scope.

## 6. Proposed MVP acceptance criteria

These are proposed synthetic-corpus gates, not evidence of real-world performance:

1. A clean, fully offline synthetic demo runs without external credentials or purchases.
2. The fixture corpus contains at least 40 labeled scenarios spanning valid, low-margin, negative-margin, stale, ambiguous, restricted, and mismatched cases.
3. Every labeled arithmetic case, including price-dependent fees and break-even calculations, matches exact expected results.
4. All labeled restricted and unclear-eligibility cases are excluded from valid rankings; unknowns are not silently imputed.
5. On the labeled synthetic corpus, adjudicated candidate precision is at least 90%, and seeded valid-scenario recall is at least 80%; show the confusion matrix and unknown/unreviewed cases separately.
6. Each assessed candidate includes provenance, comparable completed-sale evidence, itemized costs, downside scenario, dated assumptions, and a rank explanation.
7. Historical evaluation has no look-ahead; identical versioned inputs produce equivalent results.
8. A new fictional retailer source can be onboarded via configuration or a documented adapter without modifying the economics engine.
9. Default-deny scope tests pass, and fixture mode makes no outbound calls.
10. Tests, performance results, and known limitations are documented. No live-profit or market-performance claims are made.

## 7. Open decisions before implementation

- Keep initial implementation within the owner-confirmed local, synthetic scope. Separate employment clearance is not a prerequisite; all other scope restrictions remain in effect.
- Select a single persistence approach only if the fixture and report workflow needs it (file-based snapshots first; SQLite or DuckDB can be evaluated later).
- Set explicit valuation windows, freshness thresholds, minimum comparable-sale counts, uncertainty method, return reserve, and rank thresholds as versioned assumptions rather than hidden constants.
- Define what constitutes a permissible source and acceptable evidence only after a separately approved data-access scope exists.