# Bauchi Connect V3.1 — Interface and Experience Redesign

## Design rationale

The resident portal puts three tasks first: ask, report and track. Its home page presents the service directory before personal report history. Maps and finance have their own destinations. The officer workspace changes navigation and visual tone, and uses a filterable queue beside the selected case. All case counts come from the existing data and may overlap.

The report sequence uses three progressive stages: describe and check for immediate danger, choose or request a suggested category and add the location, then review jurisdiction and submit. Assistive suggestions are optional and clearly marked. Receipt, jurisdiction and resolution are distinct.

The directory uses the public register projection. It shows whether the mandate record is verified and preserves the underlying source references. The existing public API does not provide real asset-level ownership or routing metadata. The interface therefore shows jurisdiction outcomes on assessments and labelled examples where that data exists.

## Tokens and components

The reusable style layer is in the first stylesheet of `static/index.html`. It defines the foreground, surface, forest green, high-contrast control border, accent and focus tokens. The layout uses 4px and 8px spacing increments, with responsive padding and a 1200px content width. Surfaces use borders to separate regions. Navigation is contextual, and headings, tabs, status labels and controls have consistent component classes.

Bricolage Grotesque is the display face and Inter the body face. Latin and Latin Extended assets are embedded and licensed under the SIL Open Font License. System fallbacks remain available. Numbers use tabular figures where alignment helps. Icons use original, consistent 24-unit line paths and decorative SVGs are hidden from assistive technology.

Reuse `.primary` and `.secondary` for actions, `.card` for sections, `.notice` for feedback, `.status` and `.tag` for labelled state, `.steps` for progress and `.workspace-grid` for queue/detail layouts. Keep visible labels on controls and preserve the focus ring and text labels on colour-coded states.

## Implementation boundaries

The existing SQLite data, jurisdiction and evaluation engines, credentials, endpoint routes and access logic are preserved. The one server-file change allows embedded font data in Content Security Policy. The app loads no third-party font requests at runtime. No hosted V3.1 deployment was made.
