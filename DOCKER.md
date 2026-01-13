# Docker Deployment Guide

## Quick Start

### Build and Run with Docker Compose (includes PostgreSQL)

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down

# Stop and remove volumes (WARNING: deletes database)
docker-compose down -v
```

### Build and Run Standalone Docker Container

```bash
# Build the image
docker build -t servoise-backend .

# Run the container (requires external database)
docker run -d \
  --name servoise-backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:password@host:5432/dbname \
  -e SECRET_KEY=your-secret-key \
  -e GOOGLE_CLIENT_ID=your-client-id \
  -e GOOGLE_CLIENT_SECRET=your-client-secret \
  -e GOOGLE_REDIRECT_URI=https://your-domain.com/api/v1/auth/google/callback \
  -e FRONTEND_CALLBACK_URL=https://your-frontend.com/callback \
  -e CORS_ORIGINS='["https://your-frontend.com"]' \
  -e DEBUG=False \
  servoise-backend
```

## Environment Variables

Required environment variables:

- `DATABASE_URL` - Database connection string (default: `sqlite:///./data/servoise.db` for SQLite)
- `SECRET_KEY` - Secret key for JWT tokens (use a strong random string)
- `GOOGLE_CLIENT_ID` - Google OAuth client ID
- `GOOGLE_CLIENT_SECRET` - Google OAuth client secret
- `GOOGLE_REDIRECT_URI` - Backend callback URL
- `FRONTEND_CALLBACK_URL` - Frontend callback URL
- `CORS_ORIGINS` - JSON array of allowed origins (e.g., `["https://your-frontend.com"]`)

Optional environment variables:

- `DEBUG` - Set to `False` for production (default: `True`)
- `PORT` - Port to run on (default: `8000`)
- `WORKERS` - Number of worker processes (default: `4`)

## Production Deployment

### Using Docker Compose

1. Create a `.env` file with your environment variables:
```bash
SECRET_KEY=your-very-secure-secret-key-here
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=https://your-backend.com/api/v1/auth/google/callback
FRONTEND_CALLBACK_URL=https://your-frontend.com/callback
CORS_ORIGINS=["https://your-frontend.com"]
DEBUG=False
DATABASE_URL=postgresql://servoise:password@postgres:5432/servoise_db
```

2. Build and start:
```bash
docker-compose up -d
```

The SQLite database will be stored in a Docker volume and persist across container restarts.

### Using Docker Standalone

For simple deployments with SQLite:

```bash
docker build -t servoise-backend .

docker run -d \
  --name servoise-backend \
  --restart unless-stopped \
  -p 8000:8000 \
  -v servoise-db:/app/data \
  --env-file .env \
  servoise-backend
```

Note: The `-v servoise-db:/app/data` volume ensures your SQLite database persists across container restarts.

## Health Check

The container includes a health check that monitors `/health` endpoint:
- Checks every 30 seconds
- 10 second timeout
- 40 second start period (allows migrations to complete)
- 3 retries before marking as unhealthy

## Database Migrations

Migrations run automatically on container startup via the `start.sh` script. The script:
1. Waits for database to be ready
2. Runs `alembic upgrade head`
3. Starts the application

## Troubleshooting

### View logs
```bash
docker logs servoise-backend
docker-compose logs backend
```

### Check health
```bash
curl http://localhost:8000/health
```

### Run migrations manually
```bash
docker exec -it servoise-backend alembic upgrade head
```

### Access container shell
```bash
docker exec -it servoise-backend /bin/bash
```

### Rebuild after code changes
```bash
docker-compose build --no-cache backend
docker-compose up -d
```

## Security Notes

- The Dockerfile runs as a non-root user (`appuser`)
- Never commit `.env` files to version control
- Use strong `SECRET_KEY` values in production
- Ensure `DEBUG=False` in production
- Use HTTPS in production
- Configure proper CORS origins
