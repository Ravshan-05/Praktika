"""Бизнес-логика: группы, студенты, занятия, оценки и посещаемость."""
from datetime import date
from database import Database


class JournalService:
    def __init__(self, database=None):
        self.db = database or Database()

    @staticmethod
    def _required(value, label):
        value = str(value).strip()
        if not value:
            raise ValueError(f"Поле «{label}» обязательно.")
        return value

    def add_group(self, name, specialty=""):
        name = self._required(name, "Название группы")
        with self.db.connect() as con:
            cur = con.execute(
                "INSERT INTO study_groups(name, specialty) VALUES (?, ?)",
                (name, specialty.strip()))
            return cur.lastrowid

    def list_groups(self):
        with self.db.connect() as con:
            return [dict(r) for r in con.execute(
                "SELECT * FROM study_groups ORDER BY name")]

    def delete_group(self, group_id):
        with self.db.connect() as con:
            con.execute("DELETE FROM study_groups WHERE id=?", (group_id,))

    def add_student(self, group_id, last_name, first_name, middle_name=""):
        last_name = self._required(last_name, "Фамилия")
        first_name = self._required(first_name, "Имя")
        with self.db.connect() as con:
            cur = con.execute("""INSERT INTO students
                (group_id, last_name, first_name, middle_name)
                VALUES (?, ?, ?, ?)""",
                (int(group_id), last_name, first_name, middle_name.strip()))
            return cur.lastrowid

    def update_student(self, student_id, group_id, last_name, first_name,
                       middle_name=""):
        last_name = self._required(last_name, "Фамилия")
        first_name = self._required(first_name, "Имя")
        with self.db.connect() as con:
            con.execute("""UPDATE students SET group_id=?, last_name=?,
                first_name=?, middle_name=? WHERE id=?""",
                (int(group_id), last_name, first_name, middle_name.strip(),
                 int(student_id)))

    def delete_student(self, student_id):
        with self.db.connect() as con:
            con.execute("DELETE FROM students WHERE id=?", (int(student_id),))

    def list_students(self, group_id=None, search=""):
        sql = """SELECT s.*, g.name AS group_name FROM students s
                 JOIN study_groups g ON g.id=s.group_id WHERE 1=1"""
        params = []
        if group_id not in (None, "", "Все группы"):
            sql += " AND s.group_id=?"
            params.append(int(group_id))
        if search.strip():
            sql += """ AND (s.last_name LIKE ? OR s.first_name LIKE ?
                      OR s.middle_name LIKE ?)"""
            pattern = f"%{search.strip()}%"
            params.extend([pattern] * 3)
        sql += " ORDER BY s.last_name, s.first_name"
        with self.db.connect() as con:
            return [dict(r) for r in con.execute(sql, params)]

    def add_lesson(self, group_id, subject, lesson_date, topic=""):
        subject = self._required(subject, "Предмет")
        lesson_date = self._required(lesson_date, "Дата занятия")
        date.fromisoformat(lesson_date)
        with self.db.connect() as con:
            cur = con.execute("""INSERT INTO lessons
                (group_id, subject, lesson_date, topic)
                VALUES (?, ?, ?, ?)""",
                (int(group_id), subject, lesson_date, topic.strip()))
            return cur.lastrowid

    def list_lessons(self, group_id=None):
        sql = """SELECT l.*, g.name AS group_name FROM lessons l
                 JOIN study_groups g ON g.id=l.group_id WHERE 1=1"""
        params = []
        if group_id not in (None, "", "Все группы"):
            sql += " AND l.group_id=?"
            params.append(int(group_id))
        sql += " ORDER BY l.lesson_date DESC, l.subject"
        with self.db.connect() as con:
            return [dict(r) for r in con.execute(sql, params)]

    def set_grade(self, student_id, lesson_id, grade, comment=""):
        grade = int(grade)
        if grade not in range(2, 6):
            raise ValueError("Оценка должна быть целым числом от 2 до 5.")
        with self.db.connect() as con:
            con.execute("""INSERT INTO grades(student_id, lesson_id, grade, comment)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(student_id, lesson_id) DO UPDATE SET
                grade=excluded.grade, comment=excluded.comment""",
                (int(student_id), int(lesson_id), grade, comment.strip()))

    def list_grades(self, student_id=None):
        sql = """SELECT gr.*, s.last_name || ' ' || s.first_name AS student,
                 l.subject, l.lesson_date, g.name AS group_name
                 FROM grades gr
                 JOIN students s ON s.id=gr.student_id
                 JOIN lessons l ON l.id=gr.lesson_id
                 JOIN study_groups g ON g.id=s.group_id WHERE 1=1"""
        params = []
        if student_id is not None:
            sql += " AND gr.student_id=?"
            params.append(int(student_id))
        sql += " ORDER BY l.lesson_date DESC"
        with self.db.connect() as con:
            return [dict(r) for r in con.execute(sql, params)]

    def average_grade(self, student_id):
        with self.db.connect() as con:
            row = con.execute(
                "SELECT AVG(grade) AS avg FROM grades WHERE student_id=?",
                (int(student_id),)).fetchone()
            return round(row["avg"], 2) if row["avg"] is not None else None

    def set_attendance(self, student_id, lesson_id, status):
        allowed = {"Присутствовал", "Отсутствовал", "Опоздал"}
        if status not in allowed:
            raise ValueError("Недопустимый статус посещаемости.")
        with self.db.connect() as con:
            con.execute("""INSERT INTO attendance(student_id, lesson_id, status)
                VALUES (?, ?, ?)
                ON CONFLICT(student_id, lesson_id) DO UPDATE SET
                status=excluded.status""",
                (int(student_id), int(lesson_id), status))

    def list_attendance(self, group_id=None):
        sql = """SELECT a.*, s.last_name || ' ' || s.first_name AS student,
                 l.subject, l.lesson_date, g.name AS group_name
                 FROM attendance a
                 JOIN students s ON s.id=a.student_id
                 JOIN lessons l ON l.id=a.lesson_id
                 JOIN study_groups g ON g.id=s.group_id WHERE 1=1"""
        params = []
        if group_id not in (None, "", "Все группы"):
            sql += " AND s.group_id=?"
            params.append(int(group_id))
        sql += " ORDER BY l.lesson_date DESC, student"
        with self.db.connect() as con:
            return [dict(r) for r in con.execute(sql, params)]
