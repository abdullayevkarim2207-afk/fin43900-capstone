# Validation and AI use

## Material inputs and lineage

| Input | Evidence and timing | Transformation and limits |
|---|---|---|
| Industrial starting cash flow | Ford Q2 2026 Form 10-Q, available July 29, 2026 | USD 6–7B full-year non-GAAP adjusted FCF guidance. Project 1 subtracts assumed Ford Credit distributions of USD 2.000/1.875/1.875B and adds after-tax Company interest based on a USD 1,249.4M reference and a 21% tax assumption. Reconcile that interest reference to the original calculation before approval. |
| Enterprise-to-equity bridge | Ford FY2025 Form 10-K, balances as of Dec. 31, 2025 | Industrial EV plus Company cash above the USD 20B operating floor, less Company debt, pension/OPEB deficits and noncontrolling interest, plus Ford Credit equity marked at 0.8x/1.0x/1.2x book. Ford Credit debt stays inside the separately valued credit business. Divide by Project 1's 3,979M diluted-share reference. Mixed report dates are explicit. |
| Forecast assumptions | Project 1, `project1_fcff.py` | Five year-end FCFF values for 2026–2030; WACC 11%/10%/9% and terminal growth 2%/2.5%/3%. The bundled scenarios have no probabilities. |
| Shared Ford quote | Project 1's saved USD 12.86 observation dated Sept. 24, 2026, attributed to StockAnalysis | The original project describes an intraday observation. Independent timestamp verification is open. A price entered in the app is treated as hypothetical unless it equals the saved reference. |
| Paper benchmark | Project 2's 65% SGOV / 35% VT all-month result, Yahoo Finance adjusted-price series through Sept. 1, 2026, retrieved Oct. 22, 2026 | Used retrospectively as fixed comparator weights. The retrieval postdates the Ford price date, so the screen cannot establish a live Sept. 24 decision or an out-of-sample result. This capstone carries only derived weights, no raw vendor series or personal data. |
| Candidate policy | Proposed capstone controls | 5% Ford funded from VT; 3% SGOV reserve floor inherited from the prior mandate; 15% base upside and low-case price floor retained from Project 1; 25 bp monitoring budget proposed here. The low-case price floor is stricter for initial entry under the isolated shock. |

