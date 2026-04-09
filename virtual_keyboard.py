import tkinter as tk

class VirtualKeyboard(tk.Canvas):
    def __init__(self, parent, language='русский'):
        super().__init__(parent, bg='#E0F7FA', highlightthickness=0)
        self.language = language
        self.key_rects = {}
        self.create_keyboard()

    def create_keyboard(self):
        if self.language == 'русский':
            keys = [
                ["ё", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "Backspace"],
                ["Tab", "й", "ц", "у", "к", "е", "н", "г", "ш", "щ", "з", "х", "ъ", "\\"],
                ["Caps", "ф", "ы", "в", "а", "п", "р", "о", "л", "д", "ж", "э", "Enter"],
                ["Shift", "я", "ч", "с", "м", "и", "т", "ь", "б", "ю", ". ,", "Shift"],
                [" "],
            ]
        else:
            keys = [
                ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "Backspace"],
                ["Tab", "q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "[", "]", "\\"],
                ["Caps", "a", "s", "d", "f", "g", "h", "j", "k", "l", ";", "'", "Enter"],
                ["Shift", "z", "x", "c", "v", "b", "n", "m", ",", ".", "/", "Shift"],
                [" "],
            ]

        canvas_padding = 10
        key_height = 50
        spacing = 5
        self._shift_count = 0

        # Шаг 1: вычисляем ширину всех строк
        row_widths = []
        max_row_width = 0

        for row in keys:
            row_width = 0
            for key in row:
                if key == " ":
                    width = 300
                elif key.lower() == "tab":
                    width = 70
                elif key.lower() == "caps":
                    width = 90
                elif key.lower() == "shift":
                    width = 110
                elif key.lower() == "backspace":
                    width = 60
                elif len(key) > 3:
                    width = 90
                else:
                    width = 50
                row_width += width + spacing
            row_width -= spacing
            row_widths.append(row_width)
            max_row_width = max(max_row_width, row_width)

        # Шаг 2: отрисовка клавиш
        y_start = 10
        for row_index, row in enumerate(keys):
            row_width = row_widths[row_index]
            x = (max_row_width - row_width) // 2

            for key in row:
                if key == " ":
                    width = 300
                elif key.lower() == "tab":
                    width = 70
                elif key.lower() == "caps":
                    width = 90
                elif key.lower() == "shift":
                    width = 110
                elif key.lower() == "backspace":
                    width = 60
                elif len(key) > 3:
                    width = 90
                else:
                    width = 50

                rect = self.create_rectangle(
                    x, y_start, x + width, y_start + key_height,
                    fill="white", outline="#A0CFEF", width=2
                )

                label = (
                    "⟵" if key.lower() == "backspace"
                    else "SPACE" if key == " "
                    else key.upper()
                )

                text = self.create_text(
                    x + width // 2,
                    y_start + key_height // 2,
                    text=label,
                    font=("Helvetica", 12)
                )

                kl = key.lower()
                if kl == "shift":
                    dict_key = f"shift_{'l' if self._shift_count == 0 else 'r'}"
                    self._shift_count += 1
                else:
                    dict_key = kl

                self.key_rects[dict_key] = (rect, text)
                x += width + spacing

            y_start += key_height + spacing

        # Шаг 3: устанавливаем ширину Canvas
        self.config(width=max_row_width + 2 * canvas_padding, height=y_start)

    def highlight_key(self, char):
        for rect_id, _ in self.key_rects.values():
            self.itemconfig(rect_id, fill="white")

        if char == ' ' and ' ' in self.key_rects:
            self.itemconfig(self.key_rects[' '][0], fill='yellow')
            return
        shift_symbols = {
            'русский': {
                '!': '1', '"': '2', '№': '3', ';': '4', '%': '5',
                ':': '6', '?': '7', '*': '8', '(': '9', ')': '0'
            },
            'английский': {
                '!': '1', '@': '2', '#': '3', '$': '4', '%': '5',
                '^': '6', '&': '7', '*': '8', '(': '9', ')': '0',
                '_': '-', '+': '=', '{': '[', '}': ']', '|': '\\',
                ':': ';', '"': "'", '<': ',', '>': '.', '?': '/'
            }
        }

        lang_key = 'английский' if self.language.lower().startswith('анг') else 'русский'
        layout = shift_symbols.get(lang_key, {})

        # Если символ требует Shift
        if char in layout:
            base_key = layout[char]
            if base_key in self.key_rects:
                self.itemconfig(self.key_rects[base_key][0], fill='yellow')
            if "shift_l" in self.key_rects:
                self.itemconfig(self.key_rects["shift_l"][0], fill='yellow')
            return

        # Верхний регистр (заглавная буква)
        if char.isalpha() and char.isupper():
            key = char.lower()
            if key in self.key_rects:
                self.itemconfig(self.key_rects[key][0], fill='yellow')
            if "shift_l" in self.key_rects:
                self.itemconfig(self.key_rects["shift_l"][0], fill='yellow')
            return

        if self.language == 'русский' and char in (',', '.'):
            if ". ," in self.key_rects:
                self.itemconfig(self.key_rects[". ,"][0], fill='yellow')
            # Shift нужен только для запятой
            if char == ',' and "shift_r" in self.key_rects:
                self.itemconfig(self.key_rects["shift_r"][0], fill='yellow')
            return

        # Обычный символ
        key = char.lower()
        if key in self.key_rects:
            self.itemconfig(self.key_rects[key][0], fill='yellow')

