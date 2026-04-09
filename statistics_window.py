import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv
from tkinter import filedialog
from custom_window import CustomWindow
from utils import resource_path

USER_FILE = 'users.json'

class StatisticsWindow:
    def __init__(self, root, username):
        self.root = root
        self.username = username
        self.user_file = USER_FILE
        self.MONTHS_RU = {
            1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
            5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
            9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
        }
        self.show()

    def show(self):
        try:
            with open(self.user_file, 'r') as f:
                users = json.load(f)
            user_data = users.get(self.username, {})
            history = user_data.get("history", {})
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить статистику: {e}")
            return

        today = datetime.today()
        first_day = today.replace(day=1)
        days = [first_day + timedelta(days=i) for i in range(31)
                if (first_day + timedelta(days=i)).month == today.month]

        date_keys = [d.strftime("%Y-%m-%d") for d in days]
        date_labels_short = [d.strftime("%d") for d in days]
        date_labels_full = [d.strftime("%d.%m.%Y") for d in days]

        avg_speeds = []
        avg_accuracy = []

        for key in date_keys:
            entries = history.get(key, [])
            if isinstance(entries, list) and entries:
                avg_cpm = sum(e.get("cpm", 0) for e in entries) / len(entries)
                avg_acc = sum(e.get("accuracy", 0) for e in entries) / len(entries)
            else:
                avg_cpm = 0
                avg_acc = 0
            avg_speeds.append(avg_cpm)
            avg_accuracy.append(avg_acc)

        month_year_str = f"{self.MONTHS_RU[today.month]} {today.year}"

        stats_win = tk.Toplevel(self.root)
        stats_win.title(f"Статистика за {month_year_str}")
        stats_win.configure(bg="#E0F7FA")
        stats_win.geometry("900x580")

        try:
            icon = tk.PhotoImage(file=resource_path("img/frog3.png"))
            stats_win.iconphoto(False, icon)
        except:
            pass

        stats_win.update_idletasks()
        sw, sh = stats_win.winfo_screenwidth(), stats_win.winfo_screenheight()
        x = (sw - 900) // 2
        y = (sh - 580) // 2
        stats_win.geometry(f"900x580+{x}+{y}")

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 5), dpi=100)
        fig.subplots_adjust(hspace=0.5)
        ax1.set_title("Средняя скорость (симв/мин)")
        ax1.set_ylabel("Симв/мин")
        ax1.set_ylim(0, max(avg_speeds + [100]) * 1.2)
        bars_speed = ax1.bar(date_labels_short, avg_speeds, color="#4A90E2")
        for rect, val in zip(bars_speed, avg_speeds):
            if val > 0:
                ax1.text(rect.get_x() + rect.get_width() / 2, val + 2, f"{val:.0f}",
                        ha='center', va='bottom', fontsize=9)

        ax2.set_title("Средняя точность (%)")
        ax2.set_ylabel("%")
        ax2.set_ylim(0, 120)
        bars_accuracy = ax2.bar(date_labels_short, avg_accuracy, color="#00BFA5")
        for rect, val in zip(bars_accuracy, avg_accuracy):
            if val > 0:
                ax2.text(rect.get_x() + rect.get_width() / 2, val + 1, f"{val:.0f}%",
                        ha='center', va='bottom', fontsize=9)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=stats_win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        ttk.Style().configure('Export.TButton',
                            font=('Helvetica', 11, 'bold'),
                            foreground='white',
                            background='#4A90E2',
                            padding=6)
        ttk.Style().map('Export.TButton', background=[('active', '#367BD3')])

        def export_to_csv():
            filepath = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV файлы", "*.csv")],
                title="Сохранить статистику"
            )
            if not filepath:
                return
            try:
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Дата", "Средняя скорость (симв/мин)", "Средняя точность (%)"])
                    for label, speed, accuracy in zip(date_labels_full, avg_speeds, avg_accuracy):
                        if speed > 0 or accuracy > 0:
                            writer.writerow([label, f"{speed:.2f}", f"{accuracy:.2f}"])
                CustomWindow.file_saved()
            except Exception as e:
                CustomWindow.file_error(e)

        btn_frame = tk.Frame(stats_win, bg="#E0F7FA")
        btn_frame.pack(pady=10)
        download_btn = ttk.Button(btn_frame, text="📥 Скачать статистику", style='Export.TButton', command=export_to_csv)
        download_btn.pack()