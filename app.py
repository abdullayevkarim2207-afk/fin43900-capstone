"""Streamlit interface for the integrated capstone."""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import altair as alt
import streamlit as st

from ai_review import EVIDENCE, build_prompt, request_review, validate_review
from decision import analyze
from project1_fcff import SAVED_MARKET_PRICE

SAVED_REVIEW = Path(__file__).parent / "docs" / "ai-review-baseline.json"
DEFER = "Defer system-use approval pending an evidence-checked diligence review."


def render_header():
    st.html("""
    <style>
        .stMainBlockContainer {max-width: 1160px; padding-top: 3rem; padding-bottom: 2rem}
        .meridian-header {background: #14263d; color: #fff; padding: 1.2rem 1.6rem;
                          border-radius: 1rem; border-left: 6px solid #59c5ae;}
        .meridian-header p {margin: 0; color: #d7e3f0; font-size: .95rem;}
        .meridian-header h1 {color: #fff; font-size: clamp(1.9rem, 4vw, 2.8rem);
                             line-height: 1.12; margin: 0; padding: .35rem 0 .5rem;}
        [data-testid="stMetric"] {padding: .8rem 1rem; background: #fff;
                                 border: 1px solid #dde5ee; border-radius: .7rem;}
        [data-testid="stMetricValue"] {font-size: 1.65rem;}
        [data-testid="stVerticalBlockBorderWrapper"] {background: #fff;}
        @media (max-width: 640px) {
            .stMainBlockContainer {padding-top: 2.25rem;}
            .meridian-header {padding: 1.1rem 1rem;}
        }
    </style>
    <header class="meridian-header">
        <p>Meridian Foundation Reserve</p>
        <h1>Ford allocation screen</h1>
        <p>Investment committee · Paper portfolio · Education only</p>
    </header>
    """)


def valuation_chart(result):
    rows = [{"case": row["case"], "value": row["value_per_share"]} for row in result["scenarios"]]
    bars = alt.Chart(alt.Data(values=rows)).mark_bar(cornerRadiusEnd=5, size=24).encode(
        x=alt.X("value:Q", title="Modeled equity value (USD per share)",
                axis=alt.Axis(format="$.0f", tickCount=5)),
        y=alt.Y("case:N", title=None, sort=["Low", "Base", "High"], axis=alt.Axis(labelPadding=10)),
        color=alt.Color("case:N", legend=None,
                        scale=alt.Scale(domain=["Low", "Base", "High"],
                                        range=["#9a562b", "#167b6c", "#27578a"])),
        tooltip=[alt.Tooltip("case:N", title="Case"),
                 alt.Tooltip("value:Q", title="Modeled value", format="$.2f")],
    )
    price = alt.Chart(alt.Data(values=[{"quote": result["price"]}])).mark_rule(
        stroke="#263d55", strokeWidth=2, strokeDash=[5, 4]
    ).encode(
        x="quote:Q", tooltip=alt.Tooltip("quote:Q", title="Comparison price", format="$.2f")
    )
    chart = (bars + price).properties(height=140).configure_view(stroke=None)
    st.altair_chart(chart, width="stretch", theme=None)
    st.caption(f"The dashed line is the comparison price of ${result['price']:,.2f}.")


def render_action(result):
    allocation = result["maximum_paper_weight"]
    st.subheader("Committee decision")
    action, system = st.columns(2)
    with action.container(border=True):
        st.caption("PORTFOLIO ACTION")
        st.markdown(f"**{result['screen_action']}**")
        st.write("Consider up to 5% for three paper review cycles, subject to committee authorization."
                 if allocation else "Retain the 65% SGOV / 35% VT paper benchmark.")
    with system.container(border=True):
        st.caption("SYSTEM USE")
        system_status = st.empty()
        system_detail = st.empty()

    measures = st.columns(3)
    measures[0].metric("Ford paper weight ceiling", f"{allocation:.0%}")
    measures[1].metric("Base modeled value", f"${result['scenarios'][1]['value_per_share']:,.2f}")
    measures[2].metric("Base modeled upside", f"{result['scenarios'][1]['ford_price_change']:+.1%}")
    return system_status, system_detail


def render_analysis(result):
    valuation, rules = st.columns([3, 2], gap="large")
    with valuation.container(border=True):
        st.subheader("Valuation scenarios")
        valuation_chart(result)
        st.table([{"Case": row["case"], "Value / share": f"${row['value_per_share']:.2f}",
                   "Ford repricing": f"{row['ford_price_change']:+.2%}",
                   "Portfolio impact": f"{row['incremental_portfolio_effect'] * 10000:+.1f} bp"}
                  for row in result["scenarios"]])
        st.caption("Impact is relative to the paper benchmark, with SGOV and VT held flat.")
    with rules.container(border=True):
        st.subheader("Decision gates")
        policy = result["policy"]
        low = result["scenarios"][0]
        observed = {
            "base_upside": f"{result['scenarios'][1]['ford_price_change']:+.1%}",
            "low_value_floor": f"USD {low['value_per_share']:.4f} vs {result['price']:.2f}",
            "incremental_loss_budget": f"{max(0.0, -low['incremental_portfolio_effect']) * 10000:.1f} bp loss",
            "reserve_floor": f"{result['candidate_weights']['SGOV']:.0%} SGOV",
        }
        gates = {
            "base_upside": f"Base upside ≥ {policy['minimum_base_upside']:.0%}",
            "low_value_floor": "Low value > comparison price",
            "incremental_loss_budget": f"Incremental loss ≤ {policy['maximum_incremental_loss'] * 10000:g} bp",
            "reserve_floor": f"SGOV weight ≥ {policy['minimum_reserve_weight']:.0%}",
        }
        for gate, label in gates.items():
            passed = result["gates"][gate]
            status = ":green-badge[Pass]" if passed else ":red-badge[Fail]"
            st.markdown(f"{status} **{label}**  \n{observed[gate]}")
        st.caption("Candidate funding shifts five percentage points from VT to Ford.")

    with st.expander("Valuation inputs and base equity bridge"):
        st.write(f"Discounted terminal value is {result['base_terminal_value_share']:.1%} "
                 "of base industrial enterprise value.")
        inputs, bridge = st.columns(2)
        inputs.markdown("**Valuation inputs**")
        inputs.json(result["valuation_inputs"], expanded=False)
        bridge.markdown("**Base equity bridge** · USD millions except per-share value")
        bridge.json(result["base_equity_bridge_usd_millions"])


