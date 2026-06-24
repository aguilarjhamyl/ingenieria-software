# analisis_facial/urls.py
from django.urls import path
from . import views

app_name = 'analisis_facial'  # ← NUEVO: define el namespace

urlpatterns = [
    # Ruta para la página del análisis facial (la que muestra el video)
    path('', views.analisis_facial_view, name='analisis_facial'),  # ← NUEVA vista
    
    # Ruta para el API que guarda la sesión (ya existente)
    path('api/guardar-sesion-facial/', views.guardar_sesion_facial, name='guardar_sesion_facial'),
]