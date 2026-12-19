"""Deterministic assessment engine for local synthetic snapshots."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

CENT = Decimal("0.01")
ZERO = Decimal("0")
ENGINE_VERSION = "0.1.0"
STATUSES = {"eligible", "restricted", "unknown"}


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a non-empty string")
    return value.strip()


def _decimal(data: dict[str, Any], key: str, default: str | None = None) -> Decimal:
    value = data.get(key, default)
    if isinstance(value, bool) or isinstance(value, float) or value is None:
        raise ValueError(f"{key} must be a decimal string or integer")
    try:
        result = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError(f"{key} must be a valid decimal") from error
    if not result.is_finite():
        raise ValueError(f"{key} must be finite")
    return result


def _date(value: Any, key: str, optional: bool = False) -> date | None:
    if value is None and optional:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{key} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"{key} must be an ISO date") from error


def _currency(value: Any, key: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Z]{3}", value):
        raise ValueError(f"{key} must be an uppercase three-letter currency code")
    return value


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _money_text(value: Decimal | None) -> str | None:
    return None if value is None else format(_money(value), ".2f")


@dataclass(frozen=True)
class Product:
    product_id: str
    brand: str
    model: str
    category: str
    identifiers: tuple[str, ...]


@dataclass(frozen=True)
class RetailOffer:
    offer_id: str
    source_id: str
    product_id: str
    variant: str
    condition: str
    bundle_quantity: int
    observed_at: date
    valid_from: date | None
    valid_to: date | None
    currency: str
    displayed_price: Decimal
    permitted_discount: Decimal
    discount_status: str
    estimated_tax: Decimal
    acquisition_shipping: Decimal
    other_mandatory_costs: Decimal
    transferability_status: str
    availability_status: str
    evidence_refs: tuple[str, ...]


@dataclass(frozen=True)
class ResaleComp:
    comp_id: str
    source_id: str
    product_id: str
    variant: str
    condition: str
    bundle_quantity: int
    sale_state: str
    sold_at: date
    currency: str
    realized_price: Decimal
    shipping_included: bool
    shipping_amount: Decimal
    geography: str
    evidence_refs: tuple[str, ...]

    @property
    def comparable_gross(self) -> Decimal:
        if self.shipping_included:
            return self.realized_price
        return self.realized_price + self.shipping_amount


@dataclass(frozen=True)
class Assumptions:
    assumption_set_id: str
    version: str
    currency: str
    target_geography: str
    marketplace_fee_rate: Decimal
    marketplace_fee_fixed: Decimal
    outbound_shipping: Decimal
    handling_cost: Decimal
    return_reserve: Decimal
    holding_cost: Decimal
    valuation_window_days: int
    freshness_threshold_days: int
    minimum_comparable_sales: int
    minimum_base_profit: Decimal


def _record_list(data: dict[str, Any], key: str) -> list[dict[str, Any]]:
    records = data.get(key)
    if not isinstance(records, list) or any(not isinstance(item, dict) for item in records):
        raise ValueError(f"{key} must be a list of objects")
    return records


def _references(data: dict[str, Any], key: str) -> tuple[str, ...]:
    values = data.get(key, [])
    if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
        raise ValueError(f"{key} must be a list of strings")
    return tuple(values)


def _positive_integer(data: dict[str, Any], key: str, default: int | None = None) -> int:
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{key} must be a positive integer")
    return value


def _parse_product(data: dict[str, Any]) -> Product:
    identifiers = _references(data, "identifiers")
    return Product(
        product_id=_required_text(data, "product_id"),
        brand=_required_text(data, "brand"),
        model=_required_text(data, "model"),
        category=_required_text(data, "category"),
        identifiers=identifiers,
    )


def _parse_offer(data: dict[str, Any]) -> RetailOffer:
    discount_status = _required_text(data, "discount_status")
    transferability_status = _required_text(data, "transferability_status")
    availability_status = _required_text(data, "availability_status")
    if discount_status not in STATUSES:
        raise ValueError("discount_status must be eligible, restricted, or unknown")
    if transferability_status not in STATUSES:
        raise ValueError("transferability_status must be eligible, restricted, or unknown")
    if availability_status not in {"available", "unavailable", "unknown"}:
        raise ValueError("availability_status must be available, unavailable, or unknown")

    bundle_quantity = _positive_integer(data, "bundle_quantity")
    displayed_price = _decimal(data, "displayed_price")
    permitted_discount = _decimal(data, "permitted_discount", "0")
    estimated_tax = _decimal(data, "estimated_tax", "0")
    acquisition_shipping = _decimal(data, "acquisition_shipping", "0")
    other_mandatory_costs = _decimal(data, "other_mandatory_costs", "0")
    if displayed_price < ZERO or permitted_discount < ZERO or permitted_discount > displayed_price:
        raise ValueError("displayed_price and permitted_discount must be non-negative; discount cannot exceed price")
    if any(value < ZERO for value in (estimated_tax, acquisition_shipping, other_mandatory_costs)):
        raise ValueError("offer cost inputs must be non-negative")

    return RetailOffer(
        offer_id=_required_text(data, "offer_id"),
        source_id=_required_text(data, "source_id"),
        product_id=_required_text(data, "product_id"),
        variant=_required_text(data, "variant"),
        condition=_required_text(data, "condition"),
        bundle_quantity=bundle_quantity,
        observed_at=_date(data.get("observed_at"), "observed_at"),
        valid_from=_date(data.get("valid_from"), "valid_from", optional=True),
        valid_to=_date(data.get("valid_to"), "valid_to", optional=True),
        currency=_currency(data.get("currency"), "currency"),
        displayed_price=displayed_price,
        permitted_discount=permitted_discount,
        discount_status=discount_status,
        estimated_tax=estimated_tax,
        acquisition_shipping=acquisition_shipping,
        other_mandatory_costs=other_mandatory_costs,
        transferability_status=transferability_status,
        availability_status=availability_status,
        evidence_refs=_references(data, "evidence_refs"),
    )


def _parse_comp(data: dict[str, Any]) -> ResaleComp:
    sale_state = _required_text(data, "sale_state")
    if sale_state not in {"completed", "asking", "unknown"}:
        raise ValueError("sale_state must be completed, asking, or unknown")
    shipping_included = data.get("shipping_included")
    if not isinstance(shipping_included, bool):
        raise ValueError("shipping_included must be a boolean")
    realized_price = _decimal(data, "realized_price")
    shipping_amount = _decimal(data, "shipping_amount", "0")
    if realized_price < ZERO or shipping_amount < ZERO:
        raise ValueError("realized_price and shipping_amount cannot be negative")
    return ResaleComp(
        comp_id=_required_text(data, "comp_id"),
        source_id=_required_text(data, "source_id"),
        product_id=_required_text(data, "product_id"),
        variant=_required_text(data, "variant"),
        condition=_required_text(data, "condition"),
        bundle_quantity=_positive_integer(data, "bundle_quantity"),
        sale_state=sale_state,
        sold_at=_date(data.get("sold_at"), "sold_at"),
        currency=_currency(data.get("currency"), "currency"),
        realized_price=realized_price,
        shipping_included=shipping_included,
        shipping_amount=shipping_amount,
        geography=_required_text(data, "geography"),
        evidence_refs=_references(data, "evidence_refs"),
    )


def _parse_assumptions(data: dict[str, Any]) -> Assumptions:
    fee_rate = _decimal(data, "marketplace_fee_rate")
    if fee_rate < ZERO or fee_rate >= Decimal("1"):
        raise ValueError("marketplace_fee_rate must be at least 0 and less than 1")
    money_fields = (
        "marketplace_fee_fixed", "outbound_shipping", "handling_cost",
        "return_reserve", "holding_cost", "minimum_base_profit",
    )
    money_values = {key: _decimal(data, key, "0") for key in money_fields}
    if any(value < ZERO for key, value in money_values.items() if key != "minimum_base_profit"):
        raise ValueError("cost assumptions must be non-negative")
    return Assumptions(
        assumption_set_id=_required_text(data, "assumption_set_id"),
        version=_required_text(data, "version"),
        currency=_currency(data.get("currency"), "assumption currency"),
        target_geography=_required_text(data, "target_geography"),
        marketplace_fee_rate=fee_rate,
        valuation_window_days=_positive_integer(data, "valuation_window_days"),
        freshness_threshold_days=_positive_integer(data, "freshness_threshold_days"),
        minimum_comparable_sales=_positive_integer(data, "minimum_comparable_sales"),
        **money_values,
    )


def _median(values: list[Decimal]) -> Decimal:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / Decimal("2")


def _fee(gross: Decimal, assumptions: Assumptions) -> Decimal:
    return _money(gross * assumptions.marketplace_fee_rate + assumptions.marketplace_fee_fixed)


def _scenario_profit(gross: Decimal, acquisition_cost: Decimal, assumptions: Assumptions) -> tuple[Decimal, Decimal]:
    net_proceeds = _money(
        gross - _fee(gross, assumptions) - assumptions.outbound_shipping
        - assumptions.handling_cost - assumptions.return_reserve
    )
    profit = _money(net_proceeds - acquisition_cost - assumptions.holding_cost)
    return net_proceeds, profit


def _offer_assessment(
    offer: RetailOffer,
    products: dict[str, Product],
    comps: list[ResaleComp],
    assumptions: Assumptions,
    as_of: date,
) -> dict[str, Any]:
    rejected: list[str] = []
    unknown: list[str] = []
    product = products.get(offer.product_id)
    if product is None:
        unknown.append("PRODUCT_NOT_FOUND")

    if offer.currency != assumptions.currency:
        rejected.append("CURRENCY_MISMATCH")
    if offer.availability_status == "unavailable":
        rejected.append("OFFER_UNAVAILABLE")
    elif offer.availability_status == "unknown":
        unknown.append("AVAILABILITY_UNCONFIRMED")
    if offer.discount_status == "restricted":
        rejected.append("DISCOUNT_RESTRICTED")
    elif offer.discount_status == "unknown":
        unknown.append("DISCOUNT_TERMS_UNKNOWN")
    if offer.transferability_status == "restricted":
        rejected.append("TRANSFER_RESTRICTED")
    elif offer.transferability_status == "unknown":
        unknown.append("TRANSFERABILITY_UNKNOWN")

    if offer.valid_from is not None and as_of < offer.valid_from:
        rejected.append("OFFER_NOT_YET_VALID")
    if offer.valid_to is not None and as_of > offer.valid_to:
        rejected.append("OFFER_EXPIRED")
    age_days = (as_of - offer.observed_at).days
    if age_days < 0:
        unknown.append("OFFER_OBSERVED_IN_FUTURE")
    elif age_days > assumptions.freshness_threshold_days:
        unknown.append("OFFER_STALE")

    matching = [
        comp for comp in comps
        if comp.sale_state == "completed"
        and comp.product_id == offer.product_id
        and comp.variant == offer.variant
        and comp.condition == offer.condition
        and comp.bundle_quantity == offer.bundle_quantity
        and comp.currency == offer.currency == assumptions.currency
        and comp.geography == assumptions.target_geography
        and comp.sold_at <= as_of
        and (as_of - comp.sold_at).days <= assumptions.valuation_window_days
    ]
    if len(matching) < assumptions.minimum_comparable_sales:
        unknown.append("INSUFFICIENT_COMPARABLE_SALES")

    if rejected:
        status = "rejected"
        reasons = rejected + unknown
    elif unknown:
        status = "unknown"
        reasons = unknown
    else:
        status = "eligible"
        reasons = []

    result: dict[str, Any] = {
        "offer_id": offer.offer_id,
        "product_id": offer.product_id,
        "status": status,
        "rank": None,
        "ranked": False,
        "reason_codes": reasons,
        "as_of": as_of.isoformat(),
        "evidence_refs": list(offer.evidence_refs),
        "comparable_sale_ids": sorted(comp.comp_id for comp in matching),
        "comparable_sale_count": len(matching),
        "acquisition_cost": None,
        "resale_low": None,
        "resale_base": None,
        "resale_high": None,
        "net_proceeds_base": None,
        "estimated_profit_low": None,
        "estimated_profit_base": None,
        "estimated_profit_high": None,
        "return_on_acquisition_cost": None,
        "break_even_resale_value": None,
        "risk_flags": [],
    }
    if status != "eligible":
        return result

    acquisition_cost = _money(
        offer.displayed_price - offer.permitted_discount + offer.estimated_tax
        + offer.acquisition_shipping + offer.other_mandatory_costs
    )
    resale_values = [_money(comp.comparable_gross) for comp in matching]
    resale_low = min(resale_values)
    resale_base = _money(_median(resale_values))
    resale_high = max(resale_values)
    net_low, profit_low = _scenario_profit(resale_low, acquisition_cost, assumptions)
    net_base, profit_base = _scenario_profit(resale_base, acquisition_cost, assumptions)
    net_high, profit_high = _scenario_profit(resale_high, acquisition_cost, assumptions)
    break_even = _money(
        (acquisition_cost + assumptions.holding_cost + assumptions.marketplace_fee_fixed
         + assumptions.outbound_shipping + assumptions.handling_cost + assumptions.return_reserve)
        / (Decimal("1") - assumptions.marketplace_fee_rate)
    )

    result.update({
        "acquisition_cost": _money_text(acquisition_cost),
        "resale_low": _money_text(resale_low),
        "resale_base": _money_text(resale_base),
        "resale_high": _money_text(resale_high),
        "net_proceeds_base": _money_text(net_base),
        "estimated_profit_low": _money_text(profit_low),
        "estimated_profit_base": _money_text(profit_base),
        "estimated_profit_high": _money_text(profit_high),
        "return_on_acquisition_cost": (
            format(profit_base / acquisition_cost, ".6f") if acquisition_cost > ZERO else None
        ),
        "break_even_resale_value": _money_text(break_even),
        "cost_breakdown": {
            "displayed_price": _money_text(offer.displayed_price),
            "permitted_discount": _money_text(offer.permitted_discount),
            "estimated_tax": _money_text(offer.estimated_tax),
            "acquisition_shipping": _money_text(offer.acquisition_shipping),
            "other_mandatory_costs": _money_text(offer.other_mandatory_costs),
            "marketplace_fee_base": _money_text(_fee(resale_base, assumptions)),
            "outbound_shipping": _money_text(assumptions.outbound_shipping),
            "handling_cost": _money_text(assumptions.handling_cost),
            "return_reserve": _money_text(assumptions.return_reserve),
            "holding_cost": _money_text(assumptions.holding_cost),
        },
    })
    if profit_base < assumptions.minimum_base_profit:
        result["reason_codes"].append("BASE_PROFIT_BELOW_MINIMUM")
    else:
        result["ranked"] = True
    if profit_low < ZERO:
        result["risk_flags"].append("DOWNSIDE_SCENARIO_NEGATIVE")
    if len(matching) < 3:
        result["risk_flags"].append("SMALL_COMPARABLE_SAMPLE")
    return result


def evaluate_manifest(data: dict[str, Any], as_of_override: str | None = None) -> dict[str, Any]:
    """Evaluate one local, synthetic manifest and return a JSON-safe report."""
    if not isinstance(data, dict):
        raise ValueError("manifest must be a JSON object")
    if data.get("source_mode") != "synthetic_local":
        raise ValueError("source_mode must be synthetic_local; external sources are disabled")
    if data.get("schema_version") != "1":
        raise ValueError("schema_version must be '1'")
    as_of_value = as_of_override or data.get("as_of")
    as_of = _date(as_of_value, "as_of")

    product_records = [_parse_product(item) for item in _record_list(data, "products")]
    products = {item.product_id: item for item in product_records}
    if len(products) != len(product_records):
        raise ValueError("product_id values must be unique")
    offers = [_parse_offer(item) for item in _record_list(data, "offers")]
    if len({item.offer_id for item in offers}) != len(offers):
        raise ValueError("offer_id values must be unique")
    comps = [_parse_comp(item) for item in _record_list(data, "resale_comps")]
    if len({item.comp_id for item in comps}) != len(comps):
        raise ValueError("comp_id values must be unique")
    assumptions_data = data.get("assumptions")
    if not isinstance(assumptions_data, dict):
        raise ValueError("assumptions must be an object")
    assumptions = _parse_assumptions(assumptions_data)

    results = [
        _offer_assessment(offer, products, comps, assumptions, as_of)
        for offer in offers
    ]
    ranked = sorted(
        (item for item in results if item["ranked"]),
        key=lambda item: (-Decimal(item["estimated_profit_base"]), item["offer_id"]),
    )
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    results.sort(key=lambda item: item["offer_id"])

    status_counts = {
        status: sum(item["status"] == status for item in results)
        for status in ("eligible", "rejected", "unknown")
    }
    report_body = {
        "engine_version": ENGINE_VERSION,
        "as_of": as_of.isoformat(),
        "assumption_set_id": assumptions.assumption_set_id,
        "assumption_version": assumptions.version,
        "source_version": _required_text(data, "source_version"),
        "attempted_count": len(results),
        "status_counts": status_counts,
        "ranked_count": len(ranked),
        "assessments": results,
    }
    canonical = json.dumps(report_body, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    run_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return {
        "run": {
            "run_id": run_hash[:16],
            "output_hash": run_hash,
            "engine_version": ENGINE_VERSION,
            "as_of": as_of.isoformat(),
            "source_version": report_body["source_version"],
            "assumption_set_id": assumptions.assumption_set_id,
            "assumption_version": assumptions.version,
            "attempted_count": len(results),
            "status_counts": status_counts,
            "ranked_count": len(ranked),
        },
        "ranked_opportunities": ranked,
        "assessments": results,
    }


def backtest_manifest(data: dict[str, Any], as_of_dates: list[str]) -> dict[str, Any]:
    """Replay snapshots using only offers and sales known by each evaluation date."""
    if not isinstance(as_of_dates, list) or not as_of_dates:
        raise ValueError("backtest requires at least one evaluation date")
    parsed_dates = [_date(value, "backtest date") for value in as_of_dates]
    if any(value is None for value in parsed_dates):
        raise ValueError("backtest dates must be ISO dates")
    dates = [value for value in parsed_dates if value is not None]
    if dates != sorted(set(dates)):
        raise ValueError("backtest dates must be unique and in ascending order")

    offers = _record_list(data, "offers")
    parsed_offers = [(_parse_offer(offer), offer) for offer in offers]
    runs = []
    for as_of in dates:
        snapshot = dict(data)
        snapshot["offers"] = [
            raw_offer for offer, raw_offer in parsed_offers
            if offer.observed_at <= as_of
        ]
        runs.append(evaluate_manifest(snapshot, as_of.isoformat()))

    return {
        "backtest": {
            "source_version": _required_text(data, "source_version"),
            "evaluation_dates": [value.isoformat() for value in dates],
            "no_look_ahead": True,
        },
        "runs": runs,
    }