"""
main.py
Entry point for the Student Management Analytics System.

Run this file to launch the application:
    python main.py
"""

from database import Database
from app import StudentManagementApp


def main():
    # Seed sample data on first run only (skipped automatically if the
    # database already has students). Comment this block out if you want
    # to start with a completely empty system.
    seed_db = Database()
    seeded = seed_db.seed_sample_data()
    seed_db.close()
    if seeded:
        print("Sample data loaded for demonstration purposes.")

    app = StudentManagementApp()
    app.mainloop()


if __name__ == "__main__":
    main()
