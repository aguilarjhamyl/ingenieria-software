# alertas/urls.py
from django.urls import path
from . import views

app_name = 'alertas'

urlpatterns = [
    path('no-leidas/', views.AlertasNoLeidasListView.as_view(), name='alertas_no_leidas'),
    path('historial/', views.HistorialAlertasListView.as_view(), name='historial_alertas'),
    path('', views.AlertaListView.as_view(), name='lista_alertas'),   # única entrada para la raíz
    path('marcar-leida/<int:pk>/', views.marcar_alerta_leida, name='marcar_leida'),
    path('cambiar-estado-caso/<int:id_reporte>/', views.cambiar_estado_caso, name='cambiar_estado_caso'),
]