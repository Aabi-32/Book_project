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

RUN chmod +x entrypoint.sh

# Expose the port Django runs on
EXPOSE 8000

ENTRYPOINT ["./entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "-c", "/app/gunicorn.conf.py"]