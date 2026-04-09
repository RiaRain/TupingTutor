import tkinter as tk
from tkinter import ttk
from PIL import ImageTk
from virtual_keyboard import VirtualKeyboard
from statistics_window import StatisticsWindow
from rating_window import RatingWindow
from custom_window import CustomWindow
from utils import resource_path


class TypingTutorUI:
    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.username = app.username
        self.stars = app.stars

        self.star_icon = None
        self.keyboard = None
        self.star_count_var = tk.StringVar(value=str(self.stars))
        self.timer_label_var = tk.StringVar(value="Время: 00:00")
        self.speed_var = tk.StringVar(value="Скорость: 0 симв/минуту")
        self.accuracy_var = tk.StringVar(value="Точность: 100%")
        self.progress_percent_var = tk.StringVar(value="Прогресс: 0%")
        self.progress_var = tk.DoubleVar(value=0)
        self.difficulty_var = tk.StringVar(value="Сложность: Лёгкий")

        self.build_ui()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use('clam')
        bg_color = '#E0F7FA'
        self.root.configure(bg=bg_color)

        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor='white', background='#4A90E2', thickness=20)
        style.map("Custom.TCombobox", fieldbackground=[('readonly', 'white')])
        style.configure('Accent.TButton', font=('Helvetica', 11, 'bold'), foreground='white', background='#4A90E2')
        style.map('Accent.TButton', background=[('active', '#367BD3')])

        main_frame = tk.Frame(self.root, bg=bg_color)
        main_frame.pack(fill="both", expand=True)

        control_frame = tk.Frame(main_frame, bg=bg_color)
        control_frame.pack(fill="x", pady=10)

        ttk.Label(control_frame, text="Тема:", background=bg_color).pack(side="left")
        self.app.topic_combobox = ttk.Combobox(control_frame, width=20, style='Custom.TCombobox', state="readonly")
        self.app.topic_combobox['values'] = list(self.app.local_texts.keys())
        self.app.topic_combobox.set("Животные и растения")
        self.app.topic_combobox.pack(side="left", padx=5, ipady=3)

        ttk.Label(control_frame, text="Язык:", background=bg_color).pack(side="left")
        self.app.language_combobox = ttk.Combobox(control_frame, width=20, style='Custom.TCombobox', state="readonly")
        self.app.language_combobox['values'] = ("русский", "английский")
        self.app.language_combobox.set("русский")
        self.app.language_combobox.pack(side="left", padx=5, ipady=3)

        self.app.generate_btn = ttk.Button(control_frame, text="Сгенерировать текст", style='Accent.TButton')
        self.app.generate_btn.pack(side="left", padx=10)

        self.rating_btn = ttk.Button(control_frame, text="Рейтинг ⭐", style='Accent.TButton')
        self.rating_btn.pack(side="left", padx=10)

        def open_rating(event=None):
            window = RatingWindow(self.root, self.username, self.app.stars)
            window.update_and_show()

        self.rating_btn.bind("<Button-1>", open_rating)

        stats_btn = ttk.Button(control_frame, text="Статистика 📊", style='Accent.TButton')
        stats_btn.pack(side="left", padx=10)
        stats_btn.bind("<Button-1>", lambda e: StatisticsWindow(self.root, self.username))

        username_frame = tk.Frame(control_frame, bg=bg_color)
        username_frame.pack(side="right", padx=10)

        try:
            self.star_icon = ImageTk.PhotoImage(file=resource_path('img/star.png'))
        except:
            pass

        tk.Label(username_frame, text=self.username, bg=bg_color, font=("Helvetica", 11)).pack(side="left", padx=(0, 5))
        if self.star_icon:
            tk.Label(username_frame, image=self.star_icon, bg=bg_color).pack(side="left")
        tk.Label(username_frame, textvariable=self.star_count_var, bg=bg_color, font=("Helvetica", 11)).pack(side="left", padx=(0, 10))

        exit_button = ttk.Button(username_frame, text="Выйти", style='Accent.TButton',
                                command=lambda: CustomWindow.goodbye(self.root))
        exit_button.pack(side="left")

        self.app.text_frame = tk.Frame(main_frame, bg="white", highlightbackground="#A0CFEF", highlightthickness=2)
        self.app.text_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.app.text_widget = tk.Text(self.app.text_frame, font=("Arial", 18), wrap="none", height=2, width=50,
                                      state="disabled", bg="white", bd=0)
        self.app.text_widget.pack(expand=True)

        stats_frame = tk.Frame(main_frame, bg=bg_color)
        stats_frame.pack(fill="x")

        tk.Label(stats_frame, textvariable=self.timer_label_var, bg=bg_color).pack(side="left", padx=10)
        tk.Label(stats_frame, textvariable=self.speed_var, bg=bg_color).pack(side="left", padx=10)
        tk.Label(stats_frame, textvariable=self.accuracy_var, bg=bg_color).pack(side="left", padx=10)
        tk.Label(stats_frame, textvariable=self.progress_percent_var, bg=bg_color).pack(side="left", padx=10)

        progress_bar = ttk.Progressbar(stats_frame, variable=self.progress_var, maximum=100, length=300,
                                      style="Custom.Horizontal.TProgressbar")
        progress_bar.pack(side="left", padx=10)

        tk.Label(stats_frame, textvariable=self.difficulty_var, bg=bg_color,
                font=("Helvetica", 11, "italic")).pack(side="left", padx=10)

        self.root.bind_all("<KeyPress>", self.app.check_letter)
        self.app.text_widget.focus_set()

        self.app.keyboard_frame = tk.Frame(main_frame, bg=bg_color)
        self.app.keyboard_frame.pack(pady=10)

        lang = self.app.language_combobox.get().strip() or "русский"
        self.keyboard = VirtualKeyboard(self.app.keyboard_frame, language=lang)
        self.keyboard.pack()

        self.app.generate_btn.bind("<Button-1>", self.app.generate_text)

  
