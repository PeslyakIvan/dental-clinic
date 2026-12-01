# Техническое задание: Микросервисная система управления стоматологией

> Основной пакет документации вынесен в [`docs/`](./docs/README.md). Этот файл — краткое ТЗ/summary.

## 1. Бизнес-требования

Цель — автоматизация работы стоматологической клиники: учёт пациентов и врачей, авторизация, запись на приём, каталог услуг и фиксация оказанного лечения/счёта.

### Bounded contexts / микросервисы

1. **Users Service (`users-service`)** — auth/JWT, пользователи, роли, пациенты, врачи. БД: `users.db` (SQLite).
2. **Appointments Service (`appointments-service`)** — записи на приём, статусы, проверка слотов, проверка doctor/patient через users-service. БД: `appointments.db` (SQLite).
3. **Billing Service (`billing-service`)** — каталог услуг, treatments/счёт, проверка appointment через appointments-service. БД: `billing.db` (SQLite).
4. **API Gateway (`gateway`)** — единая точка входа, UI (Flask+Jinja), маршрутизация REST-запросов к сервисам.

## 2. Нефункциональные требования

- Database per Service — у каждого сервиса своя SQLite-база.
- Взаимодействие только через REST JSON.
- JWT-аутентификация; пароли хешируются.
- Запуск всей системы одной командой: `python run_local.py`.
- Seed/demo данные создаются автоматически при старте.

## 3. Риски 

| Риск | Влияние | Митигация |
|---|---|---|
| Двойная запись на один слот | Высокое | UNIQUE(doctor_id,date,time) + 409 Conflict |
| Недоступность зависимого сервиса | Высокое | Healthchecks, таймауты, 503 |
| Утечка данных/секретов | Критическое | Хеш паролей, JWT secret в env, RBAC |
| Несогласованность между сервисами | Среднее | REST-проверки ID, явные контракты |

Полный реестр: [docs/03-risks.md](./docs/03-risks.md).

## 4. UML-диаграммы

### 4.1 Use Case

```mermaid
flowchart LR
    Admin([Администратор])
    Doctor([Врач])
    subgraph System[Система стоматологии]
        UC1((Войти))
        UC2((Управлять пациентами/врачами))
        UC3((Создать запись))
        UC4((Изменить статус записи))
        UC5((Управлять услугами))
        UC6((Зафиксировать лечение))
    end
    Admin --> UC1
    Doctor --> UC1
    Admin --> UC2
    Admin --> UC3
    Doctor --> UC4
    Admin --> UC4
    Admin --> UC5
    Doctor --> UC6
    Admin --> UC6
```

### 4.2 Sequence: создание записи

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant GW as API Gateway
    participant AS as Appointments Service
    participant US as Users Service
    participant DB as appointments-db

    U->>GW: POST /appointments/add
    GW->>AS: POST /appointments (JWT)
    AS->>US: GET /doctors/{id}
    US-->>AS: 200
    AS->>US: GET /patients/{id}
    US-->>AS: 200
    AS->>DB: INSERT + UNIQUE slot check
    alt Свободно
        AS-->>GW: 201 Created
        GW-->>U: redirect /appointments
    else Занято
        AS-->>GW: 409 Conflict
        GW-->>U: ошибка "Слот занят"
    end
```

### 4.3 Component / Deployment

```mermaid
graph TD
    Client[Browser] --> GW[API Gateway :5000\nFlask + Jinja]
    GW --> US[Users Service :8001\nFastAPI]
    GW --> AS[Appointments Service :8002\nFastAPI]
    GW --> BS[Billing Service :8003\nFastAPI]
    US --> UDB[(users-db\nPostgres)]
    AS --> ADB[(appointments-db\nPostgres)]
    BS --> BDB[(billing-db\nPostgres)]
    AS -. REST .-> US
    BS -. REST .-> AS
```

## 5. MVP

Входит: логин/JWT, CRUD пациентов/врачей/услуг, создание записи с проверкой слота, смена статуса, фиксация лечения, seed-данные, запуск одной командой, docs 01-08.  
Не входит: уведомления, платёжный шлюз, patient self-service, production observability.