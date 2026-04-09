# ai_client.py

import random
import time
from together import Together

TOGETHER_API_KEY = ""

client = Together(api_key=TOGETHER_API_KEY)

def generate_text_from_ai(topic, lang):
    """Генерация короткого текста через Together AI"""
    try:
        random.seed(time.time())

        response = client.chat.completions.create(
            model="meta-llama/Llama-3.3-70B-Instruct-Turbo",
            messages=[{"role": "user", "content": f"Сгенерируй предложения на тему '{topic}'. Кроме самих предложений ничего не пиши. Язык {lang}. Количество символов от 250 до 300."}],
            temperature=0.9,
            top_p=0.85,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print(f"[AI Client] Ошибка API: {e}")
        return None
    
def build_prompt(topic, level):
    if level == 1:
        return f"{topic}. Простые предложения, без вопросов и восклицаний, простые слова."
    elif level == 2:
        return f"{topic}. Предложения средней сложности. Используй запятые, восклицания, вопросительные предложения."
    else:
        return f"{topic}. Сложные предложения, со знаками препинания, цифрами и кавычками, сложные слова."

