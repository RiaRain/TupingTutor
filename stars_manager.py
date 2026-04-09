# stars_manager.py
import json
import os
from datetime import datetime
from googleapiclient.discovery import build
from registration import authorize, upload_users
from custom_window import CustomWindow

USER_FILE = 'users.json'

class StarsManager:
    def __init__(self, username):
        self.username = username

    def calculate_stars(self, cpm, accuracy):
        if accuracy < 90 or cpm < 100:
            return 1
        elif accuracy >= 95 and cpm >= 160:
            return 3
        else:
            return 2

    def save_stars(self, cpm, accuracy, stars_earned, total_stars):
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)
            user_data = users.setdefault(self.username, {})
            history = user_data.setdefault("history", {})
            today = datetime.today().strftime("%Y-%m-%d")
            day_entries = history.setdefault(today, [])
            day_entries.append({"cpm": cpm, "accuracy": accuracy})
            user_data["stars"] = total_stars
            users[self.username] = user_data
            with open(USER_FILE, 'w', encoding='utf-8') as f:
                json.dump(users, f, indent=4)
                f.flush()
                os.fsync(f.fileno())
            try:
                creds = authorize()
                service = build('drive', 'v3', credentials=creds)
                upload_users(service)
            except Exception as e:
                print("Ошибка загрузки на Google Drive:", e)
                CustomWindow.no_connection()
        except Exception as e:
            print("Ошибка при сохранении звёзд:", e)
