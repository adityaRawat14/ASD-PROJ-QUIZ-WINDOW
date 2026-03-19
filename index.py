import tkinter as tk
from tkinter import ttk, messagebox
import json, random, os

class Question:
    def __init__(self, text, options, correct):
        self.text = text
        self.options = options
        self.correct = correct
        self.user_answer = None


class QuestionBank:
    def __init__(self):
        self.files = {
            "Maths": "maths.json",
            "Physics": "physics.json",
            "Chemistry": "chemistry.json",
            "Biology": "biology.json",
            "History": "history.json"
        }

    def load(self, subject):
        with open(self.files[subject], "r", encoding="utf-8") as f:
            raw = json.load(f)

        return [Question(q[0], q[1], q[2]) for q in raw]

    def get_random(self, subject, count):
        questions = self.load(subject)
        return random.sample(questions, min(count, len(questions)))


class Quiz:
    def __init__(self, questions):
        self.questions = questions
        self.index = 0

    def current(self):
        return self.questions[self.index]

    def next(self):
        if self.index < len(self.questions) - 1:
            self.index += 1

    def prev(self):
        if self.index > 0:
            self.index -= 1

    def score(self):
        return sum(1 for q in self.questions if q.user_answer == q.correct)

    def stats(self):
        attempted = sum(1 for q in self.questions if q.user_answer is not None)
        return attempted, len(self.questions) - attempted


class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Quiz App")
        self.root.geometry("700x500")
        self.root.configure(bg="#1e1e2f")

        self.bank = QuestionBank()
        self.selected_subjects = []
        self.entries = {}

        self.show_subject_selection()

    # -------- Step 1 --------
    def show_subject_selection(self):
        self.clear()

        tk.Label(self.root, text="Select Subjects For The Quiz",
                 font=("Segoe UI", 18, "bold"),
                 bg="#1e1e2f", fg="white").pack(pady=20)

        self.vars = {}
        for sub in self.bank.files.keys():
            var = tk.BooleanVar()
            tk.Checkbutton(self.root, text=sub, variable=var,
                           font=("Segoe UI", 12),
                           bg="#1e1e2f", fg="white",
                           selectcolor="#2c2c3e").pack(anchor="w", padx=250)
            self.vars[sub] = var

        ttk.Button(self.root, text="Next", command=self.ask_counts).pack(pady=20)

    def ask_counts(self):
        self.selected_subjects = [s for s, v in self.vars.items() if v.get()]

        if not self.selected_subjects:
            messagebox.showerror("Error", "Select at least one subject")
            return

        self.clear()

        tk.Label(self.root, text="Questions per Subject",
                 font=("Segoe UI", 18, "bold"),
                 bg="#1e1e2f", fg="white").pack(pady=20)

        self.entries = {}

        for sub in self.selected_subjects:
            frame = tk.Frame(self.root, bg="#1e1e2f")
            frame.pack(pady=5)

            tk.Label(frame, text=sub, width=12,
                     bg="#1e1e2f", fg="white").pack(side=tk.LEFT)

            entry = tk.Entry(frame, width=5)
            entry.pack(side=tk.LEFT)

            self.entries[sub] = entry

        ttk.Button(self.root, text="Start Quiz", command=self.start_quiz).pack(pady=20)


    def start_quiz(self):
        questions = []

        for sub, entry in self.entries.items():
            if entry.get().isdigit():
                count = int(entry.get())
                questions += self.bank.get_random(sub, count)

        if not questions:
            messagebox.showerror("Error", "Enter valid counts")
            return

        random.shuffle(questions)
        self.quiz = Quiz(questions)
        self.show_quiz()

    def show_quiz(self):
        self.clear()

        self.var = tk.IntVar()

        self.q_label = tk.Label(self.root, wraplength=600,
                                font=("Segoe UI", 14, "bold"),
                                bg="#1e1e2f", fg="white")
        self.q_label.pack(pady=20)

        self.opts = []
        for i in range(4):
            rb = tk.Radiobutton(self.root, variable=self.var, value=i,
                                font=("Segoe UI", 11),
                                bg="#1e1e2f", fg="white",
                                selectcolor="#2c2c3e")
            rb.pack(anchor="w", padx=150)
            self.opts.append(rb)

        self.status = tk.Label(self.root, fg="cyan", bg="#1e1e2f")
        self.status.pack(pady=10)

     
        self.map_frame = tk.Frame(self.root, bg="#1e1e2f")
        self.map_frame.pack(pady=10)

        self.map_buttons = []
        for i in range(len(self.quiz.questions)):
            btn = tk.Button(self.map_frame, text=str(i+1), width=3,
                            command=lambda i=i: self.jump(i))
            btn.grid(row=i//10, column=i%10, padx=2, pady=2)
            self.map_buttons.append(btn)

       
        frame = tk.Frame(self.root, bg="#1e1e2f")
        frame.pack(pady=10)

        ttk.Button(frame, text="Prev", command=self.prev_q).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Next", command=self.next_q).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Submit", command=self.submit).pack(side=tk.LEFT, padx=5)

        self.load()

    def load(self):
        q = self.quiz.current()
        self.q_label.config(text=f"Q{self.quiz.index+1}: {q.text}")

        for i, opt in enumerate(q.options):
            self.opts[i].config(text=opt)

        self.var.set(q.user_answer if q.user_answer is not None else -1)

        self.update_map()

        a, u = self.quiz.stats()
        self.status.config(text=f"Attempted: {a} | Unanswered: {u}")

    def save(self):
        if self.var.get() != -1:
            self.quiz.current().user_answer = self.var.get()

    def next_q(self):
        self.save()
        self.quiz.next()
        self.load()

    def prev_q(self):
        self.save()
        self.quiz.prev()
        self.load()

    def jump(self, index):
        self.save()
        self.quiz.index = index
        self.load()

    def update_map(self):
        for i, q in enumerate(self.quiz.questions):
            if q.user_answer is None:
                self.map_buttons[i].config(bg="red")
            else:
                self.map_buttons[i].config(bg="green")

    def submit(self):
        self.save()
        score = self.quiz.score()
        total = len(self.quiz.questions)

        messagebox.showinfo("Result", f"Score: {score}/{total}")
        self.show_subject_selection()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()


# -------------------- Run --------------------
root = tk.Tk()
app = QuizApp(root)
root.mainloop()