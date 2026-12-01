# Документация проекта «Стоматология»

## TL;DR

Документация описывает MVP микросервисной системы управления стоматологической клиникой: бизнес-требования, архитектуру, риски, сценарии, модель данных, тестирование, roadmap и UML use cases. Система состоит из API Gateway и трёх сервисов (`users`, `appointments`, `billing`) с отдельными SQLite-базами (Database per Service).

## Оглавление

| № | Файл | Описание |
|---|---|---|
| 01 | [Бизнес-требования](./01-business-requirements.md) | Цели, персоны, User Stories, FR/NFR, критерии приёмки, scope MVP |
| 02 | [Архитектура](./02-architecture.md) | Компоненты, стек, API, sequence/component диаграммы |
| 03 | [Риски](./03-risks.md) | Реестр рисков, матрица, безопасность, митигации |
| 04 | [Пользовательские сценарии](./04-user-flows.md) | Flow-схемы и ключевые пользовательские пути |
| 05 | [Модель данных](./05-data-model.md) | ER-диаграммы по сервисам, таблицы, связи, индексы |
| 06 | [Стратегия тестирования](./06-testing-strategy.md) | Smoke/manual тесты, тест-кейсы, критерии готовности |
| 07 | [Дорожная карта](./07-roadmap.md) | MVP, Phase 2, Phase 3 |
| 08 | [Use Cases](./08-use-cases.md) | UML Use Case диаграммы и трассируемость |

## Как читать

1. Начните с [01-business-requirements.md](./01-business-requirements.md) — границы MVP.
2. Посмотрите [02-architecture.md](./02-architecture.md) и [05-data-model.md](./05-data-model.md) — как система устроена.
3. Проверьте [03-risks.md](./03-risks.md) и [06-testing-strategy.md](./06-testing-strategy.md) перед запуском/демо.
4. Для защиты проекта используйте [08-use-cases.md](./08-use-cases.md) и диаграммы Mermaid (рендерятся GitHub автоматически).