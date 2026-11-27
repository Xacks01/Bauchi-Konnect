# Changelog

## V3 jurisdiction refinement

- Added a configurable 16-domain register and five separately isolated fictional routing examples.
- Removed hardcoded sanitation routing. AI returns a provisional category and activity, and the server applies the evidence, lifecycle, coverage and exclusion rules.
- Retained historical case references and introduced a legacy taxonomy crosswalk for stored categories and evaluation.
- Updated the grant brief, walkthrough, governance, architecture and development roadmap. No real mandates or procedures were activated.

## V3 proof of concept

- Preserved the exact V2 proof at `baseline/v2.html` and copied its original rules into the comparison harness. The V3 interface starts from the later private prototype so it retains the reporting category and emergency gate.
- Preserved green styling, responsive navigation, bilingual resident views, ward/landmark dropdowns, photo input, voice controls, map, trend panels and finance sources.
- Replaced browser-only cases with SQLite-backed shared records. Browser storage now holds only local My Reports shortcuts. Tracking uses new protected references. Existing browser-local demo cases are intentionally isolated in V2.
- Replaced the runtime keyword classifier with a configurable structured interpretation provider and labelled manual fallback. Replaced scripted chat branches with sourced retrieval, a model decision when available and constrained bilingual rendering.
- Added expiring review receipts, manual category and routing confirmation, fictional officer authentication, auditable decisions, and private tracking projections.
- Added a held-out benchmark, unit/integration testing and setup and grant documentation.
- Deferred multimodal analysis, an internal evaluation UI, independent Hausa review, authenticated resident accounts, field deployment, and advanced GIS and operational integrations.

## Funded-scope menu cleanup

- Removed the optional resident activity menu, filtered the officer activity menu to municipal service and uncertain, and removed excluded activities from the public register and examples.
- Configured exclusions are omitted from service intake and AI category options. The server still screens excluded activities and blocks assignment and administrative action.
