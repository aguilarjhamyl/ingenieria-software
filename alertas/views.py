# alertas/views.py
from django.views.generic import ListView, UpdateView, DetailView
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from core.mixins import DirectorOrAdminRequiredMixin
from .models import AlertaRiesgo
from core.models import SeguimientoCaso, EstadoGeneral
from reportes.models import ReporteIncidenteEscolar
from analisis_facial.models import AnalisisFacialIa

# Mixin para permitir solo a Directores y Administradores
class DirectorAdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.id_rol.nombre_rol in [
            'Director',
            'Administrador',
            'Psicologo',
        ]

# Lista de alertas no leídas
class AlertasNoLeidasListView(DirectorAdminRequiredMixin, ListView):
    model = AlertaRiesgo
    template_name = 'alertas/lista_alertas.html'
    context_object_name = 'alertas'
    paginate_by = 10

    def get_queryset(self):
        return AlertaRiesgo.objects.filter(
            id_usuario_destino=self.request.user.id_usuario,
            leida=False,
        ).select_related(
            'id_reporte', 'id_analisis', 'id_usuario_destino'
        ).order_by('-fecha_alerta')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Alertas no leídas'
        context['solo_no_leidas'] = True
        context['list_url'] = 'alertas:alertas_no_leidas'
        context['estados'] = EstadoGeneral.objects.filter(aplica_reporte=True, activo=True)
        return context

# Historial completo de alertas
class HistorialAlertasListView(DirectorAdminRequiredMixin, ListView):
    model = AlertaRiesgo
    template_name = 'alertas/lista_alertas.html'
    context_object_name = 'alertas'
    paginate_by = 10

    def get_queryset(self):
        return AlertaRiesgo.objects.filter(
            id_usuario_destino=self.request.user.id_usuario,
        ).select_related(
            'id_reporte', 'id_analisis', 'id_usuario_destino'
        ).order_by('-fecha_alerta')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Historial de alertas'
        context['solo_no_leidas'] = False
        context['list_url'] = 'alertas:historial_alertas'
        context['estados'] = EstadoGeneral.objects.filter(aplica_reporte=True, activo=True)
        return context

# Marcar una alerta como leída (vista de acción)
@login_required
@require_POST
def marcar_alerta_leida(request, pk):
    if request.user.id_rol.nombre_rol not in [
        'Director',
        'Administrador',
        'Psicologo',
    ]:
        messages.error(request, 'No tienes permiso para realizar esta acción.')
        return redirect('alertas:alertas_no_leidas')
    alerta = get_object_or_404(
        AlertaRiesgo,
        pk=pk,
        id_usuario_destino=request.user.id_usuario,
    )
    if not alerta.leida:
        alerta.leida = True
        alerta.fecha_lectura = timezone.now()
        alerta.save()
        messages.success(request, 'Alerta marcada como leída.')
    return redirect(request.META.get('HTTP_REFERER', 'alertas:alertas_no_leidas'))

# Vista para cambiar el estado de un caso (asociado a un reporte)
def cambiar_estado_caso(request, id_reporte):
    reporte = get_object_or_404(ReporteIncidenteEscolar, pk=id_reporte)
    if not request.user.id_rol.nombre_rol in ['Director', 'Administrador']:
        messages.error(request, 'No tienes permiso para gestionar casos.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        nuevo_estado_id = request.POST.get('estado_id')
        comentario = request.POST.get('comentario', '')
        if nuevo_estado_id:
            nuevo_estado = get_object_or_404(
                EstadoGeneral,
                pk=nuevo_estado_id,
                aplica_reporte=True,
                activo=True,
            )
            # Registrar seguimiento
            SeguimientoCaso.objects.create(
                id_reporte=reporte,
                id_usuario_responsable=request.user.id_usuario,
                id_estado=nuevo_estado,
                comentario=comentario
            )
            messages.success(request, f'Caso actualizado a estado "{nuevo_estado.nombre}".')
        else:
            messages.error(request, 'Selecciona un estado válido.')
    return redirect(request.META.get('HTTP_REFERER', 'alertas:alertas_no_leidas'))

class AlertaListView(DirectorAdminRequiredMixin, ListView):
    model = AlertaRiesgo
    template_name = 'alertas/lista_alertas.html'
    context_object_name = 'alertas'

    def get_queryset(self):
        return AlertaRiesgo.objects.filter(
            id_usuario_destino=self.request.user.id_usuario,
        ).select_related(
            'id_reporte', 'id_analisis', 'id_usuario_destino'
        ).order_by('-fecha_alerta')

def test_cambiar_estado_caso_reporte_inexistente(admin_client):
    url = reverse('alertas:cambiar_estado_caso', args=[99999])
    response = admin_client.post(url, {'estado': 1})
    assert response.status_code == 404