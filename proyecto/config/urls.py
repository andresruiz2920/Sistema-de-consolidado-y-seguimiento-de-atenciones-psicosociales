from django.urls import include, path

from atenciones.urls import aprendiz_urlpatterns, atencion_urlpatterns, coordinacion_urlpatterns
from auditoria.urls import urlpatterns as auditoria_urls
from cuentas.urls import auth_urlpatterns, usuario_urlpatterns
from cuentas.web_urls import urlpatterns as web_urls
from indicadores.urls import urlpatterns as indicadores_urls

urlpatterns = [
    # Interfaz web
    path("", include((web_urls, "web"))),

    # API REST
    path("api/v1/auth/", include((auth_urlpatterns, "auth"))),
    path("api/v1/usuarios/", include((usuario_urlpatterns, "usuarios"))),
    path("api/v1/auditoria/", include((auditoria_urls, "auditoria"))),
    path("api/v1/coordinaciones/", include((coordinacion_urlpatterns, "coordinaciones"))),
    path("api/v1/aprendices/", include((aprendiz_urlpatterns, "aprendices"))),
    path("api/v1/atenciones/", include((atencion_urlpatterns, "atenciones"))),
    path("api/v1/indicadores/", include((indicadores_urls, "indicadores"))),
]
