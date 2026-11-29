if __package__:
    from .comments.application import app, create_app
    from .comments.models import Comment, db
else:
    from comments.application import app, create_app
    from comments.models import Comment, db


__all__ = ["app", "create_app", "Comment", "db"]
