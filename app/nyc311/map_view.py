import folium
import pandas as pd


DEFAULT_LOCATION = (40.712776, -74.005974)
DEFAULT_ZOOM = 12
NYC_BOUNDS = (40.49, 40.92, -74.26, -73.70)
MAP_PADDING = (20, 20)
MAP_MAX_ZOOM = 16
CIRCLE_STYLE = {
    "radius": 20,
    "color": "#be535b",
    "fill": True,
    "fill_color": "#dd0426",
    "fill_opacity": 0.7,
}


def is_nyc_location(latitude, longitude):
    south, north, west, east = NYC_BOUNDS
    return south <= latitude <= north and west <= longitude <= east


def render_complaint_map(complaints, map_factory=folium.Map):
    map_view = map_factory(location=DEFAULT_LOCATION, zoom_start=DEFAULT_ZOOM)
    locations = []

    for _, complaint in complaints.iterrows():
        latitude = complaint["Latitude"]
        longitude = complaint["Longitude"]
        if pd.isna(latitude) or pd.isna(longitude):
            continue

        latitude = float(latitude)
        longitude = float(longitude)
        if not is_nyc_location(latitude, longitude):
            continue

        popup = (
            f"Date Closed: {complaint['ClosedDate']}<br><br>"
            f"Complaint Type: {complaint['ComplaintType']}<br><br>"
            f"Agency: {complaint.get('AgencyName', 'Not available')}"
        )
        folium.Circle(
            location=[latitude, longitude],
            popup=folium.Popup(popup, max_width=300),
            **CIRCLE_STYLE,
        ).add_to(map_view)
        locations.append([latitude, longitude])

    if locations:
        map_view.fit_bounds(
            locations,
            padding=MAP_PADDING,
            max_zoom=MAP_MAX_ZOOM,
        )

    return map_view._repr_html_()
