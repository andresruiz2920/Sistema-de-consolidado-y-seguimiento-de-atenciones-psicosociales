from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.services import registrar
from cuentas.permissions import EsAdmin, EsProfesional

from .models import Aprendiz, Atencion, Coordinacion, Seguimiento
from .serializers import (
    AprendizSerializer,
    AtencionSerializer,
    CoordinacionSerializer,
    HistorialAtencionSerializer,
    SeguimientoSerializer,
)


def _ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")


# ---------------------------------------------------------------------------
# Coordinaciones
# ---------------------------------------------------------------------------

class CoordinacionListCreateView(APIView):
    """
    GET  /api/v1/coordinaciones/  — autenticado
    POST /api/v1/coordinaciones/  — admin
    """

    def get_permissions(self):
        if self.request.method == "POST":
            return [EsAdmin()]
        from rest_framework.permissions import IsAuthenticated
        return [IsAuthenticated()]

    def get(self, request):
        qs = Coordinacion.objects.all()
        return Response(CoordinacionSerializer(qs, many=True).data)

    def post(self, request):
        ser = CoordinacionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        obj = ser.save()
        registrar(usuario=request.user, accion="CREAR_COORDINACION",
                  recurso="coordinacion", recurso_id=obj.pk, ip=_ip(request))
        return Response(CoordinacionSerializer(obj).data, status=status.HTTP_201_CREATED)


class CoordinacionUpdateView(APIView):
    """PATCH /api/v1/coordinaciones/{id}/ — admin"""

    permission_classes = [EsAdmin]

    def patch(self, request, pk):
        try:
            obj = Coordinacion.objects.get(pk=pk)
        except Coordinacion.DoesNotExist:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)
        ser = CoordinacionSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        registrar(usuario=request.user, accion="EDITAR_COORDINACION",
                  recurso="coordinacion", recurso_id=obj.pk, ip=_ip(request))
        return Response(CoordinacionSerializer(obj).data)


# ---------------------------------------------------------------------------
# Aprendices
# ---------------------------------------------------------------------------

class AprendizListCreateView(APIView):
    """
    GET  /api/v1/aprendices/?documento=&nombre=  — profesional
    POST /api/v1/aprendices/                      — profesional
    """

    permission_classes = [EsProfesional]

    def get(self, request):
        qs = Aprendiz.objects.select_related("coordinacion").all()
        if doc := request.query_params.get("documento"):
            qs = qs.filter(numero_documento__icontains=doc)
        if nombre := request.query_params.get("nombre"):
            # búsqueda simple sin unaccent (disponible con PostgreSQL; en SQLite se hace igual)
            qs = qs.filter(
                apellidos__icontains=nombre
            ) | qs.filter(
                nombres__icontains=nombre
            )
        registrar(usuario=request.user, accion="BUSCAR_APRENDICES",
                  recurso="aprendiz", ip=_ip(request))
        return Response(AprendizSerializer(qs.distinct(), many=True).data)

    def post(self, request):
        ser = AprendizSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        obj = ser.save()
        registrar(usuario=request.user, accion="CREAR_APRENDIZ",
                  recurso="aprendiz", recurso_id=obj.pk, ip=_ip(request))
        return Response(AprendizSerializer(obj).data, status=status.HTTP_201_CREATED)


class AprendizDetailView(APIView):
    """GET, PATCH /api/v1/aprendices/{id}/ — profesional"""

    permission_classes = [EsProfesional]

    def _get_obj(self, pk):
        try:
            return Aprendiz.objects.select_related("coordinacion").get(pk=pk)
        except Aprendiz.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self._get_obj(pk)
        if obj is None:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)
        registrar(usuario=request.user, accion="VER_APRENDIZ",
                  recurso="aprendiz", recurso_id=obj.pk, ip=_ip(request))
        return Response(AprendizSerializer(obj).data)

    def patch(self, request, pk):
        obj = self._get_obj(pk)
        if obj is None:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)
        ser = AprendizSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        registrar(usuario=request.user, accion="EDITAR_APRENDIZ",
                  recurso="aprendiz", recurso_id=obj.pk, ip=_ip(request))
        return Response(AprendizSerializer(obj).data)


# ---------------------------------------------------------------------------
# Atenciones
# ---------------------------------------------------------------------------

