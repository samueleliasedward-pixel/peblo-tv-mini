FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create uploads directory
RUN mkdir -p uploads

# Copy seed data
COPY seed_shows.json ./
COPY reference.json ./

# Run migrations and import seed data
CMD ["sh", "-c", "alembic upgrade head && python scripts/create_users.py && python scripts/import_seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]