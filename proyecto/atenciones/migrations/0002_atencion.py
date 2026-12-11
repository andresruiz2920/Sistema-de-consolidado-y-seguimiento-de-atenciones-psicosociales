import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("atenciones", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Atencion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("fecha", models.DateField()),
                ("motivo_consulta", models.CharField(max_length=300)),
                ("observaciones", models.TextField(blank=True)),
                ("creado_en", models.DateTimeField(auto_now_add=True)),
                (
                    "aprendiz",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="atenciones",
                        to="atenciones.aprendiz",
                    ),
                ),
                (
                    "coordinacion",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="atenciones",
                        to="atenciones.coordinacion",
                    ),
                ),
                (
                    "profesional",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="atenciones",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={"ordering": ["-fecha", "-creado_en"]},
        ),
        migrations.AddIndex(
            model_name="atencion",
            index=models.Index(fields=["fecha"], name="atencion_fecha_idx"),
        ),
        migrations.AddIndex(
            model_name="atencion",
            index=models.Index(fields=["profesional", "fecha"], name="atencion_prof_fecha_idx"),
        ),
        migrations.AddIndex(
            model_name="atencion",
            index=models.Index(fields=["coordinacion", "fecha"], name="atencion_coord_fecha_idx"),
        ),
    ]
