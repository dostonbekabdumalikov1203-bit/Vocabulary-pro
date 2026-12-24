
import sqlite3
import random

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.core.window import Window

WORDS = [
    ("apple", "olma", "A1"),
    ("book", "kitob", "A1"),
    ("water", "suv", "A1"),
    ("family", "oila", "A1"),
    ("school", "maktab", "A1"),
    ("beautiful", "chiroyli", "A2"),
    ("improve", "yaxshilamoq", "A2"),
    ("expensive", "qimmat", "A2"),
    ("environment", "atrof-muhit", "B1"),
    ("opportunity", "imkoniyat", "B1"),
    ("achievement", "yutuq", "B2"),
    ("consequence", "oqibat", "B2"),
    ("sustainable", "barqaror", "C1"),
    ("inevitable", "muqarrar", "C1"),
]

class VocabularyApp(App):

    def build(self):
        self.level = "A1"
        self.direction = "EN → UZ"
        self.current_word = None

        self.db = sqlite3.connect("vocabulary_pro.db")
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS learned (word TEXT PRIMARY KEY)"
        )
        self.db.commit()

        root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        root.add_widget(Label(
            text="[b]VOCABULARY PRO[/b]",
            markup=True,
            font_size=27,
            size_hint_y=None,
            height=60
        ))

        self.level_spinner = Spinner(
            text="A1",
            values=("A1", "A2", "B1", "B2", "C1"),
            size_hint_y=None,
            height=50
        )
        self.level_spinner.bind(text=self.change_level)
        root.add_widget(self.level_spinner)

        self.word_label = Label(text="Vocabulary Pro", font_size=30)
        root.add_widget(self.word_label)

        self.answer_label = Label(
            text="So'zlarni o'rganishni boshlang!",
            font_size=22
        )
        root.add_widget(self.answer_label)

        self.add_button(root, "Tarjimasini ko'rsatish", self.show_answer)
        self.add_button(root, "Keyingi so'z", self.next_word)
        self.add_button(root, "EN ↔ UZ almashtirish", self.change_direction)
        self.add_button(root, "TEST BOSHLASH", self.start_quiz)
        self.add_button(root, "Dark / Light", self.change_theme)

        self.stats_label = Label(text="")
        root.add_widget(self.stats_label)

        Window.clearcolor = (0.07, 0.08, 0.12, 1)
        self.update_stats()
        self.next_word()

        return root

    def add_button(self, root, title, function):
        btn = Button(
            text=title,
            size_hint_y=None,
            height=52
        )
        btn.bind(on_press=function)
        root.add_widget(btn)

    def change_level(self, spinner, value):
        self.level = value
        self.next_word()

    def change_direction(self, instance):
        self.direction = (
            "UZ → EN" if self.direction == "EN → UZ"
            else "EN → UZ"
        )
        self.next_word()

    def next_word(self, instance=None):
        available = [w for w in WORDS if w[2] == self.level]

        if not available:
            return

        self.current_word = random.choice(available)

        if self.direction == "EN → UZ":
            self.word_label.text = self.current_word[0]
        else:
            self.word_label.text = self.current_word[1]

        self.answer_label.text = "Tarjimasini ko'ring"

    def show_answer(self, instance):
        if self.current_word:
            index = 1 if self.direction == "EN → UZ" else 0
            self.answer_label.text = self.current_word[index]

    def start_quiz(self, instance):
        if not self.current_word:
            return

        correct = self.current_word
        question = correct[0] if self.direction == "EN → UZ" else correct[1]
        answer = correct[1] if self.direction == "EN → UZ" else correct[0]

        options = [
            w[1] if self.direction == "EN → UZ" else w[0]
            for w in WORDS
            if w != correct
        ]

        choices = random.sample(options, min(3, len(options))) + [answer]
        random.shuffle(choices)

        self.answer_label.text = (
            question + "\n\n" + " | ".join(choices)
            + "\n\nTo'g'ri javob: " + answer
        )

    def change_theme(self, instance):
        if Window.clearcolor == (0.07, 0.08, 0.12, 1):
            Window.clearcolor = (0.95, 0.95, 0.95, 1)
        else:
            Window.clearcolor = (0.07, 0.08, 0.12, 1)

    def update_stats(self):
        count = self.db.execute(
            "SELECT COUNT(*) FROM learned"
        ).fetchone()[0]
        self.stats_label.text = "Vocabulary Pro | Lug'at: " + str(len(WORDS))

    def on_stop(self):
        self.db.close()


if __name__ == "__main__":
    VocabularyApp().run()
