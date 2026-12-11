import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError

Usuario = get_user_model()
pytestmark = pytest.mark.django_db


def crear(**extra):
    datos = {"username": "ana", "password": "Clave-segura-2026", "nombre_completo": "Ana Pérez",
             "rol": Usuario.Rol.PROFESIONAL}
    return Usuario.objects.create_user(**(datos | extra))


def test_usa_el_modelo_personalizado_y_postgresql():
    assert settings.AUTH_USER_MODEL == "cuentas.Usuario"
    assert settings.DATABASES["default"]["ENGINE"].endswith("postgresql")


def test_crea_usuario_con_rol_y_clave_cifrada():
    usuario = crear()
    assert usuario.rol == "PROFESIONAL"
    assert usuario.password != "Clave-segura-2026"
    assert usuario.check_password("Clave-segura-2026")


def test_rol_es_obligatorio():
    with pytest.raises(ValidationError):
        Usuario(username="x", password="y", nombre_completo="X").full_clean()


def test_la_base_de_datos_rechaza_un_rol_invalido():
    with pytest.raises(IntegrityError):
        crear(rol="OTRO")
