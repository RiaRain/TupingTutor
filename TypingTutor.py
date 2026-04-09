import tkinter as tk
import random
import time
import unicodedata
import json
from virtual_keyboard import VirtualKeyboard
from ai_client import generate_text_from_ai
from registration import LoginApp
from admin_panel import AdminPanel
from custom_window import CustomWindow
from typing_tutor_ui import TypingTutorUI
from difficulty_manager import DifficultyManager
from stars_manager import StarsManager
from ai_client import build_prompt
from utils import resource_path


USER_FILE = 'users.json'

class TypingTutor:
    def __init__(self, root, username, stars):
        self.root = root
        self.username = username
        self.stars = stars
        root.resizable(False, False)
        self.root.title("Typing Tutor")
        self.root.geometry("1200x600")

        try:
            icon = tk.PhotoImage(file=resource_path('img/frog6.png'))
            self.root.iconphoto(False, icon)
        except Exception as e:
            print("Не удалось установить иконку:", e)

        self.current_index = 0
        self.total_typed = 0
        self.correct_typed = 0
        self.start_time = None
        self.elapsed_time = 0
        self.timer_running = False
        self.current_text = ""
        self.is_typing = False
        self.difficulty_manager = DifficultyManager(self.username)
        self.difficulty_level = self.difficulty_manager.get_level()
        self.stars_manager = StarsManager(self.username)

        self.local_texts = {
            "Животные и растения": ["Кот спит на ковре", "Собака лает громко"],
            "Природа": ["Дождь идёт весь день", "Солнце светит ярко"],
            "Школа": ["Ученик читает книгу", "Учитель объясняет тему"],
            "Путешествия": ["Мы едем в горы", "Поезд прибыл на вокзал"],
            "Компьютерные игры": ["Игрок победил босса", "Новая миссия началась"],
            "Космос": ["Ракета летит к Марсу", "Звёзды сияют в небе"],
            "Спорт": ["Футболист забил гол", "Команда выиграла матч"],
            "Еда и напитки": ["На столе лежит пицца", "Я пью апельсиновый сок"],
            "Транспорт": ["Автобус подъехал к остановке", "Машина едет быстро"],
            "Дом и семья": ["Мама готовит ужин", "Брат играет с собакой"],
            "Музыка": ["Пианист играет мелодию", "Мы слушаем концерт"],
            "Погода": ["Снег идёт с утра", "На улице сильный ветер"],
        }

        self.ui = TypingTutorUI(self)
        self.generate_text()
        self.update_difficulty_label()  
        self.paused = False
        self.root.bind("<Escape>", self.toggle_pause)

    def generate_text(self, event=None):
        self.is_typing = True
        self.show_loading()  # показываем окно
        self.root.update()
        topic = self.topic_combobox.get().strip()
        lang = self.language_combobox.get().strip()
        #динамическая сложность
        prompt = build_prompt(topic, self.difficulty_level)

        try:
            generated_text = generate_text_from_ai(prompt, lang)
            self.hide_loading() 
        except Exception as e:
            self.hide_loading() 
            print("Ошибка генерации текста:", e)
            CustomWindow.no_connection()
            return
        
        self.current_text = generated_text if generated_text else random.choice(self.local_texts.get(topic.lower(), ["Текст не найден"]))
        self.update_keyboard_language(lang)
        self.timer_running = False
        self.elapsed_time = 0
        self.start_time = None
        self.ui.timer_label_var.set("Время: 00:00")
        self.current_index = 0
        self.total_typed = 0
        self.correct_typed = 0
        self.ui.speed_var.set("Скорость: 0 симв/минуту")
        self.ui.accuracy_var.set("Точность: 100%")
        self.ui.progress_var.set(0)
        self.ui.progress_percent_var.set("Прогресс: 0%")
        self.update_text_display()
        self.highlight_next_key()
        self.root.focus_force()
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)
            user_data = users.setdefault(self.username, {})
            self.difficulty_manager.save_level()
            users[self.username] = user_data
            with open(USER_FILE, 'w', encoding='utf-8') as f:
                json.dump(users, f, indent=4)
        except Exception as e:
            print("Ошибка при сохранении уровня сложности:", e)

    def update_text_display(self):
        self.text_widget.config(state="normal")
        self.text_widget.delete("1.0", tk.END)
        for i, char in enumerate(self.current_text):
            display_char = '␣' if char == ' ' else char
            tag = "gray" if i < self.current_index else "highlight" if i == self.current_index else "normal"
            self.text_widget.insert(tk.END, display_char, tag)
        self.text_widget.tag_config("highlight", background="yellow")
        self.text_widget.tag_config("gray", foreground="gray")
        self.text_widget.tag_config("normal", foreground="black")
        self.scroll_to_index(self.current_index)
        self.text_widget.config(state="disabled")

    def check_letter(self, event):
        if self.paused:
            return
        if not self.is_typing:
            return
        if not self.timer_running:
            self.timer_running = True
            self.start_time = time.time()
            self.update_timer()
        if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "BackSpace", "Tab", "Return", "Escape"):
            return
        user_char = ' ' if event.keysym == "space" else unicodedata.normalize('NFC', event.char)
        if not user_char:
            return
        expected_char = unicodedata.normalize('NFC', self.current_text[self.current_index])
        self.total_typed += 1
        if user_char == expected_char:
            self.correct_typed += 1
            self.current_index += 1
            progress = (self.current_index / len(self.current_text)) * 100
            self.ui.progress_var.set(progress)
            self.ui.progress_percent_var.set(f"Прогресс: {int(progress)}%")
            self.update_text_display()
            self.highlight_next_key()
            total_time = time.time() - self.start_time + self.elapsed_time
            cpm = (self.correct_typed / total_time) * 60 if total_time > 0 else 0
            accuracy = (self.correct_typed / self.total_typed) * 100
            self.ui.speed_var.set(f"Скорость: {cpm:.0f} символов/мин")
            self.ui.accuracy_var.set(f"Точность: {accuracy:.2f}%")

            if self.current_index >= len(self.current_text):
                self.timer_running = False
                self.elapsed_time += time.time() - self.start_time
                stars_earned = self.stars_manager.calculate_stars(cpm, accuracy)
                self.stars += stars_earned
                self.ui.star_count_var.set(str(self.stars))
                self.stars_manager.save_stars(cpm, accuracy, stars_earned, self.stars)

                self.difficulty_manager.update_from_history()
                self.difficulty_level = self.difficulty_manager.get_level()
                self.update_difficulty_label()
                CustomWindow.success(cpm, accuracy, stars_earned, on_ok=self.generate_text)
        else:
            # Ошибка ввода
            accuracy = (self.correct_typed / self.total_typed) * 100
            self.ui.accuracy_var.set(f"Точность: {accuracy:.2f}%")

            self.flash_incorrect_letter(self.current_index)
            if hasattr(self.ui, "keyboard") and self.ui.keyboard:
                expected_char = unicodedata.normalize('NFC', self.current_text[self.current_index])
                self.ui.keyboard.highlight_key(expected_char)
            self.root.after(500, self.highlight_next_key)
            try:
                self.ui.keyboard.highlight_key(user_char, color="#FF6B6B")
            except Exception:
                pass
            self.root.after(500, self.highlight_next_key)

    def update_difficulty_label(self):
        if self.difficulty_level == 1:
            self.ui.difficulty_var.set("Сложность: Лёгкий")
        elif self.difficulty_level == 2:
            self.ui.difficulty_var.set("Сложность: Средний")
        else:
            self.ui.difficulty_var.set("Сложность: Сложный")
    
    def flash_incorrect_letter(self, index, flashes=4, interval=200):
        def toggle_color(count):
            if count <= 0:
                self.text_widget.tag_config("error", foreground="black", background="")
                return
            current_bg = self.text_widget.tag_cget("error", "background")
            new_bg = "red" if current_bg == "" else ""
            self.text_widget.tag_config("error", background=new_bg)
            self.root.after(interval, toggle_color, count - 1)
        self.text_widget.tag_remove("error", "1.0", tk.END)
        self.text_widget.tag_add("error", f"1.{index}", f"1.{index+1}")
        self.text_widget.tag_config("error", background="red")

        # Запускаем мигание
        toggle_color(flashes * 2)

    def highlight_next_key(self):
        if self.current_index < len(self.current_text):
            current_char = self.current_text[self.current_index]
            self.ui.keyboard.highlight_key(current_char)

    def update_keyboard_language(self, language):
        if self.ui.keyboard:
            self.ui.keyboard.destroy()
        self.ui.keyboard = VirtualKeyboard(self.keyboard_frame, language=language)
        self.ui.keyboard.pack()

    def scroll_to_index(self, index):
        total_chars = len(self.current_text)
        if total_chars == 0:
            return
        relative_pos = max(0.0, (index - 15) / total_chars)
        self.text_widget.xview_moveto(relative_pos)

    def update_timer(self):
        if self.timer_running:
            current_elapsed = time.time() - self.start_time + self.elapsed_time
            minutes = int(current_elapsed // 60)
            seconds = int(current_elapsed % 60)
            self.ui.timer_label_var.set(f"Время: {minutes:02}:{seconds:02}")
            self.root.after(1000, self.update_timer)

    def toggle_pause(self, event=None):
        if not self.is_typing:
            return 

        if not self.paused:
            self.paused = True
            self.timer_running = False
            if self.start_time is not None:
                self.elapsed_time += time.time() - self.start_time
            if not hasattr(self, "pause_label"):
                self.pause_label = tk.Label(
                    self.root,
                    text="⏸ Пауза. Нажмите Esc, чтобы продолжить.",
                    font=("Helvetica", 16, "bold"),
                    bg="#DDDDDD",
                    fg="black"
                )
                self.pause_label.place(relx=0.5, rely=0.16, anchor="n")
        else:
            self.paused = False
            self.timer_running = True
            self.start_time = time.time()
            self.update_timer()

            if hasattr(self, "pause_label"):
                self.pause_label.destroy()
                del self.pause_label

            # Обновляем текст
            self.update_text_display()
            self.highlight_next_key()

    def show_loading(self):
        """Показать модальное окно загрузки по центру экрана"""
        self.loading_window = tk.Toplevel(self.root)
        self.loading_window.title("Загрузка...")
        width = 500
        height = 120

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.loading_window.geometry(f"{width}x{height}+{x}+{y}")

        self.loading_window.transient(self.root)
        self.loading_window.grab_set()
        self.loading_window.resizable(False, False)

        try:
            icon = tk.PhotoImage(file=resource_path("img/frog6.png"))
            self.loading_window.iconphoto(False, icon)
        except Exception as e:
            print("Не удалось установить иконку загрузки:", e)

        tk.Label(
            self.loading_window,
            text="Генерация текста… Пожалуйста, подождите...",
            font=("Helvetica", 12),
            wraplength=450,
            justify="center"
        ).pack(expand=True, pady=20)

    def hide_loading(self):
        """Закрыть окно загрузки"""
        if hasattr(self, "loading_window"):
            self.loading_window.destroy()
            del self.loading_window

def start_typing_tutor(username, stars, is_admin=False):
    if username == "admin" and is_admin:
        AdminPanel()
    else:
        tutor_root = tk.Tk()
        window_width = 1200
        window_height = 600
        screen_width = tutor_root.winfo_screenwidth()
        screen_height = tutor_root.winfo_screenheight()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        tutor_root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        TypingTutor(tutor_root, username, stars)
        
        tutor_root.mainloop()

if __name__ == "__main__":
    login_root = tk.Tk()
    try:
        icon = tk.PhotoImage(file=resource_path('img/frog6.png'))
        login_root.iconphoto(False, icon)
    except:
        pass
    LoginApp(login_root, on_success=start_typing_tutor)
    login_root.mainloop()
