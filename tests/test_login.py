import unittest
from unittest.mock import patch, mock_open
import json
import builtins
import os

# Import the module functions
from your_module import (
    login_user, load_users, save_users,
    save_session, load_session,
    USERS_FILE, SESSION_FILE
)

class TestAuthSystem(unittest.TestCase):

    def setUp(self):
        self.mock_users = [
            {"email": "test@example.com", "password": "pass123", "role": "student"}
        ]
        self.mock_session = {
            "email": "test@example.com",
            "role": "student",
            "logged_in": True
        }

    @patch("builtins.open", new_callable=mock_open, read_data='[]')
    @patch("os.path.exists", return_value=True)
    def test_load_users(self, mock_exists, mock_file):
        users = load_users()
        self.assertEqual(users, [])

    @patch("builtins.open", new_callable=mock_open)
    def test_save_users(self, mock_file):
        save_users(self.mock_users)
        mock_file.assert_called_with(USERS_FILE, "w")
        handle = mock_file()
        handle.write.assert_called()

    @patch("builtins.open", new_callable=mock_open)
    def test_save_session(self, mock_file):
        save_session(self.mock_users[0])
        mock_file.assert_called_with(SESSION_FILE, "w")
        handle = mock_file()
        handle.write.assert_called()

    @patch("builtins.open", new_callable=mock_open, read_data=json.dumps({
        "email": "test@example.com",
        "role": "student",
        "logged_in": True
    }))
    @patch("os.path.exists", return_value=True)
    def test_load_session(self, mock_exists, mock_file):
        session = load_session()
        self.assertEqual(session["email"], "test@example.com")

    @patch("builtins.input", side_effect=["1"])  # Choosing "student" role
    @patch("builtins.open", new_callable=mock_open)
    @patch("os.path.exists", return_value=False)
    def test_new_user_creation(self, mock_exists, mock_file, mock_input):
        response = login_user("new@example.com", "newpass")
        self.assertIn("Login created", response)

    @patch("builtins.input", side_effect=[])
    @patch("builtins.open", new_callable=mock_open, read_data=json.dumps([
        {"email": "test@example.com", "password": "pass123", "role": "student"}
    ]))
    @patch("os.path.exists", return_value=True)
    def test_login_success(self, mock_exists, mock_file, mock_input):
        response = login_user("test@example.com", "pass123")
        self.assertIn("Login successful", response)

    @patch("builtins.open", new_callable=mock_open, read_data=json.dumps([
        {"email": "test@example.com", "password": "wrongpass", "role": "student"}
    ]))
    @patch("os.path.exists", return_value=True)
    def test_login_wrong_password(self, mock_exists, mock_file):
        response = login_user("test@example.com", "pass123")
        self.assertIn("Incorrect password", response)


if __name__ == "__main__":
    unittest.main()
