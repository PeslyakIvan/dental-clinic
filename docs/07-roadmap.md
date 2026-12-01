# Дорожная карта

## TL;DR

MVP покрывает основной рабочий цикл стоматологии. Phase 2 усиливает безопасность, согласованность и UX; Phase 3 — production-ready возможности.

## Roadmap

```mermaid
gantt
    title Roadmap стоматологической системы
    dateFormat  YYYY-MM-DD
    section MVP
    Docs + UML + Docker Compose        :done, m1, 2026-05-01, 1d
    Users/Appointments/Billing services:done, m2, 2026-05-01, 1d
    Gateway UI + seed + smoke check    :done, m3, 2026-05-01, 1d
    section Phase 2
    Автотесты pytest + CI              :p2a, 2026-05-10, 7d
    Soft delete + audit log            :p2b, 2026-05-15, 7d
    Patient self-service               :p2c, 2026-05-20, 7d
    section Phase 3
    Notifications/Email                :p3a, 2026-06-01, 7d
    Observability/metrics              :p3b, 2026-06-05, 7d
    Kubernetes/production hardening     :p3c, 2026-06-10, 10d
```

## Phase 2

| Задача | Ценность |
|---|---|
| Pytest + CI | Регрессии ловятся автоматически |
| RBAC на уровне endpoint | Меньше рисков доступа |
| Soft delete / статус активности | Сохранение истории |
| Улучшенная обработка ошибок gateway | Лучше UX и диагностика |

## Phase 3

| Задача | Ценность |
|---|---|
| Уведомления | Напоминания о приёмах |
| Event-driven интеграция | Меньше синхронной связности |
| Мониторинг/трейсинг | Production observability |