The isolated repricing analysis holds VT and SGOV flat and excludes
later earnings, live prices, trading costs and income. The separate joint
stress applies assumed one-period moves to both portfolios. Its starting
shocks are hypothetical and have no historical calibration or probability.
Preserve original inputs and output when refreshing the analysis.
[Ford FY2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/37996/000003799626000015/f-20251231.htm) ·
[Ford Q2 2026 Form 10-Q](https://www.sec.gov/Archives/edgar/data/37996/000003799626000156/f-20260630.htm)

## Validation and failure tests

### Project 1 source correction

Ford’s Q2 10-Q reports USD 1,875M of Ford Credit distributions in the first
half of 2026. The inherited full-year base and high assumptions of USD 1,700M
and USD 1,500M fell below the reported first-half cash flow. The capstone
sets both cases to USD 1,875M, assuming zero incremental second-half
distributions. The low case keeps USD 2,000M. These are modeling
assumptions. A future distribution would reduce modeled industrial FCFF for
the same Company FCF. The base and high values move from USD 18.80 and
USD 27.88 to USD 18.21 and USD 26.27. The USD 12.29 low case and zero Ford
ceiling are unchanged. The inherited interest proxy still needs independent
reconciliation. [Ford Q2 10-Q, Item 2 cash flow reconciliation](https://www.sec.gov/Archives/edgar/data/37996/000003799626000156/f-20260630.htm)

### Finance and interface checks

| Check | Expected and observed outcome | Evidence |
|---|---|---|
| Starting industrial FCFF | USD 6,500M − USD 1,875M + USD 1,249.4M × 0.79 = USD 5,612.026M. | `test_baseline_and_known_answers` |
| Corporate-to-portfolio handoff | A synthetic 20% Ford move at a 5% candidate weight changes portfolio return by 100 bp when other sleeves are flat. The saved low case transmits −22.3 bp and fails the valuation floor. | `test_synthetic_portfolio_arithmetic` and [executed baseline](../visible-output.json) |
| Shared-price failure | A blank, zero, negative or nonfinite quote is rejected before repricing. In the app, zero removes the decision and reset restores the saved baseline. | `test_shared_price_failure` and `test_app_opens_and_invalid_price_halts` |
| Bridge perimeter | Ford Credit debt cannot be deducted when Ford Credit equity is added separately. | `test_bridge_perimeter_failure` |
| Synthetic joint selloff | Ford −30%, VT −20%, SGOV flat gives −7.00% benchmark and −7.50% candidate, or −50.0 bp relative. The incremental 25 bp limit fails. Identical Ford and VT losses of 20% produce a 0 bp difference while both portfolios lose 7.00%. | `test_joint_drawdown_and_relative_loss_limit` |
| Low-case stress input and budget boundary | The risk view can use the observed DCF low-case repricing in place of the hypothetical Ford shock. Exactly 25 bp of incremental loss passes. | `test_risk_view_hands_off_the_low_case` and `test_joint_stress_accepts_limit_and_rejects_invalid_shocks` |

The two portfolios have identical SGOV weights. Their return difference
under common shocks is therefore `0.05 × (Ford return − VT return)`.
The example resolves the ambiguity between an absolute loss and a
relative shortfall. For formal use, the committee must still accept the
source and scale of the shocks and set its absolute loss tolerance.

### Video 2 price demonstration

Codex prepared and verified this example for the walkthrough. It changes
the comparison price in USD per share and holds the three DCF values fixed.
The figures below reproduce from `python3 decision.py` and
`python3 decision.py --price 12.25` in the same code version.

| Result | Saved baseline | Hypothetical comparison |
|---|---:|---:|
| Ford comparison price | $12.86 | $12.25 |
| Low modeled value per share | $12.29 | $12.29 |
| Low-case Ford price move | −4.46% | +0.30% |
| Low-case portfolio impact relative to benchmark | −22.3 bp | +1.5 bp |
| Low-value entry gate | Fail | Pass |
| Ford paper weight ceiling | 0% | 5% |

The remaining finance gates pass in both runs. The hypothetical screen
permits consideration of a paper trial subject to committee authorization
and risk review. Resetting the dashboard restores the saved baseline.
The independent prediction and its run belong in the record below.

## Locked Changed-Input Record

**Pending. Complete before running the chosen single-input shock.** This
section records the protocol. [Student prediction file](changed-input-prediction.md)

| Field | Pre-run or post-run evidence |
|---|---|
| Input, old and new value, units, affected outputs | Student records the chosen hypothetical price and identifies the relevant outputs while AI is off. |
| Human AI-off prediction and predicted decision effect | Student writes direction, approximate magnitude or range, expected portfolio action, and why. |
| Immutable evidence | Commit the actual prediction to GitHub before executing that changed input. Record the commit permalink. |
| Execution and actual decision effect | With AI closed, run the saved baseline and chosen changed input in the same code revision. Capture command, prices, scenario results, gate changes, and decision. |
| Reconciliation | Explain any mismatch and whether the result changes action or system-use status. |

## AI use and cold run

| Tool and interaction date | Material use | Disposition and decision effect |
|---|---|---|
| OpenAI Codex, December 5–6, 2026, exact service version unavailable | Reuse, integration, memo and scripts, source check, and tests | Carried forward the valuation and portfolio engines and corrected the inherited distribution assumption against Ford's filing. Reproduced the baseline and preserved the source limitation. |
| OpenAI Codex, December 6, 2026 ET, manual review | The Purdue route stopped at the missing API key/model check. Codex generated the baseline diligence question from the exact application prompt as a manual fallback. | Builder disposition: **Modify**. The response identified joint equity stress but left its downside budget ambiguous. A hand check of both sets of weights gives incremental return of 0.05 × (Ford return − VT return). The 25 bp cap applies to excess loss relative to the benchmark. Ask for both portfolios' total losses and have the committee set a separate absolute loss tolerance. Student disposition and Purdue endpoint verification remain open. |
| OpenAI Codex, December 7, 2026 ET, exact service version unavailable | Dashboard layout, stress calculator and tests, and evidence navigation. | Kept the archived price, prompt, and baseline JSON. Checked both weight vectors by hand and in tests. The new illustration supports the diligence discussion and leaves the historical entry action and the committee's approval conditions intact. |

The evidence record preserves the exact prompt, raw model output, schema
result, challenge, corrected question and effect on approval. The technical
guard rejects an unknown evidence ID or a new numerical claim. The app asks
the analyst for the source checked and a disposition. A completed Accept
or Modify record produces **Revise** and displays the specific item that
must be resolved. A missing or rejected review leaves system approval
deferred. [Executed manual review evidence](ai-review-baseline.json)

### Clean installation and reproduction on December 6, 2026

A new Python 3.13.1 virtual environment installed the pinned Streamlit
1.66.0 dependency and its transitive dependencies. The first install in
the restricted shell failed at DNS resolution. The authorized network
retry succeeded. The first app harness run exceeded its default three-second
startup timeout. The tests now allow a cold start up to twenty seconds.
The resulting nine tests passed, including browserless app startup,
shared-price failure, and the dependence of the system-use recommendation
on a completed analyst disposition. A clean clone of the uploaded build
reproduced the saved baseline byte for byte, replayed the manual review
guard, and passed the same nine tests. The local Streamlit health endpoint
also responded successfully. An independent human cold run remains open.

### Dashboard verification on December 7, 2026

The 14-test suite covers the risk controls, price reset, saved prompt replay,
AI disposition gate, and Purdue request formatting with a mocked transport.
There were no Purdue credentials available for a live request. The financial
CLI continues to reproduce the checked-in baseline byte for byte. A Chrome
walkthrough displayed the two committee decisions, reproduced the −50.0 bp
joint stress, passed the −4.46% DCF low-case move to the risk view, replayed
the saved AI response, and exposed the evidence links and run download.
