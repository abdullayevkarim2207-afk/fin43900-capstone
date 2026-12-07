"""Committee, valuation, portfolio-risk and evidence views."""

import json
from datetime import date
from html import escape
from pathlib import Path

import altair as alt
import streamlit as st

from decision import ILLUSTRATIVE_SHOCKS, compare_portfolios
from project1_fcff import (
    COMPANY_INTEREST,
    SAVED_MARKET_PRICE,
    SCENARIOS,
    SHARES,
    TAX_RATE,
    YEARS,
    forecast_fcff,
    value_for_rates,
)

STYLES = Path(__file__).parent / "assets" / "dashboard.css"
REPO = "https://github.com/abdullayevkarim2207-afk/fin43900-capstone"
PRIOR = "https://github.com/abdullayevkarim2207-afk/Ticker---reserach-/blob/921c7cd"
FORD_10K = "https://www.sec.gov/Archives/edgar/data/37996/000003799626000015/f-20251231.htm"
FORD_10Q = "https://www.sec.gov/Archives/edgar/data/37996/000003799626000156/f-20260630.htm"
CASE_ORDER = ["Low", "Base", "High"]
TICKER_COLORS = {"SGOV": "#397888", "VT": "#225670", "F": "#bd692f"}
SYSTEM_TEXT = {
    "Defer": ("Defer system-use approval", "Complete the evidence check and record an AI diligence disposition."),
    "Revise": ("Revise before committee use", "Resolve the recorded diligence item before returning for approval."),
}


def render_header():
    st.html(STYLES)
    st.html("""
    <header class="meridian-header">
        <div>
            <p class="meridian-brand">Meridian Foundation Reserve</p>
            <h1>Ford allocation review</h1>
            <p class="meridian-purpose">Should the committee fund a 5% Ford position from its global equity sleeve?</p>
        </div>
        <div class="meridian-snapshot">
            <strong>F · Ford Motor Company</strong>
            Paper portfolio · Education only
        </div>
    </header>
    """)


def render_price_context(result):
    date_label = date.fromisoformat(result["price_reference_date"]).strftime("%b %d, %Y")
    if result["input_type"] == "Saved reference":
        label = f"Historical reference · {date_label} · Ford USD {result['price']:.2f} per share"
    else:
        label = f"Hypothetical price · Saved reference was USD {SAVED_MARKET_PRICE:.2f} on {date_label}"
    st.caption(label)


def decision_card(label, title, reason, deferred):
    style = " meridian-card--defer" if deferred else ""
    return f"""
    <section class="meridian-card{style}">
        <p class="meridian-eyebrow">{escape(label)}</p>
        <h2>{escape(title)}</h2>
        <p>{escape(reason)}</p>
    </section>
    """


def render_summary(result):
    allocation = result["maximum_paper_weight"]
    low, base, _ = result["scenarios"]
    portfolio, system = st.columns(2)
    action_detail = (
        "Consider up to 5% for three monthly paper reviews, subject to committee authorization."
        if allocation else "Retain the 65% SGOV / 35% VT paper benchmark for three monthly reviews."
    )
    portfolio.html(decision_card("Portfolio action", result["screen_action"], action_detail, not allocation))
    system_card = system.empty()

    ceiling, value, upside, loss = st.columns(4)
    ceiling.metric("Ford paper weight ceiling", f"{allocation:.0%}")
    value.metric("Base modeled value", f"${base['value_per_share']:,.2f}")
    upside.metric("Base upside to price", f"{base['ford_price_change']:+.1%}")
    loss.metric("Low-case incremental loss", f"{max(0.0, -low['incremental_portfolio_effect']) * 10000:.1f} bp")
    return system_card


def update_system_card(card, state):
    title, detail = SYSTEM_TEXT[state]
    card.html(decision_card("System use", title, detail, state == "Defer"))


def render_valuation_chart(result):
    rows = [{"case": row["case"], "value": row["value_per_share"]} for row in result["scenarios"]]
    bars = alt.Chart(alt.Data(values=rows)).mark_bar(cornerRadiusEnd=4, size=18).encode(
        x=alt.X("value:Q", title="Modeled equity per share (USD)",
                axis=alt.Axis(format="$.0f", tickCount=6)),
        y=alt.Y("case:N", title=None, sort=CASE_ORDER, axis=alt.Axis(labelPadding=8)),
        color=alt.Color("case:N", legend=None,
                        scale=alt.Scale(domain=CASE_ORDER, range=["#a6663e", "#137765", "#376483"])),
        tooltip=[alt.Tooltip("case:N", title="Case"),
                 alt.Tooltip("value:Q", title="Modeled value", format="$.2f")],
    )
    quote = alt.Chart(alt.Data(values=[{"quote": result["price"]}])).mark_rule(
        stroke="#243b4a", strokeWidth=2, strokeDash=[4, 4]
    ).encode(x="quote:Q", tooltip=alt.Tooltip("quote:Q", title="Comparison price", format="$.2f"))
    chart = (bars + quote).properties(
        height=117, description="Ford low, base, and high equity values against the selected comparison price."
    ).configure_view(stroke=None).configure_axis(gridColor="#dae5e6", labelColor="#304b58",
                                                  titleColor="#304b58")
    st.altair_chart(chart, width="stretch", theme=None)
    st.caption(f"Dashed line at the USD {result['price']:,.2f} comparison price.")


