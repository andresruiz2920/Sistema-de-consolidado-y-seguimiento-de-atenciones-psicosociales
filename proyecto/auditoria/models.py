from django.conf import settings
from django.db import models


class Auditoria(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="eventos_auditoria",
    )
    accion = models.CharField(max_length=64)
    recurso = models.CharField(max_length=64)
    recurso_id = models.BigIntegerField(null=True, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha_hora"]
        indexes = [models.Index(fields=["usuario", "fecha_hora"])]

    def __str__(self):
        return f"{self.accion} {self.recurso} por {self.usuario_id} a {self.fecha_hora}"
