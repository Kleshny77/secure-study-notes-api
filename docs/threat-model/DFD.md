# DFD.md — Data Flow Diagram для Study Notes

## Диаграмма потоков данных

```mermaid
graph TD
    %% External entities
    User[User<br/>Пользователь]

    %% Trust boundaries
    subgraph Edge["Trust Boundary: Edge"]
        WebAPI[Web API<br/>FastAPI Server]
        Auth[Auth Service<br/>JWT/AuthN]
    end

    subgraph Core["Trust Boundary: Core"]
        AppService[App Service<br/>Business Logic]
        Database[(Database<br/>SQLite/Postgres)]
    end

    %% Data flows
    User -->|F1: HTTPS<br/>credentials, requests| WebAPI
    WebAPI -->|F2: Internal<br/>auth tokens| Auth
    Auth -->|F3: Internal<br/>user context| WebAPI
    WebAPI -->|F4: Internal<br/>CRUD operations| AppService
    AppService -->|F5: SQL<br/>notes, tags, queries| Database
    Database -->|F6: SQL<br/>query results| AppService
    AppService -->|F7: Internal<br/>response data| WebAPI
    WebAPI -->|F8: HTTPS<br/>JSON responses| User

    %% Styling
    classDef external fill:#e1f5fe
    classDef edge fill:#fff3e0
    classDef core fill:#f3e5f5
    classDef database fill:#e8f5e8

    class User external
    class WebAPI,Auth edge
    class AppService core
    class Database database
```

## Список потоков данных

| ID | Откуда → Куда | Канал/Протокол | Данные/PII | Комментарий |
|---|---|---|---|---|
| F1 | User → WebAPI | HTTPS | credentials, requests | Аутентификация и API запросы |
| F2 | WebAPI → Auth | Internal | auth tokens | Проверка токенов |
| F3 | Auth → WebAPI | Internal | user context | Контекст пользователя |
| F4 | WebAPI → AppService | Internal | CRUD operations | Бизнес-операции |
| F5 | AppService → Database | SQL | notes, tags, queries | Запросы к БД |
| F6 | Database → AppService | SQL | query results | Результаты запросов |
| F7 | AppService → WebAPI | Internal | response data | Данные ответа |
| F8 | WebAPI → User | HTTPS | JSON responses | Ответы клиенту |

## Компоненты системы

- **User**: Внешний пользователь системы
- **WebAPI**: FastAPI сервер, точка входа
- **Auth Service**: Сервис аутентификации (JWT)
- **App Service**: Бизнес-логика (CRUD заметок/тегов)
- **Database**: Хранилище данных (SQLite/Postgres)

## Trust Boundaries

- **Edge**: WebAPI + Auth (внешняя зона)
- **Core**: AppService + Database (внутренняя зона)
