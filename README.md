# Ұстаз AI

Веб-приложение (Flask) для учителей казахского языка и литературы.

## Как запустить

1. Скачать проект и перейти в папку:

   ```bash
   git clone https://github.com/ademaabsamat/Ustaz-ai.git
   cd Ustaz-ai
   ```

2. Один раз создать окружение и установить зависимости (нужен Python 3.9 или новее):

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

   На Windows (при установке Python отметьте **Add Python to PATH**):

   ```bat
   python -m venv .venv
   .venv\Scripts\pip install -r requirements.txt
   ```

   Папку `.venv` с другого компьютера не копируйте — создайте заново.

3. Создать в папке проекта файл `llm_config.json` с ключом Gemini
   (ключ берётся на https://aistudio.google.com/apikey):

   ```json
   {"gemini_api_key": "ВАШ_КЛЮЧ"}
   ```

   Необязательно: можно добавить запасные `"groq_api_key"` и `"openrouter_api_key"`.
   Файл не попадает в git — ключ никому не отправляйте.
   В Блокноте Windows при сохранении выберите тип «Все файлы» и кодировку UTF-8,
   иначе получится `llm_config.json.txt`.

4. Запустить:

   ```bash
   .venv/bin/python app.py
   ```

   На Windows: `.venv\Scripts\python app.py`

5. Открыть в браузере http://localhost:5050

Остановить сервер — `Ctrl+C`.

Другой порт:

- macOS / Linux: `PORT=8000 .venv/bin/python app.py`
- Windows (PowerShell): `$env:PORT=8000; .venv\Scripts\python app.py`
