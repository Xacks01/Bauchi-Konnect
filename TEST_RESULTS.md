# V3 verification

## Executed

- Python unittest suite, 9/9 passed. The tests started a local HTTP server and used temporary SQLite files. Checks covered credentialless mode, provider request shape and schema, malformed provider output, timeout handling with an injected transport, model recommendation safeguards, grounded Hausa source lookup, untrusted source selection, model budget, synthetic submissions, tampered and replayed reviews, emergency reporting, unauthorised officer reads and writes, same-origin validation, authenticated assignment and correction, resident tracking, separation of private notes and photos, and persistence on reopening the database.
- Local in-app browser walkthrough in offline mode. Entered a fictional Hausa waste report with a deliberately incorrect initial classification. Verified that the missing location prevented submission, completed the ward and landmark fields, reviewed and submitted, signed in as a fictional officer, corrected the category, chose the demo sanitation queue, assigned an officer, changed the status, and retrieved the public response using the reference. The internal note was absent from tracking.
- The browser displayed the map and finance modules at a 390 × 844 viewport. The resident dashboard fit the viewport with no horizontal document overflow and exposed 20 map areas. The finance view rendered in Hausa with the existing sourced allocation. The viewport was restored.
- The benchmark evaluated the exact V2 rules on 94 held-out synthetic examples. The results are in `eval/results.json`.
- The UI JavaScript parsed in Node 20.12.2. The server and integration tests ran with Python 3.9.6.

## Pending or out of scope

- Live inference and comparative metrics require a configured API key and approval for billable calls. Model tests used injected transport fixtures only.
- Physical camera and microphone capture, Hausa voice, evaluation by qualified native speakers, field connectivity and accessibility testing, and private cross-device hosting were not validated.
- Photo evidence storage and exclusion from tracking were exercised with test fixtures. Full media security and production security review remain pending.

## Jurisdiction refinement

The revised HTTP and engine suite passed 13 tests. Additional coverage includes all six excluded activity types, the five independently configured fictional outcomes, exact asset and ward matching, proof of human confirmation, draft/suspension/retirement behavior, rejection of client-supplied routes, and an excluded case that remains blocked after an attempted category change. The live model was not called. The 390-pixel browser walkthrough above applies to the preceding V3 build.

The revised app also passed a local browser walkthrough. The Service register displayed all five fictional outcomes. The report form offered 16 categories and accepted a fictional public-conveniences report into unverified human review.
