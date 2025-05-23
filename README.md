# fun-ex-code-clinics

This is the starter code for the `fun-ex-code-clinics` team project.

**Note**: Remember to update the `.lms/exercises.toml` file with the student email addresses of all team members, as the LMS will use this to allocate relevant activities to team members.

## Project Structure

This repository contains the following files already:

* `tests/` - this directory contains LMS acceptance tests, which will be run against your code when you submit.
* `secrets/credentials.json` - this file needs to be used with the Google Python module in order to authenticate with the Google API
* `clinic.py` - empty placeholder python file to get you going with the clinic setup and bookings
* `calendar-sync.py` - empty placeholder python file to get started with the tool to sync calendars
* `requirements.txt` - file to use with `PIP` to install Google Python module

### To Test

* To run all the acceptance tests: `python -m unittest tests/test_main.py`
* _Note_: at the minimum, these (*unedited*) tests must succeed before you may submit the solution for review.



# Coding Clinics Booking System 

The Code Clinic Booking System is a simple, command-line-based tool designed to streamline the booking and management of appointments for coding assistance sessions. It is tailored for educational institutions or organizations where volunteers offer scheduled help sessions to students.

Features

    Logging in: Logs in a user as either a volunteer or a student

    Create Slots: Volunteers can create time slots for upcoming coding assistance sessions.

    Delete Slot: Volunteers can remove slots that are no longer available.

    Book Slot: Students can browse available time slots and book appointments.

    Cancel Booking: Students can cancel existing appointments if needed.

    View Calendar: Users can view a schedule of available sessions.

    View Booking Details: Users can see detailed information about their booked sessions.

    Unit testing: Unit testing for every file in the code clinics 


