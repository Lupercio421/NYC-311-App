import unittest

from app.comments.application import create_app
from app.comments.models import Comment, db


class CommentValidationTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("sqlite://")
        self.app.config["TESTING"] = True
        with self.app.app_context():
            db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_missing_and_blank_comments_are_rejected(self):
        for form_data in ({}, {"contents": " \n\t "}):
            with self.subTest(form_data=form_data):
                response = self.client.post("/", data=form_data)
                self.assertEqual(response.status_code, 400)
                self.assertIn(b"Enter a comment before submitting.", response.data)

        with self.app.app_context():
            self.assertEqual(Comment.query.count(), 0)

    def test_oversized_comment_is_rejected(self):
        response = self.client.post("/", data={"contents": "x" * 4097})

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"4096 characters or fewer", response.data)
        with self.app.app_context():
            self.assertEqual(Comment.query.count(), 0)

    def test_valid_comment_is_trimmed_and_saved(self):
        response = self.client.post("/", data={"contents": "  useful feedback  "})

        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            comment = Comment.query.one()
            self.assertEqual(comment.content, "useful feedback")


if __name__ == "__main__":
    unittest.main()
