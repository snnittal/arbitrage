"""Generate labeled, entirely fictional offline evaluation scenarios."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "fixtures" / "synthetic_corpus.json"


def build_manifest() -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "schema_version": "1",
        "source_mode": "synthetic_local",
        "source_version": "generated-synthetic-corpus-1",
        "as_of": "2026-12-18",
        "assumptions": {
            "assumption_set_id": "synthetic-us-v1",
            "version": "1",
            "currency": "USD",
            "target_geography": "US",
            "marketplace_fee_rate": "0.10",
            "marketplace_fee_fixed": "0.30",
            "outbound_shipping": "8.00",
            "handling_cost": "0.00",
            "return_reserve": "4.00",
            "holding_cost": "0.00",
            "valuation_window_days": 30,
            "freshness_threshold_days": 7,
            "minimum_comparable_sales": 2,
            "minimum_base_profit": "10.00",
        },
        "products": [
            {
                "product_id": "synthetic-organizer-blue",
                "brand": "Fictional Home",
                "model": "Stackable Organizer",
                "category": "household",
                "identifiers": ["SYN-CORPUS-001"],
            },
            {
                "product_id": "synthetic-lamp-neutral",
                "brand": "Fictional Home",
                "model": "Desk Lamp",
                "category": "household",
                "identifiers": ["SYN-CORPUS-002"],
            },
        ],
        "offers": [],
        "resale_comps": [],
        "labels": [],
    }

    groups = [
        ("valid", 8),
        ("low_margin", 8),
        ("negative_margin", 6),
        ("stale", 4),
        ("unknown_terms", 4),
        ("restricted", 4),
        ("variant_mismatch", 3),
        ("insufficient_sales", 3),
        ("unavailable", 4),
    ]
    case_number = 0
    for group, count in groups:
        for offset in range(count):
            case_number += 1
            case_id = f"synthetic-{case_number:03d}"
            offer: dict[str, Any] = {
                "offer_id": case_id,
                "source_id": "fictional-retailer-a" if offset % 2 == 0 else "fictional-retailer-b",
                "product_id": "synthetic-organizer-blue",
                "variant": "blue",
                "condition": "new",
                "bundle_quantity": 1,
                "observed_at": "2026-12-16",
                "valid_from": "2026-12-01",
                "valid_to": "2026-12-31",
                "currency": "USD",
                "displayed_price": "45.00",
                "permitted_discount": "0.00",
                "discount_status": "eligible",
                "estimated_tax": "0.00",
                "acquisition_shipping": "0.00",
                "other_mandatory_costs": "0.00",
                "transferability_status": "eligible",
                "availability_status": "available",
                "evidence_refs": [f"synthetic://offers/{case_id}"],
            }
            expected_status = "eligible"
            expected_ranked = False

            if group == "valid":
                offer["displayed_price"] = str(40 + offset * 2) + ".00"
                expected_ranked = True
            elif group == "low_margin":
                offer["displayed_price"] = str(78 + offset) + ".00"
            elif group == "negative_margin":
                offer["displayed_price"] = str(105 + offset * 2) + ".00"
            elif group == "stale":
                offer["observed_at"] = "2026-11-20"
                offer["displayed_price"] = "45.00"
                expected_status = "unknown"
            elif group == "unknown_terms":
                offer["discount_status" if offset % 2 == 0 else "transferability_status"] = "unknown"
                expected_status = "unknown"
            elif group == "restricted":
                offer["transferability_status"] = "restricted"
                expected_status = "rejected"
            elif group == "variant_mismatch":
                offer["variant"] = "red"
                expected_status = "unknown"
            elif group == "insufficient_sales":
                offer["product_id"] = "synthetic-lamp-neutral"
                offer["variant"] = "neutral"
                expected_status = "unknown"
            elif group == "unavailable":
                offer["availability_status"] = "unavailable"
                expected_status = "rejected"

            manifest["offers"].append(offer)
            manifest["labels"].append({
                "offer_id": case_id,
                "scenario_group": group,
                "expected_status": expected_status,
                "expected_ranked": expected_ranked,
            })

    for index, price in enumerate(("100.00", "110.00", "120.00"), start=1):
        manifest["resale_comps"].append({
            "comp_id": f"synthetic-sale-{index:03d}",
            "source_id": "fictional-market-a" if index != 2 else "fictional-market-b",
            "product_id": "synthetic-organizer-blue",
            "variant": "blue",
            "condition": "new",
            "bundle_quantity": 1,
            "sale_state": "completed",
            "sold_at": f"2026-12-{18 - index:02d}",
            "currency": "USD",
            "realized_price": price,
            "shipping_included": True,
            "shipping_amount": "0.00",
            "geography": "US",
            "evidence_refs": [f"synthetic://sales/synthetic-sale-{index:03d}"],
        })
    manifest["resale_comps"].append({
        "comp_id": "synthetic-asking-001",
        "source_id": "fictional-market-a",
        "product_id": "synthetic-organizer-blue",
        "variant": "blue",
        "condition": "new",
        "bundle_quantity": 1,
        "sale_state": "asking",
        "sold_at": "2026-12-17",
        "currency": "USD",
        "realized_price": "999.00",
        "shipping_included": True,
        "shipping_amount": "0.00",
        "geography": "US",
        "evidence_refs": ["synthetic://sales/synthetic-asking-001"],
    })
    manifest["resale_comps"].append({
        "comp_id": "synthetic-lamp-sale-001",
        "source_id": "fictional-market-a",
        "product_id": "synthetic-lamp-neutral",
        "variant": "neutral",
        "condition": "new",
        "bundle_quantity": 1,
        "sale_state": "completed",
        "sold_at": "2026-12-15",
        "currency": "USD",
        "realized_price": "55.00",
        "shipping_included": True,
        "shipping_amount": "0.00",
        "geography": "US",
        "evidence_refs": ["synthetic://sales/synthetic-lamp-sale-001"],
    })
    return manifest


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(build_manifest(), indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(build_manifest()['labels'])} synthetic cases at {OUTPUT.relative_to(ROOT)}")