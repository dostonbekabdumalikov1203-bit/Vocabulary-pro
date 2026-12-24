
import sqlite3
import random

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.core.window import Window

DB = "vocabulary_pro.db"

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
    dark = BooleanProperty(True)
    level = StringProperty("A1")
    direction = StringProperty("EN → UZ")
    current_word = None
    learned = set()

    def build(self):
        self.db = sqlite3.connect(DB)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS learned (
                word TEXT PRIMARY KEY
            )
        """)
        self.db.executemany(
            "INSERT OR IGNORE INTO learned VALUES (?)",
            [(w[0],) for w in WORDS]
        )
        self.db.commit()

        self.learned = {
            row[0] for row in
            self.db.execute("SELECT word FROM learned")
            if False
        }

        self.words = WORDS

        root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        self.title_label = Label(
            text="[b]VOCABULARY PRO[/b]",
            markup=True,
            font_size=27,
            size_hint_y=None,
            height=60
        )
        root.add_widget(self.title_label)

        self.level_spinner = Spinner(
            text="A1",
            values=("A1", "A2", "B1", "B2", "C1"),
            size_hint_y=None,
            height=50
        )
        self.level_spinner.bind(text=self.change_level)
        root.add_widget(self.level_spinner)

        self.direction_button = Button(
            text="EN → UZ",
            size_hint_y=None,
            height=48
        )
        self.direction_button.bind(
            on_press=self.change_direction
        )
        root.add_widget(self.direction_button)

        self.word_label = Label(
            text="Vocabulary Pro",
            font_size=30,
            bold=True
        )
        root.add_widget(self.word_label)

        self.answer_label = Label(
            text="So'zlarni o'rganishni boshlang!",
            font_size=22
        )
        root.add_widget(self.answer_label)

        self.show_button = Button(
            text="Tarjimasini ko'rsatish",
            size_hint_y=None,
            height=55
        )
        self.show_button.bind(on_press=self.show_answer)
        root.add_widget(self.show_button)

        self.next_button = Button(
            text="Keyingi so'z",
            size_hint_y=None,
            height=55
        )
        self.next_button.bind(on_press=self.next_word)
        root.add_widget(self.next_button)

        self.quiz_button = Button(
            text="TEST BOSHLASH",
            size_hint_y=None,
            height=55
        )
        self.quiz_button.bind(on_press=self.start_quiz)
        root.add_widget(self.quiz_button)

        self.quiz_label = Label(
            text="",
            font_size=18
        )
        root.add_widget(self.quiz_label)

        self.theme_button = Button(
            text="Dark / Light",
            size_hint_y=None,
            height=45
        )
        self.theme_button.bind(on_press=self.change_theme)
        root.add_widget(self.theme_button)

        self.stats_label = Label(
            text="",
            size_hint_y=None,
            height=35
        )
        root.add_widget(self.stats_label)

        self.update_theme()
        self.update_stats()
        self.next_word()

        return root

    def change_level(self, spinner, value):
        self.level = value
        self.next_word()

    def change_direction(self, instance):
        if self.direction == "EN → UZ":
            self.direction = "UZ → EN"
        else:
            self.direction = "EN → UZ"

        self.direction_button.text = self.direction
        self.next_word()

    def next_word(self, instance=None):
        available = [
            w for w in self.words if w[2] == self.level
        ]

        if not available:
            self.word_label.text = "So'z topilmadi"
            return

        self.current_word = random.choice(available)

        if self.direction == "EN → UZ":
            self.word_label.text = self.current_word[0]
        else:
            self.word_label.text = self.current_word[1]

        self.answer_label.text = "Tarjimasini ko'rish uchun bosing"
        self.quiz_label.text = ""

    def show_answer(self, instance):
        if not self.current_word:
            return

        if self.direction == "EN → UZ":
            answer = self.current_word[1]
        else:
            answer = self.current_word[0]

        self.answer_label.text = answer

    def start_quiz(self, instance):
        correct = self.current_word

        if self.direction == "EN → UZ":
            question = correct[0]
            answer = correct[1]
            options = [w[1] for w in self.words
                       if w[0] != correct[0]]
        else:
            question = correct[1]
            answer = correct[0]
            options = [w[0] for w in self.words
                       if w[1] != correct[1]]

        choices = random.sample(options, min(3, len(options)))
        choices.append(answer)
        random.shuffle(choices)

        self.quiz_label.text = (
            f"{question}\n\n" +
            "     |     ".join(choices) +
            f"\n\nTo'g'ri javob: {answer}"
        )

    def change_theme(self, instance):
        self.dark = not self.dark
        self.update_theme()

    def update_theme(self):
        if self.dark:
            Window.clearcolor = (0.07, 0.08, 0.12, 1)
        else:
            Window.clearcolor = (0.94, 0.94, 0.94, 1)

    def update_stats(self):
        count = self.db.execute(
            "SELECT COUNT(*) FROM learned"
        ).fetchone()[0]

        self.stats_label.text = (
            f"Jami lug'at: {len(self.words)} ta"
        )

    def on_stop(self):
        if hasattr(self, "db"):
            self.db.close()


if __name__ == "__main__":
    VocabularyApp().run()