def render_scenario_table(result):
    rows = []
    for row in result["scenarios"]:
        name = row["case"]
        repricing = row["ford_price_change"]
        impact = row["incremental_portfolio_effect"] * 10000
        style = ' class="selected"' if name == "Base" else ""
        sign = ' class="negative"' if impact < 0 else ""
        rows.append(f"""
        <tr{style}>
            <th scope="row">{escape(name)}</th>
            <td>${row['value_per_share']:.2f}</td>
            <td{sign}>{repricing:+.2%}</td>
            <td{sign}>{impact:+.1f} bp</td>
        </tr>
        """)
    st.html(f"""
    <div class="meridian-table-wrap">
        <table class="meridian-table" aria-label="Ford valuation cases and relative portfolio impact">
            <thead><tr><th scope="col">Case</th><th scope="col">Value / share</th>
                <th scope="col">Ford repricing</th><th scope="col">Portfolio impact</th></tr></thead>
            <tbody>{''.join(rows)}</tbody>
        </table>
    </div>
    """)
    st.caption("Impact compares the 5% Ford candidate with the benchmark while VT and SGOV are held flat.")


def render_gates(result):
    low, base, _ = result["scenarios"]
    policy = result["policy"]
    cards = {
        "base_upside": (f"Base upside ≥ {policy['minimum_base_upside']:.0%}",
                        f"Modeled upside {base['ford_price_change']:+.1%}"),
        "low_value_floor": ("Low value > comparison price",
                            f"Low USD {low['value_per_share']:.4f} vs price USD {result['price']:.2f}"),
        "incremental_loss_budget": (f"Incremental loss ≤ {policy['maximum_incremental_loss'] * 10000:g} bp",
                                    f"Isolated low case {max(0, -low['incremental_portfolio_effect']) * 10000:.1f} bp loss"),
        "reserve_floor": (f"SGOV weight ≥ {policy['minimum_reserve_weight']:.0%}",
                          f"Candidate holds {result['candidate_weights']['SGOV']:.0%} SGOV"),
    }
    rows = []
    for gate, (label, observed) in cards.items():
        passed = result["gates"][gate]
        style = "" if passed else " meridian-gate--fail"
        rows.append(f"""
        <div class="meridian-gate{style}">
            <div><strong>{escape(label)}</strong><p>{escape(observed)}</p></div>
            <span class="meridian-pill">{'Pass' if passed else 'Fail'}</span>
        </div>
        """)
    st.html(f'<div class="meridian-gates">{"".join(rows)}</div>')


def render_committee(result):
    scenarios, gates = st.columns([1.52, 1], gap="medium")
    with scenarios.container(border=True):
        st.subheader("Valuation scenarios")
        render_valuation_chart(result)
        render_scenario_table(result)
    with gates.container(border=True):
        st.subheader("Entry gates")
        render_gates(result)
        st.caption("The benchmark stays in place whenever an entry gate fails.")

    with st.expander("Committee conditions and reversal triggers"):
        st.markdown(
            "Refresh the quote and filings at each of the three monthly reviews. "
            "Reopen a paper trial up to 5% only when all entry gates pass, the committee accepts "
            "a calibrated joint stress and the analyst closes the recorded diligence item. "
            "Return to 0% at the next paper review if a condition fails."
        )
        st.markdown(
            "Before approving the system, require an independent cold run, source reconciliation, "
            "a calibrated joint stress with an explicit total-loss tolerance, and a disposition "
            "of the model's diligence question."
        )


