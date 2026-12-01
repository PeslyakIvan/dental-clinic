# Система управления стоматологией — микросервисная архитектура

Учебный проект: веб-система для автоматизации работы стоматологической клиники. Проект переработан из монолитного Flask-приложения в микросервисную архитектуру с API Gateway, отдельными сервисами и изолированными базами данных.

## TL;DR

- **Архитектура**: API Gateway + 3 микросервиса + 3 изолированные SQLite-БД (Database per Service).
- **Стек**: Python, FastAPI (сервисы), Flask + Jinja2 (Gateway/UI), SQLite, SQLAlchemy, JWT.
- **MVP**: авторизация, управление пациентами и врачами, запись на приём с проверкой пересечений слотов, каталог услуг, фиксация лечения/счёт.
- **Запуск**: `python run_local.py` — поднимает всю систему одной командой, seed-данные создаются автоматически.

## Быстрый старт

```bash
python run_local.py
```

Скрипт:
- создаёт `.venv` и устанавливает зависимости всех модулей;
- создаёт `.env` (если `.env` отсутствует);
- запускает 4 процесса: users/appointments/billing/gateway;
- показывает ссылки и учётные данные; по `Ctrl+C` останавливает все процессы.

Каждый микросервис использует свою SQLite-базу (Database per Service):
- `services/users-service/users.db`
- `services/appointments-service/appointments.db`
- `services/billing-service/billing.db`

Логи: `.local-logs/`.

После запуска:

| Компонент | URL | Назначение |
|---|---|---|
| Gateway / UI | http://localhost:5000 | Веб-интерфейс |
| Users Service | http://localhost:8001/docs | Swagger API пользователей |
| Appointments Service | http://localhost:8002/docs | Swagger API записей |
| Billing Service | http://localhost:8003/docs | Swagger API услуг/лечения |

## Демо-учётные записи (seed)

| Роль | Логин | Пароль |
|---|---|---|
| Администратор | `admin` | `admin123` |
| Врач | `doctor` | `doctor123` |

## Структура репозитория

```text
.
├── README.md
├── requirements.md
├── run_local.py
├── .env                      # создаётся автоматически, в git не хранится
├── .gitignore
├── docs/
│   ├── README.md
│   ├── 01-business-requirements.md
│   ├── 02-architecture.md
│   ├── 03-risks.md
│   ├── 04-user-flows.md
│   ├── 05-data-model.md
│   ├── 06-testing-strategy.md
│   ├── 07-roadmap.md
│   ├── 08-use-cases.md
│   └── diagrams/
│       ├── src/
│       └── img/
├── gateway/                      # Flask UI + routing/auth proxy
├── services/
│   ├── users-service/            # Auth, patients, doctors, users.db
│   ├── appointments-service/     # Appointments, slot validation, appointments.db
│   └── billing-service/          # Services catalog, treatments, billing.db
└── legacy/                       # Старый монолит и нерелевантные файлы
```

## Архитектура

```mermaid
graph TD
    Client[Браузер / клиент] --> GW[API Gateway :5000]
    GW --> US[Users Service :8001]
    GW --> AS[Appointments Service :8002]
    GW --> BS[Billing Service :8003]

    US --> UDB[(users.db)]
    AS --> ADB[(appointments.db)]
    BS --> BDB[(billing.db)]

    AS -. "REST: проверка врача/пациента" .-> US
    BS -. "REST: проверка записи" .-> AS
```

## Документация

- [Оглавление docs](./docs/README.md)
- [Бизнес-требования](./docs/01-business-requirements.md)
- [Архитектура](./docs/02-architecture.md)
- [Риски](./docs/03-risks.md)
- [Пользовательские сценарии](./docs/04-user-flows.md)
- [Модель данных](./docs/05-data-model.md)
- [Стратегия тестирования](./docs/06-testing-strategy.md)
- [Дорожная карта](./docs/07-roadmap.md)
- [Use Case диаграммы](./docs/08-use-cases.md)

## Принципы реализации

- **Database per Service**: сервисы не делят БД и не импортируют модели друг друга. Каждый сервис использует свою SQLite-базу.
- **REST JSON**: межсервисное взаимодействие только через HTTP API.
- **JWT**: users-service выдаёт токен, gateway/сервисы проверяют доступ.
- **Проверка слотов**: appointments-service запрещает двойную запись врача на одно время (`UNIQUE` + проверка).
- **Seed data**: при старте создаются демо-пользователи, врачи, пациенты, услуги и пример записи.
