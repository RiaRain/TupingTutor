import tkinter as tk
from tkinter import ttk, messagebox
from PIL import ImageTk
import json
import os
from registration import authorize, download_or_create_users
from googleapiclient.discovery import build
from utils import resource_path

USER_FILE = 'users.json'

class RatingWindow:
    def __init__(self, root, username, stars):
        self.root = root
        self.username = username
        self.stars = stars
        self.users = {}  # пока пусто

    def update_and_show(self):
        self.users = self.load_users()
        if self.users:
            self.show()

    def load_users(self):
        try:
            creds = authorize()
            service = build('drive', 'v3', credentials=creds)
            download_or_create_users(service)
        except Exception as e:
            messagebox.showwarning("Предупреждение", f"Не удалось загрузить свежие данные с сервера:\n{e}")
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)

            if self.username in users:
                users[self.username]["stars"] = self.stars
                with open(USER_FILE, 'w', encoding='utf-8') as f_out:
                    json.dump(users, f_out, indent=4)
                    f_out.flush()
                    os.fsync(f_out.fileno())
            return users

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить рейтинг: {e}")
            return {}

    def show(self):
        rating_list = [(name, data.get("stars", 0)) for name, data in self.users.items() if isinstance(data, dict)]
        top_10 = sorted(rating_list, key=lambda x: x[1], reverse=True)[:10]

        rating_window = tk.Toplevel(self.root)
        rating_window.title("Топ-10 по звёздам")
        rating_window.configure(bg="#E0F7FA")
        rating_window.resizable(False, False)

        win_w, win_h = 420, 570
        scr_w = rating_window.winfo_screenwidth()
        scr_h = rating_window.winfo_screenheight()
        x = (scr_w // 2) - (win_w // 2)
        y = (scr_h // 2) - (win_h // 2)
        rating_window.geometry(f"{win_w}x{win_h}+{x}+{y}")

        try:
            frog_icon = tk.PhotoImage(file=resource_path("img/frog3.png"))
            rating_window.iconphoto(False, frog_icon)
        except:
            pass

        title_label = tk.Label(rating_window, text="\U0001F3C6 Топ-10", font=("Helvetica", 14, "bold"), bg="#E0F7FA")
        title_label.pack(pady=12)

        try:
            trophy_icons = [
                ImageTk.PhotoImage(file=resource_path("img/trophy_gold.png")),
                ImageTk.PhotoImage(file=resource_path("img/trophy_silver.png")),
                ImageTk.PhotoImage(file=resource_path("img/trophy_bronze.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-4.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-5.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-6.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-7.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-8.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-9.png")),
                ImageTk.PhotoImage(file=resource_path("img/number-10.png")),
            ]
            star_icon = ImageTk.PhotoImage(file=resource_path("img/star.png"))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить иконки: {e}")
            return

        for i, (name, stars) in enumerate(top_10, 1):
            row = tk.Frame(rating_window, bg="white", highlightbackground="#A0CFEF", highlightthickness=2)
            row.pack(fill="x", padx=15, pady=2)

            if i <= 10:
                icon_label = tk.Label(row, image=trophy_icons[i - 1], bg="white")
                icon_label.image = trophy_icons[i - 1]
                icon_label.pack(side="left", padx=(5, 8), ipady=2)

            name_label = tk.Label(row, text=name, font=("Helvetica", 11), bg="white", anchor="w")
            name_label.pack(side="left", fill="x", expand=True)

            stars_frame = tk.Frame(row, bg="white")
            stars_frame.pack(side="right", padx=(0, 10), ipady=2)

            stars_text = tk.Label(stars_frame, text=str(stars), font=("Helvetica", 11), bg="white")
            stars_text.pack(side="left")

            star_img = tk.Label(stars_frame, image=star_icon, bg="white")
            star_img.image = star_icon
            star_img.pack(side="left", padx=2, ipady=2)

        ttk.Style().configure('Rating.TButton', font=('Helvetica', 11, 'bold'), foreground='white', background='#4A90E2', padding=6)
        ttk.Style().map('Rating.TButton', background=[('active', '#367BD3')])

        ttk.Button(rating_window, text="Закрыть", style='Rating.TButton', command=rating_window.destroy).pack(pady=15)