# 03 · Plan técnico

**Estado: aprobado.**

## 1. Arquitectura
Monolito Django: Python 3.12+, Django 5.2 LTS, Django REST Framework, PostgreSQL. Autenticación por sesión con protección CSRF. Pruebas con pytest-django.

```mermaid
flowchart LR
  N[Navegador] --> T[Plantillas Django]
  N --> A[API REST /api/v1]
  T --> S[Servicios y permisos]
  A --> S
  S --> O[ORM Django]
  O --> DB[(PostgreSQL)]
  S --> AU[Auditoría]
  AU --> O
```

| App Django | Responsabilidad |
|---|---|
| `cuentas` | Usuario, roles, permisos, sesión |
| `atenciones` | Coordinaciones, aprendices, atenciones, seguimientos |
| `indicadores` | Consultas agregadas |
| `auditoria` | Registro de eventos |

Las reglas de negocio viven en `services.py`; vistas web y API usan los mismos servicios y permisos.

## 2. Base de datos
```mermaid
erDiagram
  COORDINACION ||--o{ APRENDIZ : agrupa
  COORDINACION ||--o{ ATENCION : registra
  APRENDIZ ||--o{ ATENCION : recibe
  USUARIO ||--o{ ATENCION : atiende
  ATENCION ||--o{ SEGUIMIENTO : tiene
  USUARIO ||--o{ SEGUIMIENTO : escribe
  USUARIO |o--o{ AUDITORIA : genera

  USUARIO {
    bigint id PK
    string username UK
    string password
    string nombre_completo
    string rol "PROFESIONAL, COORDINADOR, ADMIN"
    boolean is_active
  }
  COORDINACION {
    bigint id PK
    string nombre UK
    boolean activa
  }
  APRENDIZ {
    bigint id PK
    string tipo_documento "UK con numero"
    string numero_documento
    string nombres
    string apellidos
    string programa
    string ficha
    bigint coordinacion_id FK
    date autorizacion_datos_fecha
  }
  ATENCION {
    bigint id PK
    bigint aprendiz_id FK
    bigint profesional_id FK
    bigint coordinacion_id FK
    date fecha
    string motivo_consulta
    text observaciones
    datetime creado_en
  }
  SEGUIMIENTO {
    bigint id PK
    bigint atencion_id FK
    bigint profesional_id FK
    date fecha
    text observaciones
    datetime creado_en
  }
  AUDITORIA {
    bigint id PK
    bigint usuario_id FK
    string accion
    string recurso
    bigint recurso_id
    string ip
    datetime fecha_hora
  }
```

Claves foráneas con `PROTECT`; los usuarios se desactivan, no se borran. Índices en documento, `atencion.fecha`, `atencion.profesional_id` y `atencion.coordinacion_id`. Búsqueda por nombre con las extensiones `unaccent` y `pg_trgm`.

## 3. Endpoints (base `/api/v1`)
| Método | Ruta | Rol | Descripción | HU |
|---|---|---|---|---|
| GET | `/auth/csrf/` | Público | Obtener token CSRF | 05 |
| POST | `/auth/login/` | Público | Iniciar sesión | 05 |
| POST | `/auth/logout/` | Autenticado | Cerrar sesión | 05 |
| GET | `/auth/me/` | Autenticado | Usuario y rol | 05 |
| GET, POST | `/usuarios/` | Admin | Listar y crear usuarios | 05 |
| PATCH | `/usuarios/{id}/` | Admin | Cambiar rol o desactivar | 05 |
| GET | `/auditoria/?usuario=&accion=&desde=&hasta=` | Admin | Consultar eventos | 05 |
| GET | `/coordinaciones/` | Autenticado | Listar | 04 |
| POST | `/coordinaciones/` | Admin | Crear | 04 |
| PATCH | `/coordinaciones/{id}/` | Admin | Editar o desactivar | 04 |
| GET | `/aprendices/?documento=&nombre=` | Profesional | Buscar | 02 |
| POST | `/aprendices/` | Profesional | Crear | 01 |
| GET, PATCH | `/aprendices/{id}/` | Profesional | Ver o actualizar datos básicos | 02 |
| GET | `/aprendices/{id}/historial/` | Profesional | Atenciones y seguimientos | 02 |
| GET, POST | `/atenciones/` | Profesional | Listar (filtros `desde`, `hasta`, `profesional`) y registrar | 01 |
| GET | `/atenciones/{id}/` | Profesional | Detalle | 01 |
| GET, POST | `/atenciones/{id}/seguimientos/` | Profesional | Listar y registrar | 03 |
| GET | `/indicadores/profesionales/?desde=&hasta=` | Coordinador | Atenciones por profesional | 04 |
| GET | `/indicadores/coordinaciones/?desde=&hasta=` | Coordinador | Atenciones y aprendices distintos | 04 |
| GET | `/indicadores/periodos/?desde=&hasta=&agrupar=mes` | Coordinador | Atenciones por periodo | 04 |

Respuestas: `400` validación, `403` sin sesión o sin permiso, `404` no existe. Listados paginados.

Ejemplo de `POST /atenciones/`:
```json
{"aprendiz_id": 15, "fecha": "2026-12-11", "motivo_consulta": "Ansiedad académica", "observaciones": "..."}
```

## 4. Pantallas web
Inicio de sesión · búsqueda de aprendiz · historial · formulario de atención · formulario de seguimiento · indicadores · usuarios y auditoría.
