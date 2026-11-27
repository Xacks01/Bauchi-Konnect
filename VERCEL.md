# Bauchi Connect on Vercel

This runs the synthetic demo in a Vercel Python Function and stores cases, sessions, review receipts and request counters in persistent PostgreSQL. The first request creates the tables. SQLite remains the default for local and PythonAnywhere use. The Vercel demo starts with a separate database. Existing reports on PythonAnywhere are not imported.

Connect this repository to the Vercel project with root directory set to the repository root and the Other framework preset. Use repository build defaults. Connect a PostgreSQL database in your Vercel workspace and set these variables for Production:

- `DATABASE_URL` — a PostgreSQL connection URL with TLS, preferably pooled, for a database dedicated to the demo. The credentials need permission to create the app tables.
- `DEMO_ACCESS_PASSWORD` and `DEMO_OFFICER_PASSWORD` — two distinct private passwords of at least 16 characters. The reviewer username is `demo`.
- `BAUCHI_SIGNING_KEY` — 32 random bytes encoded as hex. Generate locally with `python3 -c 'import secrets; print(secrets.token_hex(32))'`. Use the same value across function instances and deployments.

Set secrets in the Vercel dashboard, never in the repository. Optionally use separate credentials and a separate database for previews. AI uses offline guidance in this hosted profile. No OpenAI key is needed. Once the variables are present, redeploy the latest commit. Check `/healthz`, then test reviewer sign-in, fictional report submission, officer update and tracking across a redeploy.
