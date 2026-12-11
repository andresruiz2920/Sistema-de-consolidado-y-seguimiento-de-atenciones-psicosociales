from rest_framework import serializers

from .models import Auditoria


class AuditoriaSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.CharField(source="usuario.nombre_completo", read_only=True, default=None)

    class Meta:
        model = Auditoria
        fields = ["id", "usuario", "usuario_nombre", "accion", "recurso", "recurso_id", "ip", "fecha_hora"]
