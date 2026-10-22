# ===================== IMPORTS =====================
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.shortcuts import render
import csv
from django.http import HttpResponse
from django.db.models import Count
from django.utils import timezone
from django.views import View
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from core.mixins import AdminRequiredMixin, DetailViewWithFieldsMixin
from core.models import EstadoGeneral
from datetime import timedelta
from alertas.models import AlertaRiesgo
from analisis_facial.models import AnalisisFacialIa as AnalisisFacialIA

from .models import (
    TipoIncidente, Frecuencia, NivelRiesgo, Nivel, Curso,
    ReporteIncidenteEscolar, DetalleIncidenteEscolar
)

# ReportLab para PDF
# ReportLab para PDF
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from io import BytesIO
from datetime import datetime, timedelta

# Intentar importar modelos opcionales (evitar errores si no existen)
try:
    from alertas.models import AlertaRiesgo
except ImportError:
    AlertaRiesgo = None

try:
    from analisis_facial.models import AnalisisFacialIa as AnalisisFacialIA
except ImportError:
    AnalisisFacialIA = None

# ===================== TIPO INCIDENTE =====================
class TipoIncidenteListView(AdminRequiredMixin, ListView):
    model = TipoIncidente
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['id_tipo_incidente']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Tipos de Incidente'
        context['fields_display'] = ['ID', 'Nombre', 'Nivel base', 'Categoría', 'Activo']
        context['url_create'] = reverse_lazy('reportes:tipoincidente_create')
        context['view_url_detail'] = 'reportes:tipoincidente_detail'
        context['view_url_update'] = 'reportes:tipoincidente_update'
        context['view_url_delete'] = 'reportes:tipoincidente_delete'
        context['toggle_url'] = 'reportes:tipoincidente_toggle'
        objects = []
        for obj in context['object_list']:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_tipo_incidente,
                'Nombre': obj.nombre,
                'Nivel base': obj.nivel_riesgo_base,
                'Categoría': obj.categoria or '-',
                'Activo': obj.activo
            })
        context['objects_with_fields'] = objects
        return context

class TipoIncidenteCreateView(AdminRequiredMixin, CreateView):
    model = TipoIncidente
    fields = ['nombre', 'descripcion', 'nivel_riesgo_base', 'categoria', 'palabras_clave']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:tipoincidente_list')
    extra_context = {'title': 'Nuevo Tipo de Incidente', 'list_url': 'reportes:tipoincidente_list'}

class TipoIncidenteUpdateView(AdminRequiredMixin, UpdateView):
    model = TipoIncidente
    fields = ['nombre', 'descripcion', 'nivel_riesgo_base', 'categoria', 'palabras_clave']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:tipoincidente_list')
    extra_context = {'title': 'Editar Tipo de Incidente', 'list_url': 'reportes:tipoincidente_list'}

class TipoIncidenteDeleteView(AdminRequiredMixin, DeleteView):
    model = TipoIncidente
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:tipoincidente_list')
    extra_context = {'list_url': 'reportes:tipoincidente_list'}

class TipoIncidenteDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = TipoIncidente
    template_name = 'crud/base_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['list_url'] = 'reportes:tipoincidente_list'
        return context

class CatalogToggleActiveView(AdminRequiredMixin, View):
    model = None
    list_url = None
    label = 'Registro'
    protect_last_active = False

    def post(self, request, pk):
        item = get_object_or_404(self.model, pk=pk)
        if item.activo and self.protect_last_active:
            if self.model.objects.filter(activo=True).count() <= 1:
                messages.error(request, f'Debe permanecer al menos un {self.label} activo.')
                return redirect(self.list_url)

        item.activo = not item.activo
        item.save(update_fields=['activo'])
        estado = 'activado' if item.activo else 'desactivado'
        messages.success(request, f'{self.label} {estado} correctamente.')
        return redirect(self.list_url)

