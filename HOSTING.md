# Private hosted demonstration

The Render Blueprint runs the full Python app on one web-service instance with a 1 GB persistent disk mounted at `/var/data`. It uses offline guidance, so no model key or model charges are required. Case data and officer sessions persist on the disk. In-progress review tickets still need refreshing after a server restart.

Import this repository as a Render Blueprint after approving its paid compute and disk. Supply two distinct passwords of at least 16 characters through the dashboard. Use the username `demo` and `DEMO_ACCESS_PASSWORD` at the browser access prompt. Sign in to the officer workspace with `DEMO_OFFICER_PASSWORD`. Share demo access only with intended reviewers. The only endpoint outside the access prompt is `/healthz`, which returns basic health status.

After deployment, submit a fictional case, record an officer update, retrieve it by private reference, restart the service and confirm the record is still available. The Blueprint does not create a Vercel deployment or move the existing Vercel address. Use the new Render URL after verification.