def capture_review(screen_key, raw, route, model, captured_at=None):
    st.session_state["ai_review"] = (
        screen_key, raw, route, model, captured_at or datetime.now(timezone.utc).isoformat()
    )


def render_review(result):
    st.subheader("System review")
    st.caption("Use a model to prioritize one unresolved diligence question. "
               "Check its reasoning against the underlying evidence before recording a disposition.")
    prompt = build_prompt(result)
    screen_key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
    with st.expander("Manual review prompt and input"):
        st.code(prompt, language=None)
        manual_model = st.text_input("Model shown in the manual review tool", key=f"model_{screen_key}")
        manual = st.text_area("Paste the exact model output", key=f"manual_{screen_key}")
        if st.button("Validate pasted review"):
            st.session_state.pop("ai_review", None)
            if manual_model.strip():
                capture_review(screen_key, manual, "Manual", manual_model.strip())
            else:
                st.error("Enter the model shown in the manual review tool.")

    api, replay = st.columns(2)
    if api.button("Request Purdue GenAI Studio review"):
        st.session_state.pop("ai_review", None)
        try:
            raw = request_review(prompt)
            capture_review(screen_key, raw, "Purdue GenAI Studio API", os.environ["GENAI_MODEL"])
        except ValueError as exc:
            st.error(str(exc))

    if result["price"] == SAVED_MARKET_PRICE and replay.button("Replay saved manual review"):
        st.session_state.pop("ai_review", None)
        try:
            saved = json.loads(SAVED_REVIEW.read_text())
            if saved["exact_prompt"] != prompt:
                raise ValueError("The saved review belongs to a different evidence packet.")
            capture_review(screen_key, saved["raw_output"], "Saved manual review replay",
                           saved["model"], saved["captured_utc"])
        except (OSError, KeyError, ValueError) as exc:
            st.error(f"Could not load the saved manual review. {exc}")

    review_key, raw, route, model, captured_at = st.session_state.get("ai_review", (None,) * 5)
    if review_key != screen_key:
        return DEFER

    record = {"review_captured_utc": captured_at, "route": route, "model": model,
              "exact_prompt": prompt, "raw_output": raw}
    st.caption(f"{route} · {model}")
    try:
        review = validate_review(raw)
    except ValueError as exc:
        st.error(str(exc))
        record.update(guard="rejected", guard_reason=str(exc))
    else:
        record.update(guard="passed", parsed_review=review)
        with st.container(border=True):
            st.caption(EVIDENCE[review["evidence_id"]])
            st.text(review["question"])
            st.text(review["reason"])
    review_id = hashlib.sha256(f"{captured_at}\n{raw}".encode()).hexdigest()
    options = ("Accept", "Modify", "Reject") if record["guard"] == "passed" else ("Reject",)
    disposition = st.selectbox("Analyst disposition", options, index=None, key=f"disposition_{review_id}")
    recommendation = DEFER
    if disposition:
        rationale = st.text_area("Independent evidence checked and reason for disposition",
                                 key=f"reason_{review_id}")
        close_item = ""
        if disposition in ("Accept", "Modify"):
            close_item = st.text_area("Confirmed or corrected diligence question and evidence needed",
                                      key=f"closure_{review_id}")
        if rationale.strip() and (close_item.strip() or disposition == "Reject"):
            record.update(analyst_disposition=disposition, analyst_rationale=rationale.strip(),
                          analyst_diligence_item=close_item.strip())
            if close_item.strip():
                recommendation = "Revise before committee use. Resolve the recorded diligence item."
                st.subheader("Diligence to close")
                st.text(close_item.strip())
    record["system_recommendation"] = recommendation
    st.download_button("Download review record", json.dumps(record, indent=2),
                       "ai-review-record.json", "application/json")
    return recommendation


def main():
    st.set_page_config(page_title="Meridian | Ford allocation screen", layout="wide")
    render_header()
    with st.form("price_screen", border=False):
        price_control, run_control = st.columns([3, 1], vertical_alignment="bottom")
        price = price_control.number_input("Ford comparison price (USD per share)",
                                           value=SAVED_MARKET_PRICE, step=0.01, format="%.2f")
        run_control.form_submit_button("Run screen", type="primary", width="stretch")

    try:
        result = analyze(price)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    st.caption(f"{result['input_type']} · Historical reference date {result['price_reference_date']}")
    system_status, system_detail = render_action(result)
    render_analysis(result)
    with st.container(border=True):
        recommendation = render_review(result)
        st.info(recommendation)
    state, detail = recommendation.split(" ", 1)
    system_status.markdown(f"**{state}**")
    system_detail.write(detail[0].upper() + detail[1:])


if __name__ == "__main__":
    main()
