"""Графический интерфейс электронного журнала на Tkinter."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from services import JournalService


class ElectronicJournalApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Электронный журнал преподавателя")
        self.geometry("1050x680")
        self.minsize(850, 550)
        self.service = JournalService()
        self._build_ui()
        self.refresh_all()

    def _build_ui(self):
        header = ttk.Label(self, text="ЭЛЕКТРОННЫЙ ЖУРНАЛ ПРЕПОДАВАТЕЛЯ",
                           font=("Arial", 16, "bold"))
        header.pack(pady=12)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.groups_tab = ttk.Frame(self.tabs)
        self.students_tab = ttk.Frame(self.tabs)
        self.lessons_tab = ttk.Frame(self.tabs)
        self.grades_tab = ttk.Frame(self.tabs)
        self.attendance_tab = ttk.Frame(self.tabs)
        for tab, title in [
            (self.groups_tab, "Группы"), (self.students_tab, "Студенты"),
            (self.lessons_tab, "Занятия"), (self.grades_tab, "Оценки"),
            (self.attendance_tab, "Посещаемость")]:
            self.tabs.add(tab, text=title)
        self._build_groups()
        self._build_students()
        self._build_lessons()
        self._build_grades()
        self._build_attendance()

    def _tree(self, parent, columns, headings):
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=130, anchor="center")
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        return tree

    def _build_groups(self):
        bar = ttk.Frame(self.groups_tab); bar.pack(fill="x", padx=8, pady=8)
        self.group_name = tk.StringVar()
        self.group_specialty = tk.StringVar()
        ttk.Label(bar, text="Название группы").pack(side="left")
        ttk.Entry(bar, textvariable=self.group_name, width=18).pack(side="left", padx=5)
        ttk.Label(bar, text="Специальность").pack(side="left")
        ttk.Entry(bar, textvariable=self.group_specialty, width=22).pack(side="left", padx=5)
        ttk.Button(bar, text="Добавить группу", command=self.add_group).pack(side="left", padx=5)
        ttk.Button(bar, text="Удалить выбранную", command=self.delete_group).pack(side="left", padx=5)
        self.groups_tree = self._tree(self.groups_tab, ("id","name","specialty"),
                                      ("ID","Группа","Специальность"))

    def _build_students(self):
        bar = ttk.Frame(self.students_tab); bar.pack(fill="x", padx=8, pady=8)
        self.st_group = tk.StringVar()
        self.st_last = tk.StringVar(); self.st_first = tk.StringVar()
        self.st_middle = tk.StringVar(); self.st_search = tk.StringVar()
        self.st_filter = tk.StringVar(value="Все группы")
        ttk.Label(bar, text="Группа").pack(side="left")
        self.st_group_box = ttk.Combobox(bar, textvariable=self.st_group, width=12,
                                         state="readonly")
        self.st_group_box.pack(side="left", padx=4)
        for label, var, width in [("Фамилия",self.st_last,13),("Имя",self.st_first,12),
                                  ("Отчество",self.st_middle,13)]:
            ttk.Label(bar,text=label).pack(side="left")
            ttk.Entry(bar,textvariable=var,width=width).pack(side="left",padx=3)
        ttk.Button(bar,text="Добавить",command=self.add_student).pack(side="left",padx=4)
        filterbar = ttk.Frame(self.students_tab); filterbar.pack(fill="x", padx=8)
        ttk.Label(filterbar,text="Поиск").pack(side="left")
        ttk.Entry(filterbar,textvariable=self.st_search,width=25).pack(side="left",padx=5)
        ttk.Label(filterbar,text="Фильтр группы").pack(side="left")
        self.st_filter_box = ttk.Combobox(filterbar,textvariable=self.st_filter,
            width=14,state="readonly")
        self.st_filter_box.pack(side="left",padx=5)
        self.st_filter_box.bind("<<ComboboxSelected>>",lambda e:self.refresh_students())
        ttk.Button(filterbar,text="Найти",command=self.refresh_students).pack(side="left")
        ttk.Button(filterbar,text="Удалить выбранного",command=self.delete_student).pack(side="left",padx=5)
        self.students_tree = self._tree(self.students_tab,
            ("id","group_name","last_name","first_name","middle_name"),
            ("ID","Группа","Фамилия","Имя","Отчество"))

    def _build_lessons(self):
        bar=ttk.Frame(self.lessons_tab); bar.pack(fill="x",padx=8,pady=8)
        self.l_group=tk.StringVar(); self.l_subject=tk.StringVar()
        self.l_date=tk.StringVar(value=date.today().isoformat()); self.l_topic=tk.StringVar()
        ttk.Label(bar,text="Группа").pack(side="left")
        self.l_group_box=ttk.Combobox(bar,textvariable=self.l_group,width=12,state="readonly")
        self.l_group_box.pack(side="left",padx=4)
        for label,var,width in [("Предмет",self.l_subject,17),("Дата ГГГГ-ММ-ДД",self.l_date,13),
                                ("Тема",self.l_topic,20)]:
            ttk.Label(bar,text=label).pack(side="left")
            ttk.Entry(bar,textvariable=var,width=width).pack(side="left",padx=3)
        ttk.Button(bar,text="Создать занятие",command=self.add_lesson).pack(side="left",padx=5)
        self.lessons_tree=self._tree(self.lessons_tab,
            ("id","group_name","subject","lesson_date","topic"),
            ("ID","Группа","Предмет","Дата","Тема"))

    def _build_grades(self):
        bar=ttk.Frame(self.grades_tab); bar.pack(fill="x",padx=8,pady=8)
        self.g_student=tk.StringVar(); self.g_lesson=tk.StringVar()
        self.g_grade=tk.StringVar(value="5"); self.g_comment=tk.StringVar()
        ttk.Label(bar,text="Студент ID").pack(side="left")
        ttk.Entry(bar,textvariable=self.g_student,width=8).pack(side="left",padx=4)
        ttk.Label(bar,text="Занятие ID").pack(side="left")
        ttk.Entry(bar,textvariable=self.g_lesson,width=8).pack(side="left",padx=4)
        ttk.Label(bar,text="Оценка").pack(side="left")
        ttk.Combobox(bar,textvariable=self.g_grade,values=("2","3","4","5"),
                     width=4,state="readonly").pack(side="left",padx=4)
        ttk.Label(bar,text="Комментарий").pack(side="left")
        ttk.Entry(bar,textvariable=self.g_comment,width=20).pack(side="left",padx=4)
        ttk.Button(bar,text="Сохранить оценку",command=self.add_grade).pack(side="left",padx=4)
        self.grades_tree=self._tree(self.grades_tab,
            ("id","student","group_name","subject","lesson_date","grade","comment"),
            ("ID","Студент","Группа","Предмет","Дата","Оценка","Комментарий"))

    def _build_attendance(self):
        bar=ttk.Frame(self.attendance_tab); bar.pack(fill="x",padx=8,pady=8)
        self.a_student=tk.StringVar(); self.a_lesson=tk.StringVar()
        self.a_status=tk.StringVar(value="Присутствовал")
        ttk.Label(bar,text="Студент ID").pack(side="left")
        ttk.Entry(bar,textvariable=self.a_student,width=8).pack(side="left",padx=4)
        ttk.Label(bar,text="Занятие ID").pack(side="left")
        ttk.Entry(bar,textvariable=self.a_lesson,width=8).pack(side="left",padx=4)
        ttk.Label(bar,text="Статус").pack(side="left")
        ttk.Combobox(bar,textvariable=self.a_status,width=18,state="readonly",
            values=("Присутствовал","Отсутствовал","Опоздал")).pack(side="left",padx=4)
        ttk.Button(bar,text="Сохранить",command=self.add_attendance).pack(side="left",padx=5)
        self.attendance_tree=self._tree(self.attendance_tab,
            ("id","student","group_name","subject","lesson_date","status"),
            ("ID","Студент","Группа","Предмет","Дата","Посещаемость"))

    def _selected_id(self, tree):
        selected=tree.selection()
        if not selected: raise ValueError("Сначала выберите запись в таблице.")
        return int(tree.item(selected[0],"values")[0])

    def _run(self, action):
        try:
            action()
        except (ValueError, TypeError) as exc:
            messagebox.showwarning("Проверьте данные",str(exc))
        except Exception as exc:
            messagebox.showerror("Ошибка",f"Операция не выполнена: {exc}")
        self.refresh_all()

    def add_group(self):
        self._run(lambda:self.service.add_group(self.group_name.get(),self.group_specialty.get()))
        self.group_name.set(""); self.group_specialty.set("")

    def delete_group(self):
        def action():
            self.service.delete_group(self._selected_id(self.groups_tree))
        self._run(action)

    def add_student(self):
        def action():
            group_id=int(self.st_group_box.get().split(" | ")[0])
            self.service.add_student(group_id,self.st_last.get(),self.st_first.get(),self.st_middle.get())
            self.st_last.set(""); self.st_first.set(""); self.st_middle.set("")
        self._run(action)

    def delete_student(self):
        self._run(lambda:self.service.delete_student(self._selected_id(self.students_tree)))

    def add_lesson(self):
        def action():
            group_id=int(self.l_group_box.get().split(" | ")[0])
            self.service.add_lesson(group_id,self.l_subject.get(),self.l_date.get(),self.l_topic.get())
            self.l_subject.set(""); self.l_topic.set("")
        self._run(action)

    def add_grade(self):
        self._run(lambda:self.service.set_grade(self.g_student.get(),self.g_lesson.get(),
                                                 self.g_grade.get(),self.g_comment.get()))

    def add_attendance(self):
        self._run(lambda:self.service.set_attendance(self.a_student.get(),self.a_lesson.get(),
                                                      self.a_status.get()))

    def _fill(self, tree, rows, keys):
        for item in tree.get_children(): tree.delete(item)
        for row in rows:
            tree.insert("", "end", values=tuple(row.get(k,"") for k in keys))

    def refresh_groups(self):
        groups=self.service.list_groups()
        self._fill(self.groups_tree,groups,("id","name","specialty"))
        values=[f'{g["id"]} | {g["name"]}' for g in groups]
        self.st_group_box["values"]=values; self.l_group_box["values"]=values
        filters=["Все группы"]+values
        self.st_filter_box["values"]=filters
        if values and not self.st_group.get(): self.st_group.set(values[0])
        if values and not self.l_group.get(): self.l_group.set(values[0])

    def refresh_students(self):
        selected=self.st_filter.get()
        group_id=None if selected=="Все группы" or not selected else selected.split(" | ")[0]
        self._fill(self.students_tree,self.service.list_students(group_id,self.st_search.get()),
                   ("id","group_name","last_name","first_name","middle_name"))

    def refresh_all(self):
        self.refresh_groups()
        self.refresh_students()
        self._fill(self.lessons_tree,self.service.list_lessons(),
                   ("id","group_name","subject","lesson_date","topic"))
        self._fill(self.grades_tree,self.service.list_grades(),
                   ("id","student","group_name","subject","lesson_date","grade","comment"))
        self._fill(self.attendance_tree,self.service.list_attendance(),
                   ("id","student","group_name","subject","lesson_date","status"))
