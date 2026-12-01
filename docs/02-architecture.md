# Архитектура

## TL;DR

Система использует микросервисную архитектуру: Flask Gateway/UI принимает запросы браузера, вызывает FastAPI-сервисы по REST JSON, каждый сервис владеет своей PostgreSQL-базой. Межсервисные проверки выполняются синхронно по HTTP.

## Компоненты

| Компонент | Технология | Ответственность |
|---|---|---|
| Gateway / UI | Flask, Jinja2, Bootstrap | Единая точка входа, HTML UI, JWT-сессия браузера, проксирование в сервисы |
| Users Service | FastAPI, SQLAlchemy, PostgreSQL | Пользователи, auth/JWT, пациенты, врачи |
| Appointments Service | FastAPI, SQLAlchemy, PostgreSQL | Записи на приём, статусы, проверка слотов, проверка doctor/patient через users-service |
| Billing Service | FastAPI, SQLAlchemy, PostgreSQL | Каталог услуг, treatments/счёт, проверка appointment через appointments-service |
| users-db / appointments-db / billing-db | PostgreSQL 16 | Изолированные хранилища данных |

## Диаграмма компонентов

```mermaid
graph TD
    B[Browser] -->|HTTP/HTML| G[API Gateway :5000]
    G -->|REST JSON| U[Users Service :8001]
    G -->|REST JSON| A[Appointments Service :8002]
    G -->|REST JSON| BL[Billing Service :8003]

    U --> UDB[(users-db)]
    A --> ADB[(appointments-db)]
    BL --> BDB[(billing-db)]

    A -->|GET /doctors/{id}, /patients/{id}| U
    BL -->|GET /appointments/{id}| A
```

## Sequence: создание записи на приём

```mermaid
sequenceDiagram
    actor Admin as Администратор
    participant GW as Gateway
    participant AS as Appointments Service
    participant US as Users Service
    participant DB as appointments-db

    Admin->>GW: POST /appointments/add
    GW->>AS: POST /appointments (JWT)
    AS->>US: GET /doctors/{id}
    US-->>AS: 200 Doctor
    AS->>US: GET /patients/{id}
    US-->>AS: 200 Patient
    AS->>DB: Проверка UNIQUE(doctor_id,date,time)
    alt Слот свободен
        AS->>DB: INSERT appointment status=scheduled
        AS-->>GW: 201 Created
        GW-->>Admin: Redirect /appointments
    else Слот занят
        AS-->>GW: 409 Conflict
        GW-->>Admin: Ошибка "Время занято"
    end
```

## API-контракты (MVP)

### Users Service (`:8001`)
| Метод | Путь | Описание |
|---|---|---|
| POST | `/auth/login` | Логин, выдача JWT |
| GET | `/auth/me` | Текущий пользователь |
| GET/POST | `/patients` | Список/создание пациентов |
| DELETE | `/patients/{id}` | Удаление пациента |
| GET/POST | `/doctors` | Список/создание врачей |
| DELETE | `/doctors/{id}` | Удаление врача |
| GET | `/health` | Health-check |

### Appointments Service (`:8002`)
| Метод | Путь | Описание |
|---|---|---|
| GET/POST | `/appointments` | Список/создание записей |
| PATCH | `/appointments/{id}/status` | Смена статуса |
| DELETE | `/appointments/{id}` | Удаление записи |
| GET | `/appointments/{id}` | Получение записи (для billing) |
| GET | `/health` | Health-check |

### Billing Service (`:8003`)
| Метод | Путь | Описание |
|---|---|---|
| GET/POST | `/services` | Каталог услуг |
| DELETE | `/services/{id}` | Удаление услуги |
| GET/POST | `/treatments` | Список/создание лечения |
| DELETE | `/treatments/{id}` | Удаление лечения |
| GET | `/health` | Health-check |

## Принципиальные решения

- **Database per Service**: исключает shared DB coupling; cross-service FK заменены ID + REST-проверками.
- **JWT**: users-service выпускает токен; gateway хранит его в session cookie и передаёт в `Authorization: Bearer`.
- **Gateway как UI BFF**: шаблоны Jinja переиспользуются, gateway агрегирует данные из сервисов.
- **Healthchecks**: docker-compose ждёт healthy DB/сервисы перед запуском зависимых компонентов.