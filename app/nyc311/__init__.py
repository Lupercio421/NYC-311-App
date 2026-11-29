from flask import Flask

from .complaints import ComplaintCatalog, create_complaint_data_source
from .map_view import render_complaint_map
from .routes import create_blueprint

def create_app(complaint_source=None, map_renderer=render_complaint_map):
    app = Flask(
        __name__,
        static_folder="../static",
        template_folder="../templates",
    )
    source = (
        complaint_source
        if complaint_source is not None
        else create_complaint_data_source()
    )
    catalog = ComplaintCatalog(source)
    app.extensions["complaint_catalog"] = catalog
    app.register_blueprint(create_blueprint(catalog, map_renderer))
    return app


__all__ = ["create_app"]
