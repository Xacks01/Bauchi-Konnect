# Bauchi Connect V3

SDCI’s proposed Seed-stage proof of concept for AI-enabled civic engagement and inclusive public-service access in Bauchi. The resident, fictional officer, map, and public-finance views retain the existing green mobile-first interface. This is a demonstration environment with synthetic records.

## Start locally

Requires Python 3.9 or later with SQLite support. Node 20 or later runs the exact JavaScript V2 benchmark. The application has no third-party runtime packages.

```sh
cp .env.example .env
python3 -c 'import secrets; print(secrets.token_urlsafe(18))'
```

Put the generated password in `DEMO_OFFICER_PASSWORD` in `.env`. Use a fictional demo password of at least 12 characters. Keep `AI_MODE=offline` for a no-cost walkthrough.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 server.py
```

Open http://127.0.0.1:8093. Start a fictional report, answer No to immediate danger, choose a category and location, select **Review report**, then submit. Save the private reference. Sign in to **Officer dashboard**, open the case, confirm the category and activity, inspect the register outcome, assign a fictional triage officer and record a public update. Use **Track a request** in an independent browser session to check it. The application starts with an empty workspace. Create a synthetic case to populate the map and charts. The original V2 is runnable locally by opening `baseline/v2.html` in a browser.

## Enable live inference

Use an approved OpenAI project and obtain explicit authorisation for provider charges. Set these in your private `.env`:

```dotenv
AI_MODE=live
OPENAI_MODEL=gpt-5.4-mini
OPENAI_API_KEY=<your project API key>
MODEL_CALL_BUDGET=30
```

Restart the server. The model is configurable. The suggested mini model supports Structured Outputs and is a starting point to evaluate for multilingual quality, latency and cost. Hausa quality is unmeasured. The browser never receives the API key. Each attempted live request consumes a slot in the SQLite UTC-day usage counter. Set a project-level spend limit as well. Model failure, a missing credential or budget exhaustion leaves manual reporting available. Use a newly configured private project for recording, and avoid revealing the password, API key or private reference on video.

OpenAI references: [model](https://developers.openai.com/api/docs/models/gpt-5.4-mini) and [Responses Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).

## Test and evaluate

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 eval/run.py
PYTHONDONTWRITEBYTECODE=1 python3 eval/run.py --split development --live --limit 3 --output eval/live-smoke.json
PYTHONDONTWRITEBYTECODE=1 python3 eval/run.py --live --output eval/live-results.json
```

The first two commands make no provider calls. The live smoke run attempts three model interpretations and eight assistant calls. The full live benchmark attempts 94 interpretations and eight assistant calls. The CLI bypasses the web server counter and must be run only under a separately approved budget. To estimate spend, set `EVAL_INPUT_USD_PER_MILLION` and `EVAL_OUTPUT_USD_PER_MILLION` using your current rates. The estimate uses uncached list-rate multiplication and recorded token usage. It is not an invoice. See [evaluation methodology](EVALUATION_REPORT.md).

## Data and deployment

Cases, interpretations, events, officer sessions and usage are persisted in SQLite. Categories and knowledge records are versioned source data, and benchmark results are JSON. For a clean demonstration, stop the server and start it with a fresh file, for example `DATABASE=demo-recording.sqlite PYTHONDONTWRITEBYTECODE=1 python3 server.py`. Clear this origin’s site data if you also want to remove browser-local tracking shortcuts.

Use loopback for local recording. An authorised shared demo would require a persistent disk and private HTTPS access with an authentication gateway. Set `COOKIE_SECURE=1` behind HTTPS and keep the server private. The previous deployment serves static files and cannot run this Python/SQLite backend as-is. A future Sites port would need a supported worker runtime, persistent storage bindings, and secrets. No external V3 deployment was made.

Only synthetic reports and explicitly safe synthetic photos are in scope. My Reports shortcuts are local to one browser. A separate browser or device can track the same case by reference if it can access the same server. Voice is experimental. The FAQ and map stay available as supplementary views, with provisional geographical crosswalks. Finance figures reproduce two published FAAC transfers and do not track expenditure.


## Municipal Service Responsibility Register

Open **Service register** to see the provisional domains and four public fictional examples. The authoritative configuration is `service_register.json`. Use `SERVICE_REGISTER_PATH` to point to an approved replacement and restart the server. The fictional examples are loaded separately and cannot enable administrative routing.

Keep stable IDs. Use `draft` for provisional intake, `active` only after document and asset verification, `suspended` to stop intake and routing, and `removed` as a tombstone for historical cases. Bump the register revision on policy changes. New categories appear in the form and model schema from configuration. Existing cases keep their private references. Assess any changes to the comparison dataset separately.

Registry entries need a verified mandate, operational owner, approved procedure, grant status, named approval record and explicit ward/asset coverage before a direct, shared or referral route can qualify. Shared cases also require the listed institutions, and referral cases require a recipient and procedure. Every verified route still requires a human decision. All officer actions in this application are simulations and the API sends no external referrals. See [development roadmap](DEVELOPMENT_ROADMAP.md).

## V3.1 interface and experience redesign

The resident portal and officer workspace have separate navigation. Use the top-right workspace switch for officer access. See [the design system](DESIGN_SYSTEM.md) and [verification notes](V3.1_VERIFICATION.md). Locally embedded OFL typefaces are covered by the licence files in `licenses/`.
