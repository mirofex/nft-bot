
# GIFTVERSE

Telegram Mini App ecosystem for collecting, gaming and social interaction around Telegram Gifts.

## Technology

- Python 3.11
- FastAPI
- aiogram 3
- PostgreSQL
- Redis
- SQLAlchemy 2
- Alembic
- React
- TypeScript

## Architecture

A modular monolith deployed as one Amvera application.

- `backend/` - API and application services
- `frontend/` - Telegram Mini App
- `database/` - database models and migrations
- `workers/` - background jobs
- `admin/` - administration
- `config/` - application configuration

## Core modules

- Gift Battle
- Gift Hunt
- Gift Market
- Gift League
- Gift Empire

## Security

Secrets are supplied through environment variables.
Never commit bot tokens, passwords or private API credentials.

## Project status

Initial development.
