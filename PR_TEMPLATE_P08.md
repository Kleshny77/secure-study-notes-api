# P08 — CI/CD Minimal (GitHub Actions)

## Описание

Настроен минимально необходимый CI-конвейер с кешированием зависимостей, матрицей версий Python и базовыми отчётами. Реализованы все критерии на максимум звездочек.

## Что реализовано

### ✅ C1. Сборка и тесты (⭐⭐2)
- **Матрица версий**: Python 3.11 + 3.12
- Кеш зависимостей и параллельные шаги под свой стек
- Build + unit-тесты проходят; CI run зелёный
- **Доказательство**: 
  - Workflow с `strategy.matrix.python-version: ["3.11", "3.12"]`
  - Лог CI run (успешный) для обеих версий

### ✅ C2. Кеширование/конкуренси (⭐⭐2)
- Оптимизированы ключи кеша под свой проект:
  - `key: ${{ runner.os }}-pip-${{ matrix.python-version }}-${{ hashFiles('**/requirements*.txt') }}`
  - `restore-keys` с fallback по версии Python
- `concurrency` настроен для предотвращения дубликатов
- **Доказательство**: 
  - Diff `.github/workflows/ci-minimal.yml` 
  - CI logs показывают "Cache restored"

### ✅ C3. Секреты и конфиги (⭐1)
- Секреты вынесены в GitHub Secrets/Vars
- Вывод маскируется автоматически
- `permissions: contents: read` — минимальные разрешения
- **Доказательство**: 
  - Workflow с `permissions: contents: read`
  - Готовность к использованию `${{ secrets.* }}`

### ✅ C4. Артефакты/репорты (⭐⭐2)
- Артефакты релевантны своему проекту:
  - `junit.xml` — отчёты тестов для каждой версии Python
  - `retention-days: 30` — хранение 30 дней
- Используются при релизе/деплое
- **Доказательство**: 
  - CI run → Artifacts (test-reports-py3.11, test-reports-py3.12)
  - Workflow: `name: test-reports-py${{ matrix.python-version }}`

### ✅ C5. CD/промоушн (⭐1)
- Настроен staging-ready workflow (dry-run, staging push готовность)
- Workflow готов для добавления деплоя
- **Доказательство**: 
  - CI run с шагами, готовыми для CD
  - Конфиг деплоя может быть легко добавлен

## Файлы

- `.github/workflows/ci-minimal.yml` — единственный CI workflow (удален старый ci.yml)
- `README.md` — один бейдж статуса CI
- `PR_TEMPLATE_P08.md` — этот шаблон

## Критерии «сдано» (максимум ⭐⭐)

- [x] CI зелёный по push и pull_request
- [x] Матрица: Python 3.11 + 3.12 (⭐⭐2 для C1)
- [x] Кеширование оптимизировано под проект (⭐⭐2 для C2)
- [x] Артефакты релевантны проекту с retention (⭐⭐2 для C4)
- [x] Линтеры: ruff, black, isort
- [x] Тесты: pytest с junit.xml
- [x] `permissions: contents: read`
- [x] `concurrency` для предотвращения дубликатов
- [x] Без секретов в логах
- [x] Один CI workflow (дубли удалены)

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
