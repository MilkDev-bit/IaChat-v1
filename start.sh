#!/usr/bin/env bash

echo "Iniciando servicios..."

echo "Levantando MongoDB y Mongo Express con Docker Compose..."
docker compose up --build -d

echo "Esperando 5 segundos para que MongoDB se active..."
sleep 5

if [ -f .env ]; then
	export $(grep -v '^#' .env | xargs)
fi

echo "Limpiando la base de datos (AI-ModelDB)..."
mongosh "mongodb://${MONGO_INITDB_ROOT_USERNAME:-admin}:${MONGO_INITDB_ROOT_PASSWORD:-password123}@localhost:27017/AI-ModelDB?authSource=admin" --eval "db.dropDatabase()"
echo "Base de datos limpia."

echo "Activando entorno virtual 'venv'..."
source venv/Scripts/activate

echo "Iniciando API de FastAPI en modo desarrollo..."
fastapi dev main.py