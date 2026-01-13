# Servoise Backend

High-performance FastAPI backend for Servoise - AI-powered digital workers platform.

## Features

- ⚡ FastAPI with async/await support
- 🚀 High-performance with GZip compression
- 🔒 CORS middleware configured
- 🔐 Google OAuth authentication
- 💾 SQLAlchemy ORM with Alembic migrations
- 📝 Auto-generated API documentation
- ⚙️ Environment-based configuration
- 🏗️ Scalable project structure

## Getting Started

### Prerequisites

- Python 3.11+
- pip

### Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy environment file:
```bash
cp .env.example .env
```

4. Run the application:
```bash
python main.py
```

Or with uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

### Endpoints

- `GET /health` - Health check
- `GET /api/v1/health` - Detailed health check
- `GET /api/v1/hello` - Hello world endpoint

## Project Structure

```
servoise-backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── auth.py
│   │       │   └── health.py
│   │       └── router.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── db/
│   │   └── base.py
│   └── models/
│       ├── __init__.py
│       └── user.py
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── alembic.ini
├── main.py
├── Makefile
├── requirements.txt
└── README.md
```

## Development

For development with auto-reload:
```bash
uvicorn main:app --reload
```

For production with multiple workers:
```bash
uvicorn main:app --workers 4 --host 0.0.0.0 --port 8000
```

## Configuration

All configuration is managed through environment variables. See `.env.example` for available options.

### Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable Google+ API
4. Go to "Credentials" → "Create Credentials" → "OAuth 2.0 Client ID"
5. Set authorized redirect URI: `http://localhost:8000/api/v1/auth/google/callback`
6. Copy the Client ID and Client Secret to your `.env` file:
   ```
   GOOGLE_CLIENT_ID=your-client-id
   GOOGLE_CLIENT_SECRET=your-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback
   ```

## Database Migrations

### Using Makefile

```bash
# Create initial migration
make migrate

# Apply migrations
make upgrade

# Rollback last migration
make downgrade

# Create migration with custom message
make create-migration MESSAGE="add user table"

# Reset database (WARNING: deletes all data)
make reset-db
```

### Using Alembic directly

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## API Endpoints

### Authentication

- `GET /api/v1/auth/google` - Initiate Google OAuth flow
- `GET /api/v1/auth/google/callback` - Google OAuth callback
- `GET /api/v1/auth/me` - Get current user (requires Bearer token)

### Health

- `GET /health` - Basic health check
- `GET /api/v1/health` - Detailed health check
- `GET /api/v1/hello` - Hello world endpoint
