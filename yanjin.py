import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


COURSE_NAME = "Basic Computer Program"
STUDENT_COUNT = 20
MAX_MIDTERM = 50
MAX_FINAL = 50


def calculate_grade(total):
    """Convert a score out of 100 to a letter grade."""
    if total >= 80:
        return "A"
    if total >= 75:
        return "B+"
    if total >= 70:
        return "B"
    if total >= 65:
        return "C+"
    if total >= 60:
        return "C"
    if total >= 55:
        return "D+"
    if total >= 50:
        return "D"
    return "F"


class GradeCalculatorApp:
    COLORS = {
        "navy": "#14213D",
        "blue": "#2563EB",
        "blue_hover": "#1D4ED8",
        "sky": "#EAF2FF",
        "bg": "#F4F7FB",
        "card": "#FFFFFF",
        "text": "#172033",
        "muted": "#687387",
        "border": "#DCE3EE",
        "green": "#15803D",
        "green_bg": "#DCFCE7",
        "red": "#DC2626",
        "red_bg": "#FEE2E2",
        "orange": "#C2410C",
        "orange_bg": "#FFEDD5",
    }

    def __init__(self, root):
        self.root = root
        self.root.title(f"Grade Calculator - {COURSE_NAME}")
        self.root.geometry("1180x760")
        self.root.minsize(1040, 650)
        self.root.configure(bg=self.COLORS["bg"])

        self.student_rows = []
        self.summary_vars = {
            "checked": tk.StringVar(value="0 / 20"),
            "average": tk.StringVar(value="0.00"),
            "highest": tk.StringVar(value="0.00"),
            "lowest": tk.StringVar(value="0.00"),
            "passed": tk.StringVar(value="0"),
            "failed": tk.StringVar(value="0"),
        }

        self._configure_styles()
        self._build_header()
        self._build_main_content()
        self._build_footer()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "TEntry",
            fieldbackground="#FFFFFF",
            foreground=self.COLORS["text"],
            bordercolor=self.COLORS["border"],
            lightcolor=self.COLORS["border"],
            darkcolor=self.COLORS["border"],
            padding=7,
            font=("Tahoma", 10),
        )
        style.map("TEntry", bordercolor=[("focus", self.COLORS["blue"])])

        style.configure(
            "Vertical.TScrollbar",
            background="#CBD5E1",
            troughcolor=self.COLORS["bg"],
            bordercolor=self.COLORS["bg"],
            arrowcolor=self.COLORS["muted"],
        )

    def _build_header(self):
        header = tk.Frame(self.root, bg=self.COLORS["navy"], height=112)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_area = tk.Frame(header, bg=self.COLORS["navy"])
        title_area.pack(side="left", padx=32, pady=20)

        tk.Label(
            title_area,
            text="ระบบรวมคะแนนและตัดเกรด",
            bg=self.COLORS["navy"],
            fg="white",
            font=("Tahoma", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_area,
            text=f"รายวิชา {COURSE_NAME}  •  นักศึกษา {STUDENT_COUNT} คน",
            bg=self.COLORS["navy"],
            fg="#C9D7F2",
            font=("Tahoma", 11),
        ).pack(anchor="w", pady=(6, 0))

        score_box = tk.Frame(header, bg="#20345D", padx=18, pady=11)
        score_box.pack(side="right", padx=32, pady=22)
        tk.Label(
            score_box,
            text="คะแนนเต็ม",
            bg="#20345D",
            fg="#BFD1F5",
            font=("Tahoma", 9),
        ).pack()
        tk.Label(
            score_box,
            text="Midterm 50  +  Final 50  =  100",
            bg="#20345D",
            fg="white",
            font=("Tahoma", 11, "bold"),
        ).pack(pady=(3, 0))

    def _build_main_content(self):
        main = tk.Frame(self.root, bg=self.COLORS["bg"])
        main.pack(fill="both", expand=True, padx=26, pady=(22, 14))

        self.table_card = tk.Frame(
            main,
            bg=self.COLORS["card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        self.table_card.pack(side="left", fill="both", expand=True)

        side_panel = tk.Frame(main, bg=self.COLORS["bg"], width=260)
        side_panel.pack(side="right", fill="y", padx=(18, 0))
        side_panel.pack_propagate(False)

        self._build_score_table()
        self._build_summary(side_panel)
        self._build_grade_criteria(side_panel)

    def _build_score_table(self):
        heading = tk.Frame(self.table_card, bg=self.COLORS["card"])
        heading.pack(fill="x", padx=18, pady=(15, 10))
        tk.Label(
            heading,
            text="ตารางบันทึกคะแนน",
            bg=self.COLORS["card"],
            fg=self.COLORS["text"],
            font=("Tahoma", 14, "bold"),
        ).pack(side="left")
        tk.Label(
            heading,
            text="กรอกคะแนนแล้วระบบจะคำนวณอัตโนมัติ",
            bg=self.COLORS["card"],
            fg=self.COLORS["muted"],
            font=("Tahoma", 9),
        ).pack(side="right", pady=(4, 0))

        columns = tk.Frame(self.table_card, bg=self.COLORS["sky"], height=42)
        columns.pack(fill="x", padx=18)
        columns.pack_propagate(False)

        widths = [5, 14, 27, 13, 13, 13, 10]
        headers = ["ลำดับ", "รหัสนักศึกษา", "ชื่อ-นามสกุล", "Midterm", "Final", "รวม", "เกรด"]
        for index, (header, width) in enumerate(zip(headers, widths)):
            columns.grid_columnconfigure(index, weight=width, uniform="score_columns")
            tk.Label(
                columns,
                text=header,
                bg=self.COLORS["sky"],
                fg=self.COLORS["navy"],
                font=("Tahoma", 9, "bold"),
            ).grid(row=0, column=index, sticky="nsew", padx=3)
        columns.grid_rowconfigure(0, weight=1)

        canvas_holder = tk.Frame(self.table_card, bg=self.COLORS["card"])
        canvas_holder.pack(fill="both", expand=True, padx=(18, 5), pady=(4, 16))

        self.canvas = tk.Canvas(
            canvas_holder,
            bg=self.COLORS["card"],
            highlightthickness=0,
        )
        scrollbar = ttk.Scrollbar(canvas_holder, orient="vertical", command=self.canvas.yview)
        self.rows_frame = tk.Frame(self.canvas, bg=self.COLORS["card"])
        self.canvas_window = self.canvas.create_window((0, 0), window=self.rows_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.rows_frame.bind("<Configure>", self._update_scroll_region)
        self.canvas.bind("<Configure>", self._resize_canvas_window)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        for column, weight in enumerate(widths):
            self.rows_frame.grid_columnconfigure(column, weight=weight, uniform="score_columns")

        for row_number in range(1, STUDENT_COUNT + 1):
            self._create_student_row(row_number)

    def _create_student_row(self, row_number):
        row_bg = "#FFFFFF" if row_number % 2 else "#F9FBFE"
        pady = 4

        student_id = tk.StringVar(value=f"ST{row_number:03d}")
        student_name = tk.StringVar(value=f"นักศึกษา {row_number}")
        midterm = tk.StringVar()
        final = tk.StringVar()
        total = tk.StringVar(value="-")
        grade = tk.StringVar(value="-")

        tk.Label(
            self.rows_frame,
            text=str(row_number),
            bg=row_bg,
            fg=self.COLORS["muted"],
            font=("Tahoma", 10),
        ).grid(row=row_number - 1, column=0, sticky="nsew", padx=3, pady=pady)

        id_entry = ttk.Entry(self.rows_frame, textvariable=student_id, justify="center")
        id_entry.grid(row=row_number - 1, column=1, sticky="ew", padx=4, pady=pady)

        name_entry = ttk.Entry(self.rows_frame, textvariable=student_name)
        name_entry.grid(row=row_number - 1, column=2, sticky="ew", padx=4, pady=pady)

        validate_midterm = (self.root.register(lambda value: self._validate_score(value, MAX_MIDTERM)), "%P")
        validate_final = (self.root.register(lambda value: self._validate_score(value, MAX_FINAL)), "%P")

        midterm_entry = ttk.Entry(
            self.rows_frame,
            textvariable=midterm,
            justify="center",
            validate="key",
            validatecommand=validate_midterm,
        )
        midterm_entry.grid(row=row_number - 1, column=3, sticky="ew", padx=4, pady=pady)

        final_entry = ttk.Entry(
            self.rows_frame,
            textvariable=final,
            justify="center",
            validate="key",
            validatecommand=validate_final,
        )
        final_entry.grid(row=row_number - 1, column=4, sticky="ew", padx=4, pady=pady)

        total_label = tk.Label(
            self.rows_frame,
            textvariable=total,
            bg=row_bg,
            fg=self.COLORS["text"],
            font=("Tahoma", 10, "bold"),
        )
        total_label.grid(row=row_number - 1, column=5, sticky="nsew", padx=4, pady=pady)

        grade_label = tk.Label(
            self.rows_frame,
            textvariable=grade,
            bg="#EEF2F7",
            fg=self.COLORS["muted"],
            font=("Tahoma", 10, "bold"),
            padx=8,
        )
        grade_label.grid(row=row_number - 1, column=6, sticky="nsew", padx=8, pady=7)

        row_data = {
            "student_id": student_id,
            "name": student_name,
            "midterm": midterm,
            "final": final,
            "total": total,
            "grade": grade,
            "grade_label": grade_label,
        }
        self.student_rows.append(row_data)

        midterm.trace_add("write", lambda *_args, row=row_data: self._calculate_row(row))
        final.trace_add("write", lambda *_args, row=row_data: self._calculate_row(row))

    def _build_summary(self, parent):
        card = tk.Frame(
            parent,
            bg=self.COLORS["card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="x")

        tk.Label(
            card,
            text="สรุปผลคะแนน",
            bg=self.COLORS["card"],
            fg=self.COLORS["text"],
            font=("Tahoma", 14, "bold"),
        ).pack(anchor="w", padx=18, pady=(16, 12))

        items = [
            ("กรอกคะแนนแล้ว", "checked", self.COLORS["blue"]),
            ("คะแนนเฉลี่ย", "average", self.COLORS["navy"]),
            ("คะแนนสูงสุด", "highest", self.COLORS["green"]),
            ("คะแนนต่ำสุด", "lowest", self.COLORS["orange"]),
            ("ผ่าน (≥ 50)", "passed", self.COLORS["green"]),
            ("ไม่ผ่าน", "failed", self.COLORS["red"]),
        ]

        for label, key, color in items:
            line = tk.Frame(card, bg=self.COLORS["card"])
            line.pack(fill="x", padx=18, pady=5)
            tk.Label(
                line,
                text=label,
                bg=self.COLORS["card"],
                fg=self.COLORS["muted"],
                font=("Tahoma", 9),
            ).pack(side="left")
            tk.Label(
                line,
                textvariable=self.summary_vars[key],
                bg=self.COLORS["card"],
                fg=color,
                font=("Tahoma", 11, "bold"),
            ).pack(side="right")

        tk.Frame(card, bg=self.COLORS["card"], height=8).pack()

    def _build_grade_criteria(self, parent):
        card = tk.Frame(
            parent,
            bg=self.COLORS["card"],
            highlightbackground=self.COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, pady=(14, 0))

        tk.Label(
            card,
            text="เกณฑ์การตัดเกรด",
            bg=self.COLORS["card"],
            fg=self.COLORS["text"],
            font=("Tahoma", 12, "bold"),
        ).pack(anchor="w", padx=18, pady=(14, 9))

        criteria = [
            ("A", "80 - 100"),
            ("B+", "75 - 79"),
            ("B", "70 - 74"),
            ("C+", "65 - 69"),
            ("C", "60 - 64"),
            ("D+", "55 - 59"),
            ("D", "50 - 54"),
            ("F", "0 - 49"),
        ]
        for grade, score_range in criteria:
            line = tk.Frame(card, bg=self.COLORS["card"])
            line.pack(fill="x", padx=18, pady=2)
            tk.Label(
                line,
                text=grade,
                width=4,
                bg=self.COLORS["sky"] if grade != "F" else self.COLORS["red_bg"],
                fg=self.COLORS["blue"] if grade != "F" else self.COLORS["red"],
                font=("Tahoma", 9, "bold"),
                pady=2,
            ).pack(side="left")
            tk.Label(
                line,
                text=score_range,
                bg=self.COLORS["card"],
                fg=self.COLORS["muted"],
                font=("Tahoma", 9),
            ).pack(side="right")

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=self.COLORS["bg"])
        footer.pack(fill="x", padx=26, pady=(0, 20))

        self._make_button(
            footer,
            "คำนวณทั้งหมด",
            self.calculate_all,
            self.COLORS["blue"],
            "white",
        ).pack(side="left")
        self._make_button(
            footer,
            "บันทึกเป็น CSV",
            self.export_csv,
            self.COLORS["green"],
            "white",
        ).pack(side="left", padx=10)
        self._make_button(
            footer,
            "ล้างคะแนน",
            self.clear_scores,
            "#E2E8F0",
            self.COLORS["text"],
        ).pack(side="left")
        self._make_button(
            footer,
            "ออกจากโปรแกรม",
            self.root.destroy,
            "#FFFFFF",
            self.COLORS["red"],
            border=True,
        ).pack(side="right")

    def _make_button(self, parent, text, command, bg, fg, border=False):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="solid" if border else "flat",
            bd=1 if border else 0,
            highlightthickness=0,
            cursor="hand2",
            font=("Tahoma", 10, "bold"),
            padx=18,
            pady=9,
        )

    @staticmethod
    def _validate_score(value, maximum):
        if value == "":
            return True
        try:
            score = float(value)
            return 0 <= score <= maximum and len(value) <= 6
        except ValueError:
            return False

    def _calculate_row(self, row):
        midterm_text = row["midterm"].get().strip()
        final_text = row["final"].get().strip()

        if not midterm_text or not final_text:
            row["total"].set("-")
            row["grade"].set("-")
            row["grade_label"].configure(bg="#EEF2F7", fg=self.COLORS["muted"])
            self._update_summary()
            return

        total = float(midterm_text) + float(final_text)
        grade = calculate_grade(total)
        row["total"].set(f"{total:.2f}")
        row["grade"].set(grade)

        if grade == "F":
            row["grade_label"].configure(bg=self.COLORS["red_bg"], fg=self.COLORS["red"])
        elif grade.startswith("D"):
            row["grade_label"].configure(bg=self.COLORS["orange_bg"], fg=self.COLORS["orange"])
        else:
            row["grade_label"].configure(bg=self.COLORS["green_bg"], fg=self.COLORS["green"])

        self._update_summary()

    def _update_summary(self):
        completed_scores = []
        for row in self.student_rows:
            if row["total"].get() != "-":
                completed_scores.append(float(row["total"].get()))

        count = len(completed_scores)
        self.summary_vars["checked"].set(f"{count} / {STUDENT_COUNT}")
        if not completed_scores:
            for key in ("average", "highest", "lowest"):
                self.summary_vars[key].set("0.00")
            self.summary_vars["passed"].set("0")
            self.summary_vars["failed"].set("0")
            return

        self.summary_vars["average"].set(f"{sum(completed_scores) / count:.2f}")
        self.summary_vars["highest"].set(f"{max(completed_scores):.2f}")
        self.summary_vars["lowest"].set(f"{min(completed_scores):.2f}")
        self.summary_vars["passed"].set(str(sum(score >= 50 for score in completed_scores)))
        self.summary_vars["failed"].set(str(sum(score < 50 for score in completed_scores)))

    def calculate_all(self):
        incomplete = []
        for index, row in enumerate(self.student_rows, start=1):
            if not row["midterm"].get().strip() or not row["final"].get().strip():
                incomplete.append(str(index))
            self._calculate_row(row)

        if incomplete:
            messagebox.showwarning(
                "ข้อมูลยังไม่ครบ",
                "กรุณากรอกคะแนน Midterm และ Final ให้ครบ\n"
                f"แถวที่ยังไม่ครบ: {', '.join(incomplete)}",
            )
        else:
            messagebox.showinfo("คำนวณสำเร็จ", "คำนวณคะแนนและตัดเกรดครบทั้ง 20 คนแล้ว")

    def clear_scores(self):
        if not messagebox.askyesno("ยืนยันการล้างคะแนน", "ต้องการล้างคะแนน Midterm และ Final ทั้งหมดหรือไม่?"):
            return
        for row in self.student_rows:
            row["midterm"].set("")
            row["final"].set("")

    def export_csv(self):
        if not any(row["total"].get() != "-" for row in self.student_rows):
            messagebox.showwarning("ยังไม่มีผลคะแนน", "กรุณากรอกคะแนนอย่างน้อย 1 คนก่อนบันทึกไฟล์")
            return

        output_path = filedialog.asksaveasfilename(
            title="บันทึกผลคะแนน",
            defaultextension=".csv",
            initialfile="basic_computer_program_grades.csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not output_path:
            return

        try:
            with Path(output_path).open("w", newline="", encoding="utf-8-sig") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["ลำดับ", "รหัสนักศึกษา", "ชื่อ-นามสกุล", "Midterm (50)", "Final (50)", "รวม (100)", "เกรด"])
                for index, row in enumerate(self.student_rows, start=1):
                    writer.writerow(
                        [
                            index,
                            row["student_id"].get().strip(),
                            row["name"].get().strip(),
                            row["midterm"].get().strip(),
                            row["final"].get().strip(),
                            row["total"].get(),
                            row["grade"].get(),
                        ]
                    )
            messagebox.showinfo("บันทึกสำเร็จ", f"บันทึกไฟล์เรียบร้อยแล้ว\n{output_path}")
        except OSError as error:
            messagebox.showerror("บันทึกไม่สำเร็จ", f"ไม่สามารถบันทึกไฟล์ได้\n{error}")

    def _update_scroll_region(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _resize_canvas_window(self, event):
        self.canvas.itemconfigure(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def main():
    root = tk.Tk()
    GradeCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
