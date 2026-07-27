import tkinter as tk
from tkinter import font
from CSVReader import CSVReader


class QuestionFrame:
    count = -1
    questions = []
    sep_char = "_"

    def __init__(self, csv_file):
        # Read the CSV file and populate the questions list
        csv_reader = CSVReader(csv_file)
        csv_reader.read_csv()
        self.questions = csv_reader.get_data()

        # Initialize the Tkinter window
        self.root = tk.Tk()
        self.root.title("Question Frame")
        self.root.attributes("-fullscreen", True)

        # Create the question label with word wrapping
        self.question_label = tk.Label(self.root, text="", font=("Arial", 54), fg="blue", wraplength=self.root.winfo_width())
        self.question_label.pack(pady=10)

        # Create a frame for the answers with word wrapping
        self.answer_labels = []
        max_answers = max(len(row) - 1 for row in self.questions)  # Find the maximum number of answers
        for i in range(max_answers):
            label = tk.Label(self.root, text="", font=("Arial", 48), fg="red", wraplength=self.root.winfo_width())
            label.pack(pady=5)
            self.answer_labels.append(label)

        # Bind key events
        self.root.bind("<Right>", lambda event: self.bringNextQuestion())
        self.root.bind("<Left>", lambda event: self.bringPreviousQuestion())
        self.root.bind("<Key>", self.key_pressed)
        self.root.bind("<Escape>", lambda event: self.root.destroy())

        # Bind the resize event to update wraplength dynamically
        self.root.bind("<Configure>", self.update_wraplength)

        # Store the last revealed answer for undo
        self.last_answer_index = None

    def run(self):
        self.bringNextQuestion()
        self.root.mainloop()

    def layOutQandAs(self):
        # Get the current question and answers
        current_row = self.questions[self.count]
        question = current_row[0]
        answers = current_row[1:]

        # Update the question label
        self.question_label.config(text=question)

        # Update the answer labels with masked answers in uppercase
        for i, answer in enumerate(answers):
            masked_answer = " ".join([word[0] + self.sep_char * (len(word) - 1) for word in answer.split()])
            self.answer_labels[i].config(text=f"{i + 1}. {masked_answer.upper()}")

        # Clear unused labels
        for i in range(len(answers), len(self.answer_labels)):
            self.answer_labels[i].config(text="")

    def bringNextQuestion(self):
        # Increment the counter
        self.count += 1
        if self.count >= len(self.questions):
            self.count = len(self.questions) - 1  # Prevent going out of bounds
            return
        self.layOutQandAs()

    def bringPreviousQuestion(self):
        # Decrement the counter
        self.count -= 1
        if self.count < 0:
            self.count = 0
        self.layOutQandAs()

    def showAnswer(self, answerIndex):
        if self.count == -1 or answerIndex < 0 or answerIndex >= len(self.questions[self.count]) - 1:
            return

        # Reveal the full answer in uppercase
        answer = self.questions[self.count][answerIndex + 1]
        self.answer_labels[answerIndex].config(text=f"{answerIndex + 1}. {answer.upper()}")
        self.last_answer_index = answerIndex

    def undo(self):
        if self.last_answer_index is not None:
            # Mask the last revealed answer again
            answer = self.questions[self.count][self.last_answer_index + 1]
            masked_answer = " ".join([word[0] + self.sep_char * (len(word) - 1) for word in answer.split()])
            self.answer_labels[self.last_answer_index].config(text=f"{self.last_answer_index + 1}. {masked_answer.upper()}")
            self.last_answer_index = None

    def key_pressed(self, event):
        # Show the answer for the pressed key if it's a number
        if event.char.isdigit():
            answer_index = int(event.char) - 1
            self.showAnswer(answer_index)

        # Call undo() if 'q' or 'Q' is pressed
        elif event.char.lower() == 'q':
            self.undo()

    def update_wraplength(self, event):
        # Update wraplength for all labels based on the current frame width
        new_width = self.root.winfo_width()  # Get the current width of the window
        self.question_label.config(wraplength=new_width)
        for label in self.answer_labels:
            label.config(wraplength=new_width)