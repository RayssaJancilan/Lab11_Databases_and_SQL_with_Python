import sqlite3
from datetime import datetime, date


conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")


cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id)
        REFERENCES students(student_id),
    UNIQUE(student_id, attendance_date)
)
""")

conn.commit()


students = [
    ("S001", "Juan Dela Cruz"),
    ("S002", "Maria Santos"),
    ("S003", "Pedro Reyes"),
    ("S004", "Ana Garcia"),
    ("S005", "Mark Lopez"),
    ("S006", "Sofia Ramos"),
    ("S007", "John Mendoza"),
    ("S008", "Angela Cruz")
]

cursor.executemany("""
INSERT OR IGNORE INTO students
(student_id, full_name)
VALUES (?, ?)
""", students)

conn.commit()


initial_attendance = [
    ("S001", "2026-12-01", "Present"),
    ("S002", "2026-12-01", "Absent"),
    ("S006", "2026-12-01", "Present"),
    ("S007", "2026-12-01", "Present"),
    ("S008", "2026-12-01", "Absent"),

    ("S001", "2026-12-02", "Present"),
    ("S002", "2026-12-02", "Present"),
    ("S003", "2026-12-02", "Absent"),
    ("S004", "2026-12-02", "Present"),
    ("S005", "2026-12-02", "Absent")
]

cursor.executemany("""
INSERT OR IGNORE INTO attendance
(student_id, attendance_date, status)
VALUES (?, ?, ?)
""", initial_attendance)

conn.commit()


def validate_date(input_date):

    try:
        datetime.strptime(input_date, "%Y-%m-%d")
        return True

    except ValueError:
        return False


def display_students():

    print("\n========== STUDENT LIST ==========")

    cursor.execute("""
    SELECT student_id, full_name
    FROM students
    ORDER BY student_id
    """)

    for student in cursor.fetchall():
        print(f"{student[0]} - {student[1]}")


def record_attendance():

    print("\n========== RECORD ATTENDANCE ==========")

    display_students()

    student_id = input("\nEnter Student ID: ").strip()

    cursor.execute("""
    SELECT full_name
    FROM students
    WHERE student_id = ?
    """, (student_id,))

    student = cursor.fetchone()

    if student is None:
        print("ERROR: Student ID not found.")
        return

    print("Student Name:", student[0])

    attendance_date = input(
        "Enter Date (YYYY-MM-DD): "
    ).strip()

    if not validate_date(attendance_date):
        print("ERROR: Invalid date format.")
        return

    status = input(
        "Enter Status (Present/Absent): "
    ).strip().capitalize()

    if status not in ["Present", "Absent"]:
        print("ERROR: Please enter Present or Absent.")
        return

    cursor.execute("""
    SELECT attendance_id
    FROM attendance
    WHERE student_id = ?
    AND DATE(attendance_date) = DATE(?)
    """, (student_id, attendance_date))

    if cursor.fetchone():
        print("WARNING: Attendance already recorded for this student on this date!")
        return

    cursor.execute("""
    INSERT INTO attendance
    (student_id, attendance_date, status)
    VALUES (?, DATE(?), ?)
    """, (student_id, attendance_date, status))

    conn.commit()

    print("\nAttendance successfully recorded!")
    print("Student:", student[0])
    print("Date:", attendance_date)
    print("Status:", status)

def view_all_attendance():

    print("\n========== ALL ATTENDANCE RECORDS ==========")

    cursor.execute("""
    SELECT attendance.attendance_id,
           students.student_id,
           students.full_name,
           DATE(attendance.attendance_date),
           attendance.status

    FROM attendance

    JOIN students
    ON attendance.student_id = students.student_id

    ORDER BY attendance.attendance_date,
             students.student_id
    """)

    records = cursor.fetchall()

    if not records:
        print("No attendance records found.")
        return

    for row in records:
        print(
            f"ID: {row[0]} | "
            f"{row[1]} | "
            f"{row[2]} | "
            f"Date: {row[3]} | "
            f"Status: {row[4]}"
        )



def filter_by_student():

    print("\n========== SEARCH BY STUDENT ==========")

    student_id = input("Enter Student ID: ").strip()

    cursor.execute("""
    SELECT full_name
    FROM students
    WHERE student_id = ?
    """, (student_id,))

    student = cursor.fetchone()

    if student is None:
        print("Student ID not found.")
        return

    print("\nStudent:", student[0])

    cursor.execute("""
    SELECT DATE(attendance_date), status
    FROM attendance
    WHERE student_id = ?
    ORDER BY DATE(attendance_date)
    """, (student_id,))

    records = cursor.fetchall()

    if records:
        for record in records:
            print(f"Date: {record[0]} | Status: {record[1]}")
    else:
        print("No attendance records found.")


def filter_by_date():

    print("\n========== SEARCH BY DATE ==========")

    search_date = input(
        "Enter Date (YYYY-MM-DD): "
    ).strip()

    if not validate_date(search_date):
        print("ERROR: Invalid date format.")
        return

    cursor.execute("""
    SELECT students.student_id,
           students.full_name,
           attendance.status

    FROM attendance

    JOIN students
    ON attendance.student_id = students.student_id

    WHERE DATE(attendance.attendance_date) = DATE(?)

    ORDER BY students.student_id
    """, (search_date,))

    records = cursor.fetchall()

    if records:
        print("\nAttendance for:", search_date)

        for row in records:
            print(
                f"{row[0]} - {row[1]} | "
                f"Status: {row[2]}"
            )
    else:
        print("No attendance records found for this date.")


def attendance_summary():

    print("\n========== ATTENDANCE SUMMARY ==========")

    cursor.execute("""
    SELECT
        COUNT(*) AS total_records,

        SUM(CASE
            WHEN status = 'Present' THEN 1
            ELSE 0
        END) AS total_present,

        SUM(CASE
            WHEN status = 'Absent' THEN 1
            ELSE 0
        END) AS total_absent

    FROM attendance
    """)

    result = cursor.fetchone()

    print("Total Attendance Records:", result[0])
    print("Total Present:", result[1] or 0)
    print("Total Absent:", result[2] or 0)


while True:

    print("\n========================================")
    print("       ATTENDANCE RECORDING SYSTEM")
    print("========================================")
    print("1. Display All Students")
    print("2. Record Attendance")
    print("3. View All Attendance Records")
    print("4. Search Attendance by Student")
    print("5. Filter Attendance by Date")
    print("6. Attendance Summary")
    print("7. Exit")
    print("========================================")

    choice = input("Enter your choice (1-7): ").strip()

    if choice == "1":
        display_students()

    elif choice == "2":
        record_attendance()

    elif choice == "3":
        view_all_attendance()

    elif choice == "4":
        filter_by_student()

    elif choice == "5":
        filter_by_date()

    elif choice == "6":
        attendance_summary()

    elif choice == "7":
        print("\nThank you for using the Attendance Recording System!")

        conn.close()
        break

    else:
        print("Invalid choice. Please select 1-7.")
