# backend/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from usuarios.views import editar_perfil, cambiar_password
from core.views import api_notificaciones, marcar_notificaciones_leidas, api_analizar_sentimiento
from core.views import chatbot

# Importaciones de vistas desde sus aplicaciones
from core.views import (
    index, como_comenzar, forgot_password,
    reporte_incidente_escolar, detalle_incidente, guardar_reporte_completo,
    analisis_facial_ia
)
from usuarios.views import login_view, logout_view
from dashboard import views as dashboard_views
from dashboard.views import dashboard, generar_alerta

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard, name='dashboard'),
    path('dashboard/reportes/', dashboard_views.panel_reportes, name='dashboard_reportes'),
    path('dashboard/reportes-riesgo/', dashboard_views.panel_reportes_riesgo, name='dashboard_reportes_riesgo'),
    path('dashboard/casos-activos/', dashboard_views.panel_casos_activos, name='dashboard_casos_activos'),
    path('dashboard/historial-seguimientos/', dashboard_views.panel_historial_seguimientos, name='dashboard_historial_seguimientos'),
    path('dashboard/historial-analisis/', dashboard_views.panel_historial_analisis, name='dashboard_historial_analisis'),
    path('generar-alerta/', generar_alerta, name='dashboard_generar_alerta'),
    path('como-comenzar/', como_comenzar, name='como_comenzar'),
    path('reporte-incidente-escolar/', reporte_incidente_escolar, name='reporte_incidente_escolar'),
    path('detalle-incidente-escolar/', detalle_incidente, name='detalle_incidente'),
    path('guardar-reporte-completo/', guardar_reporte_completo, name='guardar_reporte_completo'),
    path('analisis-facial-ia/', analisis_facial_ia, name='analisis_facial_ia'),
    path('forgot-password/', forgot_password, name='forgot_password'),

    # CRUDs con namespaces
    path('admin-crud/usuarios/', include('usuarios.urls')),   # app_name='usuarios'
    path('admin-crud/reportes/', include('reportes.urls')),   # app_name='reportes'

    path('api/notificaciones/', api_notificaciones, name='api_notificaciones'),
    path('api/analizar-sentimiento/', api_analizar_sentimiento, name='api_analizar_sentimiento'),
    path('api/marcar-leidas/', marcar_notificaciones_leidas, name='marcar_leidas'),
    path('alertas/', include('alertas.urls')),
    
    path('perfil/editar/', editar_perfil, name='editar_perfil'),
    path('perfil/cambiar-password/', cambiar_password, name='cambiar_password'),

    path('', include('analisis_facial.urls')),
    path('chatbot/', chatbot, name='chatbot'),
]

# Servir archivos multimedia en modo DEBUG
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)