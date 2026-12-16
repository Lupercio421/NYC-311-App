# Local development guide

## What is in this repository?

The project contains two Flask applications. The 311 site is organized in `app/nyc311/`: `complaints.py` handles complaint data loading and search, `map_view.py` renders the Folium map, and `routes.py` handles HTTP requests. The comments demo is in `app/comments/`, with its SQLAlchemy model and application setup separated into different modules. Both applications share templates in `app/templates/` and static files in `app/static/`.

The top-level `app/nyc311_app.py` and `app/flask_app.py` modules remain as compatibility imports for the reorganized packages. The dataset represents a historical period in 2020; it is not a live 311 feed.

Data and dependencies:

- `resources/complaint.csv` is the default local data source. If `DATABASE_URL` is set, the 311 app reads the `complaint` table from that database instead.
- `resources/Dump.sql` is a MySQL 8.0 dump containing a `complaint` table.
- The repository-root `requirements.txt` lists the Python packages used by the applications. It includes Gunicorn for production hosting.
- The project Python version is **3.12.16**. Check `python3.12 --version` before creating the virtual environment; the existing environment may have been created with a different Python version.

## Prerequisites

- Python 3.12.16
- Docker Desktop (or another Docker Engine) only if you want to test the optional MySQL data source

Run commands below from the repository root.

## 1. Create and install the Python environment

If you do not already have a project virtual environment:

```bash
python3.12 -m venv .venv
```

Confirm that the interpreter is the expected version:

```bash
python3.12 --version
```

It should report `Python 3.12.16`. If `.venv` already exists and uses a different Python version, recreate that environment with Python 3.12.16 before continuing.

Activate it and install the project dependencies:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 2. Start a local MySQL database

MySQL is optional: without `DATABASE_URL`, the 311 app uses the local CSV. To use the SQL dataset, the dump was produced by MySQL 8.0; start a local MySQL 8 image:

```bash
docker run --name nyc311-mysql \
  -e MYSQL_ROOT_PASSWORD=${localroot} \
  -e MYSQL_DATABASE=311calls \
  -e MYSQL_USER=nyc311 \
  -e MYSQL_PASSWORD=${localdev} \
  -p 127.0.0.1:3307:3306 \
  -v nyc311-mysql-data:/var/lib/mysql \
  -d mysql:8.4
```

These example passwords are for local development only. The port is bound to the local computer, not all network interfaces. Wait for MySQL to finish initializing:

```bash
docker logs -f nyc311-mysql
```

Stop following the logs once MySQL reports that it is ready. On later runs, start the existing container with:

```bash
docker start nyc311-mysql
```

## 3. Load the provided SQL data

Import the dump into the `311calls` database:

```bash
docker exec -i nyc311-mysql mysql -uroot -plocalroot 311calls < resources/Dump.sql
```

The dump drops and recreates the `complaint` table. Confirm that it loaded:

```bash
docker exec -it nyc311-mysql mysql -u nyc311 -p -D 311calls \
  -e "SELECT COUNT(*) FROM complaint;"
```

The CSV and SQL dump are separate copies of the data. The application uses one configured data source for both the map and borough summary.

## 4. Configure the 311 app data source

To use the CSV, leave `DATABASE_URL` unset. To use the local MySQL database, set the connection URL in the terminal where Flask will run:

```bash
export DATABASE_URL='mysql+pymysql://nyc311:localdev@127.0.0.1:3307/311calls'
```

Keep local credentials out of committed source files.

## 5. Run and smoke-test the 311 page

With the virtual environment active, start the 311 application from the repository root:

```bash
python -m app.nyc311
```

Open <http://127.0.0.1:5000/> and submit a NYC ZIP code present in the selected data source, such as `11226`. The page should show the borough summary and a map of matching calls. MySQL only needs to be running if `DATABASE_URL` is set.

To stop Flask, press `Ctrl+C`. To stop MySQL while keeping its data volume for next time:

```bash
docker stop nyc311-mysql
```

## Troubleshooting

- **Cannot connect to MySQL:** Check `docker ps` and confirm `nyc311-mysql` is running and port `3307` is available.
- **Access denied:** Check the `DATABASE_URL` value and ensure it matches the local MySQL user and password used above.
- **`complaint` table not found:** Import `resources/Dump.sql` into the `311calls` database as shown above.
- **CSV file not found:** Confirm the app uses the project-relative path in step 4; the original absolute path only exists on the hosted server.
- **Import or installation errors:** Confirm the active environment reports Python 3.12.16 (`python --version`) and that the virtual environment is activated. Check that dependencies were installed from the repository-root `requirements.txt`.
