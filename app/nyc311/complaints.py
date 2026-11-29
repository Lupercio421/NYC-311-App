import os
from pathlib import Path
from typing import Protocol

import pandas as pd
from sqlalchemy import create_engine


REQUIRED_COLUMNS = {
    "UniqueKey",
    "ClosedDate",
    "AgencyName",
    "ComplaintType",
    "IncidentZip",
    "Borough",
    "Latitude",
    "Longitude",
}

COLUMN_ALIASES = {
    "Unique.Key": "UniqueKey",
    "Closed.Date": "ClosedDate",
    "Agency.Name": "AgencyName",
    "Complaint.Type": "ComplaintType",
    "Incident.Zip": "IncidentZip",
}


class ComplaintDataSource(Protocol):
    def load(self) -> pd.DataFrame:
        """Return complaint rows in the source's native column format."""


class CsvComplaintDataSource:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> pd.DataFrame:
        return pd.read_csv(self.path)


class SqlComplaintDataSource:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def load(self) -> pd.DataFrame:
        engine = create_engine(self.database_url)
        try:
            with engine.connect() as connection:
                return pd.read_sql_query("SELECT * FROM complaint", connection)
        finally:
            engine.dispose()


def create_complaint_data_source(
    database_url=None,
    csv_path=None,
) -> ComplaintDataSource:
    if database_url is None:
        database_url = os.getenv("DATABASE_URL")
    if database_url:
        return SqlComplaintDataSource(database_url)

    if csv_path is None:
        csv_path = Path(__file__).resolve().parents[2] / "resources" / "complaint.csv"
    return CsvComplaintDataSource(Path(csv_path))


def normalize_complaints(data: pd.DataFrame) -> pd.DataFrame:
    normalized = data.rename(columns=COLUMN_ALIASES).copy()
    missing_columns = REQUIRED_COLUMNS - set(normalized.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Complaint data is missing required columns: {missing}")

    normalized["IncidentZip"] = (
        normalized["IncidentZip"]
        .astype("string")
        .str.strip()
        .str.extract(r"^(\d{5})(?:\.0+)?$", expand=False)
    )
    return normalized


class ComplaintCatalog:
    def __init__(self, source: ComplaintDataSource):
        self.source = source
        self._data = None

    @property
    def data(self) -> pd.DataFrame:
        if self._data is None:
            self._data = normalize_complaints(self.source.load())
        return self._data

    def top_boroughs(self, limit=3):
        counts = self.data.groupby("Borough")["UniqueKey"].count()
        return [
            (borough, int(count))
            for borough, count in counts.nlargest(limit).items()
        ]

    def empty_results(self) -> pd.DataFrame:
        return self.data.iloc[0:0]

    def search_zip(self, zipcode: str):
        if not zipcode.isdigit() or len(zipcode) != 5:
            return self.empty_results(), "Enter a valid five-digit ZIP code."

        matches = self.data[self.data["IncidentZip"] == zipcode]
        if matches.empty:
            return matches, f"No 311 calls were found for ZIP code {zipcode}."

        return matches, None
