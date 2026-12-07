# Capstone recording guide

Use a screen recording with your face visible in a corner throughout. Start
the app from the README, then preload the files below in your editor. Zoom
in until the share prices and basis points are legible. Turn off
notifications. Keep keys and account screens out of frame. Replace bracketed
notes with what actually happened before you record. The finished videos
need their own corrected transcripts.

For the manual review demo, open [the saved response](ai-review-baseline.json).
Copy the object shown in `parsed_review` into the app's manual review box
to rehearse the guard. For a recorded evidence run, paste the exact
`raw_output` text with the JSON escaping decoded. The response used
OpenAI Codex as the fallback model. Inspect the weights and record your own
disposition before describing it on camera.

## Video 1 · How I built it with AI · target 4:20, maximum 6:00

| Time | Show and point out |
|---|---|
| 0:00 | Face camera and the README. Point to both disclosure statements. |
| 0:25 | Show `project1_fcff.py`, `portfolio.py`, and `decision.py` in the file tree. |
| 1:10 | Show the Ford Q2 10-Q reconciliation and `FORD_CREDIT_H1_DISTRIBUTIONS`. |
| 2:00 | Show System review in the app. Open the prompt, show the actual model response and the disposition record. |
| 3:20 | Show the pre-run GitHub commit, then the separate result. If one is pending, say so. |
| 4:05 | Return to face camera for your takeaway. |

**0:00 · Say** “I used OpenAI Codex to help integrate my earlier projects,
review the implementation, and build tests. The app uses generative AI to
prioritize a diligence question. The analysis and decision are mine. This
is for education, not investment advice.”

**0:25 · Say** “I started with my Ford industrial cash flow model from
Project 1 and the Meridian reserve portfolio from Project 2. I reused the
Ford Credit equity bridge and the portfolio's weighted-return and reserve
functions. In the capstone, the three modeled Ford values flow into the
portfolio calculation. Changing the comparison price changes the modeled
return of the proposed Ford allocation.”

**1:10 · Say** “I checked the inherited inputs against the filing. Ford's
first-half distributions from Ford Credit were 1.875 billion dollars.
That already exceeded my original base and high full-year assumptions.
I used the reported amount in those two cases with zero assumed additional
second-half distributions. That brought base value from 18 dollars and 80
cents to 18 dollars and 21 cents. The paper decision stayed at zero Ford.”

**2:00 · Say** “The app gives the model a defined evidence packet and asks
which unresolved issue deserves committee attention first. The app checks
the three fields and evidence ID. I then check the reasoning and record
Accept, Modify, or Reject. Here is the original response. [Name the actual
model and route. Summarize its answer, identify the specific weakness you
checked, and show what you kept or corrected.] The review record retains
the exact prompt, response and disposition. A closed diligence record
still needs committee review before the system can be approved.”

**3:20 · Say** “For my changed-input test, I wrote my prediction with AI
closed. Here is the GitHub commit that preserved it before I ran the case.
[Show old and new values, your predicted outcome, then actual decision and
any mismatch. Use this wording only after completing the record.]”

**4:05 · Say** “The final paper action follows the documented finance
rules. The AI review informs what has to be resolved before we use this
system for committee decisions.”

## Video 2 · Technical overview · target 6:00, maximum 10:00

| Time | Show and point out |
|---|---|
| 0:00 | Face camera and app title. Keep the camera overlay on. |
| 0:25 | Show README startup command and historical reference date. |
| 0:55 | Show `starting_industrial_fcff`, `equity_bridge`, and the app's bridge expander. |
| 2:20 | Show `screen` and the scenario table. Highlight the low row and failed gate. |
| 3:45 | Enter zero in the price box and click Run screen. Restore 12.86 and rerun. |
| 4:30 | Show `request_review`, `validate_review` and the review record in the app. |
| 5:30 | Show the validation file and close on limits. |

**0:00 · Say** “I used OpenAI Codex to help integrate the Python models,
audit inputs and test the interface. The in-app AI helps prioritize
committee diligence. The analysis and decision are mine. This is for
education, not investment advice.”

**0:25 · Say** “The README starts a local Streamlit app. It loads a saved
historical Ford comparison price of 12 dollars and 86 cents, dated
September 24, 2026. An edited price is marked hypothetical. I can reproduce
the same baseline from the command line with `python decision.py`.”

