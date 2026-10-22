# analisis_facial/urls.py
from django.urls import path
from . import views

app_name = 'analisis_facial'  # ← NUEVO: define el namespace

urlpatterns = [
    path('analisis-facial/', views.analisis_facial_view, name='analisis_facial'),
    
    # Ruta para el API que guarda la sesión (ya existente)
    path('api/guardar-sesion-facial/', views.guardar_sesion_facial, name='guardar_sesion_facial'),
]