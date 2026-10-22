# core/mixins.py
from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView

class AdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.id_rol.activo or request.user.id_rol.nombre_rol != 'Administrador':
            raise PermissionDenied("No tienes permisos para acceder a esta sección.")
        return super().dispatch(request, *args, **kwargs)

class DirectorOrAdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        rol = request.user.id_rol.nombre_rol
        if not request.user.id_rol.activo or rol not in ['Administrador', 'Director']:
            raise PermissionDenied("Acceso restringido a Directores y Administradores.")
        return super().dispatch(request, *args, **kwargs)

class PsicologoOrAdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        rol = request.user.id_rol.nombre_rol
        if not request.user.id_rol.activo or rol not in ['Administrador', 'Psicologo']:
            raise PermissionDenied("Acceso restringido a Psicólogos y Administradores.")
        return super().dispatch(request, *args, **kwargs)

class DetailViewWithFieldsMixin(DetailView):
    """
    Mixin para agregar automáticamente al contexto la lista de campos del modelo,
    excluyendo campos sensibles (contraseñas, tokens, etc.).
    Las claves foráneas se muestran como "ID - Nombre".
    """
    sensitive_fields = ['clave_hash', 'password', 'token', 'secret', 'api_key']
    exclude_fields = []

    def get_queryset(self):
        qs = super().get_queryset()
        # Obtener todos los campos de tipo ForeignKey (many_to_one) para precargarlos
        fk_fields = [f.name for f in self.model._meta.get_fields() if f.many_to_one and not f.one_to_one]
        if fk_fields:
            qs = qs.select_related(*fk_fields)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = self.get_object()
        fields = []
        excluded = set(self.sensitive_fields) | set(self.exclude_fields)

        for field in obj._meta.get_fields():
            if field.one_to_many or field.many_to_many:
                continue
            if field.name in excluded:
                continue

            value = getattr(obj, field.name, None)
            verbose_name = field.verbose_name

            if field.many_to_one and value is not None:
                # Formato: "ID - Nombre"
                if hasattr(value, 'pk'):
                    display_value = f"{value.pk} - {value}"
                else:
                    display_value = value
            else:
                display_value = value

            fields.append({
                'name': verbose_name,
                'value': display_value,
            })

        context['fields'] = fields
        context['model_name'] = obj._meta.verbose_name
        if not context.get('list_url'):
            context['list_url'] = f"{obj._meta.app_label}:{obj._meta.model_name}_list"
        return context