from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('generar-alerta/', views.generar_alerta, name='dashboard_generar_alerta'),

    # Reportes
    path('reportes/', views.ReporteListView.as_view(), name='reporte_list'),
    path('reportes/nuevo/', views.ReporteCreateView.as_view(), name='reporte_create'),
    path('reportes/<int:pk>/', views.ReporteDetailView.as_view(), name='reporte_detail'),
    path('reportes/<int:pk>/editar/', views.ReporteUpdateView.as_view(), name='reporte_update'),
    path('reportes/<int:pk>/eliminar/', views.ReporteDeleteView.as_view(), name='reporte_delete'),
]