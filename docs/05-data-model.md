# Модель данных

## TL;DR

Каждый сервис владеет своей БД. Связи между сервисами реализуются через внешние идентификаторы (`doctor_id`, `patient_id`, `appointment_id`) и REST-проверки, без межбазовых FK.

## ER: Users Service (`users-db`)

```mermaid
erDiagram
    USERS {
        int id PK
        string username UK
        string password_hash
        string role
        int doctor_id FK_nullable
        datetime created_at
    }
    DOCTORS {
        int id PK
        string full_name
        string specialty
        string phone
        string email
        date hire_date
    }
    PATIENTS {
        int id PK
        string full_name
        string phone
        string email
        date registration_date
    }
    DOCTORS ||--o| USERS : "может иметь учётку"
```

## ER: Appointments Service (`appointments-db`)

```mermaid
erDiagram
    APPOINTMENTS {
        int id PK
        date appointment_date
        time appointment_time
        int patient_id
        int doctor_id
        string status
        datetime created_at
    }
```

**Ограничения:** `UNIQUE(doctor_id, appointment_date, appointment_time)`, индекс по doctor/date, статус в `scheduled|completed|cancelled`.

## ER: Billing Service (`billing-db`)

```mermaid
erDiagram
    SERVICES {
        int id PK
        string name
        string category
        numeric base_price
    }
    TREATMENTS {
        int id PK
        int appointment_id
        int service_id FK
        int quantity
        numeric final_price
        datetime created_at
    }
    SERVICES ||--o{ TREATMENTS : "используется"
```

**Ограничение:** `appointment_id` — внешний ID из appointments-service, проверяется REST-запросом перед созданием treatment.