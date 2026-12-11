"""
T2 · Pruebas de aceptación PA-05 y PA-07.

PA-05: usuario sin permisos recibe 403.
PA-07: consultar un historial deja registro en auditoría.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from auditoria.models import Auditoria

Usuario = get_user_model()
pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _crear_usuario(username, rol, password="Clave-segura-2026"):
    return Usuario.objects.create_user(
        username=username,
        password=password,
        nombre_completo=username.capitalize(),
        rol=rol,
    )


@pytest.fixture
def admin(db):
    return _crear_usuario("admin1", "ADMIN")


@pytest.fixture
def profesional(db):
    return _crear_usuario("prof1", "PROFESIONAL")


@pytest.fixture
def coordinador(db):
    return _crear_usuario("coord1", "COORDINADOR")


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


# ---------------------------------------------------------------------------
# PA-05 · Usuario sin permisos recibe acceso denegado
# ---------------------------------------------------------------------------

class TestAccesoDenegado:
    def test_anonimo_en_me_recibe_403(self, client):
        resp = client.get(reverse("auth:auth-me"))
        assert resp.status_code == 403

    def test_profesional_no_accede_a_usuarios(self, client, profesional):
        _login(client, profesional)
        resp = client.get(reverse("usuarios:usuario-list-create"))
        assert resp.status_code == 403

    def test_coordinador_no_accede_a_usuarios(self, client, coordinador):
        _login(client, coordinador)
        resp = client.get(reverse("usuarios:usuario-list-create"))
        assert resp.status_code == 403

    def test_profesional_no_accede_a_auditoria(self, client, profesional):
        _login(client, profesional)
        resp = client.get(reverse("auditoria:auditoria-list"))
        assert resp.status_code == 403

    def test_coordinador_no_accede_a_auditoria(self, client, coordinador):
        _login(client, coordinador)
        resp = client.get(reverse("auditoria:auditoria-list"))
        assert resp.status_code == 403

    def test_login_fallido_deja_auditoria(self, client):
        client.get(reverse("auth:auth-csrf"))
        client.post(
            reverse("auth:auth-login"),
            {"username": "nadie", "password": "mal"},
            content_type="application/json",
        )
        assert Auditoria.objects.filter(accion="LOGIN_FALLIDO").exists()


# ---------------------------------------------------------------------------
# PA-07 · Consultar un historial deja registro en auditoría
# ---------------------------------------------------------------------------

class TestAuditoriaDeAcceso:
    def test_login_exitoso_queda_en_auditoria(self, client, profesional):
        _login(client, profesional)
        assert Auditoria.objects.filter(usuario=profesional, accion="LOGIN").exists()

    def test_logout_queda_en_auditoria(self, client, profesional):
        _login(client, profesional)
        client.post(reverse("auth:auth-logout"), content_type="application/json")
        assert Auditoria.objects.filter(usuario=profesional, accion="LOGOUT").exists()

    def test_crear_usuario_queda_en_auditoria(self, client, admin):
        _login(client, admin)
        client.post(
            reverse("usuarios:usuario-list-create"),
            {
                "username": "nuevo",
                "password": "Clave-segura-2026",
                "nombre_completo": "Nuevo Usuario",
                "rol": "PROFESIONAL",
                "is_active": True,
            },
            content_type="application/json",
        )
        assert Auditoria.objects.filter(usuario=admin, accion="CREAR_USUARIO").exists()

    def test_admin_lee_auditoria(self, client, admin, profesional):
        # Generar un evento primero
        _login(client, profesional)
        client.post(reverse("auth:auth-logout"), content_type="application/json")
        _login(client, admin)
        resp = client.get(reverse("auditoria:auditoria-list"))
        assert resp.status_code == 200
        acciones = [e["accion"] for e in resp.json()["results"]]
        assert "LOGIN" in acciones


# ---------------------------------------------------------------------------
# Flujo de sesión
# ---------------------------------------------------------------------------

class TestSesion:
    def test_login_devuelve_datos_del_usuario(self, client, profesional):
        client.get(reverse("auth:auth-csrf"))
        resp = client.post(
            reverse("auth:auth-login"),
            {"username": profesional.username, "password": "Clave-segura-2026"},
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.json()["rol"] == "PROFESIONAL"

    def test_me_devuelve_usuario_autenticado(self, client, profesional):
        _login(client, profesional)
        resp = client.get(reverse("auth:auth-me"))
        assert resp.status_code == 200
        assert resp.json()["username"] == profesional.username

    def test_admin_crea_y_edita_usuario(self, client, admin):
        _login(client, admin)
        resp = client.post(
            reverse("usuarios:usuario-list-create"),
            {
                "username": "edit_me",
                "password": "Clave-segura-2026",
                "nombre_completo": "Editable",
                "rol": "PROFESIONAL",
                "is_active": True,
            },
            content_type="application/json",
        )
        assert resp.status_code == 201
        uid = resp.json()["id"]
        resp2 = client.patch(
            reverse("usuarios:usuario-update", args=[uid]),
            {"is_active": False},
            content_type="application/json",
        )
        assert resp2.status_code == 200
        assert resp2.json()["is_active"] is False
