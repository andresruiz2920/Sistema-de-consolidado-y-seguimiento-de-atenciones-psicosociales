"""
T7 · Pruebas de aceptación PA-04 y PA-11.

PA-04: atenciones por profesional → resultado correcto.
PA-11: indicadores por coordinación y periodo → conteos coinciden con los registros.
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
def coordinador(db):
    return _crear_usuario("coord_t7", "COORDINADOR")


@pytest.fixture
def profesional1(db):
    return _crear_usuario("prof1_t7", "PROFESIONAL")


@pytest.fixture
def profesional2(db):
    return _crear_usuario("prof2_t7", "PROFESIONAL")


@pytest.fixture
def profesional_sin_perm(db):
    return _crear_usuario("prof_sin_t7", "PROFESIONAL")


@pytest.fixture
def coordinacion1(db):
    return Coordinacion.objects.create(nombre="Sistemas T7")


@pytest.fixture
def coordinacion2(db):
    return Coordinacion.objects.create(nombre="Diseño T7")


@pytest.fixture
def aprendiz1(db, coordinacion1):
    return Aprendiz.objects.create(
        tipo_documento="CC", numero_documento="A1",
        nombres="Ana", apellidos="Uno", coordinacion=coordinacion1,
    )


@pytest.fixture
def aprendiz2(db, coordinacion1):
    return Aprendiz.objects.create(
        tipo_documento="CC", numero_documento="A2",
        nombres="Beto", apellidos="Dos", coordinacion=coordinacion1,
    )


@pytest.fixture
def aprendiz3(db, coordinacion2):
    return Aprendiz.objects.create(
        tipo_documento="CC", numero_documento="A3",
        nombres="Clara", apellidos="Tres", coordinacion=coordinacion2,
    )


def _login(client, usuario, password="Clave-segura-2026"):
    client.get(reverse("auth:auth-csrf"))
    client.post(
        reverse("auth:auth-login"),
        {"username": usuario.username, "password": password},
        content_type="application/json",
    )


def _fecha(delta=0):
    return timezone.localdate() + datetime.timedelta(days=delta)


def _at(aprendiz, profesional, coordinacion, delta=0):
    return Atencion.objects.create(
        aprendiz=aprendiz,
        profesional=profesional,
        coordinacion=coordinacion,
        fecha=_fecha(delta),
        motivo_consulta="Test",
    )


# ---------------------------------------------------------------------------
# PA-04 · Atenciones por profesional
# ---------------------------------------------------------------------------

class TestIndicadoresProfesionales:
    def test_conteo_por_profesional(
        self, client, coordinador, profesional1, profesional2,
        aprendiz1, aprendiz2, coordinacion1
    ):
        _at(aprendiz1, profesional1, coordinacion1, -5)
        _at(aprendiz2, profesional1, coordinacion1, -3)
        _at(aprendiz1, profesional2, coordinacion1, -1)
        _login(client, coordinador)
        resp = client.get(reverse("indicadores:indicadores-profesionales"))
        assert resp.status_code == 200
        datos = {d["profesional_id"]: d["total_atenciones"] for d in resp.json()}
        assert datos[profesional1.pk] == 2
        assert datos[profesional2.pk] == 1

    def test_filtro_por_periodo(
        self, client, coordinador, profesional1, aprendiz1, coordinacion1
    ):
        hoy = timezone.localdate()
        mes_pasado = hoy - datetime.timedelta(days=40)
        Atencion.objects.create(aprendiz=aprendiz1, profesional=profesional1,
                                coordinacion=coordinacion1, fecha=mes_pasado,
                                motivo_consulta="Vieja")
        Atencion.objects.create(aprendiz=aprendiz1, profesional=profesional1,
                                coordinacion=coordinacion1, fecha=hoy,
                                motivo_consulta="Hoy")
        _login(client, coordinador)
        desde = (hoy - datetime.timedelta(days=10)).isoformat()
        resp = client.get(
            reverse("indicadores:indicadores-profesionales") + f"?desde={desde}"
        )
        assert resp.status_code == 200
        datos = {d["profesional_id"]: d["total_atenciones"] for d in resp.json()}
        assert datos.get(profesional1.pk, 0) == 1

    def test_profesional_no_accede(self, client, profesional_sin_perm):
        _login(client, profesional_sin_perm)
        resp = client.get(reverse("indicadores:indicadores-profesionales"))
        assert resp.status_code == 403

    def test_anonimo_no_accede(self, client):
        resp = client.get(reverse("indicadores:indicadores-profesionales"))
        assert resp.status_code == 403


# ---------------------------------------------------------------------------
# PA-11 · Indicadores por coordinación y periodo
# ---------------------------------------------------------------------------

class TestIndicadoresCoordinaciones:
    def test_conteo_por_coordinacion(
        self, client, coordinador, profesional1,
        aprendiz1, aprendiz2, aprendiz3, coordinacion1, coordinacion2
    ):
        _at(aprendiz1, profesional1, coordinacion1, -5)
        _at(aprendiz2, profesional1, coordinacion1, -3)
        _at(aprendiz3, profesional1, coordinacion2, -1)
        _login(client, coordinador)
        resp = client.get(reverse("indicadores:indicadores-coordinaciones"))
        assert resp.status_code == 200
        datos = {d["coordinacion_id"]: d for d in resp.json()}
        assert datos[coordinacion1.pk]["total_atenciones"] == 2
        assert datos[coordinacion2.pk]["total_atenciones"] == 1

    def test_aprendices_distintos(
        self, client, coordinador, profesional1,
        aprendiz1, aprendiz2, coordinacion1
    ):
        # aprendiz1 recibe 2 atenciones; aprendiz2 recibe 1 → distintos = 2
        _at(aprendiz1, profesional1, coordinacion1, -5)
        _at(aprendiz1, profesional1, coordinacion1, -3)
        _at(aprendiz2, profesional1, coordinacion1, -1)
        _login(client, coordinador)
        resp = client.get(reverse("indicadores:indicadores-coordinaciones"))
        assert resp.status_code == 200
        datos = {d["coordinacion_id"]: d for d in resp.json()}
        assert datos[coordinacion1.pk]["aprendices_distintos"] == 2

    def test_no_incluye_motivos_ni_observaciones(
        self, client, coordinador, profesional1, aprendiz1, coordinacion1
    ):
        _at(aprendiz1, profesional1, coordinacion1, -1)
        _login(client, coordinador)
        resp = client.get(reverse("indicadores:indicadores-coordinaciones"))
        for fila in resp.json():
            assert "motivo_consulta" not in fila
            assert "observaciones" not in fila


class TestIndicadoresPeriodos:
    def test_conteo_por_mes(
        self, client, coordinador, profesional1,
        aprendiz1, aprendiz2, coordinacion1
    ):
        hoy = timezone.localdate()
        # Dos atenciones este mes
        Atencion.objects.create(aprendiz=aprendiz1, profesional=profesional1,
                                coordinacion=coordinacion1,
                                fecha=hoy.replace(day=1), motivo_consulta="M1a")
        Atencion.objects.create(aprendiz=aprendiz2, profesional=profesional1,
                                coordinacion=coordinacion1,
                                fecha=hoy.replace(day=1), motivo_consulta="M1b")
        _login(client, coordinador)
        resp = client.get(
            reverse("indicadores:indicadores-periodos") + "?agrupar=mes"
        )
        assert resp.status_code == 200
        totales = {r["periodo"]: r["total_atenciones"] for r in resp.json()}
        mes_actual = hoy.replace(day=1).isoformat()
        assert totales.get(mes_actual, 0) == 2

    def test_orden_cronologico(
        self, client, coordinador, profesional1,
        aprendiz1, aprendiz2, coordinacion1
    ):
        hoy = timezone.localdate()
        hace_dos_meses = hoy.replace(day=1) - datetime.timedelta(days=60)
        Atencion.objects.create(aprendiz=aprendiz1, profesional=profesional1,
                                coordinacion=coordinacion1,
                                fecha=hoy.replace(day=1), motivo_consulta="Hoy")
        Atencion.objects.create(aprendiz=aprendiz2, profesional=profesional1,
                                coordinacion=coordinacion1,
                                fecha=hace_dos_meses, motivo_consulta="Antes")
        _login(client, coordinador)
        resp = client.get(reverse("indicadores:indicadores-periodos") + "?agrupar=mes")
        assert resp.status_code == 200
        periodos = [r["periodo"] for r in resp.json()]
        assert periodos == sorted(periodos)