class AtencionListCreateView(APIView):
    """
    GET  /api/v1/atenciones/?desde=&hasta=&profesional=  — profesional
    POST /api/v1/atenciones/                              — profesional
    """

    permission_classes = [EsProfesional]

    def get(self, request):
        qs = Atencion.objects.select_related("aprendiz", "profesional", "coordinacion")
        if desde := request.query_params.get("desde"):
            qs = qs.filter(fecha__gte=desde)
        if hasta := request.query_params.get("hasta"):
            qs = qs.filter(fecha__lte=hasta)
        if prof := request.query_params.get("profesional"):
            qs = qs.filter(profesional_id=prof)
        return Response(AtencionSerializer(qs, many=True).data)

    def post(self, request):
        ser = AtencionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        obj = ser.save(profesional=request.user)
        registrar(usuario=request.user, accion="CREAR_ATENCION",
                  recurso="atencion", recurso_id=obj.pk, ip=_ip(request))
        return Response(AtencionSerializer(obj).data, status=status.HTTP_201_CREATED)


class AtencionDetailView(APIView):
    """GET /api/v1/atenciones/{id}/ — profesional"""

    permission_classes = [EsProfesional]

    def get(self, request, pk):
        try:
            obj = Atencion.objects.select_related(
                "aprendiz", "profesional", "coordinacion"
            ).get(pk=pk)
        except Atencion.DoesNotExist:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)
        registrar(usuario=request.user, accion="VER_ATENCION",
                  recurso="atencion", recurso_id=obj.pk, ip=_ip(request))
        return Response(AtencionSerializer(obj).data)


# ---------------------------------------------------------------------------
# Historial del aprendiz (PA-02, PA-06)
# ---------------------------------------------------------------------------

class AprendizHistorialView(APIView):
    """GET /api/v1/aprendices/{id}/historial/ — profesional"""

    permission_classes = [EsProfesional]

    def get(self, request, pk):
        try:
            aprendiz = Aprendiz.objects.get(pk=pk)
        except Aprendiz.DoesNotExist:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)

        atenciones = (
            Atencion.objects.filter(aprendiz=aprendiz)
            .select_related("profesional", "coordinacion")
            .prefetch_related("seguimientos__profesional")
            .order_by("fecha", "creado_en")
        )
        registrar(
            usuario=request.user,
            accion="VER_HISTORIAL",
            recurso="aprendiz",
            recurso_id=aprendiz.pk,
            ip=_ip(request),
        )
        return Response({
            "aprendiz": AprendizSerializer(aprendiz).data,
            "atenciones": HistorialAtencionSerializer(atenciones, many=True).data,
        })


# ---------------------------------------------------------------------------
# Seguimientos (PA-03, PA-10)
# ---------------------------------------------------------------------------

class SeguimientoListCreateView(APIView):
    """
    GET  /api/v1/atenciones/{atencion_id}/seguimientos/  — profesional
    POST /api/v1/atenciones/{atencion_id}/seguimientos/  — profesional
    """

    permission_classes = [EsProfesional]

    def _get_atencion(self, pk):
        try:
            return Atencion.objects.get(pk=pk)
        except Atencion.DoesNotExist:
            return None

    def get(self, request, atencion_pk):
        atencion = self._get_atencion(atencion_pk)
        if atencion is None:
            return Response({"detail": "Atención no encontrada."}, status=status.HTTP_404_NOT_FOUND)
        qs = Seguimiento.objects.filter(atencion=atencion).select_related("profesional")
        return Response(SeguimientoSerializer(qs, many=True).data)

    def post(self, request, atencion_pk):
        atencion = self._get_atencion(atencion_pk)
        if atencion is None:
            return Response({"detail": "Atención no encontrada."}, status=status.HTTP_404_NOT_FOUND)
        ser = SeguimientoSerializer(data=request.data, context={"atencion": atencion})
        ser.is_valid(raise_exception=True)
        obj = ser.save(atencion=atencion, profesional=request.user)
        registrar(
            usuario=request.user,
            accion="CREAR_SEGUIMIENTO",
            recurso="seguimiento",
            recurso_id=obj.pk,
            ip=_ip(request),
        )
        return Response(SeguimientoSerializer(obj).data, status=status.HTTP_201_CREATED)
