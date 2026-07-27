import tkinter as tk
import tkinter.simpledialog as simpledialog

from CSVReader import CSVReader


class QuestionFrame:
    sep_char = "_"

    def __init__(self, csv_file):
        self.count = -1
        self.questions = []
        self.answer_labels = []
        self.last_answer_index = None

        # Read the CSV file.
        csv_reader = CSVReader(csv_file)
        csv_reader.read_csv()
        self.questions = csv_reader.get_data()

        if not self.questions:
            raise ValueError("The CSV file does not contain any questions.")

        # Create the main window.
        self.root = tk.Tk()
        self.root.title("Question Frame")

        # Maximize the window.
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1200x800")

        self.root.minsize(800, 600)
        self.root.maxsize(1920, 1080)

        # ---------------------------------------------------------
        # Question label
        # ---------------------------------------------------------
        self.question_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 54),
            fg="blue",
            justify=tk.CENTER,
            wraplength=1000,
        )
        self.question_label.pack(
            fill=tk.X,
            padx=20,
            pady=10,
        )

        # ---------------------------------------------------------
        # Main frame
        # ---------------------------------------------------------
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(
            fill=tk.BOTH,
            expand=True,
        )

        # One row filling the available height.
        self.main_frame.grid_rowconfigure(0, weight=1)

        # 80% answers and 20% timer.
        self.main_frame.grid_columnconfigure(
            0,
            weight=4,
            uniform="main_columns",
        )
        self.main_frame.grid_columnconfigure(
            1,
            weight=1,
            uniform="main_columns",
        )

        # ---------------------------------------------------------
        # Answers frame: 80%
        # ---------------------------------------------------------
        self.answers_frame = tk.Frame(
            self.main_frame,
            bg=self.root.cget("bg"),
        )
        self.answers_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        max_answers = max(
            len(row) - 1
            for row in self.questions
        )

        for _ in range(max_answers):
            label = tk.Label(
                self.answers_frame,
                text="",
                font=("Arial", 42),
                fg="red",
                justify=tk.LEFT,
                anchor="w",
                wraplength=800,
            )
            label.pack(
                fill=tk.X,
                padx=20,
                pady=5,
            )
            self.answer_labels.append(label)

        # ---------------------------------------------------------
        # Timer frame: 20%
        # ---------------------------------------------------------
        self.timer_frame = tk.Frame(
            self.main_frame,
            bg="lightgray",
        )
        self.timer_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
        )

        # Timer variables.
        self.timer_running = False
        self.timer_paused = False
        self.default_timer_value = 60
        self.remaining_time = self.default_timer_value
        self.timer_after_id = None

        # Timer display.
        self.timer_label = tk.Label(
            self.timer_frame,
            text=str(self.default_timer_value),
            font=("Arial", 72),
            fg="green",
            bg="lightgray",
        )
        self.timer_label.pack(
            pady=(30, 20),
        )

        self.set_button = tk.Button(
            self.timer_frame,
            text="Ayarla",
            font=("Arial", 18),
            command=self.set_timer,
        )
        self.set_button.pack(
            fill=tk.X,
            padx=30,
            pady=10,
        )

        self.start_button = tk.Button(
            self.timer_frame,
            text="Başla",
            font=("Arial", 18),
            command=self.start_timer,
        )
        self.start_button.pack(
            fill=tk.X,
            padx=30,
            pady=5,
        )

        self.pause_button = tk.Button(
            self.timer_frame,
            text="Durdur",
            font=("Arial", 18),
            command=self.pause_timer,
        )
        self.pause_button.pack(
            fill=tk.X,
            padx=30,
            pady=5,
        )

        self.reset_button = tk.Button(
            self.timer_frame,
            text="Sıfırla",
            font=("Arial", 18),
            command=self.reset_timer,
        )
        self.reset_button.pack(
            fill=tk.X,
            padx=30,
            pady=5,
        )

        # ---------------------------------------------------------
        # Keyboard bindings
        # ---------------------------------------------------------
        self.root.bind(
            "<Right>",
            lambda event: self.bring_next_question(),
        )
        self.root.bind(
            "<Left>",
            lambda event: self.bring_previous_question(),
        )
        self.root.bind(
            "<Key>",
            self.key_pressed,
        )
        self.root.bind(
            "<Escape>",
            lambda event: self.root.destroy(),
        )

        self.root.bind(
            "a",
            lambda event: self.set_timer(),
        )
        self.root.bind(
            "b",
            lambda event: self.start_timer(),
        )
        self.root.bind(
            "d",
            lambda event: self.pause_timer(),
        )
        self.root.bind(
            "s",
            lambda event: self.reset_timer(),
        )

        # Update wrapping when the window or answer frame changes size.
        self.root.bind(
            "<Configure>",
            self.update_wraplength,
        )

    def run(self):
        self.bring_next_question()
        self.root.mainloop()

    def layout_questions_and_answers(self):
        current_row = self.questions[self.count]

        question = current_row[0]
        answers = current_row[1:]

        self.question_label.config(text=question)

        for index, answer in enumerate(answers):
            masked_answer = self.mask_answer(answer)

            self.answer_labels[index].config(
                text=f"{index + 1}. {masked_answer.upper()}"
            )

        # Clear labels that are not needed for this question.
        for index in range(
            len(answers),
            len(self.answer_labels),
        ):
            self.answer_labels[index].config(text="")

        self.last_answer_index = None

    def mask_answer(self, answer):
        masked_words = []

        for word in answer.split():
            if not word:
                continue

            masked_word = (
                word[0]
                + self.sep_char * (len(word) - 1)
            )
            masked_words.append(masked_word)

        return " ".join(masked_words)

    def bring_next_question(self):
        if self.count < len(self.questions) - 1:
            self.count += 1
            self.layout_questions_and_answers()

    def bring_previous_question(self):
        if self.count > 0:
            self.count -= 1
            self.layout_questions_and_answers()

    def show_answer(self, answer_index):
        if self.count < 0:
            return

        number_of_answers = (
            len(self.questions[self.count]) - 1
        )

        if not 0 <= answer_index < number_of_answers:
            return

        answer = self.questions[self.count][answer_index + 1]

        self.answer_labels[answer_index].config(
            text=f"{answer_index + 1}. {answer.upper()}"
        )

        self.last_answer_index = answer_index

    def undo(self):
        if self.last_answer_index is None:
            return

        answer = self.questions[self.count][
            self.last_answer_index + 1
        ]

        masked_answer = self.mask_answer(answer)

        self.answer_labels[
            self.last_answer_index
        ].config(
            text=(
                f"{self.last_answer_index + 1}. "
                f"{masked_answer.upper()}"
            )
        )

        self.last_answer_index = None

    def key_pressed(self, event):
        if event.char.isdigit():
            answer_index = int(event.char) - 1
            self.show_answer(answer_index)

        elif event.char.lower() == "q":
            self.undo()

    def update_wraplength(self, event=None):
        root_width = self.root.winfo_width()
        answers_width = self.answers_frame.winfo_width()

        self.question_label.config(
            wraplength=max(root_width - 40, 100)
        )

        for label in self.answer_labels:
            label.config(
                wraplength=max(answers_width - 40, 100)
            )

    # ---------------------------------------------------------
    # Timer methods
    # ---------------------------------------------------------
    def start_timer(self):
        if self.timer_running and not self.timer_paused:
            return

        self.timer_running = True
        self.timer_paused = False
        self.pause_button.config(text="Durdur")

        self.schedule_timer_update()

    def pause_timer(self):
        if not self.timer_running:
            return

        self.timer_paused = not self.timer_paused

        if self.timer_paused:
            self.pause_button.config(text="Devam Et")
            self.cancel_timer_update()
        else:
            self.pause_button.config(text="Durdur")
            self.schedule_timer_update()

    def reset_timer(self):
        self.cancel_timer_update()

        self.timer_running = False
        self.timer_paused = False
        self.remaining_time = self.default_timer_value

        self.timer_label.config(
            text=str(self.remaining_time)
        )
        self.pause_button.config(text="Durdur")

    def update_timer(self):
        self.timer_after_id = None

        if not self.timer_running or self.timer_paused:
            return

        self.timer_label.config(
            text=str(self.remaining_time)
        )

        if self.remaining_time > 0:
            self.remaining_time -= 1
            self.schedule_timer_update()
        else:
            self.timer_running = False

    def schedule_timer_update(self):
        self.cancel_timer_update()

        self.timer_after_id = self.root.after(
            1000,
            self.update_timer,
        )

    def cancel_timer_update(self):
        if self.timer_after_id is not None:
            self.root.after_cancel(self.timer_after_id)
            self.timer_after_id = None

    def set_timer(self):
        new_time = simpledialog.askinteger(
            "Zaman Ayarla",
            "Lütfen süreyi saniye cinsinden girin:",
            parent=self.root,
            minvalue=1,
            maxvalue=3600,
        )

        if new_time is None:
            return

        self.cancel_timer_update()

        self.default_timer_value = new_time
        self.remaining_time = new_time
        self.timer_running = False
        self.timer_paused = False

        self.timer_label.config(
            text=str(self.remaining_time)
        )
        self.pause_button.config(text="Durdur")