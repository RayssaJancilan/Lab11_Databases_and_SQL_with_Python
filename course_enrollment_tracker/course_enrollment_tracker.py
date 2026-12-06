
import sqlite3

conn = sqlite3.connect("course_enrollment.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    course_id TEXT PRIMARY KEY,
    course_name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    enrollment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    course_id TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id) REFERENCES courses(course_id),
    UNIQUE(student_id, course_id)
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


courses = [
    ("C101", "Python Programming"),
    ("C102", "Database Management"),
    ("C103", "Computer Networks"),
    ("C104", "Electronics"),
    ("C105", "Web Development")
]

cursor.executemany("""
INSERT OR IGNORE INTO courses
(course_id, course_name)
VALUES (?, ?)
""", courses)

conn.commit()


def enroll_student(student_id, course_id):

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    if cursor.fetchone() is None:
        print("Error: Student ID does not exist.")
        return

    cursor.execute(
        "SELECT * FROM courses WHERE course_id = ?",
        (course_id,)
    )

    if cursor.fetchone() is None:
        print("Error: Course ID does not exist.")
        return

    cursor.execute("""
    SELECT * FROM enrollments
    WHERE student_id = ? AND course_id = ?
    """, (student_id, course_id))

    if cursor.fetchone():
        print("WARNING: Student is already enrolled in this course!")
        return

    cursor.execute("""
    INSERT INTO enrollments (student_id, course_id)
    VALUES (?, ?)
    """, (student_id, course_id))

    conn.commit()
    print("Student successfully enrolled!")


initial_enrollments = [
    ("S001", "C101"),
    ("S001", "C102"),
    ("S002", "C101"),
    ("S002", "C103"),
    ("S003", "C102"),
    ("S003", "C104"),
    ("S004", "C103"),
    ("S005", "C105"),
    ("S006", "C104"),
    ("S007", "C105")
]

for student_id, course_id in initial_enrollments:
    enroll_student(student_id, course_id)


def display_students():
    print("\n========== STUDENT LIST ==========")

    cursor.execute("SELECT * FROM students ORDER BY student_id")

    for student in cursor.fetchall():
        print(f"{student[0]} - {student[1]}")


def display_courses():
    print("\n========== COURSE LIST ==========")

    cursor.execute("SELECT * FROM courses ORDER BY course_id")

    for course in cursor.fetchall():
        print(f"{course[0]} - {course[1]}")


def student_courses():
    student_id = input("\nEnter Student ID: ").strip()

    cursor.execute("""
    SELECT students.full_name, courses.course_id,
           courses.course_name
    FROM enrollments
    JOIN students
    ON enrollments.student_id = students.student_id
    JOIN courses
    ON enrollments.course_id = courses.course_id
    WHERE students.student_id = ?
    """, (student_id,))

    results = cursor.fetchall()

    if results:
        print(f"\nCourses enrolled by {results[0][0]}:")

        for row in results:
            print(f"{row[1]} - {row[2]}")
    else:
        cursor.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (student_id,)
        )

        if cursor.fetchone():
            print("This student has no enrolled courses.")
        else:
            print("Student ID not found.")


def course_students():
    course_id = input("\nEnter Course ID: ").strip()

    cursor.execute("""
    SELECT courses.course_name, students.student_id,
           students.full_name
    FROM enrollments
    JOIN students
    ON enrollments.student_id = students.student_id
    JOIN courses
    ON enrollments.course_id = courses.course_id
    WHERE courses.course_id = ?
    """, (course_id,))

    results = cursor.fetchall()

    if results:
        print(f"\nStudents enrolled in {results[0][0]}:")

        for row in results:
            print(f"{row[1]} - {row[2]}")
    else:
        cursor.execute(
            "SELECT * FROM courses WHERE course_id = ?",
            (course_id,)
        )

        if cursor.fetchone():
            print("No students enrolled in this course.")
        else:
            print("Course ID not found.")


def display_enrollments():
    print("\n========== ENROLLMENT RECORDS ==========")

    cursor.execute("""
    SELECT students.student_id, students.full_name,
           courses.course_id, courses.course_name
    FROM enrollments
    JOIN students
    ON enrollments.student_id = students.student_id
    JOIN courses
    ON enrollments.course_id = courses.course_id
    ORDER BY students.student_id
    """)

    for row in cursor.fetchall():
        print(f"{row[0]} - {row[1]} | {row[2]} - {row[3]}")


while True:

    print("\n===================================")
    print("       COURSE ENROLLMENT TRACKER")
    print("===================================")
    print("1. Display All Students")
    print("2. Display All Courses")
    print("3. Enroll Student in a Course")
    print("4. View Courses of a Student")
    print("5. View Students in a Course")
    print("6. Display All Enrollments")
    print("7. Exit")
    print("===================================")

    choice = input("Enter your choice (1-7): ").strip()

    if choice == "1":
        display_students()

    elif choice == "2":
        display_courses()

    elif choice == "3":
        display_students()
        display_courses()

        student_id = input("\nEnter Student ID: ").strip()
        course_id = input("Enter Course ID: ").strip()

        enroll_student(student_id, course_id)

    elif choice == "4":
        student_courses()

    elif choice == "5":
        course_students()

    elif choice == "6":
        display_enrollments()

    elif choice == "7":
        print("\nThank you for using Course Enrollment Tracker!")

        conn.close()
        break

    else:
        print("Invalid choice. Please select 1-7.")

