I used OpenAI Codex to help integrate, validate, and document the system and generate a manual diligence response. The app also supports Purdue GenAI Studio for the diligence review.

The analysis and decision are mine. Education, not investment advice.

# Meridian Ford allocation screen

The Meridian Foundation Reserve committee is deciding whether to move five
percentage points from VT to Ford for three monthly **paper** review cycles.
The benchmark is 65% SGOV and 35% VT. The saved screen recommends retaining
that benchmark with 0% Ford and deferring system-use approval pending
diligence. The case uses zero client capital.

## Run locally

Use Python 3.13. From the repository root, on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows PowerShell, create the environment with `py -3.13 -m venv .venv`.
Use `.\.venv\Scripts\python.exe` in place of `python` for installation and startup.

Open the local URL printed in the terminal. Click **Run screen** at the saved
USD 12.86 price. The brief should show **0% Ford**, **USD 18.21** base
modeled value, **−22.3 bp** relative impact in the low case and a failed
low-value gate. Entering zero and clicking **Run screen** stops the decision.
**Reset saved price** restores the historical case.

| View | What to inspect |
|---|---|
| Committee brief | The action and system-use recommendation, valuation cases, entry gates, and reversal conditions. |
| Valuation | Cash-flow assumptions, signed equity bridge, and base WACC and terminal-growth sensitivity. |
| Portfolio risk | The VT-to-Ford funding change and an editable one-period stress. The starting example gives −7.00% benchmark, −7.50% candidate and −50.0 bp relative impact. Use the low-case toggle to pass the current Ford valuation repricing into the joint stress. |
| AI diligence | Purdue request, exact manual prompt, saved response replay, analyst disposition and evidence download. |
| Evidence | Filing and source links, submission records and **Download current run**. |

Run `python decision.py` for the same baseline in JSON and
`python -m unittest discover -s tests -v` for the tests.
[Saved baseline](visible-output.json)

The numerical screen starts without credentials. For a Purdue review, set
`GENAI_API_KEY` and `GENAI_MODEL` in the process environment using your account
and a model available to it. The template lists variable names. The app does
not read an `.env` file. If the API fails, copy the exact application prompt,
obtain a response through the manual protocol, paste it into the app, and
enter the model shown by the review tool, then save the exact response and your own disposition using **Download review record**. A schema pass still
requires a human evidence check. On the saved USD 12.86 case, use **Replay
saved manual review** in **AI diligence** to demonstrate the documented
response. It was obtained through Codex after the Purdue setup check
found no credentials. [Purdue RCAC API guide](https://docs.rcac.purdue.edu/services/genai/api/)

## Reuse and data flow

- Project 1's `project1_fcff.py` values Ford's industrial business and
  separately bridges Ford Credit equity. Project 2's `portfolio.py` supplies
  weighted-sleeve arithmetic and reserve checking. Both source files were
  copied from the earlier course repository at revision `921c7cd`. The capstone corrects Project 1’s base and high Ford Credit distribution assumptions against the Q2 filing and enforces the strict low-case entry condition.
- `decision.py` passes each Ford USD/share value to the portfolio screen. The
  screen divides by a single validated comparison price and applies the
  candidate weight. It labels edited prices as hypothetical. Its
  `compare_portfolios` function reuses the Project 2 weighted-return
  calculation for both the isolated screen and the joint stress. The
  stress informs diligence across the three paper reviews. It uses
  illustrative shocks and does not set a committee-approved risk limit.
- `ai_review.py` sends the evidence packet and asks for the highest priority
  diligence question. Code checks its shape and citation ID. The analyst
  checks the reasoning and records the disposition. System-use approval
  stays deferred pending that review, then the app asks for revisions based
  on the accepted diligence item.
- [Decision memo](docs/decision-memo.md) · [Validation and AI use](docs/validation-and-ai-use.md) · [Manifest](manifest.csv)
- [Recording scripts](docs/recording-guide.md)
