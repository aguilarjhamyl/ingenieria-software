# reportes/urls.py
from django.urls import path
from . import views
from reportes.views import ReporteAdministrativoView

app_name = 'reportes'

urlpatterns = [
    # ==================== TipoIncidente ====================
    path('tipos/', views.TipoIncidenteListView.as_view(), name='tipoincidente_list'),
    path('tipos/nuevo/', views.TipoIncidenteCreateView.as_view(), name='tipoincidente_create'),
    path('tipos/<int:pk>/', views.TipoIncidenteDetailView.as_view(), name='tipoincidente_detail'),
    path('tipos/<int:pk>/editar/', views.TipoIncidenteUpdateView.as_view(), name='tipoincidente_update'),
    path('tipos/<int:pk>/eliminar/', views.TipoIncidenteDeleteView.as_view(), name='tipoincidente_delete'),
    path('tipos/<int:pk>/estado/', views.TipoIncidenteToggleActiveView.as_view(), name='tipoincidente_toggle'),

    # ==================== Frecuencia ====================
    path('frecuencias/', views.FrecuenciaListView.as_view(), name='frecuencia_list'),
    path('frecuencias/nuevo/', views.FrecuenciaCreateView.as_view(), name='frecuencia_create'),
    path('frecuencias/<int:pk>/', views.FrecuenciaDetailView.as_view(), name='frecuencia_detail'),
    path('frecuencias/<int:pk>/editar/', views.FrecuenciaUpdateView.as_view(), name='frecuencia_update'),
    path('frecuencias/<int:pk>/eliminar/', views.FrecuenciaDeleteView.as_view(), name='frecuencia_delete'),
    path('frecuencias/<int:pk>/estado/', views.FrecuenciaToggleActiveView.as_view(), name='frecuencia_toggle'),

    # ==================== NivelRiesgo ====================
    path('niveles-riesgo/', views.NivelRiesgoListView.as_view(), name='nivelriesgo_list'),
    path('niveles-riesgo/<int:pk>/', views.NivelRiesgoDetailView.as_view(), name='nivelriesgo_detail'),
    path('niveles-riesgo/<int:pk>/estado/', views.NivelRiesgoToggleActiveView.as_view(), name='nivelriesgo_toggle'),

    # ==================== Nivel educativo ====================
    path('niveles/', views.NivelListView.as_view(), name='nivel_list'),
    path('niveles/<int:pk>/', views.NivelDetailView.as_view(), name='nivel_detail'),
    path('niveles/<int:pk>/estado/', views.NivelToggleActiveView.as_view(), name='nivel_toggle'),

    # ==================== Curso ====================
    path('cursos/', views.CursoListView.as_view(), name='curso_list'),
    path('cursos/nuevo/', views.CursoCreateView.as_view(), name='curso_create'),
    path('cursos/<int:pk>/', views.CursoDetailView.as_view(), name='curso_detail'),
    path('cursos/<int:pk>/editar/', views.CursoUpdateView.as_view(), name='curso_update'),
    path('cursos/<int:pk>/eliminar/', views.CursoDeleteView.as_view(), name='curso_delete'),
    path('cursos/<int:pk>/estado/', views.CursoToggleActiveView.as_view(), name='curso_toggle'),

    # ==================== EstadoGeneral ====================
    path('estados/', views.EstadoGeneralListView.as_view(), name='estadogeneral_list'),
    path('estados/nuevo/', views.EstadoGeneralCreateView.as_view(), name='estadogeneral_create'),
    path('estados/<int:pk>/', views.EstadoGeneralDetailView.as_view(), name='estadogeneral_detail'),
    path('estados/<int:pk>/editar/', views.EstadoGeneralUpdateView.as_view(), name='estadogeneral_update'),
    path('estados/<int:pk>/eliminar/', views.EstadoGeneralDeleteView.as_view(), name='estadogeneral_delete'),
    path('estados/<int:pk>/estado/', views.EstadoGeneralToggleActiveView.as_view(), name='estadogeneral_toggle'),

    # ==================== Reporte administrativo ====================
    path('reporte-administrativo/', ReporteAdministrativoView.as_view(), name='reporte_administrativo'),

    # ==================== ReporteIncidenteEscolar (CRUD completo) ====================
    # Estas son las rutas que estaban faltando en tu segunda versión
    path('reportes/', views.ReporteListView.as_view(), name='reporte_list'),
    path('reportes/nuevo/', views.ReporteCreateView.as_view(), name='reporte_create'),       # ← NUEVA
    path('reportes/<int:pk>/', views.ReporteDetailView.as_view(), name='reporte_detail'),
    path('reportes/<int:pk>/editar/', views.ReporteUpdateView.as_view(), name='reporte_update'),  # ← NUEVA
    path('reportes/<int:pk>/eliminar/', views.ReporteDeleteView.as_view(), name='reporte_delete'), # ← NUEVA
]