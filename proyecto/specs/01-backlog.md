# 01 · Product Backlog

> Sustituye al backlog del documento RETO C (PBI007–PBI012), que corresponde a otro proyecto (prospectos de Mesas Sectoriales).
> Los criterios marcados con **(+)** son propuestas que no están en el documento original.

| Orden | PBI | HU | Prioridad | Puntos |
|---|---|---|---|---|
| 1 | PBI-001 Gestionar perfiles | HU-05 | Alta | 8 |
| 2 | PBI-002 Registrar atención | HU-01 | Alta | 5 |
| 3 | PBI-003 Buscar aprendiz y consultar antecedentes | HU-02 | Alta | 5 |
| 4 | PBI-004 Registrar seguimiento | HU-03 | Alta | 3 |
| 5 | PBI-005 Consultar estadísticas | HU-04 | Media | 5 |

## PBI-001 · Gestionar perfiles (HU-05)
Como administrador, quiero controlar permisos para proteger la confidencialidad de la información.
1. Existen los roles profesional, coordinador y administrador.
2. Cada rol accede solo a sus funciones; lo demás responde "acceso denegado".
3. Se audita quién hizo qué y cuándo, incluidas las consultas de historiales **(+)** y los accesos denegados **(+)**.

## PBI-002 · Registrar atención (HU-01)
Como profesional psicosocial, quiero registrar una atención para conservar la información institucional.
1. Se registran aprendiz, fecha, motivo de consulta y observaciones.
2. El profesional responsable se toma del usuario autenticado.
3. No se aceptan fechas futuras **(+)**.
4. Si el aprendiz no existe, se puede crear antes de la atención **(+)**.

## PBI-003 · Buscar aprendiz y consultar antecedentes (HU-02)
Como profesional, quiero consultar antecedentes para conocer intervenciones anteriores.
1. Búsqueda por número de documento.
2. Búsqueda por nombre, total o parcial, sin distinguir tildes ni mayúsculas **(+)**.
3. Historial con las atenciones y sus seguimientos en orden cronológico.

## PBI-004 · Registrar seguimiento (HU-03)
Como profesional psicosocial, quiero documentar sesiones posteriores para mantener la continuidad del proceso.
1. Cada seguimiento se asocia a una atención inicial.
2. Se conserva el orden cronológico.
3. Se conserva la autoría del profesional.
4. La fecha no puede ser anterior a la de la atención **(+)**.

## PBI-005 · Consultar estadísticas (HU-04)
Como coordinador, quiero visualizar indicadores para medir gestión y cobertura.
1. Atenciones por profesional.
2. Atenciones por coordinación.
3. Atenciones por periodo.
4. Aprendices distintos atendidos, como medida de cobertura **(+)**.
5. No se muestran motivos ni observaciones **(+)**.