class TipoIncidenteToggleActiveView(CatalogToggleActiveView):
    model = TipoIncidente
    list_url = 'reportes:tipoincidente_list'
    label = 'El tipo de incidente'

# ===================== FRECUENCIA =====================
class FrecuenciaListView(AdminRequiredMixin, ListView):
    model = Frecuencia
    template_name = 'crud/base_list.html'
    paginate_by = 20
    ordering = ['id_frecuencia']   # ← añade esta línea

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Frecuencias'
        context['fields_display'] = ['ID', 'Nombre', 'Ponderación', 'Activo']
        context['url_create'] = reverse_lazy('reportes:frecuencia_create')
        context['view_url_detail'] = 'reportes:frecuencia_detail'
        context['view_url_update'] = 'reportes:frecuencia_update'
        context['view_url_delete'] = 'reportes:frecuencia_delete'
        context['toggle_url'] = 'reportes:frecuencia_toggle'
        objects = []
        for obj in context['object_list']:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_frecuencia,
                'Nombre': obj.nombre_frecuencia,
                'Ponderación': obj.ponderacion,
                'Activo': obj.activo,
            })
        context['objects_with_fields'] = objects
        return context

class FrecuenciaCreateView(AdminRequiredMixin, CreateView):
    model = Frecuencia
    fields = ['nombre_frecuencia', 'descripcion', 'ponderacion']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:frecuencia_list')
    extra_context = {'title': 'Nueva Frecuencia', 'list_url': 'reportes:frecuencia_list'}

class FrecuenciaUpdateView(AdminRequiredMixin, UpdateView):
    model = Frecuencia
    fields = ['nombre_frecuencia', 'descripcion', 'ponderacion']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:frecuencia_list')
    extra_context = {'title': 'Editar Frecuencia', 'list_url': 'reportes:frecuencia_list'}

class FrecuenciaDeleteView(AdminRequiredMixin, DeleteView):
    model = Frecuencia
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:frecuencia_list')
    extra_context = {'list_url': 'reportes:frecuencia_list'}

class FrecuenciaDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = Frecuencia
    template_name = 'crud/base_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['list_url'] = 'reportes:frecuencia_list'
        return context

class FrecuenciaToggleActiveView(CatalogToggleActiveView):
    model = Frecuencia
    list_url = 'reportes:frecuencia_list'
    label = 'La frecuencia'
    
class DetailViewWithListUrlMixin:
    list_url = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.list_url:
            context['list_url'] = self.list_url
        return context

# ===================== NIVEL RIESGO =====================
class NivelRiesgoListView(AdminRequiredMixin, ListView):
    model = NivelRiesgo
    template_name = 'reportes/nivelriesgo_list.html'
    paginate_by = 10
    ordering = ['id_riesgo']   # ← añade esta línea

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        riesgos = context['object_list']
        context['model_name'] = 'Niveles de Riesgo'
        context['fields_display'] = ['ID', 'Nombre', 'Color', 'Número', 'Acción Inmediata', 'Puntaje', 'Activo']
        context['toggle_url'] = 'reportes:nivelriesgo_toggle'
        context['niveles_riesgo'] = [
            {
                'id': riesgo.pk,
                'nombre': riesgo.nombre_riesgo,
                'color': riesgo.color_riesgo,
                'numero': riesgo.nro_riesgo,
                'puntaje': f'{riesgo.puntaje_minimo}–{riesgo.puntaje_maximo}',
                'activo': riesgo.activo,
                'accion_inmediata': riesgo.requiere_accion_inmediata,
                'toggle_url': reverse(
                    'reportes:nivelriesgo_toggle',
                    kwargs={'pk': riesgo.pk},
                ),
            }
            for riesgo in riesgos
        ]
        context['total_niveles_riesgo'] = NivelRiesgo.objects.count()
        context['niveles_riesgo_activos'] = NivelRiesgo.objects.filter(activo=True).count()
        context['niveles_riesgo_urgentes'] = NivelRiesgo.objects.filter(
            activo=True,
            requiere_accion_inmediata=True,
        ).count()
        objects = []
        for obj in riesgos:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_riesgo,
                'Nombre': obj.nombre_riesgo,
                'Color': obj.color_riesgo,
                'Número': obj.nro_riesgo,
                'Acción Inmediata': 'Sí' if obj.requiere_accion_inmediata else 'No',
                'Puntaje': f"{obj.puntaje_minimo}-{obj.puntaje_maximo}",
                'Activo': obj.activo,
            })
        context['objects_with_fields'] = objects
        return context

