import random
import tkinter as tk
from tkinter import messagebox

# ---------- Soft sage + cream theme ----------
BG = "#FAF7F2"          # warm cream background
CARD = "#FFFFFF"
INK = "#2F3E36"         # main text
MUTED = "#8A978F"       # small / secondary text
SAGE = "#6F9C84"
SAGE_DARK = "#4F7B63"
SAGE_LIGHT = "#E3EDE6"
PEACH = "#F2B49B"
SAND = "#E6E0D4"
CORAL = "#E08E7D"
FONT = "Helvetica"

TOTAL_QUESTIONS = 10
LEVELS = {1: ("Easy", 1, 9),
          2: ("Moderate", 10, 99),
          3: ("Advanced", 1000, 9999)}

PRAISE = ["Spot on", "Nice one", "Perfect", "Great work", "Exactly right"]
RANK_MESSAGES = {"A+": "Outstanding work!", "A": "Brilliant!", "B": "Really good!",
                 "C": "Solid effort!", "D": "Keep practising!", "F": "Every expert starts here."}


# ---------- Logic ----------
def randomInt(level):
    """Random integer sized by difficulty level."""
    _, low, high = LEVELS[level]
    return random.randint(low, high)


def decideOperation():
    """Randomly return '+' or '-'."""
    return random.choice(["+", "-"])


def isCorrect(user_answer, correct_answer, feedback_label):
    """Check the answer, show a message, return True/False."""
    if user_answer == correct_answer:
        feedback_label.config(text=random.choice(PRAISE), fg=SAGE_DARK)
        return True
    feedback_label.config(text="Not quite", fg=CORAL)
    return False


