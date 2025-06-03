# tests/test_login.py
import unittest
import json
import os
from unittest.mock import patch
from io import StringIO

from commands import login

class TestLogin(unittest.TestCase):
    def setUp(self):
        # Create a test users.json
        self.test_users = [
            {"email": "test@wethinkcode.com", "password": "1234", "role": "student"},
            {"email": "volunteer@help.com", "password": "abcd", "role": "volunteer"}
        ]
        with open("users.json", "w") as f:
            json.dump(self.test_users, f)

    def tearDown(self):
        # Cleanup test files
        if os.path.exists("users.json"):
            os.remove("users.json")
        if os.path.exists("session.json"):
            os.remove("session.json")

    def test_successful_login(self):
        args = ["--user", "test@wethinkcode.com", "--password", "1234"]
        with patch("sys.stdout", new=StringIO()) as fake_out:
            login.run(args)
            output = fake_out.getvalue()
            self.assertIn("✅ Login successful as student", output)

    def test_wrong_password(self):
        args = ["--user", "test@wethinkcode.com", "--password", "wrong"]
        with patch("sys.stdout", new=StringIO()) as fake_out:
            login.run(args)
            output = fake_out.getvalue()
            self.assertIn("❌ Incorrect password", output)

    def test_user_not_found(self):
        args = ["--user", "unknown@user.com", "--password", "1234"]
        with patch("sys.stdout", new=StringIO()) as fake_out:
            login.run(args)
            output = fake_out.getvalue()
            self.assertIn("❌ Login failed: User not found", output)

if __name__ == "__main__":
    unittest.main()
