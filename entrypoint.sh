echo "ENTRYPOINT STARTED"
#!/bin/sh

echo "Waiting for PostgreSQL..."
while ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" > /dev/null 2>&1; do
  sleep 1
done
echo "PostgreSQL is ready."

python manage.py makemigrations --noinput
python manage.py migrate --noinput
python manage.py collectstatic --noinput

gunicorn config.wsgi:application -c gunicorn.conf.py 

