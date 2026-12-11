"""Clases de permiso reutilizables basadas en el rol del usuario."""

from rest_framework.permissions import BasePermission, IsAuthenticated


class EsProfesional(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol == "PROFESIONAL"


class EsCoordinador(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol == "COORDINADOR"


class EsAdmin(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol == "ADMIN"


class EsAdminOProfesional(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol in ("ADMIN", "PROFESIONAL")
