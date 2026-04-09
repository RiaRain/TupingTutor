import tkinter as tk
from tkinter import messagebox
import json
import os
from googleapiclient.discovery import build
from registration import upload_users, authorize

USER_FILE = 'users.json'

class AdminPanel:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Панель администратора")
        self.root.configure(bg="#E0F7FA")

        # Центрируем окно
        win_w, win_h = 400, 500
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w // 2) - (win_w // 2)
        y = (screen_h // 2) - (win_h // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x}+{y}")

        self.draw_ui()
        self.root.mainloop()

    def draw_ui(self):
        tk.Label(self.root, text="Пользователи", font=("Helvetica", 14, "bold"), bg="#E0F7FA").pack(pady=10)
        container = tk.Frame(self.root, bg="#E0F7FA")
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        canvas = tk.Canvas(container, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.list_frame = tk.Frame(canvas, bg="white")
        self.list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.list_frame, anchor="nw", width=360)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-1*(event.delta/120)), "units"))
        scrollbar.pack(side="right", fill="y")

        self.user_labels = []
        self.selected_user = None

        self.load_users()

        tk.Button(self.root, text="Удалить выбранного", bg="#EF5350", fg="white",
                font=("Helvetica", 11, "bold"), command=self.delete_selected).pack(pady=10)

    def load_users(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        try:
            with open(USER_FILE, "r", encoding="utf-8") as f:
                self.users = json.load(f)

            self.user_labels = []
            for name in self.users:
                if name != "admin":
                    label = tk.Label(self.list_frame, text=name, font=("Helvetica", 11),
                                     bg="white", anchor="w", padx=10, pady=5)
                    label.pack(fill="x", padx=5, pady=1)
                    label.bind("<Button-1>", lambda e, lbl=label: self.select_user(lbl))
                    self.user_labels.append(label)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить пользователей: {e}")

    def select_user(self, label):
        for lbl in self.user_labels:
            lbl.config(bg="white")
        label.config(bg="#C8E6C9")
        self.selected_user = label.cget("text")

    def delete_selected(self):
        if not self.selected_user:
            messagebox.showwarning("Нет выбора", "Выберите пользователя для удаления.")
            return
        confirm = messagebox.askyesno("Подтверждение", f"Удалить пользователя '{self.selected_user}'?")
        if confirm:
            try:
                del self.users[self.selected_user]
                with open(USER_FILE, "w", encoding="utf-8") as f:
                    json.dump(self.users, f, indent=4)
                service = build("drive", "v3", credentials=authorize())
                upload_users(service)
                self.selected_user = None
                self.load_users()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось удалить: {e}")
