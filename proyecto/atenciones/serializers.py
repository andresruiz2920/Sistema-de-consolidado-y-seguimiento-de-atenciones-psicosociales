from rest_framework import serializers

from .models import Aprendiz, Atencion, Coordinacion


class CoordinacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coordinacion
        fields = ["id", "nombre", "activa"]


class AprendizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aprendiz
        fields = [
            "id",
            "tipo_documento",
            "numero_documento",
            "nombres",
            "apellidos",
            "programa",
            "ficha",
            "coordinacion",
            "autorizacion_datos_fecha",
        ]

    def validate(self, data):
        tipo = data.get("tipo_documento", getattr(self.instance, "tipo_documento", None))
        numero = data.get("numero_documento", getattr(self.instance, "numero_documento", None))
        qs = Aprendiz.objects.filter(tipo_documento=tipo, numero_documento=numero)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                {"numero_documento": "Ya existe un aprendiz con ese tipo y número de documento."}
            )
        return data


class AtencionSerializer(serializers.ModelSerializer):
    profesional = serializers.PrimaryKeyRelatedField(read_only=True)
    profesional_nombre = serializers.CharField(source="profesional.nombre_completo", read_only=True)

    class Meta:
        model = Atencion
        fields = [
            "id",
            "aprendiz",
            "profesional",
            "profesional_nombre",
            "coordinacion",
            "fecha",
            "motivo_consulta",
            "observaciones",
            "creado_en",
        ]
        read_only_fields = ["profesional", "profesional_nombre", "creado_en"]

    def validate_fecha(self, value):
        from django.utils import timezone
        hoy = timezone.localdate()
        if value > hoy:
            raise serializers.ValidationError("La fecha no puede ser futura.")
        return value


class HistorialAtencionSerializer(serializers.ModelSerializer):
    """Atención con sus seguimientos, para el historial del aprendiz."""

    profesional_nombre = serializers.CharField(source="profesional.nombre_completo", read_only=True)
    seguimientos = serializers.SerializerMethodField()

    class Meta:
        model = Atencion
        fields = [
            "id",
            "fecha",
            "profesional",
            "profesional_nombre",
            "coordinacion",
            "motivo_consulta",
            "observaciones",
            "creado_en",
            "seguimientos",
        ]

    def get_seguimientos(self, obj):
        # Importación local para evitar ciclo; Seguimiento vive en el mismo modelo
        from .models import Seguimiento  # noqa: PLC0415 — creado en T6
        qs = Seguimiento.objects.filter(atencion=obj).order_by("fecha", "creado_en")
        return SeguimientoResumenSerializer(qs, many=True).data


class SeguimientoResumenSerializer(serializers.ModelSerializer):
    profesional_nombre = serializers.CharField(source="profesional.nombre_completo", read_only=True)

    class Meta:
        from .models import Seguimiento  # noqa: PLC0415
        model = Seguimiento
        fields = ["id", "fecha", "profesional", "profesional_nombre", "observaciones", "creado_en"]


class SeguimientoSerializer(serializers.ModelSerializer):
    profesional = serializers.PrimaryKeyRelatedField(read_only=True)
    profesional_nombre = serializers.CharField(source="profesional.nombre_completo", read_only=True)

    class Meta:
        from .models import Seguimiento  # noqa: PLC0415
        model = Seguimiento
        fields = ["id", "atencion", "fecha", "profesional", "profesional_nombre", "observaciones", "creado_en"]
        read_only_fields = ["atencion", "profesional", "profesional_nombre", "creado_en"]

    def validate_fecha(self, value):
        # La fecha no puede ser anterior a la de la atención (PA-10)
        atencion = self.context.get("atencion")
        if atencion and value < atencion.fecha:
            raise serializers.ValidationError(
                "La fecha del seguimiento no puede ser anterior a la de la atención."
            )
        return value
