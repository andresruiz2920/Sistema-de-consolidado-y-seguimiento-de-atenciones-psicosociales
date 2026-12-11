from django.urls import path

from .views import (
    IndicadoresCoordinacionesView,
    IndicadoresPeriodosView,
    IndicadoresProfesionalesView,
)

urlpatterns = [
    path("profesionales/", IndicadoresProfesionalesView.as_view(), name="indicadores-profesionales"),
    path("coordinaciones/", IndicadoresCoordinacionesView.as_view(), name="indicadores-coordinaciones"),
    path("periodos/", IndicadoresPeriodosView.as_view(), name="indicadores-periodos"),
]
