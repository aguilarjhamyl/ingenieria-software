# usuarios/urls.py
from django.urls import path
from . import views

app_name = 'usuarios'

urlpatterns = [
    # CRUD Roles
    path('roles/', views.RolListView.as_view(), name='rol_list'),
    path('roles/<int:pk>/', views.RolDetailView.as_view(), name='rol_detail'),
    path('roles/nuevo/', views.RolCreateView.as_view(), name='rol_create'), 
    # path('roles/<int:pk>/editar/', views.RolUpdateView.as_view(), name='rol_update'),
    # path('roles/<int:pk>/eliminar/', views.RolDeleteView.as_view(), name='rol_delete'),

    # CRUD Usuarios
    path('usuarios/', views.UsuarioListView.as_view(), name='usuario_list'),
    path('usuarios/nuevo/', views.UsuarioCreateView.as_view(), name='usuario_create'),
    path('usuarios/<int:pk>/', views.UsuarioDetailView.as_view(), name='usuario_detail'),
    path('usuarios/<int:pk>/editar/', views.UsuarioUpdateView.as_view(), name='usuario_update'),
    path('usuarios/<int:pk>/eliminar/', views.UsuarioDeleteView.as_view(), name='usuario_delete'),
]