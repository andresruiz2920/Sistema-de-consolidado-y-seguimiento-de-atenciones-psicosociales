"""
Indicadores (PBI-005) — solo coordinadores.

Endpoints:
  GET /api/v1/indicadores/profesionales/?desde=&hasta=
  GET /api/v1/indicadores/coordinaciones/?desde=&hasta=
  GET /api/v1/indicadores/periodos/?desde=&hasta=&agrupar=mes
"""

from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncYear
from rest_framework.response import Response
from rest_framework.views import APIView

from atenciones.models import Atencion
from cuentas.permissions import EsCoordinador


def _filtrar_por_periodo(qs, params):
    if desde := params.get("desde"):
        qs = qs.filter(fecha__gte=desde)
    if hasta := params.get("hasta"):
        qs = qs.filter(fecha__lte=hasta)
    return qs


class IndicadoresProfesionalesView(APIView):
    """GET /api/v1/indicadores/profesionales/ — coordinador"""

    permission_classes = [EsCoordinador]

    def get(self, request):
        qs = _filtrar_por_periodo(Atencion.objects.all(), request.query_params)
        datos = (
            qs.values("profesional__id", "profesional__nombre_completo")
            .annotate(total_atenciones=Count("id"))
            .order_by("-total_atenciones")
        )
        return Response([
            {
                "profesional_id": r["profesional__id"],
                "profesional_nombre": r["profesional__nombre_completo"],
                "total_atenciones": r["total_atenciones"],
            }
            for r in datos
        ])


class IndicadoresCoordinacionesView(APIView):
    """GET /api/v1/indicadores/coordinaciones/ — coordinador"""

    permission_classes = [EsCoordinador]

    def get(self, request):
        qs = _filtrar_por_periodo(Atencion.objects.all(), request.query_params)
        datos = (
            qs.values("coordinacion__id", "coordinacion__nombre")
            .annotate(
                total_atenciones=Count("id"),
                aprendices_distintos=Count("aprendiz", distinct=True),
            )
            .order_by("-total_atenciones")
        )
        return Response([
            {
                "coordinacion_id": r["coordinacion__id"],
                "coordinacion_nombre": r["coordinacion__nombre"],
                "total_atenciones": r["total_atenciones"],
                "aprendices_distintos": r["aprendices_distintos"],
            }
            for r in datos
        ])


class IndicadoresPeriodosView(APIView):
    """GET /api/v1/indicadores/periodos/?agrupar=mes — coordinador"""

    permission_classes = [EsCoordinador]

    def get(self, request):
        qs = _filtrar_por_periodo(Atencion.objects.all(), request.query_params)
        agrupar = request.query_params.get("agrupar", "mes")
        trunc = TruncMonth("fecha") if agrupar == "mes" else TruncYear("fecha")
        datos = (
            qs.annotate(periodo=trunc)
            .values("periodo")
            .annotate(total_atenciones=Count("id"))
            .order_by("periodo")
        )
        return Response([
            {
                "periodo": row["periodo"].isoformat() if row["periodo"] else None,
                "total_atenciones": row["total_atenciones"],
            }
            for row in datos
        ])
