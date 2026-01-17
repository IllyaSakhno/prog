# Локальний чат-бот (DialoGPT)

Коротко: простий CLI-чатбот на основі `microsoft/DialoGPT-small`.

Швидкий старт:

1. Створіть віртуальне середовище (рекомендується):

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Встановіть залежності:

```bash
pip install -r requirements.txt
```

3. Запустіть бота:

```bash
python gpt.py
```

Примітки:
- Перший запуск завантажить модель з Hugging Face — потрібне інтернет-з'єднання.
- Якщо виникають проблеми з установкою `torch` на Windows, зверніться до офіційної інструкції: https://pytorch.org
