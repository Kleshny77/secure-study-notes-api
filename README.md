#  Study Notes

 Сервис для создания личных конспектов с тегами.

## Содержание
- [](#)
  - [Содержание](#содержание)
  - [Требования окружения](#требования-окружения)
  - [Установка и запуск](#установка-и-запуск)
  - [Конфигурация](#конфигурация)
  - [Тесты и качество](#тесты-и-качество)
  - [API (если применимо)](#api-если-применимо)
  - [Архитектура](#архитектура)
  - [Безопасность](#безопасность)
  - [Отладка CI](#отладка-ci)
  - [Лицензия](#лицензия)

## Требования окружения
- Python >= 3.10, Git, make (опционально).

## Установка и запуск
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
pre-commit install
pytest -q
```
Запуск приложения (если есть):
TBA

## Конфигурация
- Переменные среды: `APP_ENV`, `DB_URL` (пример).
- Секреты не храним в репозитории - используем GitHub Secrets/Environments.

## Тесты и качество
```bash
ruff check --fix . && black . && isort .
pytest -q
pre-commit run --all-files
```

## API
- Базовый URL: `/api/v1`
- **Заметки**: `CRUD /notes` - создание, чтение, обновление, удаление заметок
- **Теги**: `CRUD /tags` - создание, чтение, обновление, удаление тегов
- **Поиск**: `GET /notes?tag=` - получение заметок по тегу
- Коды ошибок и формат ответа:
```json
{ "code": "VALIDATION_ERROR", "message": "...", "details": {...} }
```

## Архитектура
- Слои/модули, зависимости, границы доверия. TBA

## Безопасность
- Валидация ввода, обработка ошибок, отсутствие IDOR, секреты вне кода.

## Отладка CI
- Смотрите вкладку Actions → последний Failed шаг.
- Типовые фиксы: `ruff --fix .`, `black .`, `isort .`, `pytest -q`.

## Лицензия
MIT

# SecDev Course Template

Стартовый шаблон для студенческого репозитория (HSE SecDev 2025).

## Быстрый старт
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
pre-commit install
uvicorn app.main:app --reload
```

## Ритуал перед PR
```bash
ruff check --fix .
black .
isort .
pytest -q
pre-commit run --all-files
```

### Ветки и PR (P02)
- Рабочие ветки: `p02-<short-topic>` (одна тема — один PR).
- PR открывается в `main` по шаблону, без прямых пушей в `main`.
- Требование: зелёный статус CI `CI / build`.

## Тесты
```bash
pytest -q
```

## CI
В репозитории настроен workflow **CI** (GitHub Actions) — required check для `main`.
Badge добавится автоматически после загрузки шаблона в GitHub.

## Контейнеры
```bash
docker build -t secdev-app .
docker run --rm -p 8000:8000 secdev-app
# или
docker compose up --build
```

## Эндпойнты
- `GET /health` → `{"status": "ok"}`
- `POST /items?name=...` — демо-сущность
- `GET /items/{id}`

## Формат ошибок
Все ошибки — JSON-обёртка:
```json
{
  "error": {"code": "not_found", "message": "item not found"}
}
```

См. также: `SECURITY.md`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml`.
