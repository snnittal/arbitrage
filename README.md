# Promotional Arbitrage Intelligence

Local-only, synthetic-data prototype for explainable retail-offer economics. It
does not collect live data, buy or list goods, or automate transactions.

## Requirements

- Python 3.12 or newer
- No third-party packages required for the initial CLI and test suite

## Run the offline demo

From the repository root:

```sh
PYTHONPATH=src python -m arbitrage evaluate --source fixtures/demo.json
```

The 44-case synthetic corpus can be regenerated and evaluated offline:

```sh
python tools/generate_synthetic_corpus.py
PYTHONPATH=src python -m arbitrage evaluate --source fixtures/synthetic_corpus.json
```

To choose an evaluation date or write the JSON report to a file:

```sh
PYTHONPATH=src python -m arbitrage evaluate \
	--source fixtures/demo.json \
	--as-of 2026-12-18 \
	--output reports/demo.json
```

Inspect a single assessment, produce a concise review report, or replay dated
synthetic snapshots without look-ahead:

```sh
PYTHONPATH=src python -m arbitrage explain \
	--source fixtures/demo.json \
	--offer-id offer-demo-001
PYTHONPATH=src python -m arbitrage report --source fixtures/demo.json
PYTHONPATH=src python -m arbitrage backtest \
	--source fixtures/demo.json \
	--dates 2026-12-10 2026-12-18
```

The demo contains fictional products, offers, and completed sales only. Monetary
results are modeled scenarios, not live opportunities, realized profits, or
guarantees. Eligibility and comparability failures are reported but never ranked
as valid candidates.

## Run tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Scope

Fixture mode is offline and defaults to `source_mode: synthetic_local`. External
sources, credentials, purchases, listings, checkout, and transaction automation
are intentionally unsupported. See [the requirements](docs/requirements.md),
[architecture](docs/architecture.md), and [implementation plan](docs/implementation-plan.md).
The separate [live collection plan](docs/live-collection-plan.md) describes
source approval and future onboarding; it does not enable or authorize collection.
