import unittest
from unittest.mock import patch, MagicMock
import login  # import your login.py module

class TestLoginRun(unittest.TestCase):

    def setUp(self):
        # Patch load_users, save_users, save_session for all tests
        patcher_load = patch('login.load_users')
        patcher_save_users = patch('login.save_users')
        patcher_save_session = patch('login.save_session')
        patcher_generate_pwd = patch('login.generate_random_password', return_value="TempPass1")

        self.mock_load_users = patcher_load.start()
        self.mock_save_users = patcher_save_users.start()
        self.mock_save_session = patcher_save_session.start()
        self.mock_generate_pwd = patcher_generate_pwd.start()

        self.addCleanup(patcher_load.stop)
        self.addCleanup(patcher_save_users.stop)
        self.addCleanup(patcher_save_session.stop)
        self.addCleanup(patcher_generate_pwd.stop)

    @patch('builtins.print')
    def test_missing_args(self, mock_print):
        login.run([])
        mock_print.assert_any_call("Usage: python3 main.py login --user <email> --password <pwd>")

    @patch('builtins.print')
    def test_invalid_command_format(self, mock_print):
        login.run(["--user"])
        mock_print.assert_any_call("Usage: python3 main.py login --user <email> --password <pwd>")


    @patch('builtins.print')
    def test_new_student_registration(self, mock_print):
        self.mock_load_users.return_value = []

        args = ["--user", "newstudent@wethinkcode.co.za", "--password", "anything"]

        login.run(args)

        mock_print.assert_any_call("🆕 New student detected. Creating a temporary password.")
        mock_print.assert_any_call("Your temporary password is: TempPass1")
        mock_print.assert_any_call("Please login again with this password and set a new one.")
        self.mock_save_users.assert_called_once()
    
    @patch('builtins.print')
    def test_existing_student_unconfirmed_login(self, mock_print):
        user = {
            "email": "student@wethinkcode.co.za",
            "password": "correctpwd",
            "role": "student",
            "confirmed": False
        }
        self.mock_load_users.return_value = [user]

        args = ["--user", "student@wethinkcode.co.za", "--password", "correctpwd"]

        login.run(args)

        mock_print.assert_any_call("⚠️  First time login detected. Please confirm your registration and set a new password.")
        mock_print.assert_any_call("✅ Registration confirmed. Please update your password using:")
        self.mock_save_users.assert_called_once()
    
    @patch('builtins.print')
    def test_existing_student_confirmed_login_success(self, mock_print):
        user = {
            "email": "student@wethinkcode.co.za",
            "password": "correctpwd",
            "role": "student",
            "confirmed": True
        }
        self.mock_load_users.return_value = [user]

        args = ["--user", "student@wethinkcode.co.za", "--password", "correctpwd"]

        login.run(args)

        mock_print.assert_any_call("✅ Login successful as student student@wethinkcode.co.za.")
        self.mock_save_session.assert_called_once_with(user)

    @patch('builtins.print')
    def test_existing_student_wrong_password(self, mock_print):
        user = {
            "email": "student@wethinkcode.co.za",
            "password": "correctpwd",
            "role": "student",
            "confirmed": True
        }
        self.mock_load_users.return_value = [user]

        args = ["--user", "student@wethinkcode.co.za", "--password", "wrongpwd"]

        login.run(args)

        mock_print.assert_any_call("❌ Incorrect password. Please try again.")

    @patch('builtins.print')
    def test_volunteer_login_success(self, mock_print):
        user = {
            "email": "volunteer@campusteam.co.za",
            "password": "volpass",
            "role": "volunteer"
        }
        self.mock_load_users.return_value = [user]

        args = ["--user", "volunteer@campusteam.co.za", "--password", "volpass"]

        login.run(args)

        mock_print.assert_any_call("✅ Login successful as volunteer volunteer@campusteam.co.za.")
        self.mock_save_session.assert_called_once_with(user)

    @patch('builtins.print')
    def test_volunteer_not_found(self, mock_print):
        self.mock_load_users.return_value = []

        args = ["--user", "volunteer@campusteam.co.za", "--password", "somepass"]

        login.run(args)

        mock_print.assert_any_call("❌ Volunteer not found. New volunteer registration is not allowed.")

