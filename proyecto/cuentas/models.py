from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    class Rol(models.TextChoices):
        PROFESIONAL = "PROFESIONAL", "Profesional psicosocial"
        COORDINADOR = "COORDINADOR", "Coordinador"
        ADMIN = "ADMIN", "Administrador"

    nombre_completo = models.CharField(max_length=150)
    rol = models.CharField(max_length=12, choices=Rol.choices)

    REQUIRED_FIELDS = ["nombre_completo", "rol"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rol__in=["PROFESIONAL", "COORDINADOR", "ADMIN"]),
                name="usuario_rol_valido",
            )
        ]

    def __str__(self):
        return self.nombre_completo or self.username
