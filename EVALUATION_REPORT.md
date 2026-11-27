# Comparative evaluation

## Observed results

The exact V2 JavaScript classifier from revision `48f963d63fe1e37bff37d75253c9a1f67d9001b4` was run against 94 held-out items. V3 live evaluation was **not executed**. No provider credential was configured and no billable calls were made. Provider fixtures in unit tests validate wiring and safeguards only.

| V2 keyword result | Correct | Total | Accuracy |
|---|---:|---:|---:|
| All | 46 | 94 | 48.9% |
| English | 14 | 38 | 36.8% |
| Hausa | 16 | 31 | 51.6% |
| Mixed | 16 | 25 | 64.0% |

`eval/results.json` includes item outputs and per-category precision and recall. These figures describe a synthetic convenience sample intentionally rich in difficult cases. They do not estimate production accuracy, Hausa proficiency, resident outcomes or impact. Hausa and mixed examples and their labels need qualified native-speaker validation.

## Reproduction

The dataset has 104 independently labelled synthetic examples. The final ten are assigned to development, separate from the 94-item evaluation split. No benchmark reports are placed in the application prompt or service knowledge. The authors had access to both splits. A stronger evaluation should reseal a new set after native-speaker and municipal review.

Run `python3 eval/run.py` for the baseline. Configure live mode and use `python3 eval/run.py --live --output eval/live-results.json` under an approved budget. The CLI records per-case result, supported-schema yield, failure rate, mean/median wall time, token usage and optional estimated cost. Failed calls count in end-to-end classification denominators. Slice denominators and precision and recall are explicit. Ambiguity, missing information, out-of-scope, emergency and human-review measures use independent scenario tags. Routing and mandatory human review include application-enforced rules, so these scores evaluate the combined system.

The eight assistant cases separately test expected decisions and required source IDs. Review every returned claim against the selected record to assess factual support and abstention. Internal benchmark evidence should be reviewed before external presentation. No numerical factual-correctness or unsupported-claims metric has been measured.

## Manual adjudication

Use `eval/manual-review.csv`. Record item ID, reviewer alias, expected versus observed interpretation, correctness, source support, count of unsupported claims and notes. Have a second reviewer adjudicate disagreements. Report the number of reviewed items, claims assessed and any unresolved examples. Never substitute mocked responses for live measurements.


## Revised taxonomy

The historical 46/94 result remains an exact legacy-label measurement. The JSON also includes a coarse crosswalk from those older labels into the new taxonomy so enabled runs can compare on a common label set. The mapped subset does not cover all 16 services, and merging labels can change accuracy. The historical out-of-scope tags mix funding exclusions and external jurisdiction. The related metric only reports the exclusion rate of that slice. A new independently adjudicated evaluation must cover every category and separately score all five outcomes against asset-specific evidence and institutional review.
