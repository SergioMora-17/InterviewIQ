# InterviewIQ

`InterviewIQ` ahora es un proyecto full-stack de portafolio: un backend profesional con `FastAPI` y un frontend moderno en `React + TypeScript` para presentar el producto como una plataforma real de simulacion y evaluacion de entrevistas tecnicas.

## Stack tecnologico

- Backend: Python 3.12, FastAPI, PostgreSQL, SQLAlchemy 2.0, Alembic, Pydantic v2
- Seguridad: JWT Authentication, Passlib con bcrypt
- Frontend: React 18, TypeScript, Vite
- Testing: Pytest
- DevOps: Docker y Docker Compose

## Arquitectura

El proyecto sigue una separacion por capas y por aplicaciones para facilitar mantenimiento y escalabilidad:

- `app/api/v1/`: routers y definicion de endpoints
- `app/core/`: configuracion, seguridad, dependencias, logging y excepciones
- `app/models/`: entidades SQLAlchemy y relaciones
- `app/schemas/`: contratos Pydantic de entrada y salida
- `app/repositories/`: acceso encapsulado a datos
- `app/services/`: logica de negocio
- `app/tests/`: pruebas de integracion y comportamiento
- `alembic/`: configuracion y versionado de migraciones
- `frontend/`: SPA profesional para dashboard, login y presentacion del producto

## Caracteristicas principales

- Registro y login con JWT
- Refresh token
- Perfil actual autenticado
- Autorizacion por roles: `admin`, `recruiter`, `candidate`
- CRUD de usuarios con filtros por rol, estado y fecha
- CRUD de preguntas tecnicas por categoria y dificultad
- Creacion de entrevistas con asignacion manual o aleatoria
- Flujo de intentos de entrevista con respuestas y score final
- Analytics para dashboard interno
- Exportacion de resultados a CSV
- Manejo global de errores y respuestas consistentes
- Logging de requests y auditoria basica
- Dashboard visual conectado al backend
- Preview mode del frontend para demos de portafolio
- Experiencia responsive para desktop y mobile
- Modulos operativos reales para admin, recruiter y candidate
- Formularios conectados para usuarios, preguntas e entrevistas
- Flujo de intento de entrevista con respuesta y envio final

## Modelo de dominio

Entidades principales:

- `User`
- `Question`
- `Interview`
- `InterviewQuestion`
- `Attempt`
- `AttemptAnswer`
- `AuditLog`

Todas las entidades principales usan `UUID`, timestamps y campos de activacion cuando aplica.

## Instalacion local

1. Crear entorno virtual:

```bash
python -m venv .venv
```

2. Activarlo e instalar dependencias del backend:

```bash
pip install -r requirements.txt
```

3. Crear variables de entorno:

```bash
cp .env.example .env
```

4. Ajustar la conexion a PostgreSQL en `.env`.

5. Ejecutar migraciones:

```bash
alembic upgrade head
```

6. Iniciar la API:

```bash
uvicorn app.main:app --reload
```

7. En otra terminal, instalar y ejecutar el frontend:

```bash
cd frontend
npm install
npm run dev
```

8. Abrir las interfaces:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Frontend: `http://localhost:5173`

## Uso con Docker

1. Crear `.env` a partir de `.env.example`
2. Levantar servicios:

```bash
docker compose up --build
```

La aplicacion ejecuta `alembic upgrade head` al iniciar el contenedor API y deja disponible:

- API en `http://localhost:8000`
- Frontend en `http://localhost:5173`

## Variables de entorno

Variables mas relevantes:

- `POSTGRES_SERVER`
- `POSTGRES_PORT`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_REFRESH_SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `REFRESH_TOKEN_EXPIRE_MINUTES`
- `LOG_LEVEL`
- `ALLOWED_ORIGINS`

Ver valores de ejemplo en `.env.example`.

En el frontend, la URL base del backend se configura desde la propia UI y por defecto apunta a `http://localhost:8000/api/v1`.

## Migraciones

Crear nueva migracion:

```bash
alembic revision --autogenerate -m "describe-change"
```

Aplicar migraciones:

```bash
alembic upgrade head
```

Revertir ultima migracion:

```bash
alembic downgrade -1
```

## Tests

Ejecutar suite:

```bash
pytest app/tests
```

Los tests usan SQLite en memoria para validacion rapida del flujo principal.

## Frontend y experiencia visual

El frontend fue disenado para que el proyecto se vea fuerte en portafolio:

- Hero section con identidad visual propia
- Login conectado al backend
- Dashboard con metricas, banco de preguntas, entrevistas y timeline
- Sidebar por rol con vistas operativas reales
- CRUD visual para usuarios, preguntas y entrevistas
- Workspace de candidato para iniciar, responder y enviar entrevistas
- Preview mode para mostrar la UI incluso si la API no esta corriendo
- Composicion visual moderna con responsive design

## Endpoints principales

Autenticacion:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`

Usuarios:

- `POST /api/v1/users`
- `GET /api/v1/users`
- `PATCH /api/v1/users/{user_id}`
- `DELETE /api/v1/users/{user_id}`

Preguntas:

- `POST /api/v1/questions`
- `GET /api/v1/questions`
- `PATCH /api/v1/questions/{question_id}`

Entrevistas:

- `POST /api/v1/interviews`
- `GET /api/v1/interviews`
- `PATCH /api/v1/interviews/{interview_id}`

Intentos:

- `POST /api/v1/interviews/{interview_id}/start`
- `POST /api/v1/attempts/{attempt_id}/answers`
- `POST /api/v1/attempts/{attempt_id}/submit`
- `GET /api/v1/attempts/me`

Analytics y exportacion:

- `GET /api/v1/analytics/overview`
- `GET /api/v1/analytics/category-performance`
- `GET /api/v1/analytics/top-candidates`
- `GET /api/v1/analytics/hardest-interviews`
- `GET /api/v1/exports/attempts.csv`

## Decisiones tecnicas

- Se uso SQLAlchemy 2.0 con repositorios para desacoplar acceso a datos de la logica de negocio.
- Se eligio autenticacion JWT con access y refresh token para un flujo mas realista de produccion.
- `JSON` se usa para `tags` y respuestas aceptadas para mantener flexibilidad sin sobrecomplicar el modelo inicial.
- Los tests ejercen flujos funcionales completos para demostrar calidad y confiabilidad del backend.
- El frontend se implemento como aplicacion separada para reflejar una arquitectura full-stack mas cercana a produccion.
- El modo preview permite ensenar el producto en demos o entrevistas aun sin levantar todos los servicios.

## Mejoras futuras

- Blacklist o rotacion de refresh tokens
- Exportacion PDF y reportes asincromos
- Background jobs con Celery o RQ
- Rate limiting y observabilidad avanzada
- Feedback asistido por IA para respuestas abiertas
- Paginacion, busqueda full-text y soft delete mas avanzado
- Paneles especializados por rol con navegacion dedicada
- Visualizaciones con graficas reales y estados vacios mas avanzados
