import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Coordinacion",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nombre", models.CharField(max_length=120, unique=True)),
                ("activa", models.BooleanField(default=True)),
            ],
            options={"ordering": ["nombre"]},
        ),
        migrations.CreateModel(
            name="Aprendiz",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("tipo_documento", models.CharField(
                    max_length=2,
                    choices=[("CC", "Cédula de ciudadanía"), ("TI", "Tarjeta de identidad"),
                             ("CE", "Cédula de extranjería"), ("PA", "Pasaporte")],
                )),
                ("numero_documento", models.CharField(max_length=20)),
                ("nombres", models.CharField(max_length=100)),
                ("apellidos", models.CharField(max_length=100)),
                ("programa", models.CharField(max_length=200, blank=True)),
                ("ficha", models.CharField(max_length=20, blank=True)),
                ("autorizacion_datos_fecha", models.DateField(null=True, blank=True)),
                (
                    "coordinacion",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="aprendices",
                        to="atenciones.coordinacion",
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name="aprendiz",
            constraint=models.UniqueConstraint(
                fields=["tipo_documento", "numero_documento"],
                name="aprendiz_documento_unico",
            ),
        ),
        migrations.AddIndex(
            model_name="aprendiz",
            index=models.Index(fields=["numero_documento"], name="aprendiz_numero_doc_idx"),
        ),
        migrations.AddIndex(
            model_name="aprendiz",
            index=models.Index(fields=["apellidos", "nombres"], name="aprendiz_nombre_idx"),
        ),
    ]
