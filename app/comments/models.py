from flask_sqlalchemy import SQLAlchemy


MAX_COMMENT_LENGTH = 4096

db = SQLAlchemy()


class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(MAX_COMMENT_LENGTH))
