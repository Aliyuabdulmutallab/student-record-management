import csv
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

DATA_FILE = Path("data/students.json")
EXPORT_FILE = Path("data/report.csv")


def calculate_grade(average: float) -> str:
    if average >= 70:
        return "A"
    if average >= 60:
        return "B"
    if average >= 50:
        return "C"
    if average >= 45:
        return "D"
    if average >= 40:
        return "E"
    return "F"


@dataclass
class StudentRecord:
    student_id: str
    full_name: str
    class_level: str
    track: str = "General"
    scores: Dict[str, float] = field(default_factory=dict)

    def total_score(self) -> float:
        return round(sum(self.scores.values()), 2)

    def average_score(self) -> float:
        if not self.scores:
            return 0.0
        return round(sum(self.scores.values()) / len(self.scores), 2)

    def grade(self) -> str:
        if not self.scores:
            return "N/A"
        return calculate_grade(self.average_score())


class StudentRecordManager:
    def __init__(self, data_file: Path = DATA_FILE) -> None:
        self.data_file = data_file
        self.records: Dict[str, StudentRecord] = {}
        self.load()

    def load(self) -> None:
        if not self.data_file.exists():
            self.records = {}
            return
        with self.data_file.open("r", encoding="utf-8") as handle:
            raw_data = json.load(handle)
        self.records = {
            item["student_id"]: StudentRecord(**item) for item in raw_data
        }

    def save(self) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(record) for record in self.records.values()]
        with self.data_file.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def add_student(
        self,
        student_id: str,
        full_name: str,
        class_level: str,
        track: str = "General",
    ) -> StudentRecord:
        key = student_id.strip().upper()
        if not key:
            raise ValueError("Student ID cannot be empty.")
        if key in self.records:
            raise ValueError(f"Student ID '{key}' already exists.")
        record = StudentRecord(
            student_id=key,
            full_name=full_name.strip(),
            class_level=class_level.strip(),
            track=track.strip() or "General",
        )
        self.records[key] = record
        self.save()
        return record

    def get_student(self, student_id: str) -> Optional[StudentRecord]:
        return self.records.get(student_id.strip().upper())

    def search_by_name(self, query: str) -> List[StudentRecord]:
        needle = query.strip().lower()
        return [
            r for r in self.records.values() if needle in r.full_name.lower()
        ]

    def set_score(self, student_id: str, subject: str, score: float) -> StudentRecord:
        record = self.get_student(student_id)
        if not record:
            raise KeyError(f"Student '{student_id}' not found.")
        if not (0 <= score <= 100):
            raise ValueError("Score must be between 0 and 100.")
        subject_key = subject.strip().title()
        record.scores[subject_key] = round(score, 2)
        self.save()
        return record

    def delete_student(self, student_id: str) -> bool:
        key = student_id.strip().upper()
        if key not in self.records:
            return False
        del self.records[key]
        self.save()
        return True

    def export_csv(self, output_file: Path = EXPORT_FILE) -> Path:
        output_file.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = [
            "student_id",
            "full_name",
            "class_level",
            "track",
            "subjects_count",
            "total_score",
            "average_score",
            "grade",
        ]
        with output_file.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            for r in self.records.values():
                writer.writerow(
                    {
                        "student_id": r.student_id,
                        "full_name": r.full_name,
                        "class_level": r.class_level,
                        "track": r.track,
                        "subjects_count": len(r.scores),
                        "total_score": r.total_score(),
                        "average_score": r.average_score(),
                        "grade": r.grade(),
                    }
                )
        return output_file


def prompt_float(label: str) -> float:
    while True:
        raw = input(label).strip()
        try:
            return float(raw)
        except ValueError:
            print("Please enter a valid number.")


def print_record(record: StudentRecord) -> None:
    print(
        f"\nID: {record.student_id} | Name: {record.full_name} | "
        f"Class: {record.class_level} ({record.track})"
    )
    if record.scores:
        scores_str = ", ".join(
            f"{subj}: {val}" for subj, val in sorted(record.scores.items())
        )
        print(f"Scores: {scores_str}")
        print(
            f"Total: {record.total_score()} | "
            f"Average: {record.average_score()} | Grade: {record.grade()}"
        )
    else:
        print("Scores: None recorded yet.")


def run_cli() -> None:
    manager = StudentRecordManager()

    menu = """
=== Student Record Management ===
1. Add student
2. View all students
3. Search student (by ID or name)
4. Record / update subject score
5. Delete student
6. Export summary report to CSV
7. Exit
"""
    while True:
        print(menu)
        choice = input("Select an option (1-7): ").strip()

        try:
            if choice == "1":
                sid = input("Student ID: ")
                name = input("Full name: ")
                level = input("Class level (e.g., SS2): ")
                track = input("Track (e.g., Science, Art A, General): ")
                rec = manager.add_student(sid, name, level, track)
                print(f"Added {rec.student_id} - {rec.full_name}.")

            elif choice == "2":
                if not manager.records:
                    print("No student records found.")
                else:
                    for rec in manager.records.values():
                        print_record(rec)

            elif choice == "3":
                query = input("Enter Student ID or name fragment: ").strip()
                by_id = manager.get_student(query)
                if by_id:
                    print_record(by_id)
                else:
                    matches = manager.search_by_name(query)
                    if not matches:
                        print("No matching records found.")
                    for rec in matches:
                        print_record(rec)

            elif choice == "4":
                sid = input("Student ID: ")
                subject = input("Subject (e.g., Mathematics, Computer Science): ")
                score = prompt_float("Score (0-100): ")
                rec = manager.set_score(sid, subject, score)
                print(f"Updated {subject} for {rec.full_name} to {score}.")

            elif choice == "5":
                sid = input("Student ID to delete: ")
                if manager.delete_student(sid):
                    print("Record deleted.")
                else:
                    print("Student ID not found.")

            elif choice == "6":
                path = manager.export_csv()
                print(f"Report exported to {path}.")

            elif choice == "7":
                print("Goodbye.")
                break
            else:
                print("Invalid choice. Please enter 1-7.")

        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    run_cli()
