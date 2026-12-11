from django.urls import path

from .views import (
    CSRFView,
    LoginView,
    LogoutView,
    MeView,
    UsuarioListCreateView,
    UsuarioUpdateView,
)

auth_urlpatterns = [
    path("csrf/", CSRFView.as_view(), name="auth-csrf"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", MeView.as_view(), name="auth-me"),
]

usuario_urlpatterns = [
    path("", UsuarioListCreateView.as_view(), name="usuario-list-create"),
    path("<int:pk>/", UsuarioUpdateView.as_view(), name="usuario-update"),
]
