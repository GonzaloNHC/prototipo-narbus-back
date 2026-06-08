# Usar una imagen ligera de Python
FROM python:3.11-slim

# Evitar archivos .pyc y permitir logs inmediatos
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema para PostgreSQL y PDFPlumber
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir gunicorn  # Asegurar que gunicorn esté presente

# Copiar el resto del código
COPY . .

# Crear carpeta de uploads por si no existe (aunque se debería montar un volumen)
RUN mkdir -p uploads/sernac/temp

# Cloud Run usa el puerto 8080 por defecto
EXPOSE 8080

# Ejecutar con Gunicorn para producción
# -w 4: 4 trabajadores para manejar múltiples peticiones
# -k uvicorn.workers.UvicornWorker: Permite que Gunicorn entienda FastAPI (ASGI)
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "main:app", "--bind", "0.0.0.0:8080", "--timeout", "120"]
