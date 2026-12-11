"""
T5 · Pruebas de aceptación PA-02 y PA-06.

PA-02: buscar aprendiz existente → se muestra historial.
PA-06: consultar antecedentes completos → información consolidada
       (atenciones y seguimientos en orden cronológico).
"""

import datetime

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from atenciones.models import Aprendiz, Atencion, Coordinacion, Seguimiento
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
def profesional(db):
    return _crear_usuario("prof_t5", "PROFESIONAL")


@pytest.fixture
def coordinacion(db):
    return Coordinacion.objects.create(nombre="Diseño")


@pytest.fixture
def aprendiz(db, coordinacion):
    return Aprendiz.objects.create(
        tipo_documento="CC",
        numero_documento="555",
        nombres="Carlos",
        apellidos="Ruiz",
        coordinacion=coordinacion,
    )


@pytest.fixture
def atencion(db, aprendiz, profesional):
    return Atencion.objects.create(
        aprendiz=aprendiz,
        profesional=profesional,
        fecha=timezone.localdate() - datetime.timedelta(days=10),
        motivo_consulta="Primera consulta",
    )


@pytest.fixture
def seguimiento(db, atencion, profesional):
    return Seguimiento.objects.create(
        atencion=atencion,
        profesional=profesional,
        fecha=timezone.localdate() - datetime.timedelta(days=5),
        observaciones="Seguimiento inicial",
    )


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


# ---------------------------------------------------------------------------
# PA-02 · Buscar aprendiz → se muestra historial
# ---------------------------------------------------------------------------

class TestBuscarAprendiz:
    def test_buscar_por_documento(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-list-create") + "?documento=555"
        )
        assert resp.status_code == 200
        resultados = resp.json()
        assert len(resultados) == 1
        assert resultados[0]["numero_documento"] == "555"

    def test_buscar_por_nombre_parcial(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-list-create") + "?nombre=rui"
        )
        assert resp.status_code == 200
        assert any(a["apellidos"] == "Ruiz" for a in resp.json())

    def test_buscar_sin_resultados(self, client, profesional):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-list-create") + "?documento=99999"
        )
        assert resp.status_code == 200
        assert resp.json() == []

    def test_busqueda_deja_auditoria(self, client, profesional):
        _login(client, profesional)
        client.get(reverse("aprendices:aprendiz-list-create") + "?documento=555")
        assert Auditoria.objects.filter(
            usuario=profesional, accion="BUSCAR_APRENDICES"
        ).exists()


# ---------------------------------------------------------------------------
# PA-06 · Antecedentes completos en orden cronológico
# ---------------------------------------------------------------------------

class TestHistorialCompleto:
    def test_historial_contiene_aprendiz_y_atenciones(
        self, client, profesional, aprendiz, atencion
    ):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-historial", args=[aprendiz.pk])
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["aprendiz"]["numero_documento"] == "555"
        assert len(data["atenciones"]) == 1
        assert data["atenciones"][0]["motivo_consulta"] == "Primera consulta"

    def test_historial_incluye_seguimientos(
        self, client, profesional, aprendiz, atencion, seguimiento
    ):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-historial", args=[aprendiz.pk])
        )
        assert resp.status_code == 200
        segs = resp.json()["atenciones"][0]["seguimientos"]
        assert len(segs) == 1
        assert segs[0]["observaciones"] == "Seguimiento inicial"

    def test_historial_orden_cronologico(
        self, client, profesional, aprendiz, coordinacion
    ):
        hoy = timezone.localdate()
        at1 = Atencion.objects.create(
            aprendiz=aprendiz, profesional=profesional,
            fecha=hoy - datetime.timedelta(days=20), motivo_consulta="Antigua"
        )
        at2 = Atencion.objects.create(
            aprendiz=aprendiz, profesional=profesional,
            fecha=hoy - datetime.timedelta(days=5), motivo_consulta="Reciente"
        )
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-historial", args=[aprendiz.pk])
        )
        fechas = [a["fecha"] for a in resp.json()["atenciones"]]
        assert fechas == sorted(fechas)

    def test_historial_deja_auditoria(self, client, profesional, aprendiz, atencion):
        _login(client, profesional)
        client.get(reverse("aprendices:aprendiz-historial", args=[aprendiz.pk]))
        assert Auditoria.objects.filter(
            usuario=profesional, accion="VER_HISTORIAL", recurso_id=aprendiz.pk
        ).exists()

    def test_historial_aprendiz_inexistente_404(self, client, profesional):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-historial", args=[9999])
        )
        assert resp.status_code == 404

    def test_historial_sin_atenciones_vacio(self, client, profesional, aprendiz):
        _login(client, profesional)
        resp = client.get(
            reverse("aprendices:aprendiz-historial", args=[aprendiz.pk])
        )
        assert resp.status_code == 200
        assert resp.json()["atenciones"] == []