def render_valuation(result):
    st.subheader("Ford industrial cash flow and equity bridge")
    operating, equity = st.columns([1.08, 1], gap="medium")
    with operating.container(border=True):
        st.markdown("**Forecast inputs** · USD millions unless noted")
        cash_flows = {case.name: forecast_fcff(case) for case in SCENARIOS}
        assumptions = [
            ("Adjusted FCF", [f"{case.adjusted_fcf:,.0f}" for case in SCENARIOS]),
            ("Credit distributions", [f"{case.ford_credit_distribution:,.0f}" for case in SCENARIOS]),
            (f"{YEARS[0]} industrial FCFF", [f"{cash_flows[name][0]:,.1f}" for name in CASE_ORDER]),
            (f"{YEARS[-1]} industrial FCFF", [f"{cash_flows[name][-1]:,.1f}" for name in CASE_ORDER]),
            ("WACC", [f"{case.wacc:.0%}" for case in SCENARIOS]),
            ("Terminal growth", [f"{case.terminal_growth:.1%}" for case in SCENARIOS]),
            ("Ford Credit P/B", [f"{case.ford_credit_equity_multiple:.1f}×" for case in SCENARIOS]),
        ]
        st.table([{"Input": label, **dict(zip(CASE_ORDER, values))} for label, values in assumptions])
        st.caption(
            f"Starting industrial FCFF = adjusted FCF − Ford Credit distributions + "
            f"USD {COMPANY_INTEREST:,.1f}M interest × (1 − {TAX_RATE:.0%})."
        )
        st.markdown("**Base valuation sensitivity** · USD per share")
        growth_rates = (0.02, 0.025, 0.03)
        sensitivity = [
            {"WACC": f"{rate:.0%}", **{
                f"g = {growth:.1%}": f"${value_for_rates(rate, growth):.2f}" for growth in growth_rates
            }}
            for rate in (0.09, 0.10, 0.11)
        ]
        st.table(sensitivity)
        st.caption("Base operating cash flow and the Ford Credit equity multiple are held fixed.")
    with equity.container(border=True):
        st.markdown("**Base enterprise-to-equity bridge** · USD millions")
        bridge = result["base_equity_bridge_usd_millions"]
        bridge_lines = [
            ("Industrial enterprise value", bridge["industrial_ev"]),
            ("Excess Company cash", bridge["excess_company_cash"]),
            ("Company debt", -bridge["company_debt"]),
            ("Ford Credit equity value", bridge["ford_credit_equity"]),
            ("Pension and OPEB deficits", -bridge["pension_and_opeb_deficit"]),
            ("Noncontrolling interest", -bridge["noncontrolling_interest"]),
            ("Common equity value", bridge["common_equity"]),
        ]
        st.table([{"Bridge item": label, "USD millions": f"{amount:,.1f}"}
                  for label, amount in bridge_lines])
        st.caption(f"USD {bridge['common_equity']:,.1f}M ÷ {SHARES:,.0f}M shares "
                   f"= USD {bridge['value_per_share']:.2f} per share.")
        st.caption(f"Discounted terminal value is {result['base_terminal_value_share']:.1%} "
                   "of base industrial enterprise value.")


def render_funding(result):
    weight_sets = {"Benchmark": result["benchmark_weights"], "Ford candidate": result["candidate_weights"]}
    tracks = []
    for name, weights in weight_sets.items():
        segments = "".join(
            f'<span style="flex-basis:{weights[ticker]:.0%};background:{color}"></span>'
            for ticker, color in TICKER_COLORS.items() if weights[ticker]
        )
        label = ", ".join(f"{ticker} {weight:.0%}" for ticker, weight in weights.items())
        tracks.append(f"""
        <div>
            <div class="meridian-weight-title">{escape(name)} · {escape(label)}</div>
            <div class="meridian-weight-track" aria-hidden="true">{segments}</div>
        </div>
        """)
    st.html(f'<div class="meridian-weights">{"".join(tracks)}</div>')
    st.caption("The candidate funds Ford entirely from VT and leaves the reserve sleeve at 65%.")


