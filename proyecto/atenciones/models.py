from django.conf import settings
from django.db import models


class Coordinacion(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    activa = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Aprendiz(models.Model):
    class TipoDocumento(models.TextChoices):
        CC = "CC", "Cédula de ciudadanía"
        TI = "TI", "Tarjeta de identidad"
        CE = "CE", "Cédula de extranjería"
        PA = "PA", "Pasaporte"

    tipo_documento = models.CharField(max_length=2, choices=TipoDocumento.choices)
    numero_documento = models.CharField(max_length=20)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    programa = models.CharField(max_length=200, blank=True)
    ficha = models.CharField(max_length=20, blank=True)
    coordinacion = models.ForeignKey(
        Coordinacion,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="aprendices",
    )
    autorizacion_datos_fecha = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tipo_documento", "numero_documento"],
                name="aprendiz_documento_unico",
            )
        ]
        indexes = [
            models.Index(fields=["numero_documento"]),
            models.Index(fields=["apellidos", "nombres"]),
        ]

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.tipo_documento} {self.numero_documento})"


class Atencion(models.Model):
    aprendiz = models.ForeignKey(
        Aprendiz, on_delete=models.PROTECT, related_name="atenciones"
    )
    profesional = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="atenciones"
    )
    coordinacion = models.ForeignKey(
        Coordinacion, null=True, blank=True, on_delete=models.PROTECT, related_name="atenciones"
    )
    fecha = models.DateField()
    motivo_consulta = models.CharField(max_length=300)
    observaciones = models.TextField(blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha", "-creado_en"]
        indexes = [
            models.Index(fields=["fecha"]),
            models.Index(fields=["profesional", "fecha"]),
            models.Index(fields=["coordinacion", "fecha"]),
        ]

    def __str__(self):
        return f"Atención {self.pk} – {self.aprendiz} ({self.fecha})"


class Seguimiento(models.Model):
    atencion = models.ForeignKey(
        Atencion, on_delete=models.PROTECT, related_name="seguimientos"
    )
    profesional = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="seguimientos"
    )
    fecha = models.DateField()
    observaciones = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha", "creado_en"]
        indexes = [
            models.Index(fields=["atencion", "fecha"]),
        ]

    def __str__(self):
        return f"Seguimiento {self.pk} de Atención {self.atencion_id} ({self.fecha})"
