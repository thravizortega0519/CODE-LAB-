from tkinter import *
from tkinter import ttk, messagebox
import os
import re

# ---------------- Window ----------------
root = Tk()
root.title("Student Manager")
root.geometry("940x560")
root.resizable(0, 0)
root['bg'] = '#FFFFFF'

FONT = 'Segoe UI'


# ---------------- Find and load the file ----------------
FILE_NAME = "RAK.txt"        # <-- the name of your marks file


def findFile(name):
    """Look in a 'resources' folder or next to this .py file (ignores capital letters)."""
    folder = os.path.dirname(os.path.abspath(__file__))
    for base in (folder, os.getcwd()):
        for sub in (os.path.join(base, "resources"), base):
            if os.path.isdir(sub):
                for f in os.listdir(sub):
                    if f.lower() in (name.lower(), name.lower() + ".txt"):
                        return os.path.join(sub, f)
    return None


FILE_PATH = findFile(FILE_NAME)
if FILE_PATH is None:
    messagebox.showerror("Error", f"{FILE_NAME} was not found.\n\nPut it in the same folder as this "
                                  f"program (or in a 'resources' folder).\n\nLooking in:\n"
                                  f"{os.path.dirname(os.path.abspath(__file__))}")
    root.destroy()
    raise SystemExit

students = []          # each student is a dictionary


def loadStudents():
    students.clear()
    skipped = []
    with open(FILE_PATH, encoding="utf-8-sig") as file_handler:
        lines = file_handler.readlines()
    for number in range(len(lines)):
        line = lines[number].strip()
        if line == "":
            continue
        data = [d.strip() for d in re.split(r"[,;\t\uFF0C]", line)]   # also copes with ; tabs and fancy commas
        if len(data) == 1 and data[0].isdigit():       # the first line (number of students)
            continue
        if number == 0 and not data[0].isdigit():      # a heading line such as "Code,Name,..."
            continue
        try:
            students.append({
                "code": int(data[0]),
                "name": data[1],
                "marks": [int(data[2]), int(data[3]), int(data[4])],
                "exam": int(data[5])
            })
        except (ValueError, IndexError):
            skipped.append(f"Line {number + 1}:  {line[:45]}")   # remember the bad line
    if skipped:
        messagebox.showwarning("Some lines were skipped",
                               "These lines could not be read:\n\n" + "\n".join(skipped[:10])
                               + "\n\nEach line must look like:\n8439,Jake Hobbs,10,11,10,43")


def saveStudents():
    with open(FILE_PATH, "w") as file_handler:
        file_handler.write(str(len(students)) + "\n")
        for s in students:
            m = s["marks"]
            file_handler.write(f'{s["code"]},{s["name"]},{m[0]},{m[1]},{m[2]},{s["exam"]}\n')


loadStudents()
if len(students) == 0:
    messagebox.showerror("Error", f"No student records could be read from {os.path.basename(FILE_PATH)}.\n\n"
                                  "Each line should look like:\n8439,Jake Hobbs,10,11,10,43")
    root.destroy()
    raise SystemExit


# ---------------- Calculations ----------------
def coursework(s):
    return sum(s["marks"])


def total(s):
    return coursework(s) + s["exam"]


def percent(s):
    return total(s) / 160 * 100          # potential total is 160 marks


def grade(p):
    if p >= 70:
        return "A"
    elif p >= 60:
        return "B"
    elif p >= 50:
        return "C"
    elif p >= 40:
        return "D"
    else:
        return "F"


# ---------------- Show records in the table ----------------
def showRecords(records, title):
    table.delete(*table.get_children())
    for s in records:
        p = percent(s)
        g = grade(p)
        table.insert("", END, values=(s["name"], s["code"], f"{coursework(s)} / 60",
                                      f'{s["exam"]} / 100', f"{p:.1f}%", g), tags=(g,))
    titleLabel.config(text=title)
    updateSummary()


def updateSummary():
    n = len(students)
    average = sum(percent(s) for s in students) / n if n > 0 else 0
    summaryLabel.config(text=f"Students in class: {n}        Average mark: {average:.1f}%")


# ---------------- Menu functions ----------------
def viewAll():
    showRecords(students, "All student records")


def findStudents(text):
    text = text.strip()
    if text == "":
        return []
    return [s for s in students if text == str(s["code"]) or text.lower() in s["name"].lower()]


