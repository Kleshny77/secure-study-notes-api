## Контекст
Реализация практики P07 — Контейнеризация и базовый харднинг. Необходимо было собрать минимальный образ приложения и применить базовый харднинг контейнера, чтобы артефакт был воспроизводим, безопаснее по умолчанию и проверяем тестами/сканами.

## Что сделано

### C1. Dockerfile (multi-stage, size) ★★2

**Multi-stage build:**
- Стадия `build`: установка зависимостей, запуск тестов, создание wheels
- Стадия `runtime`: минимальный образ только с production зависимостями

**Оптимизация размера:**
- Базовый образ: `python:3.12-slim` (закреплена версия)
- Использование wheels для передачи зависимостей между стадиями
- Удаление временных зависимостей (gcc только в build стадии)
- `--no-cache-dir` для pip
- Кэширование слоёв через `--mount=type=cache`
- Удаление списков apt после установки

**Адаптация под сервис:**
- Dockerfile оптимизирован для FastAPI приложения Study Notes API
- Создание директорий для SQLite DB и uploads
- Правильные права на файлы (chown app:app)

**Проверка в CI:**
- `docker history` для анализа слоёв
- Проверка размера образа

### C2. Container Security ★★2

**Базовые требования ★1:**
- ✅ Контейнер работает не от root (USER app)
- ✅ HEALTHCHECK присутствует (curl на /health endpoint)
- ✅ Read-only файловая система где возможно

**Дополнительный харднинг ★★2:**
- ✅ Ограничение capabilities: `cap_drop: ALL`, `cap_add: NET_BIND_SERVICE`
- ✅ `no-new-privileges: true` (запрет повышения привилегий)
- ✅ Read-only файловая система (`read_only: true`)
- ✅ tmpfs для /tmp и /var/tmp (временные файлы в памяти)
- ✅ Проверка харднинга в CI

### C3. Compose/локальный запуск ★1

**docker-compose.yml:**
- Минимальный сервис приложения
- Настройка портов и переменных окружения
- Healthcheck конфигурация
- Volumes для данных (uploads, database)
- Все настройки безопасности из C2

**Локальный запуск:**
- `docker compose up` поднимает приложение
- Makefile с командами: build, up, down, test, lint, scan

### C4. Сканирование образа (Trivy/Hadolint) ★★2

**Hadolint:**
- Встроен в CI (hadolint-action@v3.1.0)
- Конфигурация `.hadolint.yml` с игнорированием известных правил
- Проверка при каждом PR и push

**Trivy:**
- Встроен в CI (trivy-action@master)
- Сканирование на CRITICAL, HIGH, MEDIUM уязвимости
- Формат SARIF для GitHub Security
- Кастомные политики через `.trivyignore`
- Отчёты сохраняются как артефакты CI (30 дней)
- Загрузка результатов в GitHub Security

### C5. Контейнеризация своего приложения ★★2

**Собственный сервис:**
- Study Notes API (FastAPI) полностью контейнеризирован
- Запускается через `docker compose up`
- Доступен по HTTP на порту 8000
- Интеграция с CI/CD (полная проверка в GitHub Actions)

**Файлы:**
- `Dockerfile` — multi-stage build
- `docker-compose.yml` — локальный запуск
- `.dockerignore` — оптимизирован
- `.hadolint.yml` — конфигурация линтера
- `.trivyignore` — политики сканера
- `Makefile` — команды для разработки

## Как проверял(а)
- [x] `docker build -t study-notes-api:latest .` — образ собирается
- [x] `docker compose up` — приложение запускается
- [x] `docker history` — слои оптимизированы
- [x] `docker run --rm study-notes-api:latest id -u` — не root (проверка в CI)
- [x] Hadolint проходит без критичных ошибок
- [x] Trivy сканирование выполняется, отчёты сохраняются
- [x] Healthcheck работает (проверка в CI)
- [x] Security hardening проверяется в CI

## Доказательства

**Dockerfile:**
- Multi-stage build с оптимизацией
- Не root пользователь
- HEALTHCHECK настроен
- Закреплены версии

**docker-compose.yml:**
- Минимальный сервис с healthcheck
- Настройки безопасности (capabilities, read-only, tmpfs)

**CI/CD:**
- Hadolint и Trivy встроены
- Отчёты как артефакты
- Проверка non-root и security hardening

**Скрины/логи:**
- `docker history` — в CI
- `docker images` — размер образа в CI
- `docker compose up` — успешный запуск
- Отчёты сканеров — в артефактах CI

## Выбор базового образа

Выбран `python:3.12-slim` вместо `distroless` или `alpine`:
- **Slim**: баланс между размером и удобством (curl для healthcheck, стандартные утилиты)
- **Версия закреплена**: `python:3.12-slim` для воспроизводимости
- **Оптимизация**: multi-stage build минимизирует финальный размер

## Оптимизации

1. **Размер образа**: использование wheels, удаление build зависимостей
2. **Безопасность**: не root, ограничение capabilities, read-only FS
3. **Воспроизводимость**: закреплены версии, --no-cache-dir
4. **Производительность**: кэширование слоёв, оптимизация порядка команд

