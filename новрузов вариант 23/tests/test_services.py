import tempfile
import unittest
from pathlib import Path
from database import Database
from services import JournalService


class JournalServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = JournalService(Database(Path(self.temp.name) / "test.db"))
        self.group = self.service.add_group("ИС-23", "09.02.07")
        self.student = self.service.add_student(self.group, "Иванов", "Иван")
        self.lesson = self.service.add_lesson(self.group, "Информатика", "2026-12-01", "Тема 1")

    def tearDown(self):
        self.temp.cleanup()

    def test_group_creation(self):
        self.assertEqual(len(self.service.list_groups()), 1)

    def test_student_creation_and_search(self):
        rows = self.service.list_students(search="Иван")
        self.assertEqual(rows[0]["last_name"], "Иванов")

    def test_lesson_creation(self):
        self.assertEqual(self.service.list_lessons()[0]["subject"], "Информатика")

    def test_grade_and_average(self):
        self.service.set_grade(self.student, self.lesson, 5)
        self.assertEqual(self.service.average_grade(self.student), 5.0)

    def test_invalid_grade(self):
        with self.assertRaises(ValueError):
            self.service.set_grade(self.student, self.lesson, 1)

    def test_attendance(self):
        self.service.set_attendance(self.student, self.lesson, "Присутствовал")
        self.assertEqual(self.service.list_attendance()[0]["status"], "Присутствовал")

    def test_empty_required_field(self):
        with self.assertRaises(ValueError):
            self.service.add_group(" ")

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            self.service.add_lesson(self.group, "История", "01.12.2026")


    def test_average_without_grades(self):
        self.assertIsNone(self.service.average_grade(self.student))

    def test_invalid_attendance_status(self):
        with self.assertRaises(ValueError):
            self.service.set_attendance(self.student, self.lesson, "Неизвестно")


if __name__ == "__main__":
    unittest.main()
