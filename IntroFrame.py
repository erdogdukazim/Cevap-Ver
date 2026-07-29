import tkinter as tk
from tkinter import simpledialog
from QuestionFrame import QuestionFrame

class IntroFrame:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self.timer_value = 60  # Default timer value

        # Create the root window
        self.root = tk.Tk()
        self.root.title("GİRİŞ")

        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1200x800")

        self.root.minsize(800, 600)
        self.root.maxsize(1920, 1080)

        # Create the intro label
        self.intro_label = tk.Label(
            self.root,
            text="CEVAP VER BORNOVA",
            font=("Arial", 60),
            fg="maroon",
            justify=tk.CENTER
        )
        self.intro_label.pack(expand=True)

        # Add a button to set the timer value
        self.set_timer_button = tk.Button(
            self.root,
            text="Süreyi Ayarla",
            font=("Arial", 42),
            command=self.set_timer
        )
        self.set_timer_button.pack(pady=20)

        # Bind the space key to start the QuestionFrame
        self.root.bind("<space>", lambda event: self.start_question_frame())

    def set_timer(self):
        new_time = simpledialog.askinteger(
            "Süreyi Ayarla",
            "Kaç saniye:",
            parent=self.root,
            minvalue=1,
            maxvalue=3600
        )
        if new_time is not None:
            self.timer_value = new_time

    def start_question_frame(self):
        self.root.destroy()  # Close the intro frame
        question_frame = QuestionFrame(self.csv_file, self.timer_value)  # Pass the timer value
        question_frame.run()

    def run(self):
        self.root.mainloop()