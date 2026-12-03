FROM python:3.12-slim

WORKDIR /app

# Install dependencies from project root
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application code into /app
COPY backend/ .

# Update the Alembic head for any changes before Uvicorn starts
RUN chmod +x /app/alembic-upgrade.sh
ENTRYPOINT ["/app/alembic-upgrade.sh"]

# run the backend application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
