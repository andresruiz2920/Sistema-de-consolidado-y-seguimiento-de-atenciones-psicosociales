"""
T3 · Pruebas de aceptación PA-08.

PA-08: crear aprendiz con documento repetido → se rechaza.
También cubre coordinaciones y permisos por rol.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from atenciones.models import Aprendiz, Coordinacion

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
    return _crear_usuario("admin_t3", "ADMIN")


@pytest.fixture
def profesional(db):
    return _crear_usuario("prof_t3", "PROFESIONAL")


@pytest.fixture
def coordinador(db):
    return _crear_usuario("coord_t3", "COORDINADOR")


@pytest.fixture
def coordinacion(db):
    return Coordinacion.objects.create(nombre="Sistemas")


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


def _aprendiz_data(**extra):
    base = {
        "tipo_documento": "CC",
        "numero_documento": "123456",
        "nombres": "Juan",
        "apellidos": "Pérez",
    }
    return {**base, **extra}


# ---------------------------------------------------------------------------
# PA-08 · Documento repetido se rechaza
# ---------------------------------------------------------------------------

class TestDocumentoUnico:
    def test_crear_aprendiz_valido(self, client, profesional):
        _login(client, profesional)
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            _aprendiz_data(),
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert Aprendiz.objects.count() == 1

    def test_documento_repetido_rechazado(self, client, profesional):
        Aprendiz.objects.create(**_aprendiz_data())
        _login(client, profesional)
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            _aprendiz_data(),
            content_type="application/json",
        )
        assert resp.status_code == 400
        assert "numero_documento" in str(resp.json())

    def test_mismo_numero_distinto_tipo_es_valido(self, client, profesional):
        Aprendiz.objects.create(**_aprendiz_data(tipo_documento="CC"))
        _login(client, profesional)
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            _aprendiz_data(tipo_documento="TI"),
            content_type="application/json",
        )
        assert resp.status_code == 201


# ---------------------------------------------------------------------------
# Permisos sobre aprendices
# ---------------------------------------------------------------------------

class TestPermisosAprendices:
    def test_anonimo_no_puede_crear_aprendiz(self, client):
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            _aprendiz_data(),
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_coordinador_no_puede_crear_aprendiz(self, client, coordinador):
        _login(client, coordinador)
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            _aprendiz_data(),
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_profesional_puede_buscar_aprendiz(self, client, profesional):
        Aprendiz.objects.create(**_aprendiz_data())
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-list-create") + "?documento=123456"
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_profesional_puede_ver_detalle(self, client, profesional):
        aprendiz = Aprendiz.objects.create(**_aprendiz_data())
        _login(client, profesional)
        resp = client.get(reverse("aprendices:aprendiz-detail", args=[aprendiz.pk]))
        assert resp.status_code == 200
        assert resp.json()["numero_documento"] == "123456"

    def test_profesional_puede_editar_aprendiz(self, client, profesional):
        aprendiz = Aprendiz.objects.create(**_aprendiz_data())
        _login(client, profesional)
        resp = client.patch(
            reverse("aprendices:aprendiz-detail", args=[aprendiz.pk]),
            {"programa": "ADSI"},
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.json()["programa"] == "ADSI"

    def test_busqueda_por_nombre_parcial(self, client, profesional):
        Aprendiz.objects.create(**_aprendiz_data(apellidos="González"))
        Aprendiz.objects.create(**_aprendiz_data(numero_documento="999", apellidos="Martínez"))
        _login(client, profesional)
        resp = client.get(reverse("aprendices:aprendiz-list-create") + "?nombre=gonz")
        assert resp.status_code == 200
        resultados = resp.json()
        assert any("González" in a["apellidos"] for a in resultados)


# ---------------------------------------------------------------------------
# Coordinaciones
# ---------------------------------------------------------------------------

class TestCoordinaciones:
    def test_autenticado_puede_listar_coordinaciones(self, client, profesional, coordinacion):
        _login(client, profesional)
        resp = client.get(reverse("coordinaciones:coordinacion-list-create"))
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_admin_puede_crear_coordinacion(self, client, admin):
        _login(client, admin)
        resp = client.post(
            reverse("coordinaciones:coordinacion-list-create"),
            {"nombre": "Contabilidad", "activa": True},
            content_type="application/json",
        )
        assert resp.status_code == 201

    def test_profesional_no_puede_crear_coordinacion(self, client, profesional):
        _login(client, profesional)
        resp = client.post(
            reverse("coordinaciones:coordinacion-list-create"),
            {"nombre": "X"},
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_admin_puede_desactivar_coordinacion(self, client, admin, coordinacion):
        _login(client, admin)
        resp = client.patch(
            reverse("coordinaciones:coordinacion-update", args=[coordinacion.pk]),
            {"activa": False},
            content_type="application/json",
        )
        assert resp.status_code == 200
        assert resp.json()["activa"] is False

    def test_nombre_duplicado_rechazado(self, client, admin, coordinacion):
        _login(client, admin)
        resp = client.post(
            reverse("coordinaciones:coordinacion-list-create"),
            {"nombre": "Sistemas"},
            content_type="application/json",
        )
        assert resp.status_code == 400

    def test_aprendiz_con_coordinacion(self, client, profesional, coordinacion):
        _login(client, profesional)
        data = _aprendiz_data(coordinacion=coordinacion.pk)
        resp = client.post(
            reverse("aprendices:aprendiz-list-create"),
            data,
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert resp.json()["coordinacion"] == coordinacion.pk
