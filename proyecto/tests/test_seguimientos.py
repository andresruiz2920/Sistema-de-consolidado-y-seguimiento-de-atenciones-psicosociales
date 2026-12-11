"""
T6 · Pruebas de aceptación PA-03 y PA-10.

PA-03: registrar seguimiento → se actualiza la historia.
PA-10: seguimiento con fecha anterior a la atención → se rechaza.
"""

import datetime

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from atenciones.models import Aprendiz, Atencion, Coordinacion, Seguimiento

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
    return _crear_usuario("prof_t6", "PROFESIONAL")


@pytest.fixture
def coordinador(db):
    return _crear_usuario("coord_t6", "COORDINADOR")


@pytest.fixture
def aprendiz(db):
    return Aprendiz.objects.create(
        tipo_documento="CC", numero_documento="888",
        nombres="María", apellidos="López",
    )


@pytest.fixture
def atencion(db, aprendiz, profesional):
    return Atencion.objects.create(
        aprendiz=aprendiz,
        profesional=profesional,
        fecha=timezone.localdate() - datetime.timedelta(days=10),
        motivo_consulta="Consulta base",
    )


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


def _url(atencion):
    return reverse("atenciones:seguimiento-list-create", args=[atencion.pk])


def _fecha(delta=0):
    return (timezone.localdate() + datetime.timedelta(days=delta)).isoformat()


# ---------------------------------------------------------------------------
# PA-03 · Registrar seguimiento actualiza la historia
# ---------------------------------------------------------------------------

class TestSeguimientoValido:
    def test_crear_seguimiento_valido(self, client, profesional, atencion):
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": _fecha(-5), "observaciones": "Mejora notable"},
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert Seguimiento.objects.count() == 1

    def test_profesional_automatico(self, client, profesional, atencion):
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": _fecha(-5), "observaciones": "Auto"},
            content_type="application/json",
        )
        assert resp.status_code == 201
        assert resp.json()["profesional"] == profesional.pk

    def test_listar_seguimientos(self, client, profesional, atencion):
        Seguimiento.objects.create(
            atencion=atencion, profesional=profesional,
            fecha=timezone.localdate() - datetime.timedelta(days=5),
            observaciones="Listado",
        )
        _login(client, profesional)
        resp = client.get(_url(atencion))
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_seguimiento_aparece_en_historial(self, client, profesional, atencion, aprendiz):
        Seguimiento.objects.create(
            atencion=atencion, profesional=profesional,
            fecha=timezone.localdate() - datetime.timedelta(days=3),
            observaciones="En historial",
        )
        _login(client, profesional)
        resp = client.get(reverse("aprendices:aprendiz-historial", args=[aprendiz.pk]))
        segs = resp.json()["atenciones"][0]["seguimientos"]
        assert len(segs) == 1
        assert segs[0]["observaciones"] == "En historial"

    def test_orden_cronologico_de_seguimientos(self, client, profesional, atencion, aprendiz):
        hoy = timezone.localdate()
        Seguimiento.objects.create(atencion=atencion, profesional=profesional,
                                   fecha=hoy - datetime.timedelta(days=2), observaciones="B")
        Seguimiento.objects.create(atencion=atencion, profesional=profesional,
                                   fecha=hoy - datetime.timedelta(days=7), observaciones="A")
        _login(client, profesional)
        resp = client.get(_url(atencion))
        fechas = [s["fecha"] for s in resp.json()]
        assert fechas == sorted(fechas)

    def test_fecha_igual_a_atencion_es_valida(self, client, profesional, atencion):
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": atencion.fecha.isoformat(), "observaciones": "Mismo día"},
            content_type="application/json",
        )
        assert resp.status_code == 201


# ---------------------------------------------------------------------------
# PA-10 · Fecha anterior a la atención se rechaza
# ---------------------------------------------------------------------------

class TestFechaAnterior:
    def test_fecha_anterior_a_atencion_rechazada(self, client, profesional, atencion):
        fecha_anterior = (atencion.fecha - datetime.timedelta(days=1)).isoformat()
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": fecha_anterior, "observaciones": "Inválido"},
            content_type="application/json",
        )
        assert resp.status_code == 400
        assert "fecha" in str(resp.json())

    def test_fecha_posterior_a_atencion_valida(self, client, profesional, atencion):
        fecha_posterior = (atencion.fecha + datetime.timedelta(days=1)).isoformat()
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": fecha_posterior, "observaciones": "Válido"},
            content_type="application/json",
        )
        assert resp.status_code == 201


# ---------------------------------------------------------------------------
# Permisos
# ---------------------------------------------------------------------------

class TestPermisosSeguimientos:
    def test_anonimo_no_puede_crear(self, client, atencion):
        resp = client.post(
            _url(atencion),
            {"fecha": _fecha(-3), "observaciones": "X"},
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_coordinador_no_puede_crear(self, client, coordinador, atencion):
        _login(client, coordinador)
        resp = client.post(
            _url(atencion),
            {"fecha": _fecha(-3), "observaciones": "X"},
            content_type="application/json",
        )
        assert resp.status_code == 403

    def test_atencion_inexistente_404(self, client, profesional):
        _login(client, profesional)
        resp = client.post(
            reverse("atenciones:seguimiento-list-create", args=[9999]),
            {"fecha": _fecha(-1), "observaciones": "X"},
            content_type="application/json",
        )
        assert resp.status_code == 404

    def test_observaciones_obligatorias(self, client, profesional, atencion):
        _login(client, profesional)
        resp = client.post(
            _url(atencion),
            {"fecha": _fecha(-3)},
            content_type="application/json",
        )
        assert resp.status_code == 400
