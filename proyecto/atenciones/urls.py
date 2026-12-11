from django.urls import path

from .views import (
    AprendizDetailView,
    AprendizHistorialView,
    AprendizListCreateView,
    AtencionDetailView,
    AtencionListCreateView,
    CoordinacionListCreateView,
    CoordinacionUpdateView,
    SeguimientoListCreateView,
)

coordinacion_urlpatterns = [
    path("", CoordinacionListCreateView.as_view(), name="coordinacion-list-create"),
    path("<int:pk>/", CoordinacionUpdateView.as_view(), name="coordinacion-update"),
]

aprendiz_urlpatterns = [
    path("", AprendizListCreateView.as_view(), name="aprendiz-list-create"),
    path("<int:pk>/", AprendizDetailView.as_view(), name="aprendiz-detail"),
    path("<int:pk>/historial/", AprendizHistorialView.as_view(), name="aprendiz-historial"),
]

atencion_urlpatterns = [
    path("", AtencionListCreateView.as_view(), name="atencion-list-create"),
    path("<int:pk>/", AtencionDetailView.as_view(), name="atencion-detail"),
    path("<int:atencion_pk>/seguimientos/", SeguimientoListCreateView.as_view(), name="seguimiento-list-create"),
]