def render_risk(result):
    with st.container(border=True):
        st.subheader("Portfolio funding")
        render_funding(result)

    with st.container(border=True):
        st.subheader("Joint stress")
        st.caption("Apply the same selected one-period moves to both portfolios. "
                   "The starting shocks are illustrative assumptions.")
        use_dcf = st.toggle("Use the valuation low case for Ford", key="stress_use_dcf")
        dcf_ford = result["scenarios"][0]["ford_price_change"]
        with st.form("joint_stress_form", border=False):
            ford, vt, sgov = st.columns(3)
            if use_dcf:
                ford.metric("Ford low-case repricing", f"{dcf_ford:+.2%}")
                ford_percent = dcf_ford * 100
            else:
                ford_percent = ford.number_input(
                    "Ford move (%)", value=ILLUSTRATIVE_SHOCKS["F"] * 100, step=1.0, format="%.2f",
                    min_value=-100.0, key="stress_ford"
                )
            vt_percent = vt.number_input(
                "VT move (%)", value=ILLUSTRATIVE_SHOCKS["VT"] * 100, step=1.0, format="%.2f",
                min_value=-100.0, key="stress_vt"
            )
            sgov_percent = sgov.number_input(
                "SGOV move (%)", value=ILLUSTRATIVE_SHOCKS["SGOV"] * 100, step=0.25, format="%.2f",
                min_value=-100.0, key="stress_sgov"
            )
            st.form_submit_button("Apply stress")
        if ford_percent is None or vt_percent is None or sgov_percent is None:
            st.error("Enter a move for each sleeve.")
            return
        ford_shock = dcf_ford if use_dcf else ford_percent / 100
        try:
            impact = compare_portfolios(ford_shock, vt_percent / 100, sgov_percent / 100)
        except ValueError as exc:
            st.error(str(exc))
            return

        benchmark, candidate, change = st.columns(3)
        benchmark.metric("Benchmark total return", f"{impact['benchmark_return']:+.2%}")
        candidate.metric("Candidate total return", f"{impact['candidate_return']:+.2%}")
        change.metric("Candidate minus benchmark", f"{impact['incremental_return'] * 10000:+.1f} bp")
        budget = result["policy"]["maximum_incremental_loss"] * 10000
        if impact["within_loss_budget"]:
            st.caption(f"Within the {budget:g} bp incremental loss limit under these selected shocks.")
        else:
            st.warning(f"The candidate loses {impact['incremental_loss'] * 10000:.1f} bp more than "
                       f"the benchmark, breaching the {budget:g} bp incremental budget.")
        st.caption("Both portfolios can lose money even if the incremental result passes. "
                   "The committee still needs an absolute loss tolerance and evidence for the shock magnitudes.")
        with st.expander("Stress arithmetic and download"):
            st.markdown(
                "Both returns use the sum of each sleeve weight times its selected move. "
                "With the same SGOV weight in both portfolios, the difference is "
                "`5% × (Ford move − VT move)`."
            )
            export = {
                "purpose": "Illustrative one-period stress, separate from entry gates",
                "ford_shock_source": "Valuation low case" if use_dcf else "Scenario input",
                "comparison_price_usd": result["price"],
                "reference_date": result["price_reference_date"],
                "benchmark_weights": result["benchmark_weights"],
                "candidate_weights": result["candidate_weights"],
                "maximum_incremental_loss": result["policy"]["maximum_incremental_loss"],
                **impact,
            }
            st.download_button("Download stress results", json.dumps(export, indent=2, allow_nan=False) + "\n",
                               "meridian-joint-stress.json", "application/json", on_click="ignore")


def render_evidence():
    st.subheader("Sources and decision boundary")
    st.markdown(
        "The quoted price is dated September 24, 2026. The portfolio comparator was assembled "
        "retrospectively using a later retrieval of historical prices. The app cannot establish "
        "what an investor would have known on the quote date or forecast returns."
    )
    st.markdown(
        f"- **Ford valuation.** Fiscal 2026 guidance and first-half Ford Credit distributions come from "
        f"the July 2026 filing. The bridge carries year-end 2025 balances and model assumptions. "
        f"[Ford Q2 2026 Form 10-Q]({FORD_10Q}) · [Ford FY2025 Form 10-K]({FORD_10K})\n"
        f"- **Reference price.** Project 1 saved USD {SAVED_MARKET_PRICE:.2f} as a historical comparison input. "
        f"The intraday observation still needs independent confirmation. [Project 1 case notes]({PRIOR}/project1_fcff.md)\n"
        f"- **Portfolio.** Project 2 supplied the 65% SGOV / 35% VT comparator and the weighted-return and "
        f"reserve calculations. [Project 2 portfolio code]({PRIOR}/portfolio.py)\n"
        f"- **Model limits.** The scenario values have no probabilities, reflect the stated assumptions, "
        f"and exclude trading costs, income and a convergence horizon. "
        f"[Validation and AI use]({REPO}/blob/main/docs/validation-and-ai-use.md)"
    )

    st.subheader("Review and submission records")
    st.table([
        {"Evidence": "Baseline and runs", "Where to find it": "Download this calculation or reproduce it from the README."},
        {"Evidence": "Cross-component failure", "Where to find it": "The tests verify that an invalid shared price stops the action."},
        {"Evidence": "AI trace and challenge", "Where to find it": "The AI diligence view replays the saved response and exports the disposition."},
        {"Evidence": "Locked changed input", "Where to find it": "Use the prediction template and the Locked Changed-Input Record in validation."},
        {"Evidence": "Committee and submission", "Where to find it": "The decision memo and manifest point to the submission artifacts."},
    ])
    st.markdown(
        f"[Decision memo]({REPO}/blob/main/docs/decision-memo.md) · "
        f"[Saved output]({REPO}/blob/main/visible-output.json) · "
        f"[Locked prediction template]({REPO}/blob/main/docs/changed-input-prediction.md) · "
        f"[Tests]({REPO}/blob/main/tests/test_capstone.py) · [Manifest]({REPO}/blob/main/manifest.csv) · "
        f"[Launch draft]({REPO}/blob/main/docs/launch-post.md) · "
        f"[Recording scripts]({REPO}/blob/main/docs/recording-guide.md)"
    )
