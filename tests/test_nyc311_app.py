import unittest

import pandas as pd

from app.nyc311 import create_app
from app.nyc311.complaints import ComplaintCatalog, normalize_complaints
from app.nyc311.map_view import render_complaint_map


class InMemoryComplaintSource:
    def __init__(self, data):
        self.data = data
        self.load_count = 0

    def load(self):
        self.load_count += 1
        return self.data.copy()


def sample_complaints():
    return pd.DataFrame(
        [
            {
                "UniqueKey": 1,
                "ClosedDate": "2020-04-29",
                "AgencyName": "NYPD",
                "ComplaintType": "Noise",
                "IncidentZip": 10001,
                "Borough": "MANHATTAN",
                "Latitude": 40.7506,
                "Longitude": -73.9972,
            },
            {
                "UniqueKey": 2,
                "ClosedDate": "2020-04-30",
                "AgencyName": "NYPD",
                "ComplaintType": "Parking",
                "IncidentZip": 10001,
                "Borough": "MANHATTAN",
                "Latitude": 41.5,
                "Longitude": -77.5,
            },
        ]
    )


class ComplaintCatalogTests(unittest.TestCase):
    def test_normalizes_sql_columns_and_numeric_zip_codes(self):
        data = sample_complaints()
        expected_zip_codes = data["IncidentZip"].astype("string")
        sql_data = data.rename(
            columns={
                "UniqueKey": "Unique.Key",
                "ClosedDate": "Closed.Date",
                "AgencyName": "Agency.Name",
                "ComplaintType": "Complaint.Type",
                "IncidentZip": "Incident.Zip",
            }
        )

        normalized = normalize_complaints(sql_data)

        pd.testing.assert_series_equal(
            normalized["IncidentZip"],
            expected_zip_codes,
            check_names=False,
        )
        self.assertIn("ComplaintType", normalized.columns)

    def test_loads_source_once_and_searches_zip(self):
        data = sample_complaints()
        zipcode = str(data.loc[0, "IncidentZip"])
        source = InMemoryComplaintSource(data)
        catalog = ComplaintCatalog(source)

        matches, message = catalog.search_zip(zipcode)
        expected_matches = catalog.data[catalog.data["IncidentZip"] == zipcode]
        catalog.top_boroughs()

        pd.testing.assert_frame_equal(matches, expected_matches)
        self.assertIsNone(message)
        self.assertEqual(source.load_count, 1)

    def test_invalid_and_missing_zip_have_clear_messages(self):
        data = sample_complaints()
        known_zipcodes = set(data["IncidentZip"].astype("string"))
        missing_zipcode = next(
            f"{candidate:05d}"
            for candidate in range(100000)
            if f"{candidate:05d}" not in known_zipcodes
        )
        catalog = ComplaintCatalog(InMemoryComplaintSource(data))

        invalid_matches, invalid_message = catalog.search_zip("abc")
        missing_matches, missing_message = catalog.search_zip(missing_zipcode)

        self.assertTrue(invalid_matches.empty)
        self.assertEqual(invalid_message, "Enter a valid five-digit ZIP code.")
        self.assertTrue(missing_matches.empty)
        self.assertIn(missing_zipcode, missing_message)


class MapRenderingTests(unittest.TestCase):
    def test_map_excludes_outlier_coordinates(self):
        html = render_complaint_map(sample_complaints())

        self.assertIn("#be535b", html)
        self.assertIn("fitBounds", html)
        self.assertNotIn("-77.5", html)


class FlaskRouteTests(unittest.TestCase):
    def test_route_uses_injected_source_and_map_renderer(self):
        data = sample_complaints()
        zipcode = str(data.loc[0, "IncidentZip"])
        borough = data.loc[0, "Borough"]
        source = InMemoryComplaintSource(data)
        app = create_app(source, map_renderer=lambda complaints: f"map:{len(complaints)}")
        app.config["TESTING"] = True
        client = app.test_client()

        response = client.post("/", data={"zipcode": zipcode})
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("map:2", html)
        self.assertIn(borough, html)
        self.assertIn('data-scroll-to-map="true"', html)
        self.assertEqual(source.load_count, 1)

    def test_invalid_or_unmatched_zip_does_not_scroll_to_map(self):
        data = sample_complaints()
        missing_zipcode = str(int(data["IncidentZip"].max()) + 1).zfill(5)
        app = create_app(
            InMemoryComplaintSource(data),
            map_renderer=lambda complaints: f"map:{len(complaints)}",
        )
        app.config["TESTING"] = True
        client = app.test_client()

        invalid_response = client.post("/", data={"zipcode": "invalid"})
        unmatched_response = client.post("/", data={"zipcode": missing_zipcode})

        self.assertIn('data-scroll-to-map="false"', invalid_response.get_data(as_text=True))
        unmatched_html = unmatched_response.get_data(as_text=True)
        self.assertIn('data-scroll-to-map="false"', unmatched_html)
        self.assertIn(missing_zipcode, unmatched_html)


if __name__ == "__main__":
    unittest.main()
