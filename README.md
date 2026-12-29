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

- **PostgreSQL** - хранение исходных данных Chinook.
- **SQL** - создание материализованной витрины продаж.
- **Apache Airflow** - автоматизация обновления и проверки витрины.
- **Apache Superset** - визуализация данных и аналитические дашборды.


## Структура проекта

```
chinook-analytics/
├── db/                  # PostgreSQL
├── airflow/             # Airflow DAGs
├── superset/            # Superset конфигурации
├── docs/images/         
├── .gitignore
└── README.md
```


- `db/data/` - исходный SQL-дамп базы Chinook.
- `db/sql/marts/` - SQL-скрипты создания аналитических витрин.
- `airflow/dags/` - основные DAG проекта.
- `superset/docker/` - конфигурация и вспомогательные скрипты Superset.
- `superset/exports/` - экспортированные дашборды, графики и датасеты.
- `docs/images/` - скриншоты дашбордов для документации.


## Data Mart

Основная витрина - `marts.sales_mart`, материализованное представление на уровне отдельной позиции продажи (`invoice_line`).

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

## Запуск

### 1. Клонирование репозитория
```bash
git clone https://github.com/BigDoKich/Chinook-analytics.git
cd Chinook-analytics
```
### 2. Запуск PostgreSQL

```bash
cd db
cp .env.example .env
```

Указать собственный пароль в `db/.env`:

```
POSTGRES_PASSWORD=your_secure_password
```
Запустить контейнер:
```bash
docker compose up -d
```
При первом запуске загрузить исходную базу данных:
```bash
docker compose exec -T db psql -U chinook -d chinook < data/Chinook_PostgreSql.sql
```
Создать аналитическую витрину:
```bash
docker compose exec -T db psql -U chinook -d chinook < sql/marts/01_sales_mart.sql
```

### 3. Запуск Apache Superset

```bash
cd ../superset
cp docker/.env.example docker/.env
```

Настроить переменные окружения:

- `DATABASE_PASSWORD` и `POSTGRES_PASSWORD` - пароль внутренней базы метаданных Superset;
- `EXAMPLES_PASSWORD` - пароль служебной базы примеров;
- `SUPERSET_SECRET_KEY` - уникальный секретный ключ приложения.

Запустить Superset 6.1.0:
```bash
TAG=6.1.0 docker compose -f docker-compose-image-tag.yml up -d
```
Интерфейс доступен по адресу:
```
http://localhost:8088
```
После запуска необходимо подключить базу данных Chinook.

SQLAlchemy URI:
```
postgresql+psycopg2://chinook:<PASSWORD>@host.docker.internal:5432/chinook
```
Для восстановления дашбордов импортировать архив:
```
superset/exports/dashboard_export.zip
```

### 4. Запуск Apache Airflow

```bash
cd ../airflow
cp .env.example .env
```
Настроить UID пользователя:
```bash
sed -i "s/^AIRFLOW_UID=.*/AIRFLOW_UID=$(id -u)/" .env
```
Сгенерировать Fernet Key:
```bash
python3 -c 'import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())'
```
Скопировать полученное значение в переменную `FERNET_KEY` файла `airflow/.env`.

Инициализировать Airflow:

```bash
docker compose up airflow-init
```

Запустить сервисы:
```bash
docker compose up -d
```
Интерфейс доступен по адресу:
```
http://localhost:8080
```
После запуска создать подключение к PostgreSQL в разделе Connections.

Параметры подключения:

- Connection ID = chinook_postgres
- Connection Type = Postgres
- Host = host.docker.internal
- Database = chinook
- Login = chinook
- Password = Значение из db/.env
- Port = 5432

После настройки подключения можно включить и запустить DAG refresh_sales_mart.

### 5. Остановка сервисов

Для остановки каждого компонента выполнить в соответствующей директории:
```bash
docker compose down
```
Для Superset:
```bash
docker compose -f docker-compose-image-tag.yml down
```