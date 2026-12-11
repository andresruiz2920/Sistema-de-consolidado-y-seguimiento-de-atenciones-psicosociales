"""Vistas web (HTML) para la aplicación."""

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie

from atenciones.models import Aprendiz, Atencion, Coordinacion, Seguimiento
from atenciones.serializers import AprendizSerializer, AtencionSerializer, SeguimientoSerializer
from auditoria.models import Auditoria
from auditoria.services import registrar

from .models import Usuario

# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
Usuario = get_user_model()

def _ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")

@ensure_csrf_cookie
def login_view(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")


def login_view(request):
    if request.user.is_authenticated:
        return _home_redirect(request.user)
    error = None
    if request.method == "POST":
        u = authenticate(request, username=request.POST.get("username"),
                         password=request.POST.get("password"))
        if u:
            login(request, u)
            registrar(usuario=u, accion="LOGIN", recurso="sesion", ip=_ip(request))
            return _home_redirect(u)
        registrar(usuario=None, accion="LOGIN_FALLIDO", recurso="sesion", ip=_ip(request))
        error = "Credenciales incorrectas."
    return render(request, "login.html", {"error": error})


def _home_redirect(usuario):
    rol = usuario.rol
    if rol == "PROFESIONAL":
        return redirect("web:buscar_aprendiz")
    if rol == "COORDINADOR":
        return redirect("web:indicadores")
    return redirect("web:usuarios")


@require_POST
@login_required
def logout_view(request):
    registrar(usuario=request.user, accion="LOGOUT", recurso="sesion", ip=_ip(request))
    logout(request)
    return redirect("web:login")


# ---------------------------------------------------------------------------
# Profesional: aprendices
# ---------------------------------------------------------------------------

def _requiere_rol(*roles):
    """Decorator simple de rol."""
    def decorator(func):
        from functools import wraps
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("web:login")
            if request.user.rol not in roles:
                return render(request, "base.html", {"messages": [{"tags": "error", "message": "Acceso denegado."}]}, status=403)
            return func(request, *args, **kwargs)
        return wrapper
    return decorator


@_requiere_rol("PROFESIONAL")
def buscar_aprendiz(request):
    q = request.GET.get("q", "").strip()
    aprendices = None
    if q:
        aprendices = (
            Aprendiz.objects.filter(numero_documento__icontains=q) |
            Aprendiz.objects.filter(apellidos__icontains=q) |
            Aprendiz.objects.filter(nombres__icontains=q)
        ).distinct().select_related("coordinacion")
        registrar(usuario=request.user, accion="BUSCAR_APRENDICES", recurso="aprendiz", ip=_ip(request))
    return render(request, "buscar_aprendiz.html", {"aprendices": aprendices, "q": q})


@_requiere_rol("PROFESIONAL")
def nuevo_aprendiz(request):
    coordinaciones = Coordinacion.objects.filter(activa=True).order_by("nombre")
    datos = {}
    errores = {}
    if request.method == "POST":
        datos = request.POST
        ser = AprendizSerializer(data=request.POST)
        if ser.is_valid():
            obj = ser.save()
            registrar(usuario=request.user, accion="CREAR_APRENDIZ",
                      recurso="aprendiz", recurso_id=obj.pk, ip=_ip(request))
            messages.success(request, "Aprendiz registrado.")
            return redirect("web:historial", pk=obj.pk)
        errores = ser.errors
    return render(request, "nuevo_aprendiz.html",
                  {"coordinaciones": coordinaciones, "datos": datos, "errores": errores})


@_requiere_rol("PROFESIONAL")
def historial(request, pk):
    aprendiz = get_object_or_404(Aprendiz, pk=pk)
    atenciones = (
        Atencion.objects.filter(aprendiz=aprendiz)
        .select_related("profesional", "coordinacion")
        .prefetch_related("seguimientos__profesional")
        .order_by("fecha", "creado_en")
    )
    registrar(usuario=request.user, accion="VER_HISTORIAL",
              recurso="aprendiz", recurso_id=aprendiz.pk, ip=_ip(request))
    return render(request, "historial.html", {"aprendiz": aprendiz, "atenciones": atenciones})


# ---------------------------------------------------------------------------
# Profesional: atenciones
# ---------------------------------------------------------------------------

@_requiere_rol("PROFESIONAL")
def nueva_atencion(request):
    aprendices = Aprendiz.objects.select_related("coordinacion").order_by("apellidos")
    coordinaciones = Coordinacion.objects.filter(activa=True).order_by("nombre")
    datos = {}
    errores = {}
    if request.method == "POST":
        datos = request.POST
        ser = AtencionSerializer(data=request.POST)
        if ser.is_valid():
            obj = ser.save(profesional=request.user)
            registrar(usuario=request.user, accion="CREAR_ATENCION",
                      recurso="atencion", recurso_id=obj.pk, ip=_ip(request))
            messages.success(request, "Atención registrada.")
            return redirect("web:historial", pk=obj.aprendiz.pk)
        errores = ser.errors
    return render(request, "nueva_atencion.html", {
        "aprendices": aprendices,
        "coordinaciones": coordinaciones,
        "datos": datos,
        "errores": errores,
        "hoy": timezone.localdate().isoformat(),
    })


# ---------------------------------------------------------------------------
# Profesional: seguimientos
# ---------------------------------------------------------------------------

@_requiere_rol("PROFESIONAL")
def nuevo_seguimiento(request, atencion_pk):
    atencion = get_object_or_404(
        Atencion.objects.select_related("aprendiz"), pk=atencion_pk
    )
    datos = {}
    errores = {}
    if request.method == "POST":
        datos = request.POST
        ser = SeguimientoSerializer(data=request.POST, context={"atencion": atencion})
        if ser.is_valid():
            obj = ser.save(atencion=atencion, profesional=request.user)
            registrar(usuario=request.user, accion="CREAR_SEGUIMIENTO",
                      recurso="seguimiento", recurso_id=obj.pk, ip=_ip(request))
            messages.success(request, "Seguimiento registrado.")
            return redirect("web:historial", pk=atencion.aprendiz.pk)
        errores = ser.errors
    return render(request, "nuevo_seguimiento.html", {
        "atencion": atencion,
        "datos": datos,
        "errores": errores,
        "hoy": timezone.localdate().isoformat(),
    })


# ---------------------------------------------------------------------------
# Coordinador: indicadores
# ---------------------------------------------------------------------------

@_requiere_rol("COORDINADOR")
def indicadores(request):
    desde = request.GET.get("desde", "")
    hasta = request.GET.get("hasta", "")
    qs = Atencion.objects.all()
    if desde:
        qs = qs.filter(fecha__gte=desde)
    if hasta:
        qs = qs.filter(fecha__lte=hasta)

    por_profesional = (
        qs.values("profesional__id", "profesional__nombre_completo")
        .annotate(total_atenciones=Count("id"))
        .order_by("-total_atenciones")
    )
    por_coordinacion = (
        qs.values("coordinacion__id", "coordinacion__nombre")
        .annotate(total_atenciones=Count("id"), aprendices_distintos=Count("aprendiz", distinct=True))
        .order_by("-total_atenciones")
    )
    por_periodo = (
        qs.annotate(periodo=TruncMonth("fecha"))
        .values("periodo")
        .annotate(total_atenciones=Count("id"))
        .order_by("periodo")
    )

    def _fmt(r):
        p = r["periodo"]
        return {"periodo": p.isoformat() if p else None, "total_atenciones": r["total_atenciones"]}

    return render(request, "indicadores.html", {
        "desde": desde, "hasta": hasta,
        "por_profesional": [
            {"profesional_nombre": r["profesional__nombre_completo"],
             "total_atenciones": r["total_atenciones"]}
            for r in por_profesional
        ],
        "por_coordinacion": [
            {"coordinacion_nombre": r["coordinacion__nombre"],
             "total_atenciones": r["total_atenciones"],
             "aprendices_distintos": r["aprendices_distintos"]}
            for r in por_coordinacion
        ],
        "por_periodo": [_fmt(r) for r in por_periodo],
    })


# ---------------------------------------------------------------------------
# Admin: usuarios
# ---------------------------------------------------------------------------

@_requiere_rol("ADMIN")
def usuarios(request):
    us = Usuario.objects.order_by("nombre_completo")
    return render(request, "usuarios.html", {"usuarios": us})


@_requiere_rol("ADMIN")
def nuevo_usuario(request):
    from .serializers import UsuarioSerializer
    datos = {}
    errores = {}
    if request.method == "POST":
        datos = request.POST
        ser = UsuarioSerializer(data=request.POST)
        if ser.is_valid():
            u = ser.save()
            registrar(usuario=request.user, accion="CREAR_USUARIO",
                      recurso="usuario", recurso_id=u.pk, ip=_ip(request))
            messages.success(request, "Usuario creado.")
            return redirect("web:usuarios")
        errores = ser.errors
    return render(request, "nuevo_usuario.html", {"datos": datos, "errores": errores})


@_requiere_rol("ADMIN")
def editar_usuario(request, pk):
    from .serializers import UsuarioPatchSerializer
    usuario = get_object_or_404(Usuario, pk=pk)
    datos = {}
    errores = {}
    if request.method == "POST":
        datos = request.POST
        patch = {
            "rol": request.POST.get("rol"),
            "is_active": bool(request.POST.get("is_active")),
        }
        if request.POST.get("nombre_completo"):
            patch["nombre_completo"] = request.POST.get("nombre_completo")
        ser = UsuarioPatchSerializer(usuario, data=patch, partial=True)
        if ser.is_valid():
            ser.save()
            registrar(usuario=request.user, accion="EDITAR_USUARIO",
                      recurso="usuario", recurso_id=usuario.pk, ip=_ip(request))
            messages.success(request, "Usuario actualizado.")
            return redirect("web:usuarios")
        errores = ser.errors
    return render(request, "nuevo_usuario.html",
                  {"usuario": usuario, "datos": datos, "errores": errores})


# ---------------------------------------------------------------------------
# Admin: auditoría
# ---------------------------------------------------------------------------

@_requiere_rol("ADMIN")
def auditoria(request):
    desde = request.GET.get("desde", "")
    hasta = request.GET.get("hasta", "")
    accion = request.GET.get("accion", "")
    qs = Auditoria.objects.select_related("usuario").order_by("-fecha_hora")
    if desde:
        qs = qs.filter(fecha_hora__date__gte=desde)
    if hasta:
        qs = qs.filter(fecha_hora__date__lte=hasta)
    if accion:
        qs = qs.filter(accion__icontains=accion)
    paginator = Paginator(qs, 50)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "auditoria.html", {
        "eventos": page_obj,
        "page_obj": page_obj,
        "desde": desde, "hasta": hasta, "accion": accion,
    })
