from django.contrib.auth import authenticate, get_user_model, login, logout
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.services import registrar

from .permissions import EsAdmin
from .serializers import UsuarioPatchSerializer, UsuarioMeSerializer, UsuarioSerializer

Usuario = get_user_model()


def _ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    return xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")


class CSRFView(APIView):
    """GET /api/v1/auth/csrf/ — devuelve el token CSRF en la cookie."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"csrfToken": get_token(request)})


class LoginView(APIView):
    """POST /api/v1/auth/login/"""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        usuario = authenticate(request, username=username, password=password)
        if usuario is None:
            registrar(usuario=None, accion="LOGIN_FALLIDO", recurso="sesion", ip=_ip(request))
            return Response({"detail": "Credenciales incorrectas."}, status=status.HTTP_403_FORBIDDEN)
        login(request, usuario)
        registrar(usuario=usuario, accion="LOGIN", recurso="sesion", ip=_ip(request))
        return Response(UsuarioMeSerializer(usuario).data)


class LogoutView(APIView):
    """POST /api/v1/auth/logout/"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        registrar(usuario=request.user, accion="LOGOUT", recurso="sesion", ip=_ip(request))
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """GET /api/v1/auth/me/"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UsuarioMeSerializer(request.user).data)


class UsuarioListCreateView(APIView):
    """GET, POST /api/v1/usuarios/ — solo administradores."""

    permission_classes = [EsAdmin]

    def get(self, request):
        qs = Usuario.objects.order_by("nombre_completo")
        return Response(UsuarioSerializer(qs, many=True).data)

    def post(self, request):
        ser = UsuarioSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        usuario = ser.save()
        registrar(usuario=request.user, accion="CREAR_USUARIO", recurso="usuario",
                  recurso_id=usuario.pk, ip=_ip(request))
        return Response(UsuarioSerializer(usuario).data, status=status.HTTP_201_CREATED)


class UsuarioUpdateView(APIView):
    """PATCH /api/v1/usuarios/{id}/ — solo administradores."""

    permission_classes = [EsAdmin]

    def patch(self, request, pk):
        try:
            usuario = Usuario.objects.get(pk=pk)
        except Usuario.DoesNotExist:
            return Response({"detail": "No encontrado."}, status=status.HTTP_404_NOT_FOUND)
        ser = UsuarioPatchSerializer(usuario, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        registrar(usuario=request.user, accion="EDITAR_USUARIO", recurso="usuario",
                  recurso_id=usuario.pk, ip=_ip(request))
        return Response(UsuarioSerializer(usuario).data)
