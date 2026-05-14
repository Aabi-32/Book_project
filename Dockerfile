FROM python:3.13-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

RUN apt-get update && apt-get install -y postgresql-client build-essential dos2unix && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip
# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your project files
COPY . .

#RUN chmod +x entrypoint.sh

# Expose the port Django runs on
EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

#docker build -t bookstore-app .
#docker run -p 8000:8000 --env-file .env bookstore-app

#docker exec -it 1cba740cc41f6b67574d5c0eeb01c6b77fca5b169b6eb7b6b1b78e90b22e871c python manage.py createsuperuser