class NivelRiesgoToggleActiveView(CatalogToggleActiveView):
    model = NivelRiesgo
    list_url = 'reportes:nivelriesgo_list'
    label = 'el nivel de riesgo'
    protect_last_active = True

class NivelRiesgoCreateView(AdminRequiredMixin, CreateView):
    model = NivelRiesgo
    fields = ['nombre_riesgo', 'color_riesgo', 'nro_riesgo', 'requiere_accion_inmediata', 'puntaje_minimo', 'puntaje_maximo']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:nivelriesgo_list')
    extra_context = {'title': 'Nuevo Nivel de Riesgo', 'list_url': 'reportes:nivelriesgo_list'}

class NivelRiesgoUpdateView(AdminRequiredMixin, UpdateView):
    model = NivelRiesgo
    fields = ['nombre_riesgo', 'color_riesgo', 'nro_riesgo', 'requiere_accion_inmediata', 'puntaje_minimo', 'puntaje_maximo']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:nivelriesgo_list')
    extra_context = {'title': 'Editar Nivel de Riesgo', 'list_url': 'reportes:nivelriesgo_list'}

class NivelRiesgoDeleteView(AdminRequiredMixin, DeleteView):
    model = NivelRiesgo
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:nivelriesgo_list')
    extra_context = {'list_url': 'reportes:nivelriesgo_list'}

class NivelRiesgoDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = NivelRiesgo
    template_name = 'crud/base_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['list_url'] = 'reportes:nivelriesgo_list'
        return context

# ===================== NIVEL EDUCATIVO =====================
class NivelListView(AdminRequiredMixin, ListView):
    model = Nivel
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['id_nivel']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Niveles Educativos'
        context['fields_display'] = ['ID', 'Nombre', 'Descripción', 'Activo']
        context['toggle_url'] = 'reportes:nivel_toggle'
        objects = []
        for obj in context['object_list']:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_nivel,
                'Nombre': obj.nombre_nivel,
                'Descripción': obj.descripcion or '-',
                'Activo': obj.activo,
            })
        context['objects_with_fields'] = objects
        return context

class NivelToggleActiveView(CatalogToggleActiveView):
    model = Nivel
    list_url = 'reportes:nivel_list'
    label = 'el nivel educativo'
    protect_last_active = True

class NivelCreateView(AdminRequiredMixin, CreateView):
    model = Nivel
    fields = ['nombre_nivel', 'descripcion']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:nivel_list')
    extra_context = {'title': 'Nuevo Nivel Educativo', 'list_url': 'reportes:nivel_list'}

class NivelUpdateView(AdminRequiredMixin, UpdateView):
    model = Nivel
    fields = ['nombre_nivel', 'descripcion']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:nivel_list')
    extra_context = {'title': 'Editar Nivel Educativo', 'list_url': 'reportes:nivel_list'}

class NivelDeleteView(AdminRequiredMixin, DeleteView):
    model = Nivel
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:nivel_list')
    extra_context = {'list_url': 'reportes:nivel_list'}

class NivelDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = Nivel
    template_name = 'crud/base_detail.html'
    list_url = 'reportes:nivel_list'

