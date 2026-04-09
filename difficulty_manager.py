import json
import os

USER_FILE = 'users.json'

class DifficultyManager:
    def __init__(self, username):
        self.username = username
        self.level = self.load_difficulty()

    def load_difficulty(self):
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)
            return users.get(self.username, {}).get("last_difficulty", self.estimate_from_history())
        except Exception as e:
            print("Ошибка загрузки уровня сложности:", e)
            return self.estimate_from_history()

    def save_level(self):
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)
            user_data = users.setdefault(self.username, {})
            user_data["last_difficulty"] = self.level
            users[self.username] = user_data
            with open(USER_FILE, 'w', encoding='utf-8') as f:
                json.dump(users, f, indent=4)
        except Exception as e:
            print("Ошибка при сохранении уровня сложности:", e)

    def estimate_from_history(self):
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                users = json.load(f)
            history = users.get(self.username, {}).get("history", {})
        except Exception as e:
            print("Ошибка загрузки истории:", e)
            return 1

        all_sessions = []
        for day_data in history.values():
            if isinstance(day_data, list):
                all_sessions.extend(day_data)

        if not all_sessions:
            return 1

        last_sessions = all_sessions[-10:]
        avg_cpm = sum(s.get("cpm", 0) for s in last_sessions) / len(last_sessions)
        avg_accuracy = sum(s.get("accuracy", 0) for s in last_sessions) / len(last_sessions)

        if avg_accuracy >= 95 and avg_cpm >= 160:
            return 3
        elif avg_accuracy >= 80 and avg_cpm >= 80:
            return 2
        else:
            return 1

    def update_from_history(self):
        self.level = self.estimate_from_history()
        self.save_level()

    def get_level(self):
        return self.level
