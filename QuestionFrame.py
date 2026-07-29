import tkinter as tk
import tkinter.simpledialog as simpledialog
import pygame

from CSVReader import CSVReader


class QuestionFrame:
    sep_char = "_"

    def __init__(self, csv_file, timer_value=60):
        self.default_timer_value = timer_value  # Use the passed timer value
        self.remaining_time = self.default_timer_value
        self.count = -1
        self.questions = []
        self.answer_labels = []
        self.last_answer_index = None

        # Initialize pygame mixer
        pygame.mixer.init()

        # Load sound files
        self.correct_sound = pygame.mixer.Sound("dogru_ses.mp3")
        self.wrong_sound = pygame.mixer.Sound("yanlis_ses.mp3")

        # ---------------------------------------------------------
        # Read the CSV file
        # ---------------------------------------------------------
        csv_reader = CSVReader(csv_file)
        csv_reader.read_csv()
        self.questions = csv_reader.get_data()

        if not self.questions:
            raise ValueError(
                "The CSV file does not contain any questions."
            )

        # ---------------------------------------------------------
        # Main window
        # ---------------------------------------------------------
        self.root = tk.Tk()
        self.root.title("SORULAR")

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

        # Set the initial text for the question label
        self.question_label.config(text="CEVAP VER BORNOVA")

        # ---------------------------------------------------------
        # Main content frame
        # ---------------------------------------------------------
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(
            fill=tk.BOTH,
            expand=True,
        )

        self.main_frame.grid_rowconfigure(
            0,
            weight=1,
        )

        # 80% answers
        self.main_frame.grid_columnconfigure(
            0,
            weight=4,
            uniform="main_columns",
        )

        # 20% timer
        self.main_frame.grid_columnconfigure(
            1,
            weight=1,
            uniform="main_columns",
        )

        # ---------------------------------------------------------
        # Answers frame — 80%
        # ---------------------------------------------------------
        self.answers_frame = tk.Frame(
            self.main_frame,
        )
        self.answers_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        # Ensure all answer labels are empty
        for number_label, answer_label in self.answer_labels:
            number_label.config(text="")
            answer_label.config(text="")

        max_answers = max(
            len(row) - 1
            for row in self.questions
        )

        # Each answer consists of:
        # 1. A black number label
        # 2. A red answer label
        for _ in range(max_answers):
            answer_row = tk.Frame(
                self.answers_frame,
            )
            answer_row.pack(
                fill=tk.X,
                padx=20,
                pady=5,
            )

            number_label = tk.Label(
                answer_row,
                text="",
                font=("Arial", 42),
                fg="black",
                anchor="n",
                justify=tk.RIGHT,
            )
            number_label.pack(
                side=tk.LEFT,
                anchor="n",
            )

            answer_label = tk.Label(
                answer_row,
                text="",
                font=("Arial", 42),
                fg="red",
                justify=tk.LEFT,
                anchor="w",
                wraplength=800,
            )
            answer_label.pack(
                side=tk.LEFT,
                fill=tk.X,
                expand=True,
                anchor="w",
            )

            self.answer_labels.append(
                (number_label, answer_label)
            )

        # ---------------------------------------------------------
        # Timer frame — 20%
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

        # Timer variables
        self.timer_running = False
        self.timer_paused = False
        self.remaining_time = self.default_timer_value
        self.timer_after_id = None

        # Timer label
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

        # Set timer button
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

        # Start timer button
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

        # Pause timer button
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

        # Reset timer button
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
        self.root.bind("<Right>",lambda event: self.bring_next_question())
        self.root.bind("<Left>", lambda event: self.bring_previous_question())
        self.root.bind("<Key>", self.key_pressed)
        self.root.bind("<Escape>", lambda event: self.close_window())
        self.root.bind("<Return>", lambda event: self.bring_next_question())
        self.root.bind("<space>", lambda event: self.bring_next_question())
        self.root.bind("a", lambda event: self.set_timer())
        self.root.bind("b", lambda event: self.start_timer())
        self.root.bind("d", lambda event: self.pause_timer())
        self.root.bind("s", lambda event: self.reset_timer())

        # Update wrapping when window size changes
        self.root.bind("<Configure>", self.update_wraplength)

        # Handle normal window closing
        self.root.protocol("WM_DELETE_WINDOW", self.close_window)

    # -------------------------------------------------------------
    # Application methods
    # -------------------------------------------------------------
    def run(self):
        self.bring_next_question()
        self.root.mainloop()

    def close_window(self):
        self.cancel_timer_update()
        self.root.destroy()

    # -------------------------------------------------------------
    # Question and answer methods
    # -------------------------------------------------------------
    def layout_questions_and_answers(self):
        current_row = self.questions[self.count]

        question = current_row[0]
        answers = current_row[1:]

        self.question_label.config(
            text=question
        )

        for index, answer in enumerate(answers):
            masked_answer = self.mask_answer(answer)

            number_label, answer_label = (
                self.answer_labels[index]
            )

            # Enumeration number is black
            number_label.config(
                text=f"{index + 1}. "
            )

            # Answer text is red
            answer_label.config(
                text=masked_answer.upper()
            )

        # Clear unused answer rows
        for index in range(
            len(answers),
            len(self.answer_labels),
        ):
            number_label, answer_label = (
                self.answer_labels[index]
            )

            number_label.config(text="")
            answer_label.config(text="")

        self.last_answer_index = None

    def mask_answer(self, answer):
        masked_words = []

        for word in answer.split():
            if len(word) == 1:
                masked_word = word
            else:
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

        answer = self.questions[self.count][
            answer_index + 1
        ]

        _, answer_label = self.answer_labels[
            answer_index
        ]

        answer_label.config(
            text=answer.upper()
        )

        self.last_answer_index = answer_index

    def undo(self):
        if self.last_answer_index is None:
            return

        answer = self.questions[self.count][
            self.last_answer_index + 1
        ]

        masked_answer = self.mask_answer(answer)

        _, answer_label = self.answer_labels[
            self.last_answer_index
        ]

        answer_label.config(
            text=masked_answer.upper()
        )

        self.last_answer_index = None

    def key_pressed(self, event):
        if event.char.isdigit():
            answer_index = int(event.char) - 1
            self.show_answer(answer_index)
            self.correct_sound.play()

        elif event.char.lower() == "y":
            self.wrong_sound.play()

        elif event.char.lower() == "q":
            self.undo()

    # -------------------------------------------------------------
    # Dynamic word wrapping
    # -------------------------------------------------------------
    def update_wraplength(self, event=None):
        root_width = self.root.winfo_width()
        answers_width = self.answers_frame.winfo_width()

        self.question_label.config(
            wraplength=max(root_width - 40, 100)
        )

        for _, answer_label in self.answer_labels:
            answer_label.config(
                wraplength=max(
                    answers_width - 120,
                    100,
                )
            )

    # -------------------------------------------------------------
    # Timer methods
    # -------------------------------------------------------------
    def start_timer(self):
        if self.timer_running and not self.timer_paused:
            return

        self.timer_running = True
        self.timer_paused = False

        self.pause_button.config(
            text="Durdur"
        )

        # Display the current value immediately
        self.timer_label.config(
            text=str(self.remaining_time)
        )

        self.schedule_timer_update()

    def pause_timer(self):
        if not self.timer_running:
            return

        self.timer_paused = not self.timer_paused

        if self.timer_paused:
            self.pause_button.config(
                text="Devam Et"
            )
            self.cancel_timer_update()

        else:
            self.pause_button.config(
                text="Durdur"
            )
            self.schedule_timer_update()

    def reset_timer(self):
        self.cancel_timer_update()

        self.timer_running = False
        self.timer_paused = False
        self.remaining_time = self.default_timer_value

        self.timer_label.config(
            text=str(self.remaining_time)
        )

        self.pause_button.config(
            text="Durdur"
        )

    def update_timer(self):
        self.timer_after_id = None

        if not self.timer_running:
            return

        if self.timer_paused:
            return

        if self.remaining_time > 0:
            self.remaining_time -= 1

            self.timer_label.config(
                text=str(self.remaining_time)
            )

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
            self.root.after_cancel(
                self.timer_after_id
            )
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

        self.pause_button.config(
            text="Durdur"
        )