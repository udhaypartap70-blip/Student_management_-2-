# Student Management Analytics System

A desktop application for managing student records and visualizing academic
performance analytics. Built with Python, Tkinter, SQLite, and Matplotlib.

## Features

- Add, edit, search, and delete student records
- Record subject-wise marks for each student
- Dashboard with key statistics: total students, average attendance,
  average performance, top performer
- Grade distribution chart (A/B/C/D/F)
- Top 5 performers chart
- Subject-wise average score chart
- Student count per course chart
- Attendance vs. performance scatter plot
- Sample data is generated automatically on first run for demonstration

## Project Structure

```
student_management_system/
├── main.py           # Entry point - run this file
├── app.py             # Tkinter GUI (dashboard, records, analytics)
├── database.py         # SQLite database layer and analytics queries
├── requirements.txt    # Python dependencies
└── database/            # SQLite database file is created here at runtime
```

## Setup Instructions (Windows + VS Code)

1. **Install Python** (if not already installed): download from
   https://www.python.org/downloads/ and make sure "Add Python to PATH"
   is checked during installation.

2. **Open the project folder in VS Code**:
   File > Open Folder > select `student_management_system`.

3. **Open a terminal in VS Code**: Terminal > New Terminal.

4. **Create and activate a virtual environment** (recommended but optional):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

5. **Install dependencies**:
   ```
   pip install -r requirements.txt
   ```
   Tkinter and sqlite3 ship with standard Python on Windows, so no
   separate install is needed for those.

6. **Run the application**:
   ```
   python main.py
   ```

The first time you run it, the app will automatically create the SQLite
database and load 15 sample students with marks so the dashboard and
analytics tabs have data to display immediately. Delete the
`database/students.db` file at any point to reset to a clean, empty system.

## Notes for Your Presentation

- The Dashboard tab is the best place to start a demo: it immediately
  shows headline numbers and two charts.
- Use "Add Student" and "Manage Marks" in the Student Records tab to show
  live data entry, then flip back to Dashboard/Analytics to show the
  charts update in real time.
- The Analytics tab shows deeper insights: subject averages, course
  distribution, and an attendance-vs-performance scatter plot, which is a
  good talking point for your project's analytical value.