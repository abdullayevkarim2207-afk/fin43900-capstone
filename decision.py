"""Translate Ford equity values into a Meridian paper-portfolio decision."""

import argparse
import json
from math import isclose, isfinite

from portfolio import expected_return, reserve_eligible_weight
from project1_fcff import SAVED_MARKET_PRICE, SCENARIOS, evaluate

PRICE_DATE = "2026-09-24"
BENCHMARK = {"SGOV": 0.65, "VT": 0.35, "F": 0.0}
PAPER_TILT = {"SGOV": 0.65, "VT": 0.30, "F": 0.05}
BASE_UPSIDE_MIN = 0.15
RESERVE_MIN = 0.03
LOSS_BUDGET = 0.0025
ILLUSTRATIVE_SHOCKS = {"F": -0.30, "VT": -0.20, "SGOV": 0.0}


def validate_price(price):
    if price is None or not isfinite(price) or price <= 0:
        raise ValueError("The shared Ford price must be finite and positive.")


def compare_portfolios(ford_return, vt_return=0.0, sgov_return=0.0):
    """Apply a common one-period return vector to both fixed portfolios."""
    shocks = {"F": ford_return, "VT": vt_return, "SGOV": sgov_return}
    if not all(value is not None and isfinite(value) and value >= -1.0 for value in shocks.values()):
        raise ValueError("Enter finite sleeve returns of at least −100%.")
    sleeves = {ticker: {"expected_return": change} for ticker, change in shocks.items()}
    benchmark_return = expected_return(BENCHMARK, sleeves)
    candidate_return = expected_return(PAPER_TILT, sleeves)
    incremental_return = candidate_return - benchmark_return
    incremental_loss = max(0.0, -incremental_return)
    return {
        "shocks": shocks,
        "benchmark_return": benchmark_return,
        "candidate_return": candidate_return,
        "incremental_return": incremental_return,
        "incremental_loss": incremental_loss,
        "within_loss_budget": incremental_loss <= LOSS_BUDGET
        or isclose(incremental_loss, LOSS_BUDGET, rel_tol=0, abs_tol=1e-12),
    }


def screen(price, values):
    """Measure price convergence with both other sleeves held flat."""
    validate_price(price)
    low, base, high = (values[name] for name in ("Low", "Base", "High"))
    if not all(isfinite(value) for value in (low, base, high)) or not 0 <= low <= base <= high:
        raise ValueError("Ford equity values must be finite, nonnegative and ordered.")

    case_values = {"Low": low, "Base": base, "High": high}
    change_by_case = {name: value / price - 1 for name, value in case_values.items()}
    if not all(isfinite(change) for change in change_by_case.values()):
        raise ValueError("The shared Ford price is too small to calculate repricing.")
    comparisons = {name: compare_portfolios(change) for name, change in change_by_case.items()}
    rows = [{"case": name, "value_per_share": case_values[name], "ford_price_change": change_by_case[name],
             "incremental_portfolio_effect": comparison["incremental_return"]}
            for name, comparison in comparisons.items()]
    reserve = reserve_eligible_weight(PAPER_TILT, {"SGOV"})
    gates = {"base_upside": price <= base / (1 + BASE_UPSIDE_MIN),
             "low_value_floor": low > price,
             "incremental_loss_budget": comparisons["Low"]["within_loss_budget"],
             "reserve_floor": reserve >= RESERVE_MIN}
    can_consider_trial = all(gates.values())
    return {"price": price, "scenarios": rows, "gates": gates,
            "maximum_paper_weight": PAPER_TILT["F"] if can_consider_trial else 0.0,
            "screen_action": "Consider a paper trial" if can_consider_trial else "Defer the Ford tilt"}


def analyze(price=SAVED_MARKET_PRICE):
    validate_price(price)
    valuations = {case.name: evaluate(case) for case in SCENARIOS}
    result = screen(price, {name: case["bridge"]["value_per_share"]
                            for name, case in valuations.items()})
    return {"price_reference_date": PRICE_DATE,
            "input_type": "Saved reference" if price == SAVED_MARKET_PRICE else "Hypothetical price",
            **result, "benchmark_weights": BENCHMARK, "candidate_weights": PAPER_TILT,
            "policy": {"minimum_base_upside": BASE_UPSIDE_MIN, "minimum_reserve_weight": RESERVE_MIN,
                       "maximum_incremental_loss": LOSS_BUDGET, "low_value_strictly_above_price": True},
            "valuation_inputs": {
                case.name: {"adjusted_fcf_usd_millions": case.adjusted_fcf,
                            "ford_credit_distributions_usd_millions": case.ford_credit_distribution,
                            "fcff_growth": list(case.growth), "wacc": case.wacc,
                            "terminal_growth": case.terminal_growth,
                            "ford_credit_book_multiple": case.ford_credit_equity_multiple}
                for case in SCENARIOS
            },
            "base_terminal_value_share": valuations["Base"]["terminal_share"],
            "base_equity_bridge_usd_millions": valuations["Base"]["bridge"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--price", type=float, default=SAVED_MARKET_PRICE)
    args = parser.parse_args()
    try:
        print(json.dumps(analyze(args.price), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
