#!/bin/sh

echo "ENTRYPOINT STARTED"

# Only run DB setup for the web container, not celery
if [ "$1" = "gunicorn" ]; then
    echo "Waiting for PostgreSQL..."
    while ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" > /dev/null 2>&1; do
        sleep 1
    done
    echo "PostgreSQL is ready."

    python manage.py migrate --noinput
    python manage.py collectstatic --noinput
fi

exec "$@"
