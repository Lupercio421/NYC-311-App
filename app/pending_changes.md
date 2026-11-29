# Pending and Incoming Changes

Track upcoming HTML and Python file changes here.

## HTML

- [x] Replace `base.html` with a complete HTML5 document: add `<!doctype html>`, `<html lang="en">`, charset, and responsive viewport metadata.
- [x] Keep only one Bootstrap version and remove duplicate Bootstrap CSS/JS imports.
- [x] Move all styles from `homepage2.html` into `static/style.css`; remove template-local `<style>` blocks.
- [x] Modernize `homepage2.html` with semantic `<main>`, `<section>`, and `<header>` elements.
- [x] Repair malformed markup in `homepage.html` and `homepage2.html`, including mismatched `</p>`, `</h5>`, and `</tr>` tags.
- [x] Remove deprecated `<font>` tags and use CSS classes for text color.
- [x] Close the ZIP-code form correctly and add `label`, `inputmode="numeric"`, and a useful pattern or validation hint.
- [x] Consolidate the navigation and footer markup in `base.html` so child templates do not redefine page structure.
- [x] Replace grid-heavy layout markup with responsive, semantic content while preserving the three-column cards and map sections.
- [x] Add meaningful image alt text and use the Jinja `url_for` helper for every static image.
- [x] Remove references to missing `vendor/`, `js/`, and plugin assets, or add them to the project.
- [x] Upgrade or remove obsolete Bootstrap 3 markup in `main_page.html`; add labels and improve the comments form.
- [x] Remove dead JavaScript and HERE Maps imports from `base.html` unless they are used.
- [x] Add visible keyboard focus styles, sufficient color contrast, and a skip-navigation link.
- [x] Treat `homepage2.html` as the active 311 page and modernized `home.html` and `main_page.html` as separate legacy/application views.
- [x] Center the hero content and ZIP-code form across the full-width header in `homepage2.html`.
- [x] Constrain Folium's generated wrapper and iframe height so the white `map-panel` contains the Leaflet map without overflow.

## Python

- [x] Organize the 311 application and comments demo into separate Python packages, with route, data, map, model, and application modules grouped by responsibility.
- [x] Validate submitted comments server-side for missing, blank, and over-limit content; display an accessible form error and preserve submitted text.
- [x] Move complaint loading and column normalization out of `nyc311_app.py` route logic into a small data-access component with a consistent result shape for CSV and database sources.
- [x] Remove database and CSV reads from module import time; initialize/load data explicitly so imports are predictable and tests can control dependencies.
- [x] Separate request handling, complaint search, and Folium map construction so each component has one clear responsibility.
- [x] Pass the complaint data source and map-building dependencies into the relevant functions or application setup rather than relying on module-level globals and concrete dependencies.
- [x] Define and validate the expected complaint data fields at the loader boundary so CSV and database sources are safely substitutable.
- [x] Move map colors, coordinate bounds, and other stable map settings into named configuration/constants, allowing map behavior to be extended without modifying core route logic.
- [x] Add focused tests for the data-source contract, ZIP search behavior, and map construction using small controlled datasets.
- [x] Research and fix the ZIP-code Folium circle flow by normalizing ZIP, latitude, longitude, and database/CSV column names.
- [x] Add Folium circle styling with a valid fill color and opacity.
- [x] Fit the map bounds when matching circles are found and return clear no-results or invalid-ZIP messages.
- [x] Prevent ZIP searches from zooming out to out-of-NYC coordinate errors by filtering invalid coordinates before creating circles or map bounds.
- [x] After a ZIP search returns matching calls, automatically navigate to the `#map` section; keep invalid-ZIP and no-results feedback at the search form.
- [ ] Modernize the active Flask entry point and route it to a clearly named template such as `index.html`.
- [x] Validate ZIP-code input server-side before querying the map or database.
- [x] Remove hard-coded database credentials from the Flask applications and disable debug mode by default.
- [ ] Replace direct database access patterns with guarded, parameterized queries or SQLAlchemy models.
- [ ] Add CSRF protection and appropriate form handling for POST requests.
- [ ] Add explicit HTTP status handling and user-visible error states for invalid ZIP codes or database failures.
