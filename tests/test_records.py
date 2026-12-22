import csv
import tempfile
import unittest
from pathlib import Path

from main import StudentRecordManager, calculate_grade


class TestStudentRecordManager(unittest.TestCase):
    def test_grade_boundaries(self) -> None:
        self.assertEqual(calculate_grade(85.0), "A")
        self.assertEqual(calculate_grade(65.0), "B")
        self.assertEqual(calculate_grade(55.0), "C")
        self.assertEqual(calculate_grade(47.0), "D")
        self.assertEqual(calculate_grade(42.0), "E")
        self.assertEqual(calculate_grade(30.0), "F")

    def test_add_score_persistence_and_csv_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            data_file = tmp_path / "students.json"
            export_file = tmp_path / "report.csv"

            manager = StudentRecordManager(data_file=data_file)
            student = manager.add_student(
                student_id="STU-001",
                full_name="Amina Musa",
                class_level="SS2",
                track="Science",
            )
            manager.set_score(student.student_id, "Mathematics", 80)
            manager.set_score(student.student_id, "Computer Science", 70)

            # Reload from disk to verify JSON persistence
            reloaded = StudentRecordManager(data_file=data_file)
            loaded_student = reloaded.get_student("stu-001")
            self.assertIsNotNone(loaded_student)
            assert loaded_student is not None
            self.assertEqual(loaded_student.total_score(), 150.0)
            self.assertEqual(loaded_student.average_score(), 75.0)
            self.assertEqual(loaded_student.grade(), "A")

            # Verify CSV export
            exported_path = reloaded.export_csv(output_file=export_file)
            self.assertTrue(exported_path.exists())

            with exported_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["student_id"], "STU-001")
            self.assertEqual(rows[0]["track"], "Science")
            self.assertEqual(rows[0]["grade"], "A")

    def test_duplicate_id_and_invalid_score_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            data_file = Path(tmpdir) / "students.json"
            manager = StudentRecordManager(data_file=data_file)
            manager.add_student("S1", "Usman Bello", "SS2", "Art A")

            with self.assertRaises(ValueError):
                manager.add_student("s1", "Duplicate Student", "SS2", "Art A")

            with self.assertRaises(ValueError):
                manager.set_score("S1", "Mathematics", 105)

            with self.assertRaises(KeyError):
                manager.set_score("MISSING", "Mathematics", 75)


if __name__ == "__main__":
    unittest.main()