def rankFor(score):
    for limit, rank in ((91, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")):
        if score >= limit:
            return rank
    return "F"


# ---------- GUI ----------
class MathsQuiz:
    def __init__(self, root):
        self.root = root
        root.title("THRAVIZ MATH QUIZ")
        root.geometry("420x520")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.level = 1
        self.score = 0
        self.question_no = 0
        self.attempt = 1
        self.answer = 0
        self.locked = False
        self.streak = 0
        self.results = []          # 'first', 'second' or 'miss' for every finished question

        self.box = tk.Frame(root, bg=BG)
        self.box.pack(expand=True)
        self.displayMenu()

    # ----- small helpers -----
    def clear(self):
        for w in self.box.winfo_children():
            w.destroy()

    def label(self, text, size=12, color=INK, bold=False, **kw):
        font = (FONT, size, "bold" if bold else "normal")
        kw.setdefault("bg", BG)
        return tk.Label(self.box, text=text, font=font, fg=color, **kw)

    def button(self, text, command, primary=True, width=24):
        base, hover = (SAGE, SAGE_DARK) if primary else (CARD, SAGE_LIGHT)
        b = tk.Button(self.box, text=text, command=command, width=width,
                      font=(FONT, 11, "bold"), bg=base, fg=CARD if primary else INK,
                      activebackground=hover, activeforeground=CARD if primary else INK,
                      relief="flat", bd=0, cursor="hand2", pady=9,
                      highlightthickness=1, highlightbackground=SAGE if primary else SAND)
        b.bind("<Enter>", lambda e: b.config(bg=hover))
        b.bind("<Leave>", lambda e: b.config(bg=base))
        return b

    def accent_line(self):
        tk.Frame(self.box, bg=PEACH, height=3, width=40).pack(pady=12)

    # ----- menu -----
    def displayMenu(self):
        self.clear()
        self.label("T  H  R  A  V  I  Z", 10, SAGE, True).pack(pady=(0, 4))
        self.label("Math Quiz", 32, INK, True).pack()
        self.accent_line()
        self.label("Pick a level to begin", 11, MUTED).pack(pady=(0, 14))
        for n, (name, low, high) in LEVELS.items():
            text = f"{name}\nnumbers {low} - {high}"
            self.button(text, lambda n=n: self.startQuiz(n), primary=(n == 1)).pack(pady=5)

    # ----- quiz screen -----
    def startQuiz(self, level):
        self.level = level
        self.score = 0
        self.question_no = 0
        self.streak = 0
        self.results = []

        self.clear()
        self.header = self.label("", 10, MUTED)
        self.header.pack()
        self.dots = tk.Canvas(self.box, width=290, height=22, bg=BG, highlightthickness=0)
        self.dots.pack(pady=(8, 0))
        self.accent_line()
        self.problem_label = self.label("", 40, INK, True)
        self.problem_label.pack(pady=(6, 14))
        self.entry = tk.Entry(self.box, font=(FONT, 22), justify="center", width=9,
                              bg=CARD, fg=INK, insertbackground=SAGE, relief="flat",
                              highlightthickness=2, highlightbackground=SAND,
                              highlightcolor=SAGE)
        self.entry.pack(pady=6, ipady=4)
        self.entry.bind("<Return>", lambda e: self.submitAnswer())
        self.button("Submit", self.submitAnswer, width=16).pack(pady=14)
        self.feedback = self.label("", 12, MUTED, True)
        self.feedback.pack()
        back = self.label("< back to levels", 9, MUTED, cursor="hand2")
        back.pack(pady=(18, 0))
        back.bind("<Button-1>", lambda e: self.displayMenu())
        self.displayProblem()

    def drawDots(self):
        """Ten little dots show how the round is going."""
        self.dots.delete("all")
        colours = {"first": SAGE, "second": PEACH, "miss": CORAL}
        for i in range(TOTAL_QUESTIONS):
            x = 10 + i * 30
            if i < len(self.results):
                self.dots.create_oval(x - 7, 4, x + 7, 18, fill=colours[self.results[i]], outline="")
            elif i == len(self.results):
                self.dots.create_oval(x - 7, 4, x + 7, 18, fill=BG, outline=SAGE, width=2)
            else:
                self.dots.create_oval(x - 6, 5, x + 6, 17, fill=SAND, outline="")

    def displayProblem(self):
        """Generate a problem, show it, and wait for an answer."""
        self.question_no += 1
        self.attempt = 1
        self.locked = False

        a, b = randomInt(self.level), randomInt(self.level)
        op = decideOperation()
        self.answer = a + b if op == "+" else a - b

        symbol = "+" if op == "+" else "\u2212"          # nicer looking minus sign
        self.problem_label.config(text=f"{a} {symbol} {b} =")
        self.feedback.config(text="")
        self.entry.delete(0, tk.END)
        self.entry.focus_set()
        self.updateHeader()
        self.drawDots()

    def updateHeader(self):
        self.header.config(
            text=f"Question {self.question_no} of {TOTAL_QUESTIONS}      Score {self.score}")

    def submitAnswer(self):
        if self.locked:
            return
        try:
            user_answer = int(self.entry.get().strip())
        except ValueError:
            self.feedback.config(text="Enter a whole number", fg=CORAL)
            return

        if isCorrect(user_answer, self.answer, self.feedback):
            if self.attempt == 1:
                self.score += 10
                self.streak += 1
                self.results.append("first")
                if self.streak >= 3:
                    self.feedback.config(text=f"{self.feedback.cget('text')}  -  {self.streak} in a row")
            else:
                self.score += 5
                self.streak = 0
                self.results.append("second")
            self.pause()
        elif self.attempt == 1:
            self.attempt = 2
            self.streak = 0
            self.feedback.config(text="Not quite - try once more", fg=CORAL)
            self.entry.delete(0, tk.END)
        else:
            self.feedback.config(text=f"The answer was {self.answer}", fg=CORAL)
            self.results.append("miss")
            self.pause()

    def pause(self):
        """Let the feedback be read, then move on."""
        self.locked = True
        self.updateHeader()
        self.drawDots()
        self.root.after(900, self.advance)

    def advance(self):
        if self.question_no >= TOTAL_QUESTIONS:
            self.displayResults()
        else:
            self.displayProblem()

    # ----- results -----
    def displayResults(self):
        """Final score out of 100, rank, breakdown and replay option."""
        rank = rankFor(self.score)
        self.clear()
        self.label("Your final score", 11, MUTED).pack()
        self.accent_line()
        self.label(f"{self.score} / 100", 40, SAGE_DARK, True).pack()
        self.label(rank, 22, INK, True, bg=PEACH, padx=22, pady=3).pack(pady=(12, 8))
        self.label(RANK_MESSAGES[rank], 12, MUTED).pack()

        first = self.results.count("first")
        second = self.results.count("second")
        miss = self.results.count("miss")
        self.label(f"Right first time: {first}     Second try: {second}     Missed: {miss}",
                   9, MUTED).pack(pady=(14, 22))

        self.button("Play again", self.askReplay, width=18).pack(pady=4)
        self.button("Quit", self.root.destroy, primary=False, width=18).pack(pady=4)

    def askReplay(self):
        if messagebox.askyesno("Play again?", "Play another round?"):
            self.displayMenu()
        else:
            self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    MathsQuiz(window)
    window.mainloop()