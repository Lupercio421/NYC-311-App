from flask import Blueprint, render_template, request


def create_blueprint(catalog, map_renderer):
    blueprint = Blueprint("nyc311", __name__)

    @blueprint.route("/", methods=["GET", "POST"])
    def home():
        complaints = catalog.empty_results()
        message = None
        if request.method == "POST":
            zipcode = (request.form.get("zipcode") or "").strip()
            complaints, message = catalog.search_zip(zipcode)

        scroll_to_map = message is None and not complaints.empty
        return render_template(
            "homepage2.html",
            cmap=map_renderer(complaints),
            pairs=catalog.top_boroughs(),
            message=message,
            scroll_to_map=scroll_to_map,
        )

    return blueprint
