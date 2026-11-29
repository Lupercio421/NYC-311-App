import os

if __package__:
    from .nyc311 import create_app
else:
    from nyc311 import create_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
