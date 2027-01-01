import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from flask import Flask
from werkzeug.datastructures import MultiDict

from controllers.users_controller import UsersController
from forms import UserForm


class TotpSecretTestCase(unittest.TestCase):
    """Test that the TOTP secret is handled like the password"""

    SECRET = "JBSWY3DPEHPK3PXP"

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(SECRET_KEY="test", WTF_CSRF_ENABLED=False)
        self.config_models = Mock()

    def form(self, user=None, **data):
        form = UserForm(self.config_models, [], obj=user, formdata=MultiDict(data) if data else None)
        form.totp_enabled = True
        return form

    def update(self, user, **data):
        """Submit the user form with the given data and return the updated user"""
        controller = UsersController.__new__(UsersController)
        controller.handler = lambda: Mock(config=lambda: {"totp_enabled": True})
        controller.update_collection = Mock()
        controller.Group = controller.Role = controller.UserInfo = Mock()
        controller.send_invite = Mock()
        with self.app.test_request_context(method="POST"):
            form = self.form(None, name="demo", **data)
            controller.create_or_update_resources(user, form, Mock())
        return user

    def user(self):
        return SimpleNamespace(
            name="demo", description=None, email=None, totp_secret=self.SECRET, user_info=None,
            groups_collection=[], roles_collection=[], force_password_change=False,
            failed_sign_in_count=0, set_password=Mock()
        )

    def test_secret_is_not_rendered(self):
        with self.app.test_request_context():
            html = self.form(self.user()).totp_secret()
        self.assertNotIn(self.SECRET, html)
        self.assertIn('type="password"', html)

    def test_empty_field_keeps_secret(self):
        self.assertEqual(self.update(self.user()).totp_secret, self.SECRET)

    def test_new_secret_replaces_secret(self):
        self.assertEqual(self.update(self.user(), totp_secret="NEWSECRET").totp_secret, "NEWSECRET")

    def test_reset_removes_secret(self):
        self.assertIsNone(self.update(self.user(), totp_secret_reset="y").totp_secret)
