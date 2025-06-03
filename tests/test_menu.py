import json
from unittest import mock
import commands.menu as menu

def test_student_menu_output(capsys):
    session = {
        "email": "student@wethinkcode.co.za",
        "role": "student",
        "logged_in": True
    }
    with mock.patch("builtins.open", mock.mock_open(read_data=json.dumps(session))):
        menu.run([])

    captured = capsys.readouterr()
    assert "📋 Logged in as: STUDENT" in captured.out
    assert "🔹 book --slot-id <id>" in captured.out
    assert "🔹 view --mine" in captured.out
    assert "🔹 view --mine" in captured.out
    assert "🔹 cancel --slot-id <id>" in captured.out
    assert "🔹 logout" in captured.out

def test_volunteer_menu_output(capsys):
    session = {
        "email": "mentor@volunteer.com",
        "role": "volunteer",
        "logged_in": True
    }
    with mock.patch("builtins.open", mock.mock_open(read_data=json.dumps(session))):
        menu.run([])

    captured = capsys.readouterr()
    assert "📋 Logged in as: VOLUNTEER" in captured.out
    assert "🔹 volunteer --slot-id <id>" in captured.out
    assert "🔹 view --mine" in captured.out


def test_not_logged_in(capsys):
    session = {
        "email": "someone@wethinkcode.co.za",
        "role": "student",
        "logged_in": False
    }
    with mock.patch("builtins.open", mock.mock_open(read_data=json.dumps(session))):
        menu.run([])

    captured = capsys.readouterr()
    assert "❌ Not logged in. Please login first." in captured.out
