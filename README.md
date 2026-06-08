# 🚌 Narbus Control API - Backend

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![PostgreSQL](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)

Sistema centralizado para el control operacional de la flota Narbus, incluyendo gestión de combustible (**Petróleo**), gestión de viajes (**Viajes**), finanzas y analítica de rendimiento.

---

## 🏗️ Arquitectura del Proyecto

El proyecto sigue una **Arquitectura Modular**. Cada dominio funcional reside en `app/modules/`, siendo autosuficiente y conteniendo todas sus capas.

### Flujo de Datos
```mermaid
graph TD
    A[Cliente / Frontend] -->|HTTP Request| B[FastAPI Router]
    B --> C[Controller]
    C --> D[Service]
    D --> E[Repository]
    E -->|SQLAlchemy| F[(Base de Datos)]
    F --> E
    E --> D
    D --> C
    C --> B
    B -->|JSON Response| A
```

### Componentes de un Módulo (`app/modules/X`)
- **API/Router**: Define los endpoints y la documentación Swagger.
- **Controller**: Orquestador que valida la intención del usuario y delega la lógica.
- **Service**: Capa de negocio pura donde se realizan cálculos (ej: rendimientos, normalización de ocupación).
- **Repository**: Encargado de las consultas directas (SQLAlchemy) y optimizaciones de base de datos.
- **Models**: Definiciones de tablas/vistas físicas y materializadas.
- **Schemas**: Modelos Pydantic para validación y serialización.

---

## 🚀 Cómo Levantar el Proyecto

### 1. Configuración del Entorno
1. Instalar Python 3.9+ y PostgreSQL.
2. Clona el repositorio.
3. Configura las variables de entorno:
   ```bash
   cp .env.example .env
   ```
   Edita `.env` con tus credenciales locales.

### 2. Instalación de Dependencias
```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Ejecución
```bash
uvicorn main:app --reload
```
Accede a `http://localhost:8000/docs` para la documentación interactiva Swagger.

---

## 📦 Módulos del Sistema

### ⛽ Petróleo (Gestión de Combustible)
Optimizado para procesar grandes volúmenes de datos de carga y telemetría Scania. Permite el monitoreo preciso del consumo y rendimiento de la flota.

- **Vistas Materializadas**: Utiliza `mvw_carga_detallada` para optimizar el rendimiento de las consultas.
- **Mantenimiento**: Si los datos no aparecen actualizados, se debe refrescar la vista:
  ```sql
  REFRESH MATERIALIZED VIEW CONCURRENTLY public.mvw_carga_detallada;
  ```

### 💰 Finanzas (Caja, Fondo a Rendir y Bancos)
Módulo central para el control de flujos de efectivo y movimientos bancarios de las distintas empresas del holding.

- **Caja**: Registro y edición de movimientos de caja diaria.
- **Fondo a Rendir**: Gestión de fondos entregados a personal para gastos operativos.
- **Bancos**: Control de saldos y movimientos en cuentas bancarias.
- **Dashboard**: Vista consolidada que agrupa saldos por empresa y tipo de cuenta.
- **Filtros**: Implementa búsqueda global y filtrado por empresa en todos los submódulos.

### 📑 Viajes (Análisis de Ocupación)
Proporciona analítica detallada sobre la ocupación de los servicios y la eficiencia en la venta de boletos.

- **KPIs**: Totales de boletos vendidos, comparación venta oficina vs. ruta.
- **Ocupación Crítica**: Identifica viajes con menos del 30% de ocupación.

### 💬 Feedback (KPIs y Satisfacción)
Centraliza los comentarios y calificaciones de clientes provenientes de Chilepasajes, Kupos y Recorrido.

- **Rankings**: Evaluación de desempeño por **Ruta** y **Conductor**.
- **Gestión**: Trazabilidad de reclamos contactados y observaciones.

### ⚖️ SERNAC Reclamos (Gestión Legal)
Módulo especializado para la gestión de reclamos formales recibidos a través del SERNAC.

- **Procesamiento de PDFs**: Extracción automática de datos usando `pdfplumber`.
- **Estructura de Carpetas**:
  ```text
  uploads/sernac/{numero_caso}/
  ├── evidencia/           # Documentos adjuntos por el consumidor
  ├── respuesta_evidencia/ # Documentos de la respuesta de la empresa
  └── {numero_caso}_principal.pdf
  ```

### 🚽 Baños y Encomiendas (Control de Ingresos)
Monitorea la recaudación por concepto de uso de baños en sucursales y servicios de encomiendas.

### 📦 Custodia (Encomiendas y Equipaje)
Gestiona el almacenamiento temporal de bultos y encomiendas en las oficinas.

### 🛠️ Common (Utilidades Compartidas)
Provee endpoints de soporte para selectores y normalización de datos en todo el sistema.
- Listado unificado de conductores, buses, trayectos y horarios.

---

## 🔐 Seguridad y Control de Acceso

### Roles de Usuario (RBAC)
El sistema utiliza identificadores numéricos string para la gestión de roles:
- **"1" (ADMIN)**: Acceso total a todos los módulos y gestión de usuarios.
- **"2" (ANALISTA_FLOTA)**: Acceso a módulos operacionales (Petróleo, Viajes, Feedback).
- **"3" (SERVICIO_CLIENTE)**: Acceso restringido a Feedback y SERNAC.

### Autenticación
- **JWT**: Emisión de tokens para sesiones seguras.
- **Bcrypt**: Las contraseñas son hasheadas con salt. Debido a limitaciones de Bcrypt, las contraseñas se truncan a **72 bytes** antes del procesamiento para asegurar compatibilidad y seguridad.

---

## 🌐 Infraestructura y Despliegue

### Producción
- **Plataforma**: Google Cloud Run.
- **CORS**: Configurado para aceptar peticiones desde el dominio oficial del frontend y entornos de desarrollo locales.
- **Almacenamiento**: Carpeta `/uploads` montada para persistencia de documentos SERNAC.

### Variables de Entorno Críticas
- `DATABASE_URL`: Conexión a PostgreSQL (Cloud SQL en producción).
- `SECRET_KEY`: Llave para la firma de tokens JWT.
- `ALGORITHM`: Algoritmo de cifrado (HS256).

---

## 📂 Estructura de Carpetas

```text
.
├── alembic/            # Migraciones de base de datos
├── app/
│   ├── core/           # Configuración central (DB, seguridad, dependencias)
│   ├── modules/        # Dominios de negocio (Arquitectura Modular)
│   │   ├── banos/          # Control de ingresos baños
│   │   ├── common/         # Selectores y utilidades compartidas
│   │   ├── custodia/       # Gestión de encomiendas
│   │   ├── feedback/       # Satisfacción al cliente
│   │   ├── finanzas/       # Caja, Bancos y Fondos a Rendir
│   │   ├── gestion_usuario/# Auth y Usuarios (RBAC)
│   │   ├── petroleo/       # Gestión de Combustible
│   │   ├── sernac_reclamos/# Gestión legal SERNAC
│   │   └── viajes/         # Analítica de ocupación
│   ├── api/            # Endpoints globales/legacy
│   ├── db/             # Modelos compartidos
│   └── schemas/        # Esquemas Pydantic globales
├── uploads/            # Almacenamiento de archivos (PDFs, evidencias)
├── main.py             # Punto de entrada FastAPI
└── README.md           # Documentación principal
```


---