def pickOne():
    """Return the one student typed in the search box (by name or number)."""
    text = searchEntry.get()
    if text.strip() == "":
        messagebox.showwarning("Search", "Type a student name or number in the box first.")
        return None
    matches = findStudents(text)
    if len(matches) == 0:
        messagebox.showinfo("Search", "No student found.")
        return None
    if len(matches) > 1:
        showRecords(matches, "Several students match - type more of the name or the number")
        return None
    return matches[0]


def viewOne():
    text = searchEntry.get()
    if text.strip() == "":
        messagebox.showwarning("Search", "Type a student name or number in the box first.")
        return
    matches = findStudents(text)
    if len(matches) == 0:
        messagebox.showinfo("Search", "No student found.")
    else:
        showRecords(matches, "Individual student record")


def showHighest():
    if len(students) == 0:
        messagebox.showinfo("No records", "There are no student records.")
        return
    best = max(total(s) for s in students)
    showRecords([s for s in students if total(s) == best], "Student with the highest total score")


def showLowest():
    if len(students) == 0:
        messagebox.showinfo("No records", "There are no student records.")
        return
    worst = min(total(s) for s in students)
    showRecords([s for s in students if total(s) == worst], "Student with the lowest total score")


def sortRecords():
    ascending = messagebox.askyesno("Sort student records",
                                    "Sort by overall percentage\n\nYes = Ascending (low to high)\nNo = Descending (high to low)")
    ordered = sorted(students, key=percent, reverse=not ascending)
    showRecords(ordered, "Sorted records - " + ("ascending" if ascending else "descending"))


def deleteStudent():
    s = pickOne()
    if s is None:
        return
    if messagebox.askyesno("Delete", f'Delete the record for {s["name"]} ({s["code"]})?'):
        students.remove(s)
        saveStudents()
        viewAll()
        messagebox.showinfo("Deleted", "Student record deleted.")


# ---------------- Add / Update form ----------------
def openForm(student=None):
    form = Toplevel(root)
    form.title("Update student" if student else "Add student")
    form.geometry("340x360")
    form.resizable(0, 0)
    form['bg'] = '#FFFFFF'
    form.grab_set()

    Label(form, text="Update student record" if student else "Add a new student",
          font=(FONT, 14, 'bold'), bg='#FFFFFF').place(x=25, y=15)

    labels = ["Student number (1000-9999)", "Student name", "Coursework mark 1 (/20)",
              "Coursework mark 2 (/20)", "Coursework mark 3 (/20)", "Exam mark (/100)"]
    entries = []
    for i in range(len(labels)):
        Label(form, text=labels[i], font=(FONT, 9), bg='#FFFFFF', fg='#555555').place(x=25, y=60 + i * 42)
        e = Entry(form, font=(FONT, 11), width=26, relief=SOLID, bd=1)
        e.place(x=25, y=80 + i * 42)
        entries.append(e)

    if student:                                     # fill the form with the current values
        values = [student["code"], student["name"]] + student["marks"] + [student["exam"]]
        for i in range(len(values)):
            entries[i].insert(0, values[i])
        entries[0].config(state='readonly')         # the student number cannot be changed

    def save():
        try:
            code = int(entries[0].get())
            marks = [int(entries[2].get()), int(entries[3].get()), int(entries[4].get())]
            exam = int(entries[5].get())
        except ValueError:
            messagebox.showerror("Error", "Numbers and marks must be whole numbers.", parent=form)
            return
        name = entries[1].get().strip()

        if code < 1000 or code > 9999:
            messagebox.showerror("Error", "Student number must be between 1000 and 9999.", parent=form)
        elif name == "" or "," in name:
            messagebox.showerror("Error", "Enter a name (without commas).", parent=form)
        elif any(m < 0 or m > 20 for m in marks):
            messagebox.showerror("Error", "Coursework marks must be between 0 and 20.", parent=form)
        elif exam < 0 or exam > 100:
            messagebox.showerror("Error", "Exam mark must be between 0 and 100.", parent=form)
        elif student is None and any(s["code"] == code for s in students):
            messagebox.showerror("Error", "That student number already exists.", parent=form)
        else:
            if student:
                student["name"], student["marks"], student["exam"] = name, marks, exam
            else:
                students.append({"code": code, "name": name, "marks": marks, "exam": exam})
            saveStudents()
            form.destroy()
            viewAll()
            messagebox.showinfo("Saved", "Student record saved.")

    Button(form, text="Save", command=save, font=(FONT, 10, 'bold'), bg='#2563EB', fg='#FFFFFF',
           relief=FLAT, width=12, pady=4).place(x=25, y=318)
    Button(form, text="Cancel", command=form.destroy, font=(FONT, 10), bg='#FFFFFF', fg='#000000',
           relief=SOLID, bd=1, width=10, pady=3).place(x=150, y=318)


