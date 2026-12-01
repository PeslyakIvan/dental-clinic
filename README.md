# Система управления стоматологией — микросервисная архитектура

Учебный проект: веб-система для автоматизации работы стоматологической клиники. Проект переработан из монолитного Flask-приложения в микросервисную архитектуру с API Gateway, отдельными сервисами и изолированными базами данных.

## TL;DR

- **Архитектура**: API Gateway + 3 микросервиса + 3 PostgreSQL (Database per Service).
- **Стек**: Python, FastAPI (сервисы), Flask + Jinja2 (Gateway/UI), PostgreSQL, SQLAlchemy, JWT, Docker Compose.
- **MVP**: авторизация, управление пациентами и врачами, запись на приём с проверкой пересечений слотов, каталог услуг, фиксация лечения/счёт.
- **Запуск**: `docker compose up --build` — поднимает всю систему одной командой, seed-данные создаются автоматически.

## Быстрый старт (Docker)

```bash
cp .env.example .env
docker compose up --build
```

## Быстрый локальный запуск без Docker

Для демонстрации без Docker Desktop можно запустить все сервисы локально одной командой. В этом режиме каждый микросервис автоматически использует свою SQLite-базу (Database per Service):

- `services/users-service/users.db`
- `services/appointments-service/appointments.db`
- `services/billing-service/billing.db`

```bash
python run_local.py
```

Скрипт:
- создаёт `.venv` и устанавливает зависимости всех модулей;
- создаёт `.env` из `.env.local.example` (если `.env` отсутствует);
- запускает 4 процесса: users/appointments/billing/gateway;
- показывает ссылки и учётные данные; по `Ctrl+C` останавливает все процессы.

Логи: `.local-logs/`. Docker-конфигурация (`docker-compose.yml`, PostgreSQL) сохранена без изменений.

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
├── REQUIREMENTS.md
├── docker-compose.yml
├── .env.example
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
│   ├── users-service/            # Auth, patients, doctors, users-db
│   ├── appointments-service/     # Appointments, slot validation, appointments-db
│   └── billing-service/          # Services catalog, treatments, billing-db
└── legacy/                       # Старый монолит и нерелевантные файлы
```

## Архитектура

```mermaid
graph TD
    Client[Браузер / клиент] --> GW[API Gateway :5000]
    GW --> US[Users Service :8001]
    GW --> AS[Appointments Service :8002]
    GW --> BS[Billing Service :8003]

    US --> UDB[(users-db)]
    AS --> ADB[(appointments-db)]
    BS --> BDB[(billing-db)]

    AS -. REST: проверка врача/пациента .-> US
    BS -. REST: проверка записи .-> AS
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

- **Database per Service**: сервисы не делят БД и не импортируют модели друг друга. В Docker — отдельные PostgreSQL; в локальном режиме без Docker — отдельные SQLite файлы.
- **REST JSON**: межсервисное взаимодействие только через HTTP API.
- **JWT**: users-service выдаёт токен, gateway/сервисы проверяют доступ.
- **Проверка слотов**: appointments-service запрещает двойную запись врача на одно время (`UNIQUE` + проверка).
- **Seed data**: при старте создаются демо-пользователи, врачи, пациенты, услуги и пример записи.
