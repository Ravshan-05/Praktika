"""Модели предметной области электронного журнала."""
from dataclasses import dataclass


@dataclass
class Student:
    id: int
    group_id: int
    last_name: str
    first_name: str
    middle_name: str = ""

    @property
    def full_name(self):
        return " ".join(x for x in
                        (self.last_name, self.first_name, self.middle_name) if x)


@dataclass
class Lesson:
    id: int
    group_id: int
    subject: str
    lesson_date: str
    topic: str = ""


@dataclass
class Grade:
    id: int
    student_id: int
    lesson_id: int
    grade: int
    comment: str = ""
