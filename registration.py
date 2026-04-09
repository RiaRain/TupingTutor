import tkinter as tk
import tkinter.ttk as ttk
import json, os, io, hashlib
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from custom_window import CustomWindow
from utils import resource_path

SCOPES = ['https://www.googleapis.com/auth/drive.file']
CREDENTIALS_FILE = resource_path('credentials.json')
USER_FILE = resource_path('users.json')

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def authorize():
    creds = None

    # Попробуем загрузить токен
    if os.path.exists('token.json'):
        try:
            creds = Credentials.from_authorized_user_file(resource_path('token.json'), SCOPES)
        except Exception as e:
            print("⚠️ Ошибка чтения токена:", e)
            creds = None

    # Проверяем, действителен ли токен
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                # если токен битый или отозван — удаляем и пробуем заново
                if "invalid_grant" in str(e):
                    print("🔁 Повреждённый токен. Удаляю и создаю новый...")
                    try:
                        os.remove('token.json')
                    except FileNotFoundError:
                        pass
                    return authorize()  # рекурсивно вызываем снова
                else:
                    raise e
        else:
            # новый вход через браузер
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0, access_type='offline', prompt='consent')
            # сохраняем новый токен
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
    return creds



def get_users_file_id(service):
    result = service.files().list(
        q="name='users.json' and trashed=false",
        fields="files(id)"
    ).execute()
    files = result.get('files', [])
    return files[0]['id'] if files else None


def download_or_create_users(service):
    file_id = get_users_file_id(service)
    if file_id:
        request = service.files().get_media(fileId=file_id)
        fh = io.FileIO(USER_FILE, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    else:
        with open(USER_FILE, 'w') as f:
            json.dump({}, f)
        upload_users(service)


def upload_users(service):
    file_id = get_users_file_id(service)
    media = MediaFileUpload(USER_FILE, mimetype='application/json')
    if file_id:
        service.files().update(fileId=file_id, media_body=media).execute()
    else:
        service.files().create(body={'name': 'users.json'}, media_body=media).execute()


class LoginApp:
    def __init__(self, master, on_success=None):
        self.master = master
        self.on_success = on_success

        master.title("Вход / Регистрация")
        master.configure(bg='#E0F7FA')
        master.resizable(False, False)
        w, h = 400, 220
        x = (master.winfo_screenwidth() - w) // 2
        y = (master.winfo_screenheight() - h) // 2
        master.geometry(f"{w}x{h}+{x}+{y}")

        style = ttk.Style(master)
        style.theme_use('clam')
        style.configure('RoundedEntry.TEntry',
                        fieldbackground='white',
                        background='white',
                        bordercolor='#A0CFEF',
                        lightcolor='#A0CFEF',
                        darkcolor='#A0CFEF',
                        borderwidth=1,
                        relief='flat',
                        padding=6)
        style.configure('Accent.TButton',
                        font=('Helvetica', 11, 'bold'),
                        foreground='white',
                        background='#4A90E2',
                        padding=6)
        style.map('Accent.TButton',
                background=[('active', '#367BD3')])

        frame = tk.Frame(master, bg='#E0F7FA')
        frame.pack(expand=True, padx=20, pady=20)

        lbl_font = ('Helvetica', 12)
        entry_width = 20

        tk.Label(frame, text="Логин:", bg='#E0F7FA', font=lbl_font).grid(row=0, column=0, sticky='e', pady=8)
        tk.Label(frame, text="Пароль:", bg='#E0F7FA', font=lbl_font).grid(row=1, column=0, sticky='e', pady=8)

        self.username = ttk.Entry(frame, width=entry_width, style='RoundedEntry.TEntry', font=('Helvetica', 12))
        self.password = ttk.Entry(frame, width=entry_width, style='RoundedEntry.TEntry', font=('Helvetica', 12), show='*')

        self.username.grid(row=0, column=1, padx=10)
        self.password.grid(row=1, column=1, padx=10)

        btn_frame = tk.Frame(frame, bg='#E0F7FA')
        btn_frame.grid(row=2, column=0, columnspan=2, pady=15)

        ttk.Button(btn_frame, text="Войти", style='Accent.TButton', command=self.login).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Регистрация", style='Accent.TButton', command=self.register).pack(side='left')

        try:
            self.service = build('drive', 'v3', credentials=authorize())
            download_or_create_users(self.service)
        except Exception as e:
            print("Ошибка подключения:", e)
            CustomWindow.file_error(e)
            return

    def login(self):
        name = self.username.get().strip()
        pwd = self.password.get().strip()
        if not name or not pwd:
            CustomWindow.show("Ошибка", "Заполните все поля!", resource_path('img/frog2.png'))
            return
        if name == "admin" and pwd == "admin":
            CustomWindow.show("Успешно", "Вход как администратор!", resource_path('img/frog6.png'))
            if self.on_success:
                self.master.destroy()
                self.on_success(username="admin", stars=0, is_admin=True)
            return

        with open(USER_FILE, 'r') as f:
            users = json.load(f)

        user_data = users.get(name)
        if isinstance(user_data, dict) and user_data.get("password") == hash_password(pwd):
            stars = user_data.get("stars", 0)
            CustomWindow.show("Успешно", "Вход выполнен!", icon_path=resource_path('img/frog6.png'))
            if self.on_success:
                self.master.destroy()
                self.on_success(username=name, stars=stars)
        else:
            CustomWindow.show("Ошибка", "Неверный логин или пароль", icon_path=resource_path('img/frog2.png'))

    def register(self):
        name = self.username.get().strip()
        pwd = self.password.get().strip()
        if not name or not pwd:
            CustomWindow.show("Ошибка", "Заполните все поля!", icon_path=resource_path('img/frog4.png'))
            return
        with open(USER_FILE, 'r') as f:
            users = json.load(f)
        if name in users:
            CustomWindow.show("Ошибка", "Пользователь уже существует", icon_path=resource_path('img/frog2.png'))
        else:
            users[name] = {
                "password": hash_password(pwd),
                "stars": 0
            }
            with open(USER_FILE, 'w') as f:
                json.dump(users, f)
            upload_users(self.service)
            CustomWindow.show("Успешно", "Пользователь зарегистрирован!", icon_path=resource_path('img/frog6.png'))


if __name__ == "__main__":
    root = tk.Tk()
    icon = tk.PhotoImage(file=resource_path('img/frog6.png'))
    root.iconphoto(False, icon)
    app = LoginApp(root)
    root.mainloop()
