import unittest
from unittest.mock import patch, mock_open
import update_password  # your module

class TestUpdatePasswordRun(unittest.TestCase):

    def setUp(self):
        self.patcher_load = patch('update_password.load_json_file')
        self.patcher_save = patch('update_password.save_json_file')
        self.mock_load_json = self.patcher_load.start()
        self.mock_save_json = self.patcher_save.start()
        self.addCleanup(self.patcher_load.stop)
        self.addCleanup(self.patcher_save.stop)

    @patch('builtins.print')
    def test_not_logged_in(self, mock_print):
        self.mock_load_json.return_value = None
        update_password.run(["--current", "old", "--new", "new"])
        mock_print.assert_any_call("❌ You must be logged in to update your password.")

    @patch('builtins.print')
    def test_missing_arguments(self, mock_print):
        self.mock_load_json.side_effect = [{"email": "user@wethinkcode.co.za", "logged_in": True}, []]
        update_password.run(["--current", "old"])
        mock_print.assert_any_call("Usage: python3 main.py update_password --current <old_pwd> --new <new_pwd>")

    @patch('builtins.print')
    def test_invalid_command_format(self, mock_print):
        self.mock_load_json.side_effect = [
        {"email": "user@wethinkcode.co.za", "logged_in": True},
        []
    ]
        update_password.run(["--current", "old", "--new"])  # 👈 missing value after --new
        mock_print.assert_any_call("❌ Invalid command format.")

    @patch('builtins.print')
    def test_current_password_incorrect(self, mock_print):
        self.mock_load_json.side_effect = [
            {"email": "user@wethinkcode.co.za", "logged_in": True},  # session
            [{"email": "user@wethinkcode.co.za", "password": "correct"}]  # users
        ]
        update_password.run(["--current", "wrong", "--new", "newpass"])
        mock_print.assert_any_call("❌ Current password is incorrect.")

    @patch('builtins.print')
    def test_user_not_found(self, mock_print):
        self.mock_load_json.side_effect = [
            {"email": "ghost@wethinkcode.co.za", "logged_in": True},  # session
            [{"email": "someone@wethinkcode.co.za", "password": "pass"}]  # users
        ]
        update_password.run(["--current", "pass", "--new", "newpass"])
        mock_print.assert_any_call("❌ User session invalid or user not found.")

    @patch('builtins.print')
    def test_password_update_successful(self, mock_print):
        user = {"email": "user@wethinkcode.co.za", "password": "old"}
        self.mock_load_json.side_effect = [
            {"email": "user@wethinkcode.co.za", "logged_in": True},  # session
            [user.copy()]  # users
        ]
        update_password.run(["--current", "old", "--new", "new"])
        self.mock_save_json.assert_called_once()
        mock_print.assert_any_call("✅ Password updated successfully.")

