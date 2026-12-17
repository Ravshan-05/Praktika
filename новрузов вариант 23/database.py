"""Создание и обслуживание базы данных электронного журнала."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("journal.db")


class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with self.connect() as con:
            con.executescript("""
                CREATE TABLE IF NOT EXISTS study_groups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    specialty TEXT DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_id INTEGER NOT NULL,
                    last_name TEXT NOT NULL,
                    first_name TEXT NOT NULL,
                    middle_name TEXT DEFAULT '',
                    FOREIGN KEY(group_id) REFERENCES study_groups(id)
                        ON DELETE RESTRICT
                );

                CREATE TABLE IF NOT EXISTS lessons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    group_id INTEGER NOT NULL,
                    subject TEXT NOT NULL,
                    lesson_date TEXT NOT NULL,
                    topic TEXT DEFAULT '',
                    FOREIGN KEY(group_id) REFERENCES study_groups(id)
                        ON DELETE RESTRICT
                );

                CREATE TABLE IF NOT EXISTS grades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    lesson_id INTEGER NOT NULL,
                    grade INTEGER NOT NULL CHECK(grade BETWEEN 2 AND 5),
                    comment TEXT DEFAULT '',
                    UNIQUE(student_id, lesson_id),
                    FOREIGN KEY(student_id) REFERENCES students(id)
                        ON DELETE CASCADE,
                    FOREIGN KEY(lesson_id) REFERENCES lessons(id)
                        ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER NOT NULL,
                    lesson_id INTEGER NOT NULL,
                    status TEXT NOT NULL CHECK(status IN
                        ('Присутствовал', 'Отсутствовал', 'Опоздал')),
                    UNIQUE(student_id, lesson_id),
                    FOREIGN KEY(student_id) REFERENCES students(id)
                        ON DELETE CASCADE,
                    FOREIGN KEY(lesson_id) REFERENCES lessons(id)
                        ON DELETE CASCADE
                );
            """)
