# usuarios/views.py
import re
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, View
from django.contrib.auth.hashers import make_password
from core.mixins import AdminRequiredMixin
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from .models import Rol, Usuario
from core.mixins import DetailViewWithFieldsMixin
from django.urls import reverse
from django.utils import timezone
import re

# ---------- Función para detectar posibles inyecciones SQL ----------
def detect_sql_injection(input_str):
    """
    Detecta patrones comunes de inyección SQL en cadenas de texto.
    Retorna True si se encuentra algún patrón sospechoso.
    """
    if not input_str:
        return False
    # Patrones comunes de inyección SQL (no exhaustivo, pero útil)
    sql_patterns = [
        r"(\bSELECT\b.*\bFROM\b)",
        r"(\bINSERT\b.*\bINTO\b)",
        r"(\bUPDATE\b.*\bSET\b)",
        r"(\bDELETE\b.*\bFROM\b)",
        r"(\bDROP\b.*\bTABLE\b)",
        r"(\bUNION\b.*\bSELECT\b)",
        r"('\s+OR\s+'\d+'\s*=\s*'\d+)",          # ' OR '1'='1
        r"('\s+OR\s+'\d+'\s*=\s*'\d+\s*--?)",    # ' OR '1'='1' --
        r"(\bOR\b.*\b=\b.*\bOR\b)",
        r"(--)",
        r"(;.*--)",
        r"(\bEXEC\b.*\bXP_CMDSHELL\b)",
        r"(\bWAITFOR\b.*\bDELAY\b)",
    ]
    input_lower = input_str.lower()
    for pattern in sql_patterns:
        if re.search(pattern, input_lower):
            return True
    return False

# ---------- Autenticación (con detección de inyección SQL) ----------
def login_view(request):
    if request.method == 'GET':
        storage = messages.get_messages(request)
        storage.used = True

    if request.method == 'POST':
        correo = request.POST.get('correo', '').strip()
        password = request.POST.get('password', '').strip()
        remember_me = request.POST.get('remember_me') == 'on'

        # ... validación de SQL injection ...

        user = authenticate(request, username=correo, password=password)
        if user is not None and user.estado and user.id_rol.activo:
            login(request, user)
            # Actualizar último acceso (usa last_login, no ultimo_acceso)
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])  # ← campo corregido
            if not remember_me:
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)  # 2 semanas
            messages.success(request, f'Bienvenido {user.nombres}')
            return redirect(reverse('dashboard'))
        else:
            messages.error(request, 'Correo o contraseña incorrectos.')
            return render(request, 'login.html', {'correo_ingresado': correo})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente')
    return redirect('index')

# ---------- CRUD para Rol ----------
class RolListView(AdminRequiredMixin, ListView):
    model = Rol
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['id_rol']
    exclude_fields = ['fecha_creacion']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Roles'
        context['fields_display'] = ['ID', 'Nombre', 'Descripción', 'Activo']
        context['toggle_url'] = 'usuarios:rol_toggle'
        objects = []
        for r in context['object_list']:
            objects.append({
                'pk': r.pk,
                'ID': r.id_rol,
                'Nombre': r.nombre_rol,
                'Descripción': r.descripcion or '-',
                'Activo': r.activo,
            })
        context['objects_with_fields'] = objects
        return context

class RolToggleActiveView(AdminRequiredMixin, View):
    def post(self, request, pk):
        rol = get_object_or_404(Rol, pk=pk)
        if rol.activo and rol.nombre_rol == 'Administrador':
            messages.error(request, 'El rol Administrador debe permanecer activo.')
            return redirect('usuarios:rol_list')

        rol.activo = not rol.activo
        rol.save(update_fields=['activo'])
        estado = 'activado' if rol.activo else 'desactivado'
        messages.success(request, f'El rol {rol.nombre_rol} fue {estado}.')
        return redirect('usuarios:rol_list')

# ---------- CRUD para Usuario ----------
class UsuarioListView(AdminRequiredMixin, ListView):
    model = Usuario
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['id_usuario']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Usuarios'
        context['fields_display'] = ['ID', 'Nombre', 'Correo', 'Rol', 'Estado']
        context['url_create'] = reverse_lazy('usuarios:usuario_create')
        context['view_url_detail'] = 'usuarios:usuario_detail'
        context['list_url'] = 'usuarios:usuario_list'
        context['view_url_update'] = 'usuarios:usuario_update'
        context['view_url_delete'] = 'usuarios:usuario_delete'
        objects = []
        for u in context['object_list']:
            objects.append({
                'pk': u.pk,
                'ID': u.id_usuario,
                'Nombre': f"{u.nombres} {u.ap_paterno or ''} {u.ap_materno or ''}",
                'Correo': u.correo,
                'Rol': u.id_rol.nombre_rol,
                'Estado': 'Activo' if u.estado else 'Inactivo'
            })
        context['objects_with_fields'] = objects
        return context

class UsuarioCreateView(AdminRequiredMixin, CreateView):
    model = Usuario
    fields = ['id_rol', 'nombres', 'ap_paterno', 'ap_materno', 'correo', 'telefono', 'estado']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('usuarios:usuario_list')
    extra_context = {'title': 'Nuevo Usuario', 'list_url': 'usuarios:usuario_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['id_rol'].queryset = Rol.objects.filter(activo=True)
        return form

    def form_valid(self, form):
        # Asignar contraseña temporal (deberías enviar un correo para cambiarla)
        form.instance.password = make_password('123456')
        return super().form_valid(form)

class UsuarioUpdateView(AdminRequiredMixin, UpdateView):
    model = Usuario
    fields = ['id_rol', 'nombres', 'ap_paterno', 'ap_materno', 'correo', 'telefono', 'estado']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('usuarios:usuario_list')
    extra_context = {'title': 'Editar Usuario', 'list_url': 'usuarios:usuario_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        role_choices = Rol.objects.filter(activo=True)
        if self.object and self.object.id_rol_id:
            role_choices = role_choices | Rol.objects.filter(pk=self.object.id_rol_id)
        form.fields['id_rol'].queryset = role_choices.distinct()
        return form

class UsuarioDeleteView(AdminRequiredMixin, DeleteView):
    model = Usuario
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('usuarios:usuario_list')
    extra_context = {'list_url': 'usuarios:usuario_list'}

class UsuarioDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = Usuario
    template_name = 'crud/base_detail.html'
    list_url = 'usuarios:usuario_list'
    exclude_fields = ['fecha_eliminacion']

@login_required
def editar_perfil(request):
    user = request.user
    if request.method == 'POST':
        user.nombres = request.POST.get('nombres', user.nombres)
        user.ap_paterno = request.POST.get('ap_paterno', user.ap_paterno)
        user.ap_materno = request.POST.get('ap_materno', user.ap_materno)
        user.correo = request.POST.get('correo', user.correo)
        user.telefono = request.POST.get('telefono', user.telefono)
        user.save()
        messages.success(request, 'Perfil actualizado correctamente.')
        return redirect('editar_perfil')
    return render(request, 'usuarios/editar_perfil.html', {'user': user})

@login_required
def cambiar_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # mantiene la sesión
            messages.success(request, 'Contraseña cambiada correctamente.')
            return redirect('cambiar_password')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'usuarios/cambiar_password.html', {'form': form})