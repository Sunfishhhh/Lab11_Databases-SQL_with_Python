# Activity 11 — Databases & SQL with Python
Suatin, John Paolo | TUPM-26-1180 | BS ECE – 1st Year

Open this folder in VS Code. Run commands from this folder in PowerShell. Use `python` instead of `py` if needed.

## Main activity
- `01_Data_and_Observation/main_procedures.ipynb`: Procedures 1–14, including CSV export; executed with approved sample inputs.
- `01_Data_and_Observation/activity11.ipynb`: all 20 assessment queries on pages 11–13, with executed outputs.
- `01_Data_and_Observation/students.db` and `students_export.csv`: four restored sample records and course data (CSV contains student rows only).
- Run the assessment separately with `py 01_Data_and_Observation/run_snippets.py --keyword Suatin`.
- Both notebooks can be run from their own directory using VS Code's Python/Jupyter extension. The procedures notebook resets the dedicated lab tables; do not use an unrelated database.

## Additional exercises
```
py 02_Additional_Exercises/enrollment_tracker.py --demo
py 02_Additional_Exercises/attendance_tracker.py --demo
```
Remove `--demo` for interactive CLI mode. The included text logs are actual test outputs.

## Profile management (exercise 3)
```
cd 02_Additional_Exercises/profile_app
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_profile_core.py
.\.venv\Scripts\python.exe test_web.py
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000/ and sign in using `student` / `Lab11Demo!`. Update the name and upload `sample_avatar.png`. Take a screenshot of the updated dashboard for the exercise test output. Local demo credentials only; not for public deployment.

## Scope and verification
The manual does not specify a GitHub submission or an exact folder layout. This folder includes runnable project files, generated data, and test evidence; the written-answer sheet is separate. The main procedures use a reopened connection after step 8 and restored sample records after step 10. Attendance reports replace the apparently copied profile-output instructions in Exercise 2. All assessment queries and both CLI demos were tested; profile core tests passed. The Flask web test requires local dependencies and has not been verified here. The user has shown the login screen running locally, but the updated dashboard is not yet verified.
