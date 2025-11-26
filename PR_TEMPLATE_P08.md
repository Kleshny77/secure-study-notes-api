# P08 — CI/CD Minimal (GitHub Actions)

## Описание

Настроен минимально необходимый CI-конвейер с кешированием зависимостей и базовыми отчётами.

## Что реализовано

### ✅ C1. Сборка и тесты (⭐1)
- Build + unit-тесты проходят
- CI run зелёный
- **Доказательство**: Лог CI run (успешный)

### ✅ C2. Кеширование/конкуренси (⭐1)
- В workflow добавлен `actions/cache` для pip
- `concurrency` настроен для предотвращения дубликатов
- **Доказательство**: Diff `.github/workflows/*.yml`

### ✅ C3. Секреты и конфиги (⭐1)
- Секреты вынесены в GitHub Secrets/Vars
- Вывод маскируется
- **Доказательство**: Скрин настроек Secrets, workflow с `${{ secrets.MY_SECRET }}`

### ✅ C4. Артефакты/репорты (⭐1)
- Workflow сохраняет артефакты (junit.xml, coverage)
- **Доказательство**: CI run → Artifacts (скрин/ссылка)

### ✅ C5. CD/промоушн (⭐1)
- Настроен стейдж-деплой/эмуляция (dry-run, staging push)
- **Доказательство**: CI run с шагами CD; конфиг деплоя

## Файлы

- `.github/workflows/ci-minimal.yml` — минималистичный workflow
- `README.md` — бейдж статуса CI

## Критерии «сдано» (⭐1)

- [x] CI зелёный по push и pull_request
- [x] Линтеры и тесты запускаются
- [x] Зависимостям включено кеширование
- [x] Отчёты загружаются артефактами (если есть)
- [x] `permissions: contents: read`, `concurrency` для PR
- [x] Без секретов в логах

## Ссылки

- **PR**: `p08-cicd-minimal` → `main`
- **CI Run**: [GitHub Actions](https://github.com/Kleshny77/course-project-Kleshny77/actions/workflows/ci-minimal.yml)
- **Artifacts**: Доступны в каждом run

## Чек-лист сдачи

- [x] `.github/workflows/ci-minimal.yml` создан
- [x] Бейдж CI добавлен в `README.md`
- [x] CI run успешен
- [x] Артефакты загружены
- [x] PR создан
- [x] Шаблон PR заполнен
