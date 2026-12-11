"""
T9 · Revisión de seguridad automatizada.

Verifica las configuraciones y comportamientos de seguridad
definidos en la especificación.
"""

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import reverse

Usuario = get_user_model()
pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Configuración de seguridad
# ---------------------------------------------------------------------------

class TestConfiguracionSeguridad:
    def test_contrasenas_no_se_guardan_en_texto_plano(self, db):
        u = Usuario.objects.create_user(
            username="seg1", password="Clave-segura-2026",
            nombre_completo="Seg Uno", rol="PROFESIONAL",
        )
        assert u.password != "Clave-segura-2026"
        assert u.check_password("Clave-segura-2026")

    def test_modelo_usuario_personalizado(self):
        assert settings.AUTH_USER_MODEL == "cuentas.Usuario"

    def test_rest_framework_usa_sesion(self):
        auths = settings.REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]
        assert any("SessionAuthentication" in a for a in auths)

    def test_rest_framework_requiere_autenticacion_por_defecto(self):
        perms = settings.REST_FRAMEWORK["DEFAULT_PERMISSION_CLASSES"]
        assert any("IsAuthenticated" in p for p in perms)

    def test_zona_horaria_bogota(self):
        assert settings.TIME_ZONE == "America/Bogota"

    def test_idioma_espanol(self):
        assert settings.LANGUAGE_CODE.startswith("es")


# ---------------------------------------------------------------------------
# Endpoints: acceso sin sesión → 403
# ---------------------------------------------------------------------------

ENDPOINTS_PROTEGIDOS = [
    ("GET",  "auth:auth-me"),
    ("GET",  "usuarios:usuario-list-create"),
    ("GET",  "auditoria:auditoria-list"),
    ("GET",  "coordinaciones:coordinacion-list-create"),
    ("GET",  "aprendices:aprendiz-list-create"),
    ("GET",  "atenciones:atencion-list-create"),
    ("GET",  "indicadores:indicadores-profesionales"),
    ("GET",  "indicadores:indicadores-coordinaciones"),
    ("GET",  "indicadores:indicadores-periodos"),
]


@pytest.mark.parametrize("metodo,nombre", ENDPOINTS_PROTEGIDOS)
def test_endpoint_sin_sesion_devuelve_403(client, metodo, nombre):
    url = reverse(nombre)
    resp = getattr(client, metodo.lower())(url)
    assert resp.status_code == 403, f"{nombre} devolvió {resp.status_code}, se esperaba 403"


# ---------------------------------------------------------------------------
# Separación de roles: cada rol solo accede a lo suyo
# ---------------------------------------------------------------------------

def _crear(username, rol):
    return Usuario.objects.create_user(
        username=username, password="Clave-segura-2026",
        nombre_completo=username, rol=rol,
    )


def _login(client, usuario):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": "Clave-segura-2026"},
        content_type="application/json",
    )


class TestSeparacionRoles:
    def test_profesional_no_ve_indicadores(self, client, db):
        u = _crear("prof_seg", "PROFESIONAL")
        _login(client, u)
        assert client.get(reverse("indicadores:indicadores-profesionales")).status_code == 403

    def test_coordinador_no_ve_auditoria(self, client, db):
        u = _crear("coord_seg", "COORDINADOR")
        _login(client, u)
        assert client.get(reverse("auditoria:auditoria-list")).status_code == 403

    def test_coordinador_no_crea_aprendices(self, client, db):
        u = _crear("coord_seg2", "COORDINADOR")
        _login(client, u)
        assert client.post(
            reverse("aprendices:aprendiz-list-create"),
            {"tipo_documento": "CC", "numero_documento": "1", "nombres": "X", "apellidos": "Y"},
            content_type="application/json",
        ).status_code == 403

    def test_profesional_no_crea_usuarios(self, client, db):
        u = _crear("prof_seg2", "PROFESIONAL")
        _login(client, u)
        assert client.post(
            reverse("usuarios:usuario-list-create"),
            {"username": "x", "password": "Clave-2026", "nombre_completo": "X", "rol": "PROFESIONAL"},
            content_type="application/json",
        ).status_code == 403

    def test_admin_puede_listar_usuarios(self, client, db):
        u = _crear("admin_seg", "ADMIN")
        _login(client, u)
        assert client.get(reverse("usuarios:usuario-list-create")).status_code == 200

    def test_coordinador_puede_ver_indicadores(self, client, db):
        u = _crear("coord_seg3", "COORDINADOR")
        _login(client, u)
        assert client.get(reverse("indicadores:indicadores-profesionales")).status_code == 200


# ---------------------------------------------------------------------------
# Auditoría: acciones quedan registradas
# ---------------------------------------------------------------------------

class TestAuditoriaCompleta:
    def test_login_queda_auditado(self, client, db):
        from auditoria.models import Auditoria
        u = _crear("audit_login", "PROFESIONAL")
        _login(client, u)
        assert Auditoria.objects.filter(usuario=u, accion="LOGIN").exists()

    def test_login_fallido_queda_auditado(self, client, db):
        from auditoria.models import Auditoria
        client.get(reverse("auth:auth-csrf"))
        client.post(
            reverse("auth:auth-login"),
            {"username": "noexiste", "password": "mal"},
            content_type="application/json",
        )
        assert Auditoria.objects.filter(accion="LOGIN_FALLIDO").exists()
