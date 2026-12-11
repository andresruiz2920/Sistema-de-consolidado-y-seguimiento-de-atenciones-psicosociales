# Consolidado de Atenciones Psicosociales

Sistema para registrar, consultar y hacer seguimiento a las atenciones a aprendices de la Dimensión Psicosocial. Reemplaza las hojas de cálculo actuales con una plataforma web con trazabilidad institucional.

## Requisitos

- Python 3.12+
- PostgreSQL 14+ *(solo para producción; el modo de desarrollo usa SQLite)*

## Inicio rápido (sin PostgreSQL)

```bash
git clone <url-del-repositorio>
cd proyecto
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
python manage.py migrate --settings=config.settings_dev
python manage.py cargar_datos_ejemplo --settings=config.settings_dev
python manage.py runserver --settings=config.settings_dev
# Abrir http://localhost:8000
```

Credenciales de ejemplo (contraseña `Demo-2026!`):

| Usuario | Rol |
|---|---|
| `admin` | Administrador |
| `coordinador` | Coordinador |
| `profesional1` | Profesional (Andrea Ríos) |
| `profesional2` | Profesional (Carlos Mendoza) |

La base de datos queda en `db_dev.sqlite3` dentro del proyecto. Para empezar de cero: borrar ese archivo y repetir los dos últimos pasos.

## Instalación

### 1. Clonar y crear entorno virtual

```bash
git clone <url-del-repositorio>
cd proyecto
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Crear base de datos en PostgreSQL

Conectarse como superusuario y ejecutar:

```sql
CREATE USER psicosocial WITH PASSWORD 'cambia-esto' CREATEDB;
CREATE DATABASE psicosocial OWNER psicosocial;
-- Extensiones para búsqueda por nombre (requeridas en producción):
\c psicosocial
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
```

### 3. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con los valores reales
```

Cargar en la terminal:

```bash
# Linux/macOS/Git Bash
set -a; source .env; set +a

# Windows PowerShell
Get-Content .env | ForEach-Object { $k,$v = $_ -split '=',2; Set-Item "env:$k" $v }
```

### 4. Aplicar migraciones y crear superusuario

```bash
python manage.py migrate
python manage.py createsuperuser
# En el campo "rol" escribir: ADMIN
```

### 5. (Opcional) Cargar datos de ejemplo ficticios

```bash
python manage.py cargar_datos_ejemplo
# Para limpiar y recrear:
python manage.py cargar_datos_ejemplo --limpiar
```

Credenciales de ejemplo (contraseña `Demo-2026!`):

| Usuario | Rol |
|---|---|
| `admin` | Administrador |
| `coordinador` | Coordinador |
| `profesional1` | Profesional (Andrea Ríos) |
| `profesional2` | Profesional (Carlos Mendoza) |

### 6. Ejecutar el servidor

```bash
python manage.py runserver
# Abrir http://localhost:8000
```

## Pruebas

```bash
# Usando SQLite en memoria (sin PostgreSQL):
pytest --ds=config.settings_test

# Con PostgreSQL real (requiere .env cargado):
pytest
```

## Roles y acceso

| Acción | Profesional | Coordinador | Administrador |
|---|---|---|---|
| Buscar y registrar aprendices | ✅ | ✗ | ✗ |
| Registrar atenciones y seguimientos | ✅ | ✗ | ✗ |
| Ver historial (motivo, observaciones) | ✅ | ✗ | ✗ |
| Ver indicadores | ✗ | ✅ | ✗ |
| Gestionar usuarios y coordinaciones | ✗ | ✗ | ✅ |
| Consultar auditoría | ✗ | ✗ | ✅ |

## Reglas de negocio clave

- Las atenciones y seguimientos no se editan ni borran (RN-01).
- El profesional responsable es siempre el usuario autenticado (RN-02).
- El documento del aprendiz (tipo + número) es único (RN-03).
- Una atención no acepta fechas futuras.
- Un seguimiento no puede ser anterior a la atención que lo origina.

## Seguridad

- Autenticación por sesión con protección CSRF.
- Contraseñas cifradas con PBKDF2 (Django por defecto).
- `SESSION_COOKIE_SECURE` y `CSRF_COOKIE_SECURE` activados en producción (`DEBUG=0`).
- Redirección a HTTPS en producción (`SECURE_SSL_REDIRECT`).
- Todos los accesos quedan registrados en la tabla de auditoría.
- Los usuarios se desactivan, nunca se borran.
- La tabla de auditoría no es modificable desde la aplicación.

## Endpoints API REST

Base: `/api/v1/`

| Método | Ruta | Rol |
|---|---|---|
| GET | `/auth/csrf/` | Público |
| POST | `/auth/login/` | Público |
| POST | `/auth/logout/` | Autenticado |
| GET | `/auth/me/` | Autenticado |
| GET, POST | `/usuarios/` | Admin |
| PATCH | `/usuarios/{id}/` | Admin |
| GET | `/auditoria/` | Admin |
| GET, POST | `/coordinaciones/` | Autenticado / Admin |
| GET, POST | `/aprendices/` | Profesional |
| GET, PATCH | `/aprendices/{id}/` | Profesional |
| GET | `/aprendices/{id}/historial/` | Profesional |
| GET, POST | `/atenciones/` | Profesional |
| GET | `/atenciones/{id}/` | Profesional |
| GET, POST | `/atenciones/{id}/seguimientos/` | Profesional |
| GET | `/indicadores/profesionales/` | Coordinador |
| GET | `/indicadores/coordinaciones/` | Coordinador |
| GET | `/indicadores/periodos/` | Coordinador |

## Estructura del proyecto

```
proyecto/
├── config/           # Settings, URLs, WSGI
├── cuentas/          # Usuario, roles, permisos, sesión, vistas web
├── atenciones/       # Coordinaciones, aprendices, atenciones, seguimientos
├── indicadores/      # Consultas agregadas
├── auditoria/        # Registro de eventos
├── templates/        # Plantillas HTML
├── tests/            # Pruebas automatizadas
└── specs/            # Backlog, especificación, plan técnico, matriz PA
```
