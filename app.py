"""Streamlit interface for the integrated capstone."""

import hashlib
import json
import os
from datetime import datetime, timezone

import streamlit as st

from ai_review import EVIDENCE, build_prompt, request_review, validate_review
from decision import analyze
from project1_fcff import SAVED_MARKET_PRICE

st.set_page_config(page_title="Meridian | Ford allocation screen", layout="wide")
st.title("Ford allocation screen")
st.caption("Meridian Foundation Reserve · Paper portfolio · Education only")
with st.form("price_screen"):
    price = st.number_input("Ford reference price (USD per share)", value=SAVED_MARKET_PRICE,
                            step=0.01, format="%.2f")
    st.form_submit_button("Run screen")

try:
    result = analyze(price)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.caption(f"{result['input_type']} · Historical reference date {result['price_reference_date']}")
allocation = result["maximum_paper_weight"]
st.header("Action")
st.write("Consider a three-cycle paper trial up to 5% if separately authorized."
         if allocation else "Defer the Ford paper tilt. Retain the paper benchmark.")
columns = st.columns(3)
columns[0].metric("Ford paper weight ceiling", f"{allocation:.0%}")
columns[1].metric("Paper benchmark", "65% SGOV / 35% VT")
columns[2].metric("Base terminal PV / industrial EV", f"{result['base_terminal_value_share']:.1%}")
st.table([{"Case": row["case"], "Value per share": f"${row['value_per_share']:.2f}",
           "Ford repricing": f"{row['ford_price_change']:+.2%}",
           "Incremental portfolio effect": f"{row['incremental_portfolio_effect'] * 10000:+.1f} bp"}
          for row in result["scenarios"]])
st.caption("Isolated repricing to modeled value. SGOV and VT are held flat.")
policy = result["policy"]
gate_labels = {
    "base_upside": f"Base upside at least {policy['minimum_base_upside']:.0%}",
    "low_value_floor": "Low valuation strictly above the comparison price",
    "incremental_loss_budget": f"Incremental loss at most {policy['maximum_incremental_loss'] * 10000:g} bp",
    "reserve_floor": f"SGOV weight at least {policy['minimum_reserve_weight']:.0%}",
}
for gate, passed in result["gates"].items():
    st.write(f"{gate_labels[gate]} · {'Pass' if passed else 'Fail'}")
with st.expander("Valuation inputs and base equity bridge"):
    st.json(result["valuation_inputs"], expanded=False)
    st.json(result["base_equity_bridge_usd_millions"])

st.header("System review")
prompt = build_prompt(result)
screen_key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
st.caption("Use the model to prioritize one unresolved diligence issue. "
           "Check its reasoning against the cited evidence before recording a disposition.")
with st.expander("Manual review prompt and input"):
    st.code(prompt, language=None)
    manual_model = st.text_input("Model shown in the manual review tool", key=f"model_{screen_key}")
    manual = st.text_area("Paste the exact model output", key=f"manual_{screen_key}")
    if st.button("Validate pasted review"):
        st.session_state.pop("ai_review", None)
        if manual_model.strip():
            st.session_state["ai_review"] = (screen_key, manual, "Manual", manual_model.strip(),
                                             datetime.now(timezone.utc).isoformat())
        else:
            st.error("Enter the model shown in the manual review tool.")

if st.button("Request Purdue GenAI Studio review"):
    st.session_state.pop("ai_review", None)
    try:
        raw = request_review(prompt)
        st.session_state["ai_review"] = (screen_key, raw, "Purdue GenAI Studio API",
                                         os.environ["GENAI_MODEL"], datetime.now(timezone.utc).isoformat())
    except ValueError as exc:
        st.error(str(exc))

review_key, raw, route, model, reviewed_at = st.session_state.get("ai_review", (None,) * 5)
system_recommendation = "Defer system-use approval pending an evidence-checked diligence review."
if review_key == screen_key:
    record = {"review_captured_utc": reviewed_at, "route": route, "model": model,
              "exact_prompt": prompt, "raw_output": raw}
    try:
        review = validate_review(raw)
    except ValueError as exc:
        st.error(str(exc))
        record.update(guard="rejected", guard_reason=str(exc))
    else:
        record.update(guard="passed", parsed_review=review)
        st.text(EVIDENCE[review["evidence_id"]])
        st.text(review["question"])
        st.text(review["reason"])
    review_id = hashlib.sha256(f"{reviewed_at}\n{raw}".encode()).hexdigest()
    options = ("Accept", "Modify", "Reject") if record["guard"] == "passed" else ("Reject",)
    disposition = st.selectbox("Analyst disposition", options, index=None,
                               key=f"disposition_{review_id}")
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
                system_recommendation = "Revise before committee use. Resolve the recorded diligence item."
                st.subheader("Diligence to close")
                st.text(close_item.strip())
    record["system_recommendation"] = system_recommendation
    st.download_button("Download review record", json.dumps(record, indent=2),
                       "ai-review-record.json", "application/json")
st.info(system_recommendation)
