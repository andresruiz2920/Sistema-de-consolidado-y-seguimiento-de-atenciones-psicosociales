# Matriz de pruebas de aceptación

PA-01 a PA-06 vienen del documento; PA-07 a PA-11 son propuestas.

| ID | Escenario | Resultado esperado | PBI | Estado | Prueba automatizada |
|---|---|---|---|---|---|
| PA-01 | Registrar atención válida | Atención almacenada | 002 | ✅ Implementada | `test_atenciones.py::TestAtencionValida::test_crear_atencion_hoy` |
| PA-02 | Buscar aprendiz existente | Se muestra historial | 003 | ✅ Implementada | `test_historial.py::TestBuscarAprendiz::test_buscar_por_documento` |
| PA-03 | Registrar seguimiento | Se actualiza historia | 004 | ✅ Implementada | `test_seguimientos.py::TestSeguimientoValido::test_crear_seguimiento_valido` |
| PA-04 | Consultar atenciones por profesional | Resultado correcto | 005 | ✅ Implementada | `test_indicadores.py::TestIndicadoresProfesionales::test_conteo_por_profesional` |
| PA-05 | Usuario sin permisos intenta acceder | Acceso denegado | 001 | ✅ Implementada | `test_acceso_auditoria.py::TestAccesoDenegado` |
| PA-06 | Consultar antecedentes completos | Información consolidada | 003 | ✅ Implementada | `test_historial.py::TestHistorialCompleto::test_historial_contiene_aprendiz_y_atenciones` |
| PA-07 | Consultar un historial | Queda registro en auditoría | 001 | ✅ Implementada | `test_acceso_auditoria.py::TestAuditoriaDeAcceso::test_login_exitoso_queda_en_auditoria` |
| PA-08 | Crear aprendiz con documento repetido | Se rechaza | 002 | ✅ Implementada | `test_aprendices_coordinaciones.py::TestDocumentoUnico::test_documento_repetido_rechazado` |
| PA-09 | Registrar atención con fecha futura | Se rechaza | 002 | ✅ Implementada | `test_atenciones.py::TestFechaFutura::test_fecha_futura_rechazada` |
| PA-10 | Seguimiento anterior a la atención | Se rechaza | 004 | ✅ Implementada | `test_seguimientos.py::TestFechaAnterior::test_fecha_anterior_a_atencion_rechazada` |
| PA-11 | Indicadores por coordinación y periodo | Conteos coinciden con los registros | 005 | ✅ Implementada | `test_indicadores.py::TestIndicadoresCoordinaciones::test_conteo_por_coordinacion` |