# ===================== CURSO =====================
class CursoListView(AdminRequiredMixin, ListView):
    model = Curso
    template_name = 'crud/base_list.html'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Cursos'
        context['fields_display'] = ['ID', 'Nivel', 'Grado', 'Paralelo', 'Nombre completo', 'Activo']
        context['url_create'] = reverse_lazy('reportes:curso_create')
        context['toggle_url'] = 'reportes:curso_toggle'
        objects = []
        for obj in context['object_list']:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_curso,
                'Nivel': obj.id_nivel.nombre_nivel if obj.id_nivel else '-',
                'Grado': obj.nro_grado,
                'Paralelo': obj.paralelo,
                'Nombre completo': obj.nombre_completo,
                'Activo': obj.activo,
            })
        context['objects_with_fields'] = objects
        return context

class CursoCreateView(AdminRequiredMixin, CreateView):
    model = Curso
    fields = ['id_nivel', 'nro_grado', 'paralelo']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:curso_list')
    extra_context = {'title': 'Nuevo Curso', 'list_url': 'reportes:curso_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['id_nivel'].queryset = Nivel.objects.filter(activo=True)
        return form

class CursoUpdateView(AdminRequiredMixin, UpdateView):
    model = Curso
    fields = ['id_nivel', 'nro_grado', 'paralelo']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:curso_list')
    extra_context = {'title': 'Editar Curso', 'list_url': 'reportes:curso_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        niveles = Nivel.objects.filter(activo=True)
        if self.object and self.object.id_nivel_id:
            niveles = niveles | Nivel.objects.filter(pk=self.object.id_nivel_id)
        form.fields['id_nivel'].queryset = niveles.distinct()
        return form

class CursoDeleteView(AdminRequiredMixin, DeleteView):
    model = Curso
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:curso_list')
    extra_context = {'list_url': 'reportes:curso_list'}

class CursoDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = Curso
    template_name = 'crud/base_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['list_url'] = 'reportes:curso_list'
        return context

class CursoToggleActiveView(CatalogToggleActiveView):
    model = Curso
    list_url = 'reportes:curso_list'
    label = 'El curso'

# ===================== ESTADO GENERAL =====================
class EstadoGeneralListView(AdminRequiredMixin, ListView):
    model = EstadoGeneral
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['id_estado']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Estados Generales'
        context['fields_display'] = ['ID', 'Nombre', 'Descripción', 'Color', 'Aplica a reportes', 'Activo']
        context['url_create'] = reverse_lazy('reportes:estadogeneral_create')
        context['toggle_url'] = 'reportes:estadogeneral_toggle'
        objects = []
        for obj in context['object_list']:
            objects.append({
                'pk': obj.pk,
                'ID': obj.id_estado,
                'Nombre': obj.nombre,
                'Descripción': obj.descripcion or '-',
                'Color': obj.color or '-',
                'Aplica a reportes': 'Sí' if obj.aplica_reporte else 'No',
                'Activo': obj.activo,
            })
        from core.models import EstadoGeneral
        context['estados'] = EstadoGeneral.objects.filter(aplica_reporte=True, activo=True)
        context['objects_with_fields'] = objects
        return context

class EstadoGeneralToggleActiveView(CatalogToggleActiveView):
    model = EstadoGeneral
    list_url = 'reportes:estadogeneral_list'
    label = 'El estado general'

class EstadoGeneralCreateView(AdminRequiredMixin, CreateView):
    model = EstadoGeneral
    fields = ['nombre', 'descripcion', 'color', 'aplica_reporte']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:estadogeneral_list')
    extra_context = {'title': 'Nuevo Estado General', 'list_url': 'reportes:estadogeneral_list'}

class EstadoGeneralUpdateView(AdminRequiredMixin, UpdateView):
    model = EstadoGeneral
    fields = ['nombre', 'descripcion', 'color', 'aplica_reporte']
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:estadogeneral_list')
    extra_context = {'title': 'Editar Estado General', 'list_url': 'reportes:estadogeneral_list'}

class EstadoGeneralDeleteView(AdminRequiredMixin, DeleteView):
    model = EstadoGeneral
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:estadogeneral_list')
    extra_context = {'list_url': 'reportes:estadogeneral_list'}

class EstadoGeneralDetailView(AdminRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = EstadoGeneral
    template_name = 'crud/base_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['list_url'] = 'reportes:estadogeneral_list'
        return context
    

class ReporteListView(AdminRequiredMixin, ListView):
    model = ReporteIncidenteEscolar
    template_name = 'crud/base_list.html'
    paginate_by = 10
    ordering = ['-id_reporte']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['model_name'] = 'Reportes de incidentes'
        context['fields_display'] = ['ID', 'Estudiante', 'Curso', 'Tipo', 'Riesgo', 'Fecha']
        context['url_create'] = reverse_lazy('reportes:reporte_create')
        context['view_url_detail'] = 'reportes:reporte_detail'
        # (opcional) si quieres permitir editar/eliminar, agrega:
        context['view_url_update'] = 'reportes:reporte_update'
        context['view_url_delete'] = 'reportes:reporte_delete'
        objects = []
        for r in context['object_list']:
            objects.append({
                'pk': r.pk,
                'ID': r.id_reporte,
                'Estudiante': r.nombres_estudiante,
                'Curso': r.id_curso.nombre_completo,
                'Tipo': r.id_tipo_incidente.nombre,
                'Riesgo': r.nivel_riesgo_fk.nombre_riesgo if r.nivel_riesgo_fk else 'Sin asignar',
                'Fecha': r.fecha_reporte.strftime('%d/%m/%Y'),
            })
        context['objects_with_fields'] = objects
        return context
    
class ReporteStaffReadRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return (
            self.request.user.id_rol.activo
            and self.request.user.id_rol.nombre_rol in [
                'Administrador',
                'Director',
                'Psicologo',
            ]
        )


class ReporteDetailView(ReporteStaffReadRequiredMixin, DetailViewWithFieldsMixin, DetailView):
    model = ReporteIncidenteEscolar
    template_name = 'crud/base_detail.html'
    list_url = 'reportes:reporte_list'

# ===================== REPORTE ADMINISTRATIVO (CON REPORTLAB) =====================
class ReporteAdministrativoView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Vista para generar reportes administrativos (HTML y PDF).
    Solo accesible para Administradores y Directores.
    """
    def test_func(self):
        return self.request.user.id_rol.nombre_rol in ['Administrador', 'Director']

    def get(self, request):
        # Obtener parámetros de filtro
        fecha_desde = request.GET.get('fecha_desde')
        fecha_hasta = request.GET.get('fecha_hasta')
        riesgo_id = request.GET.get('riesgo')
        tipo_id = request.GET.get('tipo')
        curso_id = request.GET.get('curso')
        export_pdf = request.GET.get('export_pdf') == '1'
        export_csv = request.GET.get('export_csv') == '1'

        # Construir queryset base
        reportes = ReporteIncidenteEscolar.objects.select_related(
            'id_curso', 'id_tipo_incidente', 'id_frecuencia', 'nivel_riesgo_fk'
        )

        # Aplicar filtros
        if fecha_desde:
            reportes = reportes.filter(fecha_reporte__date__gte=fecha_desde)
        if fecha_hasta:
            reportes = reportes.filter(fecha_reporte__date__lte=fecha_hasta)
        if riesgo_id:
            reportes = reportes.filter(nivel_riesgo_fk_id=riesgo_id)
        if tipo_id:
            reportes = reportes.filter(id_tipo_incidente_id=tipo_id)
        if curso_id:
            reportes = reportes.filter(id_curso_id=curso_id)

        total_reportes = reportes.count()
        export_params = request.GET.copy()
        export_params.pop('export_pdf', None)
        export_params.pop('export_csv', None)
        export_params['export_pdf'] = '1'
        pdf_url = f'?{export_params.urlencode()}'
        export_params['export_pdf'] = ''
        export_params.pop('export_pdf', None)
        export_params['export_csv'] = '1'
        csv_url = f'?{export_params.urlencode()}'

        # Datos para las tablas
        reportes_por_riesgo = reportes.values('nivel_riesgo_fk__nombre_riesgo', 'nivel_riesgo_fk__color_riesgo') \
                                        .annotate(total=Count('id_reporte')) \
                                        .order_by('-total')
        reportes_por_tipo = reportes.values('id_tipo_incidente__nombre') \
                                     .annotate(total=Count('id_reporte')) \
                                     .order_by('-total')[:10]
        reportes_por_curso = reportes.values('id_curso__nombre_completo') \
                                      .annotate(total=Count('id_reporte')) \
                                      .order_by('-total')[:10]
        ultimos_reportes = reportes.order_by('-fecha_reporte')[:10]

        # ---- Datos para las tarjetas de resumen (opcional, evita errores si los modelos no existen) ----
        hoy = timezone.now().date()
        treinta_dias = hoy - timedelta(days=30)
        total_30dias = ReporteIncidenteEscolar.objects.filter(fecha_reporte__date__gte=treinta_dias).count()

        # Manejo seguro para alertas y análisis facial (si los modelos existen)
        if AlertaRiesgo is not None:
            alertas_criticas = AlertaRiesgo.objects.filter(prioridad__gte=4, leida=False).count()
        else:
            alertas_criticas = 0

        if AnalisisFacialIA is not None:
            analisis_30dias = AnalisisFacialIA.objects.filter(fecha_analisis__date__gte=treinta_dias).count()
        else:
            analisis_30dias = 0

        context = {
            'total_reportes': total_reportes,
            'total_reportes_30dias': total_30dias,
            'alertas_criticas': alertas_criticas,
            'analisis_30dias': analisis_30dias,
            'reportes_por_riesgo': reportes_por_riesgo,
            'reportes_por_tipo': reportes_por_tipo,
            'reportes_por_curso': reportes_por_curso,
            'ultimos_reportes': ultimos_reportes,
            'filtros': {
                'fecha_desde': fecha_desde,
                'fecha_hasta': fecha_hasta,
                'riesgo_id': riesgo_id,
                'tipo_id': tipo_id,
                'curso_id': curso_id,
            },
            'niveles_riesgo': NivelRiesgo.objects.all(),
            'tipos_incidente': TipoIncidente.objects.filter(activo=True),
            'cursos': Curso.objects.all().order_by('nro_grado', 'paralelo'),
            'hoy': hoy,
            'pdf_url': pdf_url,
            'csv_url': csv_url,
        }

        if export_csv:
            response = HttpResponse(content_type='text/csv; charset=utf-8')
            response.write('\ufeff')
            response['Content-Disposition'] = (
                f'attachment; filename="reporte_administrativo_{hoy:%Y%m%d}.csv"'
            )
            writer = csv.writer(response)

            def safe_cell(value):
                if value is None:
                    return ''
                text = str(value)
                if text.startswith(('=', '+', '-', '@', '\t', '\r')):
                    return f"'{text}"
                return text

            writer.writerow([
                'ID', 'Estudiante', 'Curso', 'Tipo de incidente', 'Frecuencia',
                'Lugar', 'Fecha del incidente', 'Título', 'Descripción previa',
                'Puntaje de riesgo', 'Nivel de riesgo', 'Fecha del reporte',
                'Razón principal', 'Detalle', 'Confirmación de veracidad',
                'Archivo de evidencia',
            ])
            report_ids = reportes.values('id_reporte')
            detalles = {}
            for detalle in DetalleIncidenteEscolar.objects.filter(
                id_reporte__in=report_ids
            ).order_by('id_detalle'):
                detalles.setdefault(detalle.id_reporte_id, detalle)

            for reporte in reportes.order_by('-fecha_reporte').iterator(chunk_size=500):
                detalle = detalles.get(reporte.pk)
                writer.writerow([
                    safe_cell(reporte.id_reporte),
                    safe_cell(reporte.nombres_estudiante),
                    safe_cell(reporte.id_curso.nombre_completo),
                    safe_cell(reporte.id_tipo_incidente.nombre),
                    safe_cell(reporte.id_frecuencia.nombre_frecuencia),
                    safe_cell(reporte.lugar),
                    safe_cell(reporte.fecha_hora),
                    safe_cell(reporte.titulo_reporte),
                    safe_cell(reporte.descripcion_previa),
                    safe_cell(reporte.puntaje_riesgo_calculado),
                    safe_cell(
                        reporte.nivel_riesgo_fk.nombre_riesgo
                        if reporte.nivel_riesgo_fk else 'Sin asignar'
                    ),
                    safe_cell(reporte.fecha_reporte),
                    safe_cell(detalle.razon_principal if detalle else ''),
                    safe_cell(detalle.descripcion_detalle if detalle else ''),
                    safe_cell(detalle.confirmacion_veracidad if detalle else ''),
                    safe_cell(detalle.nombre_archivo_evidencia if detalle else ''),
                ])
            return response

        # Exportar a PDF con ReportLab (sin cambios)
        if export_pdf:
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4,
                                    rightMargin=2*cm, leftMargin=2*cm,
                                    topMargin=2*cm, bottomMargin=2*cm)
            elements = []

            styles = getSampleStyleSheet()
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'],
                                         fontSize=16, alignment=1)
            subtitle_style = ParagraphStyle('CustomSubtitle', parent=styles['Normal'],
                                            fontSize=10, alignment=1)
            heading_style = styles['Heading2']

            elements.append(Paragraph("SISTEMA WEB INTELIGENTE DE DETECCIÓN Y GESTIÓN TEMPRANA DE RIESGO PSICOEMOCIONAL EN ESTUDIANTES MEDIANTE IA", title_style))
            elements.append(Spacer(1, 0.3*cm))
            elements.append(Paragraph("CASO: UNIDAD EDUCATIVA PATACAMAYA DE CONVENIO", subtitle_style))
            elements.append(Spacer(1, 0.5*cm))
            elements.append(Paragraph(f"Reporte Administrativo - Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", subtitle_style))

            # Tabla resumen
            data_resumen = [['Total de reportes', str(total_reportes)]]
            t_resumen = Table(data_resumen, colWidths=[8*cm, 4*cm])
            t_resumen.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.lightblue),
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ]))
            elements.append(t_resumen)
            elements.append(Spacer(1, 0.5*cm))

            # Reportes por nivel de riesgo
            elements.append(Paragraph("Reportes por Nivel de Riesgo", heading_style))
            data_riesgo = [['Nivel', 'Cantidad', 'Porcentaje']]
            for item in reportes_por_riesgo:
                nombre = item.get('nivel_riesgo_fk__nombre_riesgo', 'Sin asignar')
                total = item['total']
                porcentaje = f"{round(total/total_reportes*100, 1)}%" if total_reportes > 0 else "0%"
                data_riesgo.append([nombre, str(total), porcentaje])
            t_riesgo = Table(data_riesgo, colWidths=[4*cm, 3*cm, 3*cm])
            t_riesgo.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ]))
            elements.append(t_riesgo)
            elements.append(Spacer(1, 0.5*cm))

            # Tipos de incidente más frecuentes
            elements.append(Paragraph("Tipos de Incidente más Frecuentes", heading_style))
            data_tipos = [['Tipo', 'Cantidad']]
            for item in reportes_por_tipo:
                data_tipos.append([item['id_tipo_incidente__nombre'], str(item['total'])])
            t_tipos = Table(data_tipos, colWidths=[8*cm, 2*cm])
            t_tipos.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black),
            ]))
            elements.append(t_tipos)
            elements.append(Spacer(1, 0.5*cm))

            # Cursos con más incidentes
            elements.append(Paragraph("Cursos con más Incidentes", heading_style))
            data_cursos = [['Curso', 'Cantidad']]
            for item in reportes_por_curso:
                data_cursos.append([item['id_curso__nombre_completo'], str(item['total'])])
            t_cursos = Table(data_cursos, colWidths=[8*cm, 2*cm])
            t_cursos.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black),
            ]))
            elements.append(t_cursos)
            elements.append(Spacer(1, 0.5*cm))

            # Últimos 10 reportes
            elements.append(Paragraph("Últimos 10 Reportes", heading_style))
            data_ultimos = [['Estudiante', 'Curso', 'Tipo', 'Riesgo', 'Fecha']]
            for r in ultimos_reportes:
                riesgo_nombre = r.nivel_riesgo_fk.nombre_riesgo if r.nivel_riesgo_fk else 'Sin asignar'
                data_ultimos.append([
                    r.nombres_estudiante[:30],
                    r.id_curso.nombre_completo[:20],
                    r.id_tipo_incidente.nombre[:25],
                    riesgo_nombre,
                    r.fecha_reporte.strftime('%d/%m/%Y')
                ])
            t_ultimos = Table(data_ultimos, colWidths=[3*cm, 2.5*cm, 3*cm, 2*cm, 2*cm])
            t_ultimos.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('GRID', (0,0), (-1,-1), 1, colors.black),
                ('FONTSIZE', (0,0), (-1,-1), 8),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ]))
            elements.append(t_ultimos)

            doc.build(elements)
            buffer.seek(0)

            response = HttpResponse(buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename=reporte_administrativo_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
            return response

        # Vista normal HTML
        return render(request, 'reportes/reporte_administrativo.html', context)
    
# reportes/views.py (añadir al final, después de ReporteDetailView)

class ReporteCreateView(AdminRequiredMixin, CreateView):
    model = ReporteIncidenteEscolar
    fields = [
        'nombres_estudiante', 'id_curso', 'id_tipo_incidente',
        'id_frecuencia', 'lugar', 'fecha_hora', 'titulo_reporte',
        'descripcion_previa'
    ]
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:reporte_list')
    extra_context = {'title': 'Nuevo Reporte', 'list_url': 'reportes:reporte_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['id_curso'].queryset = Curso.objects.filter(
            activo=True,
            id_nivel__activo=True,
        )
        form.fields['id_tipo_incidente'].queryset = TipoIncidente.objects.filter(activo=True)
        form.fields['id_frecuencia'].queryset = Frecuencia.objects.filter(activo=True)
        return form

class ReporteUpdateView(AdminRequiredMixin, UpdateView):
    model = ReporteIncidenteEscolar
    fields = [
        'nombres_estudiante', 'id_curso', 'id_tipo_incidente',
        'id_frecuencia', 'lugar', 'fecha_hora', 'titulo_reporte',
        'descripcion_previa'
    ]
    template_name = 'crud/base_form.html'
    success_url = reverse_lazy('reportes:reporte_list')
    extra_context = {'title': 'Editar Reporte', 'list_url': 'reportes:reporte_list'}

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['id_curso'].queryset = (
            Curso.objects.filter(activo=True, id_nivel__activo=True)
            | Curso.objects.filter(pk=self.object.id_curso_id)
        )
        form.fields['id_tipo_incidente'].queryset = (
            TipoIncidente.objects.filter(activo=True)
            | TipoIncidente.objects.filter(pk=self.object.id_tipo_incidente_id)
        )
        form.fields['id_frecuencia'].queryset = (
            Frecuencia.objects.filter(activo=True)
            | Frecuencia.objects.filter(pk=self.object.id_frecuencia_id)
        )
        return form

class ReporteDeleteView(AdminRequiredMixin, DeleteView):
    model = ReporteIncidenteEscolar
    template_name = 'crud/base_confirm_delete.html'
    success_url = reverse_lazy('reportes:reporte_list')
    extra_context = {'list_url': 'reportes:reporte_list'}
    
