# Study Notes API

**Русский** · [English](README.en.md)

![CI](https://github.com/Kleshny77/secure-study-notes-api/actions/workflows/ci-minimal.yml/badge.svg)

FastAPI-сервис личных конспектов с аккаунтами, тегами и загрузкой изображений. Репозиторий объединяет практические задания курса «Разработка безопасного программного обеспечения». В нём есть API, тесты, требования безопасности и решения по архитектуре.

[Модель угроз](docs/threat-model/) · [Требования безопасности](docs/security-nfr/) · [Архитектурные решения](docs/adr/)

## Содержание
- [Требования окружения](#требования-окружения)
- [Установка и запуск](#установка-и-запуск)
- [Конфигурация](#конфигурация)
- [API](#api)
- [Тесты](#тесты)
- [Архитектура](#архитектура)
- [Безопасность](#безопасность)
- [Лицензия](#лицензия)

## Требования окружения
- Python >= 3.11
- Git
- make (опционально)

## Установка и запуск

### 1. Создание виртуального окружения
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
```

### 2. Установка зависимостей
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # для разработки
pre-commit install
```

### 3. Запуск приложения
Перед запуском задайте свой ключ подписи JWT. Сохраните его в хранилище секретов для этой среды и используйте тот же ключ при перезапуске.

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export DATABASE_URL="sqlite:///./study_notes.db"
uvicorn app.main:app --reload
```

Для Docker Compose передайте тот же ключ из окружения или из локального `.env`. Порт по умолчанию доступен только на этой машине.

Приложение будет доступно по адресу: `http://localhost:8000`

Документация API (Swagger): `http://localhost:8000/docs`

## Конфигурация

### Переменные окружения
- `SECRET_KEY` — обязательный ключ подписи JWT длиной от 32 байт. При пустом, коротком или прежнем учебном значении сервер останавливается на старте.
- `UPLOAD_DIR` - директория для загрузки файлов (по умолчанию: `./uploads`)

### База данных
По умолчанию используется SQLite (`study_notes.db`). База данных создаётся автоматически при первом запуске.

**Важно**: Секреты не хранятся в репозитории - используйте переменные окружения или GitHub Secrets.

## API

Базовый URL: `/api/v1`

### Аутентификация

#### Регистрация пользователя
```http
POST /api/v1/register
Content-Type: application/json

{
  "username": "user123",
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Вход в систему
```http
POST /api/v1/login
Content-Type: application/x-www-form-urlencoded

username=user123&password=securepassword123
```

Ответ:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Получение информации о текущем пользователе
```http
GET /api/v1/me
Authorization: Bearer <token>
```

### Заметки (Notes)

Все операции с заметками требуют аутентификации.

#### Создание заметки
```http
POST /api/v1/notes
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Моя заметка",
  "body": "Содержимое заметки",
  "tag_names": ["python", "fastapi"]
}
```

#### Получение всех заметок
```http
GET /api/v1/notes
Authorization: Bearer <token>
```

#### Получение заметок по тегу
```http
GET /api/v1/notes?tag=python
Authorization: Bearer <token>
```

#### Получение заметки по ID
```http
GET /api/v1/notes/{note_id}
Authorization: Bearer <token>
```

#### Обновление заметки
```http
PUT /api/v1/notes/{note_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Обновлённый заголовок",
  "body": "Обновлённое содержимое",
  "tag_names": ["updated"]
}
```

#### Удаление заметки
```http
DELETE /api/v1/notes/{note_id}
Authorization: Bearer <token>
```

### Теги (Tags)

#### Создание тега
```http
POST /api/v1/tags
Content-Type: application/json

{
  "name": "python"
}
```

#### Получение всех тегов
```http
GET /api/v1/tags
```

#### Получение тега по ID
```http
GET /api/v1/tags/{tag_id}
```

#### Обновление тега
```http
PUT /api/v1/tags/{tag_id}
Content-Type: application/json

{
  "name": "updated_tag"
}
```

#### Удаление тега
```http
DELETE /api/v1/tags/{tag_id}
```

### Загрузка файлов

#### Загрузка изображения
```http
POST /upload
Content-Type: multipart/form-data

file: <binary>
```

Поддерживаемые форматы: PNG, JPEG, GIF (определяются по magic bytes).

### Формат ошибок

Все ошибки возвращаются в формате RFC 7807:
```json
{
  "type": "https://api.example.com/problems/http_error",
  "title": "HTTP Error",
  "status": 404,
  "detail": "Not found",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

## Тесты

### Запуск всех тестов
```bash
pytest -q
```

### Запуск с подробным выводом
```bash
pytest -v
```

### Запуск конкретного теста
```bash
pytest tests/test_mvp.py::test_create_note -v
```

### Проверка качества кода
```bash
ruff check --fix .
black .
isort .
pytest -q
pre-commit run --all-files
```

## Архитектура

### Структура проекта
```
.
├── app/
│   ├── main.py          # Точка входа, регистрация, логин
│   ├── routers.py       # API роутеры для заметок и тегов
│   ├── models.py        # SQLAlchemy модели
│   ├── schemas.py       # Pydantic схемы
│   ├── crud.py          # CRUD операции
│   ├── auth.py          # Аутентификация и авторизация
│   ├── database.py      # Конфигурация БД
│   ├── security.py      # Утилиты безопасности
│   ├── errors.py        # Обработка ошибок RFC 7807
│   └── upload.py        # Загрузка файлов
├── tests/
│   ├── test_mvp.py      # Тесты MVP функциональности
│   ├── conftest.py      # Конфигурация pytest
│   └── ...              # Другие тесты
├── docs/
│   └── adr/             # Архитектурные решения (ADR)
└── requirements.txt    # Зависимости
```

### Основные компоненты

- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **Pydantic** - валидация данных
- **JWT** - аутентификация через токены
- **Bcrypt** - хеширование паролей

## Безопасность

### Реализованные меры защиты

1. **Аутентификация**
   - JWT токены для аутентификации
   - Хеширование паролей с помощью bcrypt
   - Rate limiting для защиты от brute force (5 попыток за 5 минут)

2. **Авторизация**
   - Владелец может работать только со своими заметками
   - Проверка прав доступа на всех операциях

3. **Валидация и санитизация**
   - Валидация всех входных данных через Pydantic
   - Санитизация пользовательского ввода
   - Ограничения на размер данных (заголовок: 200 символов, тело: 10000 символов)

4. **Защита от SQL инъекций**
   - Использование SQLAlchemy ORM (параметризованные запросы)
   - Нет прямых SQL запросов

5. **Безопасная загрузка файлов**
   - Проверка magic bytes для определения типа файла
   - Защита от path traversal
   - Проверка на symlink атаки
   - UUID имена файлов

6. **Управление секретами**
   - Секреты хранятся в переменных окружения
   - Маскировка секретов в логах
   - Обязательная проверка ключа подписи JWT при старте

7. **Обработка ошибок**
   - RFC 7807 формат для всех ошибок
   - Защита от timing attacks при аутентификации
   - Correlation ID для отслеживания ошибок

8. **CORS**
   - Настроен CORS middleware

### Рекомендации для production

- Установите `SECRET_KEY` в переменных окружения
- Используйте PostgreSQL вместо SQLite
- Настройте HTTPS
- Используйте reverse proxy (nginx)
- Настройте мониторинг и логирование
- Регулярно обновляйте зависимости

## Архитектурные решения (ADR)

Документация архитектурных решений находится в `docs/adr/`:

- **ADR-001**: RFC 7807 формат для всех ошибок API
- **ADR-002**: Безопасная загрузка файлов с валидацией
- **ADR-003**: Управление секретами из переменных окружения

## Разработка

### Ветки и PR

- Рабочие ветки: `dev`, `p02-<short-topic>` (одна тема — один PR)
- PR открывается в `main` по шаблону
- Требование: зелёный статус CI

### Ритуал перед PR
```bash
ruff check --fix .
black .
isort .
pytest -q
pre-commit run --all-files
```

## CI/CD

В репозитории настроен workflow **CI** (GitHub Actions) — required check для `main`.

## Лицензия

MIT
