"""Streamlit entry point for the Meridian committee review."""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from ai_review import EVIDENCE, build_prompt, request_review, validate_review
from dashboard import (
    render_committee,
    render_evidence,
    render_header,
    render_price_context,
    render_risk,
    render_summary,
    render_valuation,
    update_system_card,
)
from decision import analyze
from project1_fcff import SAVED_MARKET_PRICE

SAVED_REVIEW = Path(__file__).parent / "docs" / "ai-review-baseline.json"
PRICE_KEY = "comparison_price"
DEFER = "Defer system-use approval pending an evidence-checked diligence review."
REVISE = "Revise before committee use. Resolve the recorded diligence item."


def capture_review(screen_key, raw, route, model, captured_at=None):
    st.session_state["ai_review"] = (
        screen_key, raw, route, model, captured_at or datetime.now(timezone.utc).isoformat()
    )


def review_controls(result, screen_key, prompt):
    api, replay = st.columns(2)
    if api.button("Request Purdue GenAI Studio review"):
        st.session_state.pop("ai_review", None)
        try:
            with st.spinner("Requesting a diligence question from Purdue GenAI Studio…"):
                raw = request_review(prompt)
            capture_review(screen_key, raw, "Purdue GenAI Studio API", os.environ["GENAI_MODEL"])
        except ValueError as exc:
            st.error(str(exc))

    if result["input_type"] == "Saved reference" and replay.button("Replay saved manual review"):
        st.session_state.pop("ai_review", None)
        try:
            saved = json.loads(SAVED_REVIEW.read_text(encoding="utf-8"))
            if saved["exact_prompt"] != prompt:
                raise ValueError("The saved review belongs to a different evidence packet.")
            capture_review(screen_key, saved["raw_output"], "Saved manual review replay",
                           saved["model"], saved["captured_utc"])
        except (OSError, KeyError, ValueError) as exc:
            st.error(f"Could not load the saved manual review. {exc}")

    with st.expander("Manual review prompt and input"):
        st.caption("If the API is unavailable, send this exact prompt through the manual protocol.")
        st.code(prompt, language=None)
        with st.form(f"manual_{screen_key}"):
            manual_model = st.text_input("Model shown in the manual review tool")
            manual = st.text_area("Paste the exact model output")
            if st.form_submit_button("Validate pasted review"):
                st.session_state.pop("ai_review", None)
                if manual_model.strip() and manual.strip():
                    capture_review(screen_key, manual, "Manual", manual_model.strip())
                else:
                    st.error("Enter the model name and paste its response.")


def render_review(result):
    st.subheader("System review")
    st.write("Ask the model to prioritize a diligence question, then verify its reasoning and record your disposition.")
    st.caption("The AI review affects the system-use recommendation. The portfolio action follows the finance gates.")
    prompt = build_prompt(result)
    screen_key = hashlib.sha256(prompt.encode()).hexdigest()
    review_controls(result, screen_key, prompt)

    review_key, raw, route, model, captured_at = st.session_state.get("ai_review", (None,) * 5)
    if review_key != screen_key:
        st.info(DEFER)
        return "Defer"

    record = {"review_captured_utc": captured_at, "route": route, "model": model,
              "evidence_packet_sha256": screen_key, "exact_prompt": prompt, "raw_output": raw}
    st.caption(f"{route} · {model}")
    try:
        review = validate_review(raw)
    except ValueError as exc:
        st.error(str(exc))
        record.update(guard="rejected", guard_reason=str(exc))
    else:
        record.update(guard="passed", parsed_review=review)
        with st.container(border=True):
            st.caption(f"Evidence {review['evidence_id']} · {EVIDENCE[review['evidence_id']]}")
            st.text(review["question"])
            st.text(review["reason"])
            st.caption("The response passed the format guard. Check the material claim independently.")

    review_id = hashlib.sha256(f"{screen_key}\n{captured_at}\n{raw}".encode()).hexdigest()
    options = ("Accept", "Modify", "Reject") if record["guard"] == "passed" else ("Reject",)
    disposition = st.selectbox("Analyst disposition", options, index=None, key=f"disposition_{review_id}")
    state = "Defer"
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
                state = "Revise"
                st.markdown("**Diligence to close**")
                st.text(close_item.strip())

    recommendation = REVISE if state == "Revise" else DEFER
    record["system_recommendation"] = recommendation
    st.info(recommendation)
    st.download_button("Download review record", json.dumps(record, indent=2),
                       "ai-review-record.json", "application/json", on_click="ignore")
    return state


def reset_price():
    st.session_state[PRICE_KEY] = SAVED_MARKET_PRICE


def main():
    st.set_page_config(page_title="Meridian | Ford allocation review", layout="wide")
    render_header()
    st.session_state.setdefault(PRICE_KEY, SAVED_MARKET_PRICE)
    with st.form("price_screen", border=False):
        price_control, run, reset = st.columns([3, 1.05, 1.05], vertical_alignment="bottom")
        price = price_control.number_input(
            "Ford comparison price (USD per share)", value=None, step=0.01,
            format="%.2f", key=PRICE_KEY
        )
        run.form_submit_button("Run screen", type="primary", width="stretch")
        reset.form_submit_button("Reset saved price", on_click=reset_price, width="stretch")

    try:
        result = analyze(price)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    render_price_context(result)
    system_card = render_summary(result)
    committee, valuation, risk, diligence, evidence = st.tabs(
        ["Committee brief", "Valuation", "Portfolio risk", "AI diligence", "Evidence"]
    )
    with committee:
        render_committee(result)
    with valuation:
        render_valuation(result)
    with risk:
        render_risk(result)
    with diligence:
        state = render_review(result)
    with evidence:
        snapshot = "baseline" if result["input_type"] == "Saved reference" else "hypothetical"
        st.download_button(
            "Download current run", json.dumps(result, indent=2, allow_nan=False) + "\n",
            f"meridian-{snapshot}.json", "application/json", on_click="ignore"
        )
        render_evidence()
    update_system_card(system_card, state)


if __name__ == "__main__":
    main()
