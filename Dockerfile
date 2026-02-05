# Use the official Python image as the base image
FROM python:3.9-slim

# Set environment variables for Python
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install gcc
RUN apt-get update && apt-get install -y gcc

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt /app/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the Django project files into the container
COPY . /app/

# Run migrations and create superuser
RUN python manage.py migrate && \
    echo "from django.contrib.auth.models import User; User.objects.create_superuser('admin', 'admin@gmail.com', 'Admin123')" | python manage.py shell

# Expose the port on which the Django app will run
EXPOSE 8000

# Command to run the Django development server
#CMD ["sh", "-c", "python manage.py runserver 0.0.0.0:8000 & celery -A cron_jobs worker --beat --loglevel=info"]
