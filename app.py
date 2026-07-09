"""
app.py
Student Management Analytics System
A clean, professional desktop GUI built with Tkinter, backed by SQLite,
with charts rendered through matplotlib.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database import Database

# ----------------------------------------------------------------------
# Theme / style constants
# ----------------------------------------------------------------------
COLOR_BG = "#f4f6f9"
COLOR_SIDEBAR = "#1e293b"
COLOR_SIDEBAR_ACTIVE = "#2563eb"
COLOR_SIDEBAR_TEXT = "#cbd5e1"
COLOR_CARD = "#ffffff"
COLOR_BORDER = "#e2e8f0"
COLOR_TEXT_PRIMARY = "#1e293b"
COLOR_TEXT_SECONDARY = "#64748b"
COLOR_ACCENT = "#2563eb"
COLOR_SUCCESS = "#16a34a"
COLOR_WARNING = "#d97706"
COLOR_DANGER = "#dc2626"

FONT_FAMILY = "Segoe UI"


class StudentManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Management Analytics System")
        self.geometry("1280x760")
        self.minsize(1100, 650)
        self.configure(bg=COLOR_BG)

        self.db = Database()

        self._configure_styles()
        self._build_layout()
        self.show_frame("dashboard")

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background=COLOR_BG)
        style.configure("Card.TFrame", background=COLOR_CARD)
        style.configure("Sidebar.TFrame", background=COLOR_SIDEBAR)

        style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 10))
        style.configure("Card.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 10))
        style.configure("Heading.TLabel", background=COLOR_BG, foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 18, "bold"))
        style.configure("SubHeading.TLabel", background=COLOR_BG, foreground=COLOR_TEXT_SECONDARY,
                         font=(FONT_FAMILY, 10))
        style.configure("StatValue.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 22, "bold"))
        style.configure("StatLabel.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT_SECONDARY,
                         font=(FONT_FAMILY, 10))

        style.configure("Accent.TButton", background=COLOR_ACCENT, foreground="white",
                         font=(FONT_FAMILY, 10, "bold"), padding=8, borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])

        style.configure("Secondary.TButton", background="#e2e8f0", foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 10), padding=8, borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#cbd5e1")])

        style.configure("Danger.TButton", background=COLOR_DANGER, foreground="white",
                         font=(FONT_FAMILY, 10, "bold"), padding=8, borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#b91c1c")])

        style.configure("Treeview", background="white", fieldbackground="white",
                         foreground=COLOR_TEXT_PRIMARY, rowheight=28,
                         font=(FONT_FAMILY, 10), borderwidth=0)
        style.configure("Treeview.Heading", background="#f1f5f9", foreground=COLOR_TEXT_PRIMARY,
                         font=(FONT_FAMILY, 10, "bold"), padding=6)
        style.map("Treeview", background=[("selected", COLOR_ACCENT)],
                  foreground=[("selected", "white")])

        style.configure("TEntry", padding=6, font=(FONT_FAMILY, 10))
        style.configure("TCombobox", padding=6, font=(FONT_FAMILY, 10))

    # ------------------------------------------------------------------
    def _build_layout(self):
        self.sidebar = ttk.Frame(self, style="Sidebar.TFrame", width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        title_frame = tk.Frame(self.sidebar, bg=COLOR_SIDEBAR)
        title_frame.pack(fill="x", pady=(28, 30), padx=20)
        tk.Label(title_frame, text="STUDENT MS", bg=COLOR_SIDEBAR, fg="white",
                  font=(FONT_FAMILY, 16, "bold")).pack(anchor="w")
        tk.Label(title_frame, text="Analytics System", bg=COLOR_SIDEBAR, fg=COLOR_SIDEBAR_TEXT,
                  font=(FONT_FAMILY, 9)).pack(anchor="w")

        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "Dashboard"),
            ("students", "Student Records"),
            ("analytics", "Analytics"),
            ("about", "About"),
        ]
        for key, label in nav_items:
            btn = tk.Button(self.sidebar, text=label, anchor="w", bd=0,
                             bg=COLOR_SIDEBAR, fg=COLOR_SIDEBAR_TEXT,
                             activebackground=COLOR_SIDEBAR_ACTIVE, activeforeground="white",
                             font=(FONT_FAMILY, 11), padx=20, pady=12,
                             cursor="hand2",
                             command=lambda k=key: self.show_frame(k))
            btn.pack(fill="x")
            self.nav_buttons[key] = btn

        # Main content container
        self.content = ttk.Frame(self, style="TFrame")
        self.content.pack(side="right", fill="both", expand=True)

        self.frames = {
            "dashboard": DashboardFrame(self.content, self),
            "students": StudentsFrame(self.content, self),
            "analytics": AnalyticsFrame(self.content, self),
            "about": AboutFrame(self.content, self),
        }
        for frame in self.frames.values():
            frame.place(x=0, y=0, relwidth=1, relheight=1)

    def show_frame(self, key):
        for k, btn in self.nav_buttons.items():
            btn.configure(bg=COLOR_SIDEBAR_ACTIVE if k == key else COLOR_SIDEBAR)
        frame = self.frames[key]
        frame.tkraise()
        if hasattr(frame, "refresh"):
            frame.refresh()

    def refresh_all(self):
        for frame in self.frames.values():
            if hasattr(frame, "refresh"):
                frame.refresh()

    def _on_close(self):
        self.db.close()
        self.destroy()


# ==========================================================================
# Dashboard
# ==========================================================================
class DashboardFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.db = controller.db
        self._build()

    def _build(self):
        header = ttk.Frame(self, style="TFrame")
        header.pack(fill="x", padx=30, pady=(24, 10))
        ttk.Label(header, text="Dashboard", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(header, text="Overview of student performance and records",
                  style="SubHeading.TLabel").pack(anchor="w")

        self.stats_frame = ttk.Frame(self, style="TFrame")
        self.stats_frame.pack(fill="x", padx=30, pady=10)

        charts_frame = ttk.Frame(self, style="TFrame")
        charts_frame.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        charts_frame.columnconfigure(0, weight=1)
        charts_frame.columnconfigure(1, weight=1)
        charts_frame.rowconfigure(0, weight=1)

        self.chart_card_left = self._make_card(charts_frame)
        self.chart_card_left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.chart_card_right = self._make_card(charts_frame)
        self.chart_card_right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

    def _make_card(self, parent):
        card = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                         highlightthickness=1)
        return card

    def _stat_card(self, parent, label, value, color):
        card = tk.Frame(parent, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                         highlightthickness=1)
        bar = tk.Frame(card, bg=color, width=4)
        bar.pack(side="left", fill="y")
        inner = tk.Frame(card, bg=COLOR_CARD)
        inner.pack(side="left", fill="both", expand=True, padx=18, pady=16)
        tk.Label(inner, text=str(value), bg=COLOR_CARD, fg=COLOR_TEXT_PRIMARY,
                  font=(FONT_FAMILY, 22, "bold")).pack(anchor="w")
        tk.Label(inner, text=label, bg=COLOR_CARD, fg=COLOR_TEXT_SECONDARY,
                  font=(FONT_FAMILY, 10)).pack(anchor="w")
        return card

    def refresh(self):
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        for widget in self.chart_card_left.winfo_children():
            widget.destroy()
        for widget in self.chart_card_right.winfo_children():
            widget.destroy()

        total_students = self.db.get_total_students()
        avg_attendance = self.db.get_average_attendance()
        avg_performance = self.db.get_overall_average_percentage()
        top = self.db.get_top_students(1)
        topper = top[0]["name"] if top else "N/A"

        stats = [
            ("Total Students", total_students, COLOR_ACCENT),
            ("Average Attendance", f"{avg_attendance}%", COLOR_SUCCESS),
            ("Average Performance", f"{avg_performance}%", COLOR_WARNING),
            ("Top Performer", topper, COLOR_DANGER),
        ]
        for i, (label, value, color) in enumerate(stats):
            card = self._stat_card(self.stats_frame, label, value, color)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            self.stats_frame.columnconfigure(i, weight=1)

        # Grade distribution pie chart
        tk.Label(self.chart_card_left, text="Grade Distribution", bg=COLOR_CARD,
                  fg=COLOR_TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold")).pack(
                      anchor="w", padx=16, pady=(14, 0))
        dist = self.db.get_grade_distribution()
        fig1 = Figure(figsize=(5, 3.6), dpi=100, facecolor=COLOR_CARD)
        ax1 = fig1.add_subplot(111)
        labels = [k for k, v in dist.items() if v > 0]
        sizes = [v for v in dist.values() if v > 0]
        colors = ["#2563eb", "#16a34a", "#d97706", "#eab308", "#dc2626"]
        if sizes:
            ax1.pie(sizes, labels=labels, autopct="%1.0f%%", colors=colors[:len(sizes)],
                    textprops={"fontsize": 8})
        else:
            ax1.text(0.5, 0.5, "No marks data yet", ha="center", va="center", fontsize=10)
            ax1.axis("off")
        ax1.set_facecolor(COLOR_CARD)
        fig1.tight_layout()
        canvas1 = FigureCanvasTkAgg(fig1, master=self.chart_card_left)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Top performers bar chart
        tk.Label(self.chart_card_right, text="Top 5 Performers", bg=COLOR_CARD,
                  fg=COLOR_TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold")).pack(
                      anchor="w", padx=16, pady=(14, 0))
        top5 = self.db.get_top_students(5)
        fig2 = Figure(figsize=(5, 3.6), dpi=100, facecolor=COLOR_CARD)
        ax2 = fig2.add_subplot(111)
        if top5:
            names = [row["name"].split()[0] for row in top5]
            pcts = [row["percentage"] for row in top5]
            bars = ax2.bar(names, pcts, color=COLOR_ACCENT)
            ax2.set_ylim(0, 100)
            ax2.set_ylabel("Percentage", fontsize=8)
            ax2.tick_params(axis="x", labelsize=8, rotation=15)
            ax2.tick_params(axis="y", labelsize=8)
            for bar, pct in zip(bars, pcts):
                ax2.text(bar.get_x() + bar.get_width() / 2, pct + 1, f"{pct}",
                          ha="center", fontsize=7)
        else:
            ax2.text(0.5, 0.5, "No marks data yet", ha="center", va="center", fontsize=10)
            ax2.axis("off")
        ax2.set_facecolor(COLOR_CARD)
        fig2.tight_layout()
        canvas2 = FigureCanvasTkAgg(fig2, master=self.chart_card_right)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)


# ==========================================================================
# Students frame (list, search, add, edit, delete, marks)
# ==========================================================================
class StudentsFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.db = controller.db
        self._build()

    def _build(self):
        header = ttk.Frame(self, style="TFrame")
        header.pack(fill="x", padx=30, pady=(24, 10))
        ttk.Label(header, text="Student Records", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(header, text="Add, update, and manage student information",
                  style="SubHeading.TLabel").pack(anchor="w")

        toolbar = ttk.Frame(self, style="TFrame")
        toolbar.pack(fill="x", padx=30, pady=(6, 10))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.refresh())
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=36)
        search_entry.pack(side="left", ipady=3)
        ttk.Label(toolbar, text="  Search by name, roll number, or course",
                  style="SubHeading.TLabel").pack(side="left", padx=(8, 0))

        btn_frame = ttk.Frame(toolbar, style="TFrame")
        btn_frame.pack(side="right")
        ttk.Button(btn_frame, text="Add Student", style="Accent.TButton",
                   command=self.open_add_dialog).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Edit", style="Secondary.TButton",
                   command=self.open_edit_dialog).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Manage Marks", style="Secondary.TButton",
                   command=self.open_marks_dialog).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete", style="Danger.TButton",
                   command=self.delete_selected).pack(side="left", padx=4)

        # Table
        table_card = tk.Frame(self, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                               highlightthickness=1)
        table_card.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        columns = ("roll", "name", "course", "semester", "email", "phone", "attendance")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse")
        headings = {
            "roll": "Roll No.", "name": "Name", "course": "Course",
            "semester": "Semester", "email": "Email", "phone": "Phone",
            "attendance": "Attendance %",
        }
        widths = {"roll": 100, "name": 160, "course": 150, "semester": 80,
                  "email": 220, "phone": 110, "attendance": 100}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")

        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(1, 0), pady=1)
        vsb.pack(side="right", fill="y")

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        keyword = self.search_var.get().strip()
        students = self.db.search_students(keyword) if keyword else self.db.get_all_students()
        for s in students:
            self.tree.insert("", "end", iid=str(s["id"]), values=(
                s["roll_number"], s["name"], s["course"], s["semester"],
                s["email"], s["phone"], f"{s['attendance']}%"
            ))

    def get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a student from the table first.")
            return None
        return int(sel[0])

    def open_add_dialog(self):
        StudentDialog(self, self.controller, mode="add")

    def open_edit_dialog(self):
        student_id = self.get_selected_id()
        if student_id:
            StudentDialog(self, self.controller, mode="edit", student_id=student_id)

    def open_marks_dialog(self):
        student_id = self.get_selected_id()
        if student_id:
            MarksDialog(self, self.controller, student_id)

    def delete_selected(self):
        student_id = self.get_selected_id()
        if not student_id:
            return
        student = self.db.get_student(student_id)
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{student['name']}'? "
            "This will also remove their marks records.")
        if confirm:
            self.db.conn.execute("DELETE FROM marks WHERE student_id = ?", (student_id,))
            self.db.conn.commit()
            self.db.delete_student(student_id)
            self.refresh()
            self.controller.refresh_all()


class StudentDialog(tk.Toplevel):
    def __init__(self, parent_frame, controller, mode="add", student_id=None):
        super().__init__(controller)
        self.parent_frame = parent_frame
        self.controller = controller
        self.db = controller.db
        self.mode = mode
        self.student_id = student_id

        self.title("Add Student" if mode == "add" else "Edit Student")
        self.geometry("420x480")
        self.configure(bg=COLOR_CARD)
        self.resizable(False, False)
        self.transient(controller)
        self.grab_set()

        self._build()
        if mode == "edit":
            self._load_data()

    def _labeled_entry(self, parent, label, show=None):
        ttk.Label(parent, text=label, style="Card.TLabel").pack(anchor="w", pady=(10, 2))
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var, show=show)
        entry.pack(fill="x", ipady=4)
        return var

    def _build(self):
        wrapper = tk.Frame(self, bg=COLOR_CARD, padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text="Student Details", bg=COLOR_CARD, fg=COLOR_TEXT_PRIMARY,
                  font=(FONT_FAMILY, 13, "bold")).pack(anchor="w")

        self.roll_var = self._labeled_entry(wrapper, "Roll Number")
        self.name_var = self._labeled_entry(wrapper, "Full Name")
        self.course_var = self._labeled_entry(wrapper, "Course")

        ttk.Label(wrapper, text="Semester", style="Card.TLabel").pack(anchor="w", pady=(10, 2))
        self.semester_var = tk.StringVar()
        semester_box = ttk.Combobox(wrapper, textvariable=self.semester_var,
                                     values=[str(i) for i in range(1, 9)], state="readonly")
        semester_box.pack(fill="x", ipady=3)

        self.email_var = self._labeled_entry(wrapper, "Email")
        self.phone_var = self._labeled_entry(wrapper, "Phone")
        self.attendance_var = self._labeled_entry(wrapper, "Attendance % (0-100)")

        btn_row = tk.Frame(wrapper, bg=COLOR_CARD)
        btn_row.pack(fill="x", pady=(20, 0))
        ttk.Button(btn_row, text="Cancel", style="Secondary.TButton",
                   command=self.destroy).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="Save", style="Accent.TButton",
                   command=self.save).pack(side="right")

    def _load_data(self):
        s = self.db.get_student(self.student_id)
        self.roll_var.set(s["roll_number"])
        self.name_var.set(s["name"])
        self.course_var.set(s["course"])
        self.semester_var.set(str(s["semester"]))
        self.email_var.set(s["email"] or "")
        self.phone_var.set(s["phone"] or "")
        self.attendance_var.set(str(s["attendance"]))

    def save(self):
        roll = self.roll_var.get().strip()
        name = self.name_var.get().strip()
        course = self.course_var.get().strip()
        semester = self.semester_var.get().strip()
        email = self.email_var.get().strip()
        phone = self.phone_var.get().strip()
        attendance = self.attendance_var.get().strip()

        if not roll or not name or not course or not semester:
            messagebox.showerror("Missing Information",
                                  "Roll number, name, course, and semester are required.")
            return
        try:
            semester_int = int(semester)
            attendance_val = float(attendance) if attendance else 0.0
            if not (0 <= attendance_val <= 100):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input",
                                  "Semester must be a number and attendance must be between 0 and 100.")
            return

        exclude_id = self.student_id if self.mode == "edit" else None
        if self.db.roll_number_exists(roll, exclude_id=exclude_id):
            messagebox.showerror("Duplicate Roll Number",
                                  "A student with this roll number already exists.")
            return

        if self.mode == "add":
            self.db.add_student(roll, name, course, semester_int, email, phone, attendance_val)
        else:
            self.db.update_student(self.student_id, roll, name, course, semester_int,
                                    email, phone, attendance_val)

        self.parent_frame.refresh()
        self.controller.refresh_all()
        self.destroy()


class MarksDialog(tk.Toplevel):
    def __init__(self, parent_frame, controller, student_id):
        super().__init__(controller)
        self.parent_frame = parent_frame
        self.controller = controller
        self.db = controller.db
        self.student_id = student_id
        student = self.db.get_student(student_id)

        self.title(f"Manage Marks - {student['name']}")
        self.geometry("520x520")
        self.configure(bg=COLOR_CARD)
        self.resizable(False, False)
        self.transient(controller)
        self.grab_set()

        self._build(student)
        self.refresh_marks()

    def _build(self, student):
        wrapper = tk.Frame(self, bg=COLOR_CARD, padx=20, pady=16)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text=f"{student['name']} ({student['roll_number']})",
                  bg=COLOR_CARD, fg=COLOR_TEXT_PRIMARY,
                  font=(FONT_FAMILY, 13, "bold")).pack(anchor="w")

        form = tk.Frame(wrapper, bg=COLOR_CARD)
        form.pack(fill="x", pady=(14, 10))

        ttk.Label(form, text="Subject", style="Card.TLabel").grid(row=0, column=0, sticky="w")
        self.subject_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.subject_var, width=16).grid(row=1, column=0, padx=(0, 6))

        ttk.Label(form, text="Marks Obtained", style="Card.TLabel").grid(row=0, column=1, sticky="w")
        self.obtained_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.obtained_var, width=10).grid(row=1, column=1, padx=6)

        ttk.Label(form, text="Max Marks", style="Card.TLabel").grid(row=0, column=2, sticky="w")
        self.max_var = tk.StringVar(value="100")
        ttk.Entry(form, textvariable=self.max_var, width=10).grid(row=1, column=2, padx=6)

        ttk.Label(form, text="Exam Type", style="Card.TLabel").grid(row=0, column=3, sticky="w")
        self.exam_var = tk.StringVar(value="Semester Exam")
        ttk.Entry(form, textvariable=self.exam_var, width=14).grid(row=1, column=3, padx=(6, 0))

        ttk.Button(wrapper, text="Add Marks Record", style="Accent.TButton",
                   command=self.add_marks).pack(anchor="w", pady=(6, 14))

        columns = ("subject", "obtained", "max", "exam", "date")
        self.tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=10)
        headings = {"subject": "Subject", "obtained": "Marks", "max": "Max",
                    "exam": "Exam Type", "date": "Date"}
        widths = {"subject": 130, "obtained": 60, "max": 60, "exam": 130, "date": 90}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col])
        self.tree.pack(fill="both", expand=True)

        ttk.Button(wrapper, text="Delete Selected Record", style="Danger.TButton",
                   command=self.delete_marks).pack(anchor="w", pady=(10, 0))

    def refresh_marks(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in self.db.get_marks_for_student(self.student_id):
            self.tree.insert("", "end", iid=str(m["id"]), values=(
                m["subject"], m["marks_obtained"], m["max_marks"],
                m["exam_type"], m["date_recorded"]
            ))

    def add_marks(self):
        subject = self.subject_var.get().strip()
        obtained = self.obtained_var.get().strip()
        max_marks = self.max_var.get().strip()
        exam_type = self.exam_var.get().strip() or "Exam"

        if not subject or not obtained or not max_marks:
            messagebox.showerror("Missing Information", "Subject, marks obtained, and max marks are required.")
            return
        try:
            obtained_val = float(obtained)
            max_val = float(max_marks)
            if max_val <= 0 or obtained_val < 0 or obtained_val > max_val:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid numeric marks (obtained <= max).")
            return

        self.db.add_marks(self.student_id, subject, obtained_val, max_val, exam_type)
        self.subject_var.set("")
        self.obtained_var.set("")
        self.refresh_marks()
        self.controller.refresh_all()

    def delete_marks(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Select a marks record to delete.")
            return
        self.db.delete_marks(int(sel[0]))
        self.refresh_marks()
        self.controller.refresh_all()


# ==========================================================================
# Analytics frame (deeper charts)
# ==========================================================================
class AnalyticsFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self.db = controller.db
        self._build()

    def _build(self):
        header = ttk.Frame(self, style="TFrame")
        header.pack(fill="x", padx=30, pady=(24, 10))
        ttk.Label(header, text="Analytics", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(header, text="Subject performance, course distribution, and attendance trends",
                  style="SubHeading.TLabel").pack(anchor="w")

        self.grid_frame = ttk.Frame(self, style="TFrame")
        self.grid_frame.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        self.grid_frame.columnconfigure(0, weight=1)
        self.grid_frame.columnconfigure(1, weight=1)
        self.grid_frame.rowconfigure(0, weight=1)
        self.grid_frame.rowconfigure(1, weight=1)

        self.card_subject = tk.Frame(self.grid_frame, bg=COLOR_CARD,
                                      highlightbackground=COLOR_BORDER, highlightthickness=1)
        self.card_subject.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))

        self.card_course = tk.Frame(self.grid_frame, bg=COLOR_CARD,
                                     highlightbackground=COLOR_BORDER, highlightthickness=1)
        self.card_course.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=(0, 10))

        self.card_scatter = tk.Frame(self.grid_frame, bg=COLOR_CARD,
                                      highlightbackground=COLOR_BORDER, highlightthickness=1)
        self.card_scatter.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(10, 0))

    def refresh(self):
        for card in (self.card_subject, self.card_course, self.card_scatter):
            for widget in card.winfo_children():
                widget.destroy()

        # Subject-wise average bar chart
        tk.Label(self.card_subject, text="Subject-wise Average Score", bg=COLOR_CARD,
                  fg=COLOR_TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold")).pack(
                      anchor="w", padx=16, pady=(14, 0))
        subj_data = self.db.get_subject_averages()
        fig1 = Figure(figsize=(5, 3.2), dpi=100, facecolor=COLOR_CARD)
        ax1 = fig1.add_subplot(111)
        if subj_data:
            subjects = [row["subject"] for row in subj_data]
            avgs = [row["avg_pct"] for row in subj_data]
            ax1.barh(subjects, avgs, color=COLOR_ACCENT)
            ax1.set_xlim(0, 100)
            ax1.tick_params(labelsize=8)
        else:
            ax1.text(0.5, 0.5, "No marks data yet", ha="center", va="center", fontsize=10)
            ax1.axis("off")
        ax1.set_facecolor(COLOR_CARD)
        fig1.tight_layout()
        c1 = FigureCanvasTkAgg(fig1, master=self.card_subject)
        c1.draw()
        c1.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Course distribution
        tk.Label(self.card_course, text="Students per Course", bg=COLOR_CARD,
                  fg=COLOR_TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold")).pack(
                      anchor="w", padx=16, pady=(14, 0))
        course_data = self.db.get_course_distribution()
        fig2 = Figure(figsize=(5, 3.2), dpi=100, facecolor=COLOR_CARD)
        ax2 = fig2.add_subplot(111)
        if course_data:
            courses = [row["course"] for row in course_data]
            counts = [row["count"] for row in course_data]
            ax2.bar(courses, counts, color=COLOR_SUCCESS)
            ax2.tick_params(axis="x", labelsize=7, rotation=15)
            ax2.tick_params(axis="y", labelsize=8)
        else:
            ax2.text(0.5, 0.5, "No student data yet", ha="center", va="center", fontsize=10)
            ax2.axis("off")
        ax2.set_facecolor(COLOR_CARD)
        fig2.tight_layout()
        c2 = FigureCanvasTkAgg(fig2, master=self.card_course)
        c2.draw()
        c2.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Attendance vs performance scatter
        tk.Label(self.card_scatter, text="Attendance vs Performance", bg=COLOR_CARD,
                  fg=COLOR_TEXT_PRIMARY, font=(FONT_FAMILY, 12, "bold")).pack(
                      anchor="w", padx=16, pady=(14, 0))
        rows = self.db.get_attendance_vs_performance()
        fig3 = Figure(figsize=(10, 3), dpi=100, facecolor=COLOR_CARD)
        ax3 = fig3.add_subplot(111)
        if rows:
            attendance = [r["attendance"] for r in rows]
            performance = [r["percentage"] for r in rows]
            ax3.scatter(attendance, performance, color=COLOR_ACCENT, alpha=0.75)
            ax3.set_xlabel("Attendance %", fontsize=8)
            ax3.set_ylabel("Performance %", fontsize=8)
            ax3.tick_params(labelsize=8)
        else:
            ax3.text(0.5, 0.5, "No data yet", ha="center", va="center", fontsize=10)
            ax3.axis("off")
        ax3.set_facecolor(COLOR_CARD)
        fig3.tight_layout()
        c3 = FigureCanvasTkAgg(fig3, master=self.card_scatter)
        c3.draw()
        c3.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)


# ==========================================================================
# About frame
# ==========================================================================
class AboutFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="TFrame")
        self.controller = controller
        self._build()

    def _build(self):
        wrapper = ttk.Frame(self, style="TFrame")
        wrapper.pack(fill="both", expand=True, padx=30, pady=24)

        ttk.Label(wrapper, text="About This System", style="Heading.TLabel").pack(anchor="w")
        ttk.Label(wrapper, text="Student Management Analytics System", style="SubHeading.TLabel").pack(
            anchor="w", pady=(4, 20))

        card = tk.Frame(wrapper, bg=COLOR_CARD, highlightbackground=COLOR_BORDER,
                         highlightthickness=1, padx=24, pady=20)
        card.pack(fill="x")

        info_text = (
            "This application manages student records and provides analytics on "
            "academic performance and attendance.\n\n"
            "Technology stack:\n"
            "  - Python 3\n"
            "  - Tkinter for the desktop interface\n"
            "  - SQLite for persistent local storage\n"
            "  - Matplotlib for data visualization\n\n"
            "Core features:\n"
            "  - Add, edit, search, and delete student records\n"
            "  - Record and manage subject-wise marks\n"
            "  - Dashboard with key performance indicators\n"
            "  - Grade distribution, top performers, subject averages,\n"
            "    course distribution, and attendance-vs-performance analytics"
        )
        tk.Label(card, text=info_text, bg=COLOR_CARD, fg=COLOR_TEXT_PRIMARY,
                  font=(FONT_FAMILY, 10), justify="left").pack(anchor="w")

    def refresh(self):
        pass


if __name__ == "__main__":
    app = StudentManagementApp()
    app.mainloop()