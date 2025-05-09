# fun-ex-code-clinics

This is the starter code for the `fun-ex-code-clinics` team project.

**Note**: Remember to update the `.lms/exercises.toml` file with the student email addresses of all team members, as the LMS will use this to allocate relevant activities to team members.

Refer to the Miro board for the project overview and specifications.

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
