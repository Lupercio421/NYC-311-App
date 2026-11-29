import os

from flask import Flask, redirect, render_template, request, url_for

from .models import Comment, MAX_COMMENT_LENGTH, db


def create_app(database_url=None):
    app = Flask(__name__, template_folder="../templates")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url or os.getenv(
        "COMMENTS_DATABASE_URL",
        "sqlite:///comments.sqlite3",
    )
    app.config["SQLALCHEMY_POOL_RECYCLE"] = 299
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "GET":
            return render_template(
                "main_page.html",
                comments=Comment.query.all(),
                submitted_comment="",
            )

        content = (request.form.get("contents") or "").strip()
        if not content:
            error = "Enter a comment before submitting."
        elif len(content) > MAX_COMMENT_LENGTH:
            error = f"Comments must be {MAX_COMMENT_LENGTH} characters or fewer."
        else:
            error = None

        if error:
            return (
                render_template(
                    "main_page.html",
                    comments=Comment.query.all(),
                    error=error,
                    submitted_comment=request.form.get("contents", ""),
                ),
                400,
            )

        comment = Comment(content=content)
        db.session.add(comment)
        db.session.commit()
        return redirect(url_for("index"))

    return app


app = create_app()
