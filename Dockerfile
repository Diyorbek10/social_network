FROM python:3.9-slim-bullseye

WORKDIR /app

# Git o‘rnatish
RUN apt-get update && apt-get install -y --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/*

# Kutubxonalar
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/
