"""
T4 · Pruebas de aceptación PA-01 y PA-09.

PA-01: registrar atención válida → queda almacenada.
PA-09: registrar atención con fecha futura → se rechaza.
"""

import datetime

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from atenciones.models import Aprendiz, Atencion, Coordinacion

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
def profesional(db):
    return _crear_usuario("prof_t4", "PROFESIONAL")


@pytest.fixture
def coordinador(db):
    return _crear_usuario("coord_t4", "COORDINADOR")


@pytest.fixture
def coordinacion(db):
    return Coordinacion.objects.create(nombre="Gestión")


@pytest.fixture
def aprendiz(db, coordinacion):
    return Aprendiz.objects.create(
        tipo_documento="CC",
        numero_documento="777",
        nombres="Laura",
        apellidos="Gómez",
        coordinacion=coordinacion,
    )


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


def _hoy():
    return timezone.localdate().isoformat()


def _manana():
    return (timezone.localdate() + datetime.timedelta(days=1)).isoformat()


def _ayer():
    return (timezone.localdate() - datetime.timedelta(days=1)).isoformat()


# ---------------------------------------------------------------------------
# PA-01 · Atención válida queda almacenada
# ---------------------------------------------------------------------------

class TestAtencionValida:
    def test_crear_atencion_hoy(self, client, profesional, aprendiz, coordinacion):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {
                "aprendiz": aprendiz.pk,
                "coordinacion": coordinacion.pk,
                "fecha": _hoy(),
                "motivo_consulta": "Ansiedad académica",
                "observaciones": "Se orienta al aprendiz.",
            },
            content_type="application/json",
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["profesional"] == profesional.pk
        assert data["motivo_consulta"] == "Ansiedad académica"
        assert Atencion.objects.count() == 1

    def test_crear_atencion_fecha_pasada(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {
                "aprendiz": aprendiz.pk,
                "fecha": _ayer(),
                "motivo_consulta": "Consulta pasada",
            },
            content_type="application/json",
        )
        assert resp.status_code == 201

    def test_profesional_automatico(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {"aprendiz": aprendiz.pk, "fecha": _hoy(), "motivo_consulta": "Test"},
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert resp.json()["profesional"] == profesional.pk

    def test_listar_atenciones(self, client, profesional, aprendiz):
        Atencion.objects.create(
            aprendiz=aprendiz,
            profesional=profesional,
            fecha=timezone.localdate(),
            motivo_consulta="Lista",
        )
        _login(client, profesional)
        resp = client.get(reverse("atenciones:atencion-list-create"))
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_detalle_atencion(self, client, profesional, aprendiz):
        at = Atencion.objects.create(
            aprendiz=aprendiz,
            profesional=profesional,
            fecha=timezone.localdate(),
            motivo_consulta="Detalle",
        )
        _login(client, profesional)
        resp = client.get(reverse("atenciones:atencion-detail", args=[at.pk]))
        assert resp.status_code == 200
        assert resp.json()["motivo_consulta"] == "Detalle"

    def test_filtro_por_profesional(self, client, profesional, aprendiz):
        otro = _crear_usuario("otro_prof", "PROFESIONAL")
        Atencion.objects.create(aprendiz=aprendiz, profesional=profesional,
                                fecha=timezone.localdate(), motivo_consulta="A")
        Atencion.objects.create(aprendiz=aprendiz, profesional=otro,
                                fecha=timezone.localdate(), motivo_consulta="B")
        _login(client, profesional)
        resp = client.get(
            reverse("atenciones:atencion-list-create") + f"?profesional={profesional.pk}"
        )
        assert resp.status_code == 200
        assert len(resp.json()) == 1
        assert resp.json()[0]["motivo_consulta"] == "A"


# ---------------------------------------------------------------------------
# PA-09 · Fecha futura se rechaza
# ---------------------------------------------------------------------------

class TestFechaFutura:
    def test_fecha_futura_rechazada(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {
                "aprendiz": aprendiz.pk,
                "fecha": _manana(),
                "motivo_consulta": "Futuro",
            },
            content_type="application/json",
        )
        assert resp.status_code == 400
        assert "fecha" in str(resp.json())

    def test_fecha_hoy_no_es_futura(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {
                "aprendiz": aprendiz.pk,
                "fecha": _hoy(),
                "motivo_consulta": "Hoy",
            },
            content_type="application/json",
        )
        assert resp.status_code == 201


# ---------------------------------------------------------------------------
# Permisos sobre atenciones
# ---------------------------------------------------------------------------

class TestPermisosAtenciones:
    def test_anonimo_no_puede_listar(self, client):
        resp = client.get(reverse("atenciones:atencion-list-create"))
        assert resp.status_code == 403

    def test_coordinador_no_puede_crear_atencion(self, client, coordinador, aprendiz):
        _login(client, coordinador)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {"aprendiz": aprendiz.pk, "fecha": _hoy(), "motivo_consulta": "X"},
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_motivo_obligatorio(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:atencion-list-create"),
            {"aprendiz": aprendiz.pk, "fecha": _hoy()},
            content_type="application/json",
        )
        assert resp.status_code == 400
