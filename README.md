# Chinook Analytics

Проект по построению аналитической системы на основе базы данных Chinook.

**Стек:** PostgreSQL · Apache Airflow · Apache Superset

## Архитектура

```mermaid
flowchart LR
    A[Chinook SQL dump] --> B[(PostgreSQL)]
    B --> C[marts.sales_mart]
    D[Apache Airflow] -->|Refresh и validation| C
    C --> E[Apache Superset]
    E --> F[Analytics Dashboards]
```

- **PostgreSQL** — хранение исходных данных Chinook.
- **SQL** — создание материализованной витрины продаж.
- **Apache Airflow** — автоматизация обновления и проверки витрины.
- **Apache Superset** — визуализация данных и аналитические дашборды.


## Data Mart

Основная витрина — `marts.sales_mart`, материализованное представление на уровне отдельной позиции продажи (`invoice_line`).

Витрина объединяет данные о продажах, счетах, клиентах, треках, альбомах, исполнителях и жанрах.

Основные показатели:
- Количество строк продаж.
- Выручка (`unit_price * quantity`).
- Динамика продаж по времени.
- Продажи по странам, жанрам и исполнителям.
- Анализ треков и клиентов.



## Airflow Pipeline

DAG `refresh_sales_mart` выполняет:

1. Обновление материализованной витрины `marts.sales_mart`.
2. Проверку количества строк и общей выручки.

Дополнительно настроены:
- Ежедневный запуск (`@daily`).
- Повторные попытки при ошибках.
- Callbacks для фиксации успешного и неуспешного выполнения DAG.
- Последовательное выполнение задач обновления и проверки.

## Superset Dashboards

Дашборды содержат обзорную и детальную аналитику:
- Динамика выручки.
- Продажи по странам.
- Выручка по жанрам и исполнителям.
- Популярные треки.
- Анализ клиентов.

## Dashboards

### Overview
![Overview Dashboard](docs/images/overview.png)

### Details
![Details Dashboard](docs/images/details.png)
