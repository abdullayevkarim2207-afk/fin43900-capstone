"""Generate and check an evidence-linked committee diligence question."""

import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen

URL = "https://genai.rcac.purdue.edu/api/chat/completions"
EVIDENCE = {
    "FCFF": "The FCFF conversion starts from non-GAAP guidance and removes Ford Credit distributions.",
    "CREDIT": "Ford Credit enters the bridge as equity valued from book value.",
    "PORTFOLIO": "The isolated repricing scenario holds other sleeves flat and omits joint shocks.",
    "WINDOW": "Prior portfolio weights differed materially across historical windows.",
    "QUOTE": "The September quote is a historical comparison input, with independent verification pending.",
    "TERMINAL": "The DCF depends materially on assumptions about value beyond the forecast period.",
}


def _unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError("A review field appears more than once.")
        fields[key] = value
    return fields


def build_prompt(result):
    packet = {"scenario_screen": result, "evidence": EVIDENCE}
    return (
        "Act as a skeptical committee reviewer. Compare these evidence limitations "
        "and prioritize the unresolved issue that could most change the committee's "
        "decision about using this system. Formulate a concrete diligence question "
        "and explain what evidence someone should obtain before approving use. "
        "Use only the packet. Mark inferences as such in plain language. Do not "
        "supply numbers, prices, dates, a trade recommendation, or external claims. "
        "Return only a JSON object with exactly three string keys: evidence_id "
        "(one packet evidence key), question (ends with a question mark), and "
        "reason (why it matters and what evidence to obtain).\n"
        + json.dumps(packet, sort_keys=True)
    )


def validate_review(raw):
    if not isinstance(raw, str) or len(raw) > 3000:
        raise ValueError("AI review must be text under 3,000 characters.")
    try:
        review = json.loads(raw, object_pairs_hook=_unique_fields)
    except ValueError as exc:
        raise ValueError("AI review must be a plain JSON object with unique fields.") from exc
    if not isinstance(review, dict) or set(review) != {"evidence_id", "question", "reason"}:
        raise ValueError("AI review fields do not match the required schema.")
    if not all(isinstance(value, str) and value.strip() for value in review.values()):
        raise ValueError("All AI review fields must contain text.")
    if review["evidence_id"] not in EVIDENCE:
        raise ValueError("The AI review cited an unknown evidence ID.")
    if not review["question"].strip().endswith("?"):
        raise ValueError("The diligence question must end with a question mark.")
    if any(char.isdigit() for field in ("question", "reason") for char in review[field]):
        raise ValueError("The AI review introduced a numeric claim.")
    return review


def request_review(prompt):
    key = os.environ.get("GENAI_API_KEY")
    model = os.environ.get("GENAI_MODEL")
    if not key or not model:
        raise ValueError("Set GENAI_API_KEY and GENAI_MODEL, or use manual review.")
    body = {"model": model, "messages": [{"role": "user", "content": prompt}],
            "stream": False}
    request = Request(URL, data=json.dumps(body).encode(), headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"
    })
    try:
        with urlopen(request, timeout=45) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
    except (URLError, TimeoutError, ValueError, IndexError, KeyError, TypeError) as exc:
        raise ValueError("GenAI Studio request failed. Check access or use manual review.") from exc
    if not isinstance(content, str):
        raise ValueError("GenAI Studio returned no review text.")
    return content