def updateStudent():
    s = pickOne()
    if s is not None:
        openForm(s)


# ---------------- LEFT PANEL: menu ----------------
leftFrame = Frame(root, bg='#FFFFFF')
leftFrame.place(x=0, y=0, width=270, height=560)
Frame(root, bg='#E5E7EB', width=1, height=560).place(x=270, y=0)      # thin divider line

Label(leftFrame, text="Student Manager", font=(FONT, 18, 'bold'), bg='#FFFFFF').pack(anchor=W, padx=25, pady=(22, 0))
Label(leftFrame, text="Menu", font=(FONT, 10), bg='#FFFFFF', fg='#888888').pack(anchor=W, padx=25, pady=(0, 12))

Label(leftFrame, text="Search by student name or number", font=(FONT, 9), bg='#FFFFFF',
      fg='#555555').pack(anchor=W, padx=25)
searchEntry = Entry(leftFrame, font=(FONT, 11), relief=SOLID, bd=1)
searchEntry.pack(fill=X, padx=25, pady=(3, 14), ipady=3)
searchEntry.bind("<Return>", lambda event: viewOne())


def onEnter(event):
    event.widget.config(bg='#F3F4F6')


def onLeave(event):
    event.widget.config(bg='#FFFFFF')


def menuButton(text, command):
    b = Button(leftFrame, text=text, command=command, font=(FONT, 10), bg='#FFFFFF', fg='#111111',
               activebackground='#E5E7EB', relief=FLAT, bd=0, anchor=W, padx=12, pady=7,
               highlightthickness=1, highlightbackground='#D1D5DB', cursor="hand2")
    b.pack(fill=X, padx=25, pady=3)
    b.bind("<Enter>", onEnter)
    b.bind("<Leave>", onLeave)


menuButton("1   View all student records", viewAll)
menuButton("2   View individual student record", viewOne)
menuButton("3   Show highest total score", showHighest)
menuButton("4   Show lowest total score", showLowest)
menuButton("5   Sort student records", sortRecords)
menuButton("6   Add a student record", openForm)
menuButton("7   Delete a student record", deleteStudent)
menuButton("8   Update a student record", updateStudent)

# ---------------- RIGHT PANEL: table ----------------
rightFrame = Frame(root, bg='#FFFFFF')
rightFrame.place(x=271, y=0, width=669, height=560)

titleLabel = Label(rightFrame, text="", font=(FONT, 14, 'bold'), bg='#FFFFFF', fg='#111111')
titleLabel.pack(anchor=W, padx=25, pady=(25, 10))

style = ttk.Style()
style.theme_use('clam')
style.configure("Treeview", background='#FFFFFF', fieldbackground='#FFFFFF', foreground='#111111',
                rowheight=30, font=(FONT, 10), borderwidth=0)
style.configure("Treeview.Heading", background='#F3F4F6', foreground='#374151',
                font=(FONT, 10, 'bold'), relief=FLAT, padding=6)
style.map("Treeview", background=[('selected', '#DBEAFE')], foreground=[('selected', '#111111')])

tableFrame = Frame(rightFrame, bg='#FFFFFF')
tableFrame.pack(fill=BOTH, expand=YES, padx=(25, 15))

columns = ("Name", "Number", "Coursework", "Exam", "Percentage", "Grade")
table = ttk.Treeview(tableFrame, columns=columns, show="headings")
widths = (150, 70, 95, 80, 90, 55)
for i in range(len(columns)):
    table.heading(columns[i], text=columns[i])
    table.column(columns[i], width=widths[i], anchor=W if i == 0 else CENTER)
table.tag_configure("A", foreground='#15803D')
table.tag_configure("F", foreground='#B91C1C')

scroll = Scrollbar(tableFrame, orient=VERTICAL, command=table.yview)
table.config(yscrollcommand=scroll.set)
table.pack(side=LEFT, fill=BOTH, expand=YES)
scroll.pack(side=RIGHT, fill=Y)

Frame(rightFrame, bg='#E5E7EB', height=1).pack(fill=X, padx=25, pady=(12, 0))
summaryLabel = Label(rightFrame, text="", font=(FONT, 11, 'bold'), bg='#FFFFFF', fg='#111111')
summaryLabel.pack(anchor=W, padx=25, pady=12)

viewAll()                  # show every student when the app opens
root.mainloop()