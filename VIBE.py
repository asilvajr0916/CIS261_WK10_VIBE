#Aaron Silva Jr
#CIS261
#VIBE Coding

import csv
from pathlib import Path

STUDENT_FILE = Path("student_grades.txt")


def calculate_grade(average):
    """Return a letter grade based on the student's average."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.id = student_id
        self.test_scores = test_scores
        self.average = sum(test_scores) / 3
        self.grade = calculate_grade(self.average)


def read_scores():
    """Prompt for exactly three numeric scores between 0 and 100."""
    scores = []
    for test_number in range(1, 4):
        while True:
            try:
                score = float(input(f"Enter Test {test_number} score (0-100): "))
            except ValueError:
                print("Enter a valid number.")
                continue

            if 0 <= score <= 100:
                scores.append(score)
                break
            print("Test score must be between 0 and 100.")
    return scores


def add_student(records):
    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return
    if student_id in records:
        print("That student ID already exists.")
        return

    records[student_id] = Student(name, student_id, read_scores())
    print(f"Student {name} added.")


def display_students(records):
    if not records:
        print("No student records found.")
        return

    headers = ["Student ID", "Name", "Test 1", "Test 2", "Test 3", "Average", "Grade"]
    rows = []
    for student_id, student in records.items():
        rows.append([
            student_id,
            student.name,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        ])

    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    separator = "-+-".join("-" * width for width in widths)
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print(separator)
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_class_statistics(records):
    if not records:
        print("No student records available for class statistics.")
        return

    students = list(records.items())
    highest_id, highest = max(students, key=lambda item: item[1].average)
    lowest_id, lowest = min(students, key=lambda item: item[1].average)
    class_average = sum(student.average for student in records.values()) / len(records)

    print(f"Highest average: {highest.name} ({highest_id}) - {highest.average:.2f}")
    print(f"Lowest average: {lowest.name} ({lowest_id}) - {lowest.average:.2f}")
    print(f"Class average: {class_average:.2f}")


def search_student(records):
    search_name = input("Enter a name to search for: ").strip().casefold()
    if not search_name:
        print("Search name cannot be blank.")
        return

    matches = {
        student_id: student
        for student_id, student in records.items()
        if search_name in student.name.casefold()
    }
    if not matches:
        print("No matching students found.")
        return
    display_students(matches)


def save_records(records):
    try:
        with STUDENT_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|")
            for student_id, student in records.items():
                writer.writerow([
                    student.name,
                    student_id,
                    *(f"{score:.2f}" for score in student.test_scores),
                    f"{student.average:.2f}",
                    student.grade,
                ])
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False

    print(f"Saved {len(records)} student record(s) to {STUDENT_FILE}.")
    return True


def load_records():
    if not STUDENT_FILE.exists():
        return {}

    records = {}
    with STUDENT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file, delimiter="|")
        for line_number, row in enumerate(reader, start=1):
            try:
                if len(row) != 7:
                    raise ValueError("expected seven pipe-delimited fields")
                name = row[0].strip()
                student_id = row[1].strip()
                scores = [float(value) for value in row[2:5]]
                if not student_id or not name:
                    raise ValueError("student ID and name are required")
                if any(not 0 <= score <= 100 for score in scores):
                    raise ValueError("test scores must be between 0 and 100")
                if student_id in records:
                    raise ValueError("duplicate student ID")
            except (AttributeError, TypeError, ValueError, KeyError) as error:
                print(f"Skipping invalid record on line {line_number}: {error}")
                continue

            records[student_id] = Student(name, student_id, scores)
    return records


def main():
    try:
        records = load_records()
    except (OSError, ValueError) as error:
        print(f"Could not load student records: {error}")
        return
    print(f"Loaded {len(records)} student record(s) from {STUDENT_FILE}.")

    menu = (
        "\nStudent Records Menu"
        "\n1. Add student"
        "\n2. Display all students"
        "\n3. Display class statistics"
        "\n4. Search by name"
        "\n5. Save records"
        "\nType ESC to exit"
    )

    while True:
        print(menu)
        choice = input("Choose an option: ").strip()

        if choice == "\x1b" or choice.upper() == "ESC":
            save_records(records)
            print("Goodbye.")
            break
        if choice == "1":
            add_student(records)
        elif choice == "2":
            display_students(records)
        elif choice == "3":
            display_class_statistics(records)
        elif choice == "4":
            search_student(records)
        elif choice == "5":
            save_records(records)
        else:
            print("Invalid option. Choose 1-5 or type ESC to exit.")


if __name__ == "__main__":
    main()
