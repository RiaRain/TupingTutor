import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os
from utils import resource_path

class CustomWindow:
    hint_window = None

    @classmethod
    def show(cls, title, message, icon_path, on_ok=None):
        try:
            if cls.hint_window and tk.Toplevel.winfo_exists(cls.hint_window):
                cls.hint_window.lift()
                return
        except tk.TclError:
            cls.hint_window = None
            return

        cls.hint_window = tk.Toplevel()
        win = cls.hint_window
        win.title(title)
        win.configure(bg='#E0F7FA')
        win.resizable(False, False)
        win.update_idletasks()
        width, height = 400, 190
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f"{width}x{height}+{x}+{y}")
        win.transient()
        win.grab_set()
        win.focus_force()

        content = tk.Frame(win, bg='#E0F7FA')
        content.pack(padx=10, pady=10, fill="both", expand=True)
        try:
            img = Image.open(icon_path)
            img = img.resize((130, 150), Image.Resampling.LANCZOS)
            icon_img = ImageTk.PhotoImage(img)
            icon_label = tk.Label(content, image=icon_img, bg='#E0F7FA')
            icon_label.image = icon_img
            icon_label.grid(row=0, column=0, rowspan=2, sticky='n', padx=(30, 30))
            win.iconphoto(False, icon_img)
        except Exception as e:
            print("Ошибка загрузки иконки:", e)

        lbl = tk.Label(content, text=message, bg='#E0F7FA', font=('Helvetica', 12),
                    justify='left', anchor='w', wraplength=200)
        lbl.grid(row=0, column=1, sticky='nw', pady=(0, 5))

        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Accent.TButton',
                        font=('Helvetica', 11, 'bold'),
                        foreground='white',
                        background='#4A90E2',
                        padding=6)
        style.map('Accent.TButton', background=[('active', '#367BD3')])

        def handle_ok():
            cls.hint_window = None
            try:
                win.destroy()
            except Exception:
                pass
            if on_ok:
                try:
                    on_ok()
                except Exception as e:
                    print("Ошибка в on_ok():", e)

        btn = ttk.Button(content, text="ОК", command=handle_ok, style='Accent.TButton')
        btn.grid(row=1, column=1, sticky='s', pady=(5, 0))
        win.bind('<Return>', lambda e: handle_ok())
        win.bind('<space>', lambda e: "break")
        def on_close():
            cls.hint_window = None
            try:
                win.destroy()
            except Exception:
                pass

        win.protocol("WM_DELETE_WINDOW", on_close)
        win.wait_window(win)

    @classmethod
    def no_connection(cls):
        cls.show(
            title="Нет соединения",
            message="Проверь подключение к интернету и возвращайся!",
            icon_path=resource_path("img/frog5.png"),
            on_ok=lambda: (exit() if hasattr(os, '_exit') else quit())
        )

    @classmethod
    def goodbye(cls, root):
        def close_app():
            root.quit()
            root.destroy()
        cls.show(
            title="До встречи!",
            message="Возвращайся скорее!",
            icon_path=resource_path("img/frog5.png"),
            on_ok=close_app
        )

    @classmethod
    def success(cls, cpm, accuracy, stars, on_ok=None):
        msg = (
            f"Текст завершён!\n\n"
            f"Скорость: {cpm:.0f} символов/мин\n"
            f"Точность: {accuracy:.2f}%\n"
            f"Награда: {stars} ⭐"
        )

        cls.show(
            title="Успех!",
            message=msg,
            icon_path=resource_path("img/frog3.png"),
            on_ok=on_ok
        )


    @classmethod
    def hint(cls):
        import random
        hints = [
            "Проверь каждую букву внимательно",
            "Сравни с образцом ещё раз",
            "Не торопись, точность важнее скорости"
        ]
        cls.show("Ой", random.choice(hints), icon_path=resource_path('img/frog2.png'))

    @classmethod
    def file_saved(cls):
        cls.show("Экспорт завершён", "Файл успешно сохранён.", icon_path=resource_path("img/frog3.png"))

    @classmethod
    def file_error(cls, err):
        cls.show("Ошибка", f"Не удалось сохранить файл: {err}", icon_path=resource_path("img/frog2.png"))