**0:55 · Say** “The DCF starts with Ford's full-year adjusted cash flow
guidance. It subtracts Ford Credit distributions and adds back an
after-tax industrial interest proxy to model operating cash flow. Five
annual cash flows and a terminal value give industrial enterprise
value. The equity bridge adds excess Company cash and Ford Credit equity,
then deducts Company debt, pension and other post-employment deficits,
and noncontrolling interest. Ford Credit debt is already inside the
separately valued financing business. About 70 percent of the base
industrial enterprise value comes from terminal value.”

**2:20 · Say** “The portfolio starts at 65 percent SGOV and 35 percent VT.
The candidate moves five percentage points from VT to Ford. For each
case, I divide the Ford valuation by the quote and subtract one. With VT
and SGOV held flat, multiplying by the five-percent weight gives the
incremental portfolio result. The low case is about 12 dollars and
29 cents. It produces roughly minus 22 basis points against the benchmark,
inside the 25-basis-point budget. It still fails the separate entry
condition because its modeled value is below the quote.”

**3:45 · Say** “This is the shared-input failure. A zero quote stops the
screen and removes the action and allocation. The CLI tests also check
negative and nonfinite inputs. When I restore the saved quote, the paper
weight returns to zero and the baseline table is visible again.”

**4:30 · Say** “The app sends the case and limitations to Purdue GenAI
Studio or lets the reviewer paste a response through the manual protocol.
The guard checks the JSON structure and evidence reference. Here is where
the analyst records the independent evidence and the disposition. Until
there is a reviewed diligence item, the app defers system-use approval.
A confirmed or corrected item moves the system to Revise.”

**5:30 · Say** “This is a historical, isolated repricing scenario. It
cannot establish a return forecast, a joint portfolio loss, or when a
price would converge. The validation file shows what was tested and what
still requires evidence.”

## Video 3 · Committee presentation · target 5:15, maximum 8:00

| Time | Show and point out |
|---|---|
| 0:00 | Open on the live app with your face visible and click Run screen. |
| 0:20 | Point at the Ford ceiling and benchmark. State both decisions. |
| 1:00 | Point to low, base and high scenario rows and the failed low-case gate. |
| 2:15 | Show System review and the outstanding diligence question. |
| 3:05 | Show the memo and point at the monitoring and reversal conditions. |
| 4:45 | Return to the live app for the vote request. |

**0:00 · Say** “I used OpenAI Codex to help build and test this integration.
The app also uses generative AI for committee diligence. The analysis and
decision are mine. This is for education, not investment advice.”

**0:20 · Say** “My recommendation is to defer the Ford tilt and keep the
65 percent SGOV, 35 percent VT paper benchmark for three monthly review
cycles, with zero client capital. My second recommendation is to defer
approval of the system for decision use until the diligence and source
checks are complete.”

**1:00 · Say** “Against the 12-dollar-and-86-cent historical reference,
the Ford cases are 12 dollars and 29 cents, 18 dollars and 21 cents, and
26 dollars and 27 cents. At a proposed five-percent Ford weight, the
isolated benchmark-relative effects are about minus 22, plus 208, and
plus 521 basis points. The base clears the 15 percent upside hurdle. The low
case stays within the 25-basis-point isolated loss budget, but its value
is below the quote. That is the binding entry rule at this snapshot.”

**2:15 · Say** “The screen holds the other sleeves flat. It cannot tell us
how much the portfolio would lose when Ford and VT fall together or when
Ford might reach modeled value. The saved benchmark also comes from an
estimation window that proved unstable in Project 2. For system approval
I want a documented joint stress, an independently checked price and
valuation bridge, an independent cold run, and a disposition of the
AI-generated diligence item. [Show the item you actually reviewed and
what evidence would close it.]”

**3:05 · Say** “I would reopen a trial of up to five percent only after
a refreshed quote is below the low valuation, the base still implies at
least 15 percent upside, incremental downside is within 25 basis points,
the reserve remains at least three percent, and the joint stress and
diligence response are accepted. If any condition fails during the trial,
the next paper review brings Ford back to zero. Each monthly review gets
a dated snapshot and a recorded decision. Any eventual system approval
would cover the paper review process.”

**4:45 · Say** “I am asking for two decisions today. Retain the current
paper benchmark for three monthly reviews. Defer approval of the system
until the committee has the evidence to reconsider it.”

## After recording

Upload each final recording to YouTube as Unlisted or Public and enable
captions. Open each URL signed out. Correct Ford Credit, FCFF, WACC, SGOV,
VT, basis points and material dollar figures in the captions. Export or
copy the corrected spoken text into `docs/transcript-video-1.txt`,
`docs/transcript-video-2.txt` and `docs/transcript-video-3.txt`. Use the
actual runtimes and timestamps in the manifest.
