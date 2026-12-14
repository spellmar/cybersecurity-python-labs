# Лабораторна робота №3. Облік подій автентифікації (варіант 4)
Web API на FastAPI з базою SQLite. Один запис описує кількість подій певного типу за навчальний інтервал (одиниця: events, поріг: 20).
## Встановлення
```bash
pip install -r requirements.txt
```
## Початкове заповнення бази
```bash
python -m labs.lab03.seed
```
## Запуск API
```bash
python -m uvicorn labs.lab03.main:app --reload --host 127.0.0.1 --port 8000
```
Документація: http://127.0.0.1:8000/docs
## Приклади запитів
```bash
curl -i "http://127.0.0.1:8000/ping"
curl -i "http://127.0.0.1:8000/records?category_id=1&status=new&limit=5&offset=0"
curl -i -X POST "http://127.0.0.1:8000/records" -H "Content-Type: application/json" -d '{"code":"V04-TEST","title":"Тестовий запис","category_id":1,"value":7,"status":"new"}'
```
## Перевірка коду
```bash
python -m ruff check labs/lab03
python -m ruff format --check labs/lab03
```