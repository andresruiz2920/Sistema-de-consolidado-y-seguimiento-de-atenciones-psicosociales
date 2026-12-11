from django.urls import path

from . import web_views

# app_name = "web"   <-- borrar o comentar esta línea

urlpatterns = [
    
    path("", web_views.login_view, name="login"),
    path("salir/", web_views.logout_view, name="logout"),

    # Profesional
    path("aprendices/", web_views.buscar_aprendiz, name="buscar_aprendiz"),
    path("aprendices/nuevo/", web_views.nuevo_aprendiz, name="nuevo_aprendiz"),
    path("aprendices/<int:pk>/historial/", web_views.historial, name="historial"),
    path("atenciones/nueva/", web_views.nueva_atencion, name="nueva_atencion"),
    path("atenciones/<int:atencion_pk>/seguimiento/", web_views.nuevo_seguimiento, name="nuevo_seguimiento"),

    # Coordinador
    path("indicadores/", web_views.indicadores, name="indicadores"),

    # Admin
    path("usuarios/", web_views.usuarios, name="usuarios"),
    path("usuarios/nuevo/", web_views.nuevo_usuario, name="nuevo_usuario"),
    path("usuarios/<int:pk>/editar/", web_views.editar_usuario, name="editar_usuario"),
    path("auditoria/", web_views.auditoria, name="auditoria"),
]
