# 02 · Especificación general

## Objetivo
Reemplazar las hojas de cálculo de la Dimensión Psicosocial por una plataforma para registrar, consultar y hacer seguimiento a las atenciones a aprendices, con trazabilidad institucional.

## Roles y permisos (propuesta)
| Acción | Profesional | Coordinador | Administrador |
|---|---|---|---|
| Registrar y buscar aprendices | Sí | No | No |
| Registrar atenciones y seguimientos | Sí | No | No |
| Ver historial (motivo, observaciones) | Sí | No | No |
| Ver indicadores | No | Sí | No |
| Gestionar usuarios y coordinaciones | No | No | Sí |
| Consultar auditoría | No | No | Sí |

## Reglas de negocio (propuestas)
- RN-01: Las atenciones y seguimientos no se editan ni se borran; una corrección se registra como un nuevo seguimiento.
- RN-02: El responsable es siempre el usuario autenticado.
- RN-03: El documento del aprendiz (tipo + número) es único.
- RN-04: La atención guarda la coordinación del momento, para que las estadísticas no cambien si el aprendiz se traslada.
- RN-05: La auditoría no se puede modificar desde la aplicación.
- RN-06: Antes de la primera atención se registra que existe autorización de tratamiento de datos.

## Requisitos no funcionales
- Datos sensibles (Ley 1581 de 2012): HTTPS, contraseñas cifradas, cierre de sesión por inactividad y copias de seguridad protegidas. Validar con el responsable institucional de protección de datos, en especial para menores de edad.
- Interfaz en español, usable desde el navegador.
- Zona horaria America/Bogota.

## Fuera de alcance (primera versión)
Importación de las hojas de cálculo actuales, agendamiento de citas, archivos adjuntos, notificaciones y acceso de los aprendices.

## Decisiones por confirmar
1. ¿Todo profesional puede ver el historial completo de cualquier aprendiz? Se asume que sí, con auditoría.
2. ¿Es correcto que el coordinador no vea el contenido de las atenciones? Se asume que sí.
3. ¿Qué es exactamente una "coordinación"? Se asume la coordinación académica a la que pertenece el aprendiz.
