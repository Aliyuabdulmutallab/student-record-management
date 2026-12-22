import csv
import tempfile
import unittest
from pathlib import Path

from main import StudentRecordManager, calculate_grade


class TestStudentRecords(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "students.json"
        self.manager = StudentRecordManager(data_file=self.data_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_grade_boundaries(self):
        self.assertEqual(calculate_grade(75), "A")
        self.assertEqual(calculate_grade(62), "B")
        self.assertEqual(calculate_grade(50), "C")
        self.assertEqual(calculate_grade(45), "D")
        self.assertEqual(calculate_grade(40), "E")
        self.assertEqual(calculate_grade(39.9), "F")

    def test_add_persist_and_reload_student(self):
        rec = self.manager.add_student("stu-01", "Amina Bello", "SS2", "Science")
        self.assertEqual(rec.student_id, "STU-01")
        self.assertEqual(rec.track, "Science")

        reloaded = StudentRecordManager(data_file=self.data_file)
        loaded = reloaded.get_student("STU-01")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.full_name, "Amina Bello")
        self.assertEqual(loaded.class_level, "SS2")

    def test_duplicate_id_raises(self):
        self.manager.add_student("STU-01", "Amina Bello", "SS2")
        with self.assertRaises(ValueError):
            self.manager.add_student("stu-01", "Duplicate Name", "SS2")

    def test_set_score_average_grade_and_search(self):
        self.manager.add_student("STU-02", "Musa Ibrahim", "SS2", "Art A")
        self.manager.set_score("STU-02", "mathematics", 80)
        self.manager.set_score("STU-02", "computer science", 60)

        student = self.manager.get_student("STU-02")
        self.assertEqual(student.total_score(), 140.0)
        self.assertEqual(student.average_score(), 70.0)
        self.assertEqual(student.grade(), "A")

        matches = self.manager.search_by_name("ibrahim")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].student_id, "STU-02")

    def test_invalid_score_and_missing_student(self):
        self.manager.add_student("STU-03", "Zainab Musa", "SS2")
        with self.assertRaises(ValueError):
            self.manager.set_score("STU-03", "Math", 105)
        with self.assertRaises(KeyError):
            self.manager.set_score("NO-SUCH-ID", "Math", 50)

    def test_export_csv_and_delete(self):
        self.manager.add_student("STU-04", "Sani Umar", "SS2")
        self.manager.set_score("STU-04", "Math", 55)

        csv_path = Path(self.temp_dir.name) / "report.csv"
        self.manager.export_csv(csv_path)
        self.assertTrue(csv_path.exists())

        with csv_path.open("r", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["student_id"], "STU-04")
        self.assertEqual(rows[0]["grade"], "C")

        self.assertTrue(self.manager.delete_student("STU-04"))
        self.assertFalse(self.manager.delete_student("STU-04"))


if __name__ == "__main__":
    unittest.main()
