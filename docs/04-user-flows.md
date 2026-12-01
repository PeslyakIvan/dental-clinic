# Пользовательские сценарии

## TL;DR

Ключевые MVP-потоки: вход, управление справочниками, создание записи с проверкой слота, смена статуса, фиксация лечения. Ниже flow-схемы для демо и тестирования.

## Flow: Авторизация

```mermaid
flowchart TD
    A[Пользователь открывает /login] --> B[Ввод логина и пароля]
    B --> C[Gateway -> Users Service POST /auth/login]
    C --> D{Данные верны?}
    D -- Да --> E[JWT сохранён в session]
    E --> F[Редирект на главную]
    D -- Нет --> G[Ошибка входа]
```

## Flow: Запись на приём

```mermaid
flowchart TD
    A[Admin открывает форму записи] --> B[Выбирает пациента, врача, дату, время]
    B --> C[Gateway -> Appointments Service]
    C --> D[Appointments -> Users: проверить doctor/patient]
    D --> E{Сущности существуют?}
    E -- Нет --> X[400/404 ошибка]
    E -- Да --> F{Слот свободен?}
    F -- Нет --> Y[409 Conflict: время занято]
    F -- Да --> G[Создать appointment status=scheduled]
    G --> H[Показать в списке записей]
```

## Flow: Фиксация лечения

```mermaid
flowchart TD
    A[Врач/админ открывает Добавить лечение] --> B[Выбирает запись и услугу]
    B --> C[Gateway -> Billing Service]
    C --> D[Billing -> Appointments: проверить appointment]
    D --> E{Appointment существует?}
    E -- Нет --> X[Ошибка: запись не найдена]
    E -- Да --> F[Создать treatment с quantity и final_price]
    F --> G[Отобразить в списке лечения]
```