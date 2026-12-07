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

Later earnings, live prices, joint portfolio shocks, trading costs, and
income in the isolated repricing analysis are outside this snapshot.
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
 The base FCFF
hand calculation is USD 6,500M − USD 1,875M + USD 1,249.4M × 0.79 =
USD 5,612.026M. With a hypothetical 20% Ford repricing and a 5% portfolio
weight, the weighted effect is 1% or 100 bp. The shared-price cross-component
check sends zero, negative, and nonfinite inputs through the screen. It
must stop before displaying an action or dividing by the price. The bridge
test rejects subtracting Ford Credit debt while including its equity.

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
