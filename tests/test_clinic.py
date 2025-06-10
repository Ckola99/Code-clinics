from clinic import *

def test_prompt_role_student(monkeypatch):
   monkeypatch.setattr('builtins.input', lambda _: '1')
   assert prompt_role() == "student"
   
def test_prompt_role_volunteer(monkeypatch):
   monkeypatch.setattr('builtins.input', lambda _: '2')
   assert prompt_role() == "volunteer"

def test_prompt_role_invalid(monkeypatch):
   monkeypatch.setattr('builtins.input', lambda _: '5')
   assert prompt_role() is None
   
def test_show_role_menu_student(capsys):
   show_role_menu("student")
   captured = capsys.readouterr()
   assert "Logged in as: STUDENT" in captured.out
   assert "book --slot-id" in captured.out

def test_show_role_menu_volunteer(capsys):
   show_role_menu("volunteer")
   captured = capsys.readouterr()
   assert "Logged in as: VOLUNTEER" in captured.out
   assert "volunteer --slot-id" in captured.out

def test_show_role_menu_invalid(capsys):
   show_role_menu("admin")
   captured = capsys.readouterr()
   assert "❌ Unknown role" in captured.out

