# Action plan: deploy the NYC 311 app to Railway

**Scope:** Deploy only the 311 Flask app. Use the bundled historical CSV; do not provision a SQL database. Keep the comments demo local.  
**Budget:** Maximum $10/month for Railway resources. Railway pricing and controls can change; confirm current account pricing before deployment.  
**Status:** Planning checklist. No Railway project or deployment has been created.

## 1. Prepare the repository for a production deployment

- [ ] Keep `resources/complaint.csv` in the deployed source. It is the selected read-only data source and is about 71 MB.
- [x] Keep dependencies in the repository-root [`requirements.txt`](requirements.txt), so Railway can discover them while deploying the app from the repository root.
- [x] Declare Gunicorn with the compatible constraint `gunicorn>=27.0.1,<28`. Gunicorn 27.0.1 supports Python 3.10 and later, including the project's Python 3.12.16 runtime.
- [ ] Configure Railway's build to use Python 3.12.16. The existing command `python -m app.nyc311` runs Flask's development server and is for local development, not production.
- [ ] Confirm the current local test suite passes:

  ```bash
  python -m unittest discover -s tests -v
  ```

- [ ] Smoke-test the actual CSV-backed app with `DATABASE_URL` unset. A successful response from `/` confirms the CSV is present, can be read, and the page renders. The default route loads the full CSV, so note its startup time and memory use.
- [ ] Check that the local deploy working tree contains no unintended files or secrets before pushing to GitHub.

The app's data factory uses the CSV when `DATABASE_URL` is absent. `resources/complaint.csv` is tracked in the repository. The app loads and caches the full dataset in memory, so a database is not needed for this read-only use case, but the selected Railway service must have adequate memory.

## 2. Configure a production start command

The Railway start command can target the app object exposed by `app.nyc311.__main__`:

```bash
gunicorn --bind 0.0.0.0:$PORT app.nyc311.__main__:app
```

Railway's Railpack start command runs in a shell and supports `$PORT`. The service must listen on this Railway-provided port and on `0.0.0.0`, not just `127.0.0.1`.

Before deploying, run the equivalent locally with a fixed port:

```bash
gunicorn --bind 0.0.0.0:8000 app.nyc311.__main__:app
```

Visit `http://127.0.0.1:8000/` and verify the home page and a ZIP-code search.

## 3. Create and configure the Railway service

- [ ] Sign in to Railway and create a project from the GitHub repository, following Railway's [Quick Start](https://docs.railway.com/quick-start) or [Flask deployment guide](https://docs.railway.com/guides/flask).
- [ ] Create one service for the 311 app. Set its root directory to the repository root.
- [ ] Confirm the build detects the root `requirements.txt`; inspect build logs and verify the dependencies, including Gunicorn, install successfully. Railway documents overrides in [Build Configuration](https://docs.railway.com/builds/build-configuration).
- [ ] Set the service start command to the Gunicorn command above in Railway's service settings. See [Start Command](https://docs.railway.com/deployments/start-command).
- [ ] Do **not** add a Railway database service.
- [ ] Do **not** set `DATABASE_URL`. Leave it absent so `create_complaint_data_source()` chooses `CsvComplaintDataSource`.
- [ ] Leave `FLASK_DEBUG` unset or set it to `0`; do not run the Flask development server in production.
- [ ] Review all configured variables before deploying. Only add variables the 311 app actually needs; Railway documents them under [Variables](https://docs.railway.com/variables).

## 4. Deploy and verify

- [ ] Trigger the first deployment and inspect both build and runtime logs. Railway's [deployment guide](https://docs.railway.com/deployments) describes start commands, logs, health checks, and rollbacks.
- [ ] Confirm the deployment remains running and that Railway reports no missing dependency, import, CSV path, or port-binding errors.
- [ ] In the deployed service, open **Settings → Networking → Public Networking** and select **Generate Domain**. Copy the generated `*.up.railway.app` domain; the app's home page is at `https://<generated-domain>/` (the root path `/`). The deployment logs show the start command, not this public URL.
- [ ] Test the public page, static assets, invalid ZIP feedback, a ZIP with matching records, and a ZIP with no results.
- [ ] Check the service's memory and startup behavior after the first page request, since this is when the app loads the full CSV into memory.
- [ ] Optionally configure a Railway health check after choosing an endpoint. Railway health checks require a successful 2xx response; see [Healthchecks](https://docs.railway.com/deployments/healthchecks). Do not configure one until its behavior and the CSV loading cost are understood.
- [ ] After a successful deploy, test a new deployment or restart and verify the app still loads the bundled CSV. The CSV is read-only and needs no persistent volume.

## 5. Keep spending within the limit

- [ ] Review the current [Railway pricing](https://docs.railway.com/pricing) and your account plan before enabling public traffic.
- [ ] Configure a compute usage email alert below the $10/month ceiling and a hard compute usage limit no higher than $10 if available for the account. Railway notes that reaching a hard limit takes workloads offline; see [Cost Control](https://docs.railway.com/pricing/cost-control).
- [ ] Monitor actual compute and network usage after deployment. Do not add a database, persistent volume, replica, or other service without first checking its effect on the monthly budget.

## Completion criteria

- [ ] A Railway production deployment starts with Gunicorn and binds to Railway's `PORT`.
- [ ] Public GET and ZIP-search requests work with `DATABASE_URL` absent.
- [ ] The deployed app reads the bundled CSV and its memory use fits the selected service.
- [ ] No comments demo or database service is deployed.
- [ ] Usage controls and monitoring are configured for the $10/month maximum.

## Railway references

- [Quick Start](https://docs.railway.com/quick-start)
- [Flask guide](https://docs.railway.com/guides/flask)
- [Build Configuration](https://docs.railway.com/builds/build-configuration)
- [Start Command](https://docs.railway.com/deployments/start-command)
- [Variables](https://docs.railway.com/variables)
- [Healthchecks](https://docs.railway.com/deployments/healthchecks)
- [Pricing](https://docs.railway.com/pricing)
- [Cost Control](https://docs.railway.com/pricing/cost-control)
