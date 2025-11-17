import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import json
import os
import requests

CONFIG_FILE = "config.json"
MODELS = [
    "mistralai/mistral-7b-instruct:free",
    "meta-llama/llama-3-8b-instruct:free",
    "google/gemma-7b-it:free"
]

class PortfolioProjectGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("💼 Генератор портфолио-проектов")
        self.root.geometry("850x700")
        self.api_key = self.load_api_key()

        if not self.api_key:
            self.ask_for_api_key()
        else:
            self.build_ui()

    def load_api_key(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return json.load(f).get("openrouter_api_key")
            except:
                return None
        return None

    def save_api_key(self, key):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"openrouter_api_key": key}, f)

    def ask_for_api_key(self):
        key = simpledialog.askstring(
            "🔑 OpenRouter API Key",
            "Зарегистрируйтесь на https://openrouter.ai — ключ бесплатный.\nВведите API-ключ:"
        )
        if key:
            self.api_key = key
            self.save_api_key(key)
            self.build_ui()
        else:
            self.root.quit()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f9fafb")
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), background="#f9fafb")
        style.configure("TLabel", background="#f9fafb", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Accent.TButton", foreground="white", background="#7c3aed")
        style.map("Accent.TButton", background=[("active", "#6d28d9")])

        # Заголовок
        ttk.Label(self.root, text="💼 Генератор портфолио-проектов", style="Header.TLabel").pack(pady=(20, 5))
        ttk.Label(self.root, text="Получите персонализированные идеи для проектов на Python",
                  foreground="#6b7280", background="#f9fafb").pack()

        # Форма
        form_frame = ttk.Frame(self.root)
        form_frame.pack(fill=tk.X, padx=30, pady=20)

        # Уровень
        ttk.Label(form_frame, text="Ваш уровень:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.level_var = tk.StringVar(value="Начинающий")
        ttk.Combobox(form_frame, textvariable=self.level_var,
                    values=["Начинающий", "Средний", "Продвинутый"],
                    state="readonly", width=20).grid(row=0, column=1, padx=(10, 0))

        # Интересы
        ttk.Label(form_frame, text="Интересы:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.interests = {
            "Веб": tk.BooleanVar(),
            "Данные": tk.BooleanVar(value=True),
            "GUI": tk.BooleanVar(value=True),
            "ИИ": tk.BooleanVar(),
            "Игры": tk.BooleanVar(),
            "Системное": tk.BooleanVar(),
            "Мобильное": tk.BooleanVar()
        }
        interest_frame = ttk.Frame(form_frame)
        interest_frame.grid(row=1, column=1, padx=(10, 0), sticky=tk.W)
        for i, (name, var) in enumerate(self.interests.items()):
            ttk.Checkbutton(interest_frame, text=name, variable=var).grid(row=i//3, column=i%3, sticky=tk.W, padx=(0, 10))

        # Цель
        ttk.Label(form_frame, text="Цель:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.goal_var = tk.StringVar(value="Портфолио")
        ttk.Combobox(form_frame, textvariable=self.goal_var,
                    values=["Портфолио", "Практика", "Собеседование", "Хакатон"],
                    state="readonly", width=20).grid(row=2, column=1, padx=(10, 0))

        # Модель
        ttk.Label(form_frame, text="Модель:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.model_var = tk.StringVar(value=MODELS[0])
        ttk.Combobox(form_frame, textvariable=self.model_var, values=MODELS, state="readonly", width=30).grid(row=3, column=1, padx=(10, 0))

        # Кнопка
        gen_btn = ttk.Button(self.root, text="✨ Сгенерировать идеи", command=self.generate_ideas, style="Accent.TButton")
        gen_btn.pack(pady=10)

        # Результат
        self.result_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 10))
        self.result_area.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 15))

        # Нижняя панель
        bottom = ttk.Frame(self.root)
        bottom.pack(fill=tk.X, padx=30, pady=(0, 15))
        ttk.Button(bottom, text="📋 Скопировать всё", command=self.copy_result).pack(side=tk.RIGHT)

    def get_selected_interests(self):
        return [name for name, var in self.interests.items() if var.get()]

    def generate_ideas(self):
        interests = self.get_selected_interests()
        if not interests:
            messagebox.showwarning("Внимание", "Выберите хотя бы один интерес!")
            return

        self.result_area.config(state=tk.NORMAL)
        self.result_area.delete("1.0", tk.END)
        self.result_area.insert("1.0", "Генерация идей... (10–30 секунд)")
        self.result_area.config(state=tk.DISABLED)
        self.root.update()

        try:
            prompt = f"""Ты — наставник по карьере для студентов IT.
Пользователь: уровень = {self.level_var.get()}, интересы = {', '.join(interests)}, цель = {self.goal_var.get()}.
Предложи 3 идеи для Python-проектов.
Для каждой укажи:
- Название
- Краткое описание
- Технологии (только стандартная библиотека или популярные, но простые в установке)
- Уровень сложности
- Почему это хорошо для портфолио
Ответ дай в чёткой структуре, без лишнего текста."""

            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "https://github.com/your-username/portfolio-project-generator",
                    "X-Title": "Portfolio Project Generator",
                },
                json={
                    "model": self.model_var.get(),
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=60
            )
            response.raise_for_status()
            ideas = response.json()["choices"][0]["message"]["content"].strip()

            self.result_area.config(state=tk.NORMAL)
            self.result_area.delete("1.0", tk.END)
            self.result_area.insert("1.0", ideas)
            self.result_area.config(state=tk.DISABLED)

        except Exception as e:
            self.result_area.config(state=tk.NORMAL)
            self.result_area.delete("1.0", tk.END)
            self.result_area.insert("1.0", f"❌ Ошибка:\n{e}")
            self.result_area.config(state=tk.DISABLED)

    def copy_result(self):
        text = self.result_area.get("1.0", tk.END).strip()
        if text and not text.startswith("Генерация"):
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("Готово", "Идеи скопированы!")

if __name__ == "__main__":
    root = tk.Tk()
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = PortfolioProjectGenerator(root)
    root.mainloop()