
## Запуск

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env      
.venv/bin/python main.py
```

- Swagger UI: <http://127.0.0.1:8080/swagger>
- ReDoc:      <http://127.0.0.1:8080/redoc>
- OpenAPI:    <http://127.0.0.1:8080/swagger.json>

## Тесты

```bash
.venv/bin/python -m pytest -q
```

```text
LR7/
├── api/              # роуты (auth, accounts, categories, transactions, budgets, analytics)
├── clients/          # репозитории и инициализация БД
├── controllers/      # бизнес-логика, валидация инвариантов
├── models/           # SQLAlchemy + Pydantic
├── shared/           # ошибки, утилиты, общие схемы ответов
├── tests/            # API + unit тесты
├── main.py           # точка входа
└── requirements.txt
```
