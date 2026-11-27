# Architecture

The original V2 is a dependency-free single HTML file with a JavaScript rules engine and localStorage. V3 preserves the visual layer and replaces case writes, officer reads, tracking and interpretation with a same-origin HTTP API.

```mermaid
flowchart LR
  Resident[Resident browser] -->|Synthetic report and confirmation| API[Application API]
  Officer[Signed-in fictional officer] -->|Human classification and routing review| API
  API --> S[Validation, throttling, session checks and output boundaries]
  S --> C[Case management and tracking]
  C --> J[Deterministic jurisdiction gate]
  J --> G[Municipal Service Responsibility Register]
  C --> D[(SQLite cases, audit, sessions and usage)]
  S --> I[Interpretation and grounded service assistant]
  I --> K[Versioned bilingual knowledge records]
  I -->|Explicit live mode| M[Configured OpenAI model]
  I -->|Offline or failure| F[Manual review and labelled local guidance]
  E[V2 JavaScript baseline and synthetic benchmark] --> I
  E --> R[JSON measurements and human audit]
  C -->|Status and public notes with private reference| Resident
```

## Implemented

- `server.py` serves the interface, verifies demo officer sessions, meters live calls and commits officer actions and history in one transaction. Tracking hashes a 128-bit random bearer reference. It exposes an explicit public case projection. Aggregates include coarse ward, category, date and status fields.
- `engine.py` defines a small provider interface, strict schemas, local validation, routing constraints, request scrubbing and knowledge retrieval. The model generates interpretation fields. The assistant uses the model for a grounded decision and source selection. A controlled renderer assembles bilingual excerpts, clarification prompts and escalation messages. Model-generated free text is confined to the interpretation and displayed as escaped advice.
- `knowledge.json` records source, authority, verification status and date. Illustrative workflows are separate from officially verified emergency guidance and unconfirmed Council operating procedures.
- The original submitted description is authoritative input and is stored once alongside the generated interpretation. A signed, expiring, single-use review receipt binds the result to that description. Selected ward and landmark are resident-provided and model location extraction is advisory.
- Browser photo capture compresses the image to JPEG. Images stay on the demo server and appear only in the authenticated queue. No image is sent to the model.
- The map uses GRID3 v4.0 operational boundaries and INEC electoral wards. The crosswalk is provisional. Shared ward values are repeated for display and case totals count each submission once. FAAC continues as a sourced reference feature.

## Proposed for funded development

Government-approved service and landmark directories, validated ward crosswalk, individual role-based accounts, protected uploads, verified speech services, accessibility and field pilots, stronger edge controls and observability, backup and recovery, and auditable integrations. Approved service desk staff remain responsible for decisions and case closure.


## Jurisdiction decision

The model suggests a service ID and activity from controlled enums. The backend evaluates the activity, exclusions, current register revision, evidence, operating procedure, grant status and exact asset/ward pair. It stores the server decision with the case and its audit record and re-evaluates the current register on later reads and updates. Client-supplied routes are rejected. Resident-declared activities and positive exclusion signals remain available for review even after category changes. The model receives neither the registration roster nor approval authority. Report review receipts bind the description and selected location.

Five outcomes are defined: direct Council, shared institutional, external referral, unverified, and excluded. Drafts can enter fictional human triage. Cases excluded on funding grounds cannot be assigned, have processing status advanced, or receive an administrative update. The matched route still requires human confirmation, and the proof of concept performs no dispatch. Demonstration fixtures cannot qualify as real approved scope.
