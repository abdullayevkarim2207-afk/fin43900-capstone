I used OpenAI Codex to help integrate, validate, and document the system and generate a manual diligence response. The app also supports Purdue GenAI Studio for the diligence review.

The analysis and decision are mine. Education, not investment advice.

# Meridian Ford allocation screen

The Meridian Foundation Reserve committee is deciding whether to fund a Ford
position out of its global equity sleeve for three monthly **paper** decision
cycles. The benchmark is 65% SGOV and 35% VT. The candidate shifts five
percentage points from VT to Ford with zero client capital.

## Run locally

Use Python 3.13. From the repository root, on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed in the terminal. The saved historical price is
USD 12.86. The screen should show a 0% Ford ceiling and a failed low-value
floor. The valuation chart marks the comparison price with a dashed line.
Run `python decision.py` for the same calculation in JSON and
`python -m unittest discover -s tests -v` for the checks.
[Saved baseline](visible-output.json)

The numerical screen starts without credentials. For a Purdue review, set
`GENAI_API_KEY` and `GENAI_MODEL` in the process environment using your account
and a model available to it. The template lists variable names. The app does
not read an `.env` file. If the API fails, copy the exact application prompt,
obtain a response through the manual protocol, paste it into the app, and
enter the model shown by the review tool, then save the exact response and your own disposition using **Download review record**. A schema pass still
requires a human evidence check. On the saved USD 12.86 case, use **Replay
saved manual review** to rehearse with the documented response. [Purdue RCAC API guide](https://docs.rcac.purdue.edu/services/genai/api/)

## Reuse and data flow

- Project 1's `project1_fcff.py` values Ford's industrial business and
  separately bridges Ford Credit equity. Project 2's `portfolio.py` supplies
  weighted-sleeve arithmetic and reserve checking. Both source files were
  copied from the earlier course repository at revision `921c7cd`. The capstone corrects Project 1’s base and high Ford Credit distribution assumptions against the Q2 filing and enforces the strict low-case entry condition.
- `decision.py` passes each Ford USD/share value to the portfolio screen. The
  screen divides by a single validated comparison price and applies the
  candidate weight. It labels edited prices as hypothetical.
- `ai_review.py` sends the evidence packet and asks for the highest priority
  diligence question. Code checks its shape and citation ID. The analyst
  checks the reasoning and records the disposition. System-use approval
  stays deferred pending that review, then the app asks for revisions based
  on the accepted diligence item.
- [Decision memo](docs/decision-memo.md) · [Validation and AI use](docs/validation-and-ai-use.md) · [Manifest](manifest.csv)
- [Recording scripts](docs/recording-guide.md)
