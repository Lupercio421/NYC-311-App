# Railway hosting impact: NYC 311 app

**Status:** Decisions confirmed: deploy the **311 site** using the bundled CSV; keep the comments demo local. No hosting changes have been applied.  
**Budget constraint:** Keep Railway resources at or below **$10/month**. Verify current Railway pricing and usage before provisioning services; this document does not guarantee a particular deployment will fit that cap.
**Python runtime:** Use Python **3.12.16**.

## Scope and current architecture

This repository contains two independent Flask applications, not one app with two sets of pages. The initial deployment target is the **311 site**, using the bundled CSV as its data source. The comments demo remains a local-only demo and is not part of the Railway deployment.

- The **311 site** is created by `app.nyc311.create_app` and serves the ZIP-code search and complaint map.
- The **comments demo** is created by `app.comments.application.create_app` and serves the comment form; it remains a local-only demo.

The top-level modules [`app/nyc311_app.py`](app/nyc311_app.py) and [`app/flask_app.py`](app/flask_app.py) are compatibility entry points for those separate apps. The first Railway service should target the 311 app, not combine both applications.

## Classes and components affected

| Class or component | Hosting impact | Expected action |
| --- | --- | --- |
| `ComplaintDataSource` protocol in [`app/nyc311/complaints.py`](app/nyc311/complaints.py) | Defines the data-source interface used by the 311 app. It has no hosting-specific behavior. | No change expected unless a new hosted data source is introduced. |
| `CsvComplaintDataSource` in [`app/nyc311/complaints.py`](app/nyc311/complaints.py) | Reads the bundled historical `resources/complaint.csv` using a repository-relative path. The file is about 71 MB and contains roughly 373,000 lines including the header. | **Selected source:** include the CSV in the deployment and check memory/startup use on the chosen service. It is read-only and needs no database or persistent volume. |
| `SqlComplaintDataSource` and `create_complaint_data_source` in [`app/nyc311/complaints.py`](app/nyc311/complaints.py) | The factory selects SQL when `DATABASE_URL` is set; otherwise it selects the CSV. The SQL source runs `SELECT * FROM complaint`; a hosted database must be reachable and contain the expected table and columns. | A hosted database is not part of the initial deployment. Leave `DATABASE_URL` unset so the app uses the CSV. Revisit SQL only if data freshness, writes, or scale requirements change; the current SQL source loads the full result into the in-process catalog and does not by itself reduce app memory use. |
| `ComplaintCatalog` in [`app/nyc311/complaints.py`](app/nyc311/complaints.py) | Loads and normalizes all complaint data lazily, then caches it in process memory. A service restart/redeploy reloads that data; each separate service instance has its own cache. | Assess memory and startup time for the deployed dataset. No persistent application state is stored by this class. |
| `create_app` in [`app/nyc311/__init__.py`](app/nyc311/__init__.py) | Builds the 311 Flask app, catalog, and routes, and configures static/template directories. | Use this factory as the 311 WSGI application target. Confirm Railway uses Python 3.12.16 and its working directory and start command resolve the `app` package and its resources correctly. |
| `create_blueprint` and its `home` route in [`app/nyc311/routes.py`](app/nyc311/routes.py) | Handles public GET/POST requests. Deployment exposes this route to the internet; user input is already validated through `ComplaintCatalog.search_zip`. | No hosting-only class change identified. Add production error handling or request protections only if required by the deployment/security review. |
| `render_complaint_map` in [`app/nyc311/map_view.py`](app/nyc311/map_view.py) | Renders Folium map HTML in the server process. | Confirm server resource use and that clients can load the map’s external Leaflet assets. |
| `Comment` and the shared `db` extension in [`app/comments/models.py`](app/comments/models.py) | Local demo only; not part of the Railway deployment. | No Railway action. |
| `create_app` and module-level `app` in [`app/comments/application.py`](app/comments/application.py) | Local demo only; it reads `COMMENTS_DATABASE_URL`, defaulting to SQLite, and initializes Flask-SQLAlchemy. | No Railway action. Keep its local database configuration separate from the deployed 311 service. |

`InMemoryComplaintSource` and the test classes in [`tests/test_nyc311_app.py`](tests/test_nyc311_app.py) and [`tests/test_flask_app.py`](tests/test_flask_app.py) are test support, not runtime components. They should remain useful for checking the production configuration without requiring a live Railway database.

## Recommendation: use the historical CSV first

The local development guide describes the complaint data as a historical 2020 dataset, not a live 311 feed. For the current ZIP-search and map behavior, the CSV is the selected source: it avoids database provisioning and ongoing database costs, and the app only reads the dataset.

The CSV is about 71 MB, so check the deployed service's memory and startup behavior. Importantly, the current SQL path does not query only the requested ZIP code: it selects the full table, and `ComplaintCatalog` caches the full normalized dataset in process memory. Switching to a hosted database would therefore add cost and operational setup without currently avoiding the app's full-data memory use. Reconsider SQL if the dataset needs to update independently of deployments, the app needs frequent writes, or query volume/size requires a redesigned database-backed search.

## What the comments demo does

The comments demo is a separate, small comment-board application; it is not part of the 311 ZIP search or complaint map. Its page, [`app/templates/main_page.html`](app/templates/main_page.html), lists saved comments and provides a form to post another one. The route in [`app/comments/application.py`](app/comments/application.py) trims and validates submitted text (blank text is rejected and comments are limited to 4,096 characters), stores accepted comments as `Comment` records, and redirects back to the list.

There are no user accounts, authorship, editing/deletion workflow, moderation tools, or links between a comment and a 311 complaint in the current implementation. It remains a local demo and is excluded from the Railway deployment. If that decision changes, public submission behavior and persistent storage need to be reviewed first.

## Deployment concerns beyond classes

- **Startup:** Configure the Railway service to start the 311 WSGI app with Gunicorn. The root `requirements.txt` includes `gunicorn>=27.0.1,<28`; the service still needs a production start command that binds to Railway's `PORT`. The two apps each define `/` and are not currently mounted together.
- **Python runtime:** Configure Railway and local development to use Python 3.12.16, as documented in the local development guide.
- **Database and persistence:** The 311 app will use the read-only, repository-relative CSV; no database service is needed initially. The comments app writes to SQLite by default but is local-only and excluded from Railway.
- **Configuration:** Use Railway environment variables for database URLs and other deployment-specific settings. Keep secrets out of source control. The 311 app’s `DATABASE_URL` and comments app’s `COMMENTS_DATABASE_URL` are separate settings.
- **Cost limit:** Do not provision a database for the initial deployment. Check Railway’s current service and usage pricing; configure available spend alerts/limits and monitor actual usage against the $10/month maximum.
- **Runtime verification:** Test the selected app’s build/start command, public health/page response, static assets, ZIP search or comment submission, and behavior after a restart/redeploy. Existing unit tests use in-memory data or in-memory SQLite and do not verify Railway persistence.

## Confirmed decisions

1. Use the bundled historical CSV as the 311 app's initial data source; do not provision database storage to begin with.
2. Keep the comments demo local and exclude it from the Railway deployment.
