from rest_framework.generics import ListAPIView

from cuentas.permissions import EsAdmin

from .models import Auditoria
from .serializers import AuditoriaSerializer


class AuditoriaListView(ListAPIView):
    """GET /api/v1/auditoria/ — solo administradores."""

    serializer_class = AuditoriaSerializer
    permission_classes = [EsAdmin]

    def get_queryset(self):
        qs = Auditoria.objects.select_related("usuario").all()
        p = self.request.query_params
        if uid := p.get("usuario"):
            qs = qs.filter(usuario_id=uid)
        if accion := p.get("accion"):
            qs = qs.filter(accion=accion)
        if desde := p.get("desde"):
            qs = qs.filter(fecha_hora__date__gte=desde)
        if hasta := p.get("hasta"):
            qs = qs.filter(fecha_hora__date__lte=hasta)
        return qs
