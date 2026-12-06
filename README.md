# Ұстаз AI

Веб-приложение (Flask) для учителей казахского языка и литературы.

## Как запустить

1. Скачать проект и перейти в папку:

   ```bash
   git clone https://github.com/ademaabsamat/Ustaz-ai.git
   cd Ustaz-ai
   ```

2. Один раз создать окружение и установить зависимости (нужен Python 3):

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

   На Windows: `.venv\Scripts\pip install -r requirements.txt`

3. Создать в папке проекта файл `llm_config.json` с ключом Gemini
   (ключ берётся на https://aistudio.google.com/apikey):

   ```json
   {"gemini_api_key": "ВАШ_КЛЮЧ"}
   ```

   Необязательно: можно добавить запасные `"groq_api_key"` и `"openrouter_api_key"`.
   Файл не попадает в git — ключ никому не отправляйте.

4. Запустить:

   ```bash
   .venv/bin/python app.py
   ```

   На Windows: `.venv\Scripts\python app.py`

5. Открыть в браузере http://localhost:5050

Остановить сервер — `Ctrl+C`. Другой порт: `PORT=8000 .venv/bin/python app.py`.
