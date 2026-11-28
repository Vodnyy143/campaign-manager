# Keitaro wrapper

Тестовое задание: обёртка над Admin API трекера Keitaro

Состоит из двух частей:
 
1. **Создатель кампаний.** По названию, гео-коду страны и ID оффера создаёт в Keitaro кампанию с двумя потоками:
   - поток 1: все из указанной страны редиректятся на Google;
   - поток 2: редирект на выбранный оффер (100%).
   Домен, группа и источник проставляются автоматически.
2. **Редактор кампании.** Показывает потоки и офферы кампании, умеет добавлять и удалять офферы, пересчитывает доли, позволяет закреплять (pin) доли, публиковать изменения в Keitaro (Push) и откатывать их (Cancel).

## Стек
 
- Backend: Python 3.13, FastAPI, SQLAlchemy 2.0, Alembic, httpx
- БД: PostgreSQL
- Frontend: React + TypeScript (Vite), обычный CSS
- Запуск: Docker Compose (nginx отдаёт фронт и проксирует `/api` на бэкенд)

## Быстрый старт (Docker)
 
Нужны Docker и Docker Compose.
 
1. Скопировать переменные окружения и вписать API-ключ стенда:
```bash
cp .env.example .env
```
 
   В `.env` заполнить `KEITARO_API_KEY`.
 
2. Собрать и запустить:
```bash
docker compose -f docker-compose.local.yaml up -d --build
```
 
3. Открыть:
   - приложение: http://localhost:3000
   - Swagger бэкенда: http://localhost:8000/docs
Миграции применяются автоматически при старте контейнера `backend`, отдельно запускать их не нужно.
 
Остановить: `docker compose -f docker-compose.local.yaml down`. Остановить и удалить данные БД: `docker compose -f docker-compose.local.yaml down -v`.

## Переменные окружения
 
| Переменная | Описание |
|---|---|
| `DATABASE_URL` | Строка подключения к PostgreSQL. Для запуска вне Docker хост `localhost`. В Docker Compose переопределяется на хост `db` |
| `KEITARO_BASE_URL` | `https://keitaro-for-tests.etolegko.com/admin_api/v1` |
| `KEITARO_API_KEY` | API-ключ стенда |
| `KEITARO_DOMAIN_ID` | ID домена (на стенде `1813`) |
| `KEITARO_GROUP_ID` | ID группы кампаний FORTESTS (`10332`) |
| `KEITARO_SOURCE_ID` | ID источника FORTESTS (`836`) |

## Локальная разработка (без Docker для бэкенда и фронта)
 
Поднять только базу:
 
```bash
docker compose up -d
```
 
Backend (из папки `backend`):
 
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```
 
Frontend (из папки `frontend`):
 
```bash
npm install
npm run dev
```
 
Фронт откроется на http://localhost:5173, запросы на `/api` проксируются на `localhost:8000` (см. `vite.config.ts`).