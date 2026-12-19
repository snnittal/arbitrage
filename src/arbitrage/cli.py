"""Command-line interface for offline synthetic evaluation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import backtest_manifest, evaluate_manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="arbitrage")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("evaluate", "evaluate a local synthetic manifest"),
        ("report", "summarize assessments from a local synthetic manifest"),
        ("explain", "explain one offer assessment"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--source", required=True, type=Path, help="path to a local JSON manifest")
        command.add_argument("--as-of", help="ISO date override; defaults to the manifest date")
        command.add_argument("--output", type=Path, help="write output to this local path")
        if name == "report":
            command.add_argument("--format", choices=("text", "json"), default="text")
        if name == "explain":
            command.add_argument("--offer-id", required=True, help="offer identifier to explain")

    backtest = commands.add_parser("backtest", help="replay dated local synthetic snapshots")
    backtest.add_argument("--source", required=True, type=Path, help="path to a local JSON manifest")
    backtest.add_argument("--dates", nargs="+", required=True, help="ascending ISO evaluation dates")
    backtest.add_argument("--output", type=Path, help="write JSON history to this local path")
    return parser


def _read_manifest(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as source_file:
        return json.load(source_file, parse_float=str)


def _render_explanation(assessment: dict) -> str:
    lines = [
        f"Offer: {assessment['offer_id']}",
        f"Status: {assessment['status']}",
        f"As of: {assessment['as_of']}",
        f"Reasons: {', '.join(assessment['reason_codes']) or 'none'}",
        f"Comparable completed sales: {assessment['comparable_sale_count']}",
        f"Evidence: {', '.join(assessment['evidence_refs']) or 'none'}",
    ]
    if assessment["rank"] is not None:
        lines.append(f"Rank: {assessment['rank']}")
    if assessment["acquisition_cost"] is not None:
        lines.extend([
            f"Acquisition cost: {assessment['acquisition_cost']}",
            "Resale scenarios (low/base/high): "
            f"{assessment['resale_low']} / {assessment['resale_base']} / {assessment['resale_high']}",
            "Profit scenarios (low/base/high): "
            f"{assessment['estimated_profit_low']} / {assessment['estimated_profit_base']} / "
            f"{assessment['estimated_profit_high']}",
            f"Break-even resale: {assessment['break_even_resale_value']}",
            f"Cost breakdown: {json.dumps(assessment['cost_breakdown'], sort_keys=True)}",
        ])
    lines.append(f"Risk flags: {', '.join(assessment['risk_flags']) or 'none'}")
    return "\n".join(lines) + "\n"


def _render_report(report: dict) -> str:
    run = report["run"]
    counts = run["status_counts"]
    lines = [
        f"Assessment run {run['run_id']} as of {run['as_of']}",
        f"Evaluated: {run['attempted_count']} | Eligible: {counts['eligible']} | "
        f"Rejected: {counts['rejected']} | Unknown: {counts['unknown']}",
        f"Ranked candidates: {run['ranked_count']}",
    ]
    for item in report["ranked_opportunities"]:
        lines.append(
            f"  #{item['rank']} {item['offer_id']} | base profit {item['estimated_profit_base']} | "
            f"downside {item['estimated_profit_low']} | comps {item['comparable_sale_count']}"
        )
    unranked = [item for item in report["assessments"] if not item["ranked"]]
    if unranked:
        lines.append("Not ranked:")
        for item in unranked:
            lines.append(f"  {item['offer_id']} | {item['status']} | {', '.join(item['reason_codes']) or 'below rank threshold'}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        manifest = _read_manifest(args.source)
        if args.command == "backtest":
            result = backtest_manifest(manifest, args.dates)
            rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
        else:
            report = evaluate_manifest(manifest, args.as_of)
            if args.command == "explain":
                assessment = next(
                    (item for item in report["assessments"] if item["offer_id"] == args.offer_id),
                    None,
                )
                if assessment is None:
                    raise ValueError(f"offer_id not found: {args.offer_id}")
                rendered = _render_explanation(assessment)
            elif args.command == "report" and args.format == "text":
                rendered = _render_report(report)
            else:
                rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
        if args.output is None:
            sys.stdout.write(rendered)
        else:
            args.output.write_text(rendered, encoding="utf-8")
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"arbitrage: {error}", file=sys.stderr)
        return 2
    return 0