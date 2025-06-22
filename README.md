# Code Clinics Booking System

Welcome to the **Code Clinics Booking System**. This is a Python-based command-line application developed at **WeThinkCode\_** to help students book one-on-one code clinic sessions with volunteer mentors. It integrates with Google Calendar for real-time scheduling and includes offline support.

---

## Features

* 🔐 **User Authentication**: Login with email and password; auto-registers new users with role selection.
* 🧑‍🎓🧑‍🏫 **Role-Based Menus**:

  * **Students**: Book, view, and cancel slots.
  * **Volunteers**: Create, view, and cancel available slots.
* 📆 **Google Calendar Sync**: Sync bookings and slot availability live with Google Calendar.
* 💾 **Offline Fallback**: Save bookings locally if offline and sync later.
* 📧 **Email Notifications**: Confirmation or failure emails sent on booking events.
* 🧪 **Unit Testing**: Coverage for booking, password updates, slot views, and menus.

---

## Project Structure

```
.
├── clinic.py                # Entry point script with login and redirection
├── main.py                  # Command dispatcher
├── menu.py                  # Interactive command menu based on user role
├── login.py                 # Login logic and session management
├── update_password.py       # Password update functionality
├── slot_management.py       # Core logic for managing slots and calendar sync
├── email_utils.py           # Sends emails with SMTP
├── data/
│   └── slots.json           # Local storage of slots
├── users.json               # User accounts
├── session.json             # Current session info
├── requirements.txt         # Python dependencies
├── tests/                   # Unit test scripts
│   ├── test_booking_slots.py
│   ├── test_clinic.py
│   ├── test_main.py
│   ├── test_menu.py
│   ├── test_slot_management_functions.py
│   └── test_update_password.py
```

---

## Setup Instructions

### 1. Clone the repo:

```bash
git clone <repo-url>
cd code-clinics-booking
```

### 2. Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Google Calendar Integration:

* Setup your [Google Cloud Project](https://console.cloud.google.com/) and OAuth credentials.
* Store credentials in `token.json` or appropriate service file.

### 4. Run the app:

```bash
python3 clinic.py
```

---

## Running Tests

All tests are written using `unittest` and `pytest` style. Run with:

```bash
python3 -m unittest discover -s tests
```

---

## Unit Tests Summary

### ✅ `test_booking_slots.py`

* Tests booking a free slot.
* Rejects already booked slots.
* Handles offline fallback.

### ✅ `test_clinic.py`

* Tests role prompt input handling.
* Tests role menu display.

### ✅ `test_main.py`

* Basic acceptance test of dispatcher integrity.

### ✅ `test_menu.py`

* Tests student and volunteer menu output.
* Checks behavior for not logged-in session.

### ✅ `test_slot_management_functions.py`

* Covers:

  * `merge_slots`
  * `fetch_all_slots_from_calendar`
  * `load_slots`, `save_slots`
  * `view_slots`
  * `sync_slots`

### ✅ `test_update_password.py`

* Validates:

  * Password mismatch rejection
  * Invalid input handling
  * Successful password update

---

## Authors

* 🔧 Developed by students at **WeThinkCode\_**

---

## License

MIT License — Free to use and modify.

---

## Notes

* This system is built with simplicity and clarity in mind.
* Ideal for CLI-based environments where calendar API integration is required.
* Great example of TDD, role-based access control, and offline-first design.

---

*Enjoy coding and mentoring! 💻*
