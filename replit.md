# ChatGPT Novel Generation

A Flask web app that uses OpenAI (user-supplied API key) to generate full-length novels and export them as PDFs.

## Stack

- **Backend**: Python 3.12, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Flask-Limiter
- **Job queue**: RQ + Redis (falls back to synchronous in-process runner when `REDISCLOUD_URL` is not set)
- **Database**: SQLite locally (`local.db`), MySQL/MariaDB in production
- **PDF generation**: fpdf

## How to run

The workflow `Start application` runs:

```
gunicorn app:app --bind 0.0.0.0:5000
```

Database migrations are applied automatically before startup via `flask db upgrade`.

## Environment variables

| Variable | Required | Notes |
|---|---|---|
| `SECRET_KEY` | Dev: no (uses hardcoded fallback) | Required in production (`ENV=production`) |
| `DATABASE_URL` or `JAWSDB_MARIA_URL` | No | Falls back to `sqlite:///local.db` |
| `REDISCLOUD_URL` | No | Falls back to synchronous in-process job runner |
| `RATELIMIT_STORAGE_URI` | No | Falls back to `memory://` |
| `ENV` | No | Set to `production` to enable production mode |

The `SESSION_SECRET` Replit secret is mapped to `SECRET_KEY` at startup via the run command.

## User preferences

- Keep existing project structure and stack.
