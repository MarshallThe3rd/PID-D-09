FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir paho-mqtt==2.1.0 kafka-python==2.0.2 pymongo==4.8.0 psycopg2-binary==2.9.9 flask==3.0.3
COPY . .
ENV PYTHONUNBUFFERED=1
