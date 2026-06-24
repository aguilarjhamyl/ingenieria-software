from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
# from alumnos.models import Curso, Estudiante
from incidentes.models import TipoIncidente, Reporte, DetalleReporte, EstadoGeneral

def index(request):
    return render(request, 'index.html')

def forgot_password(request):
    # Lógica de restablecimiento (stub)
    return render(request, 'forgot-password.html')

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def analisis_facial_ia(request):
    return render(request, 'analisis-facial-ia.html')

def como_comenzar(request):
    return render(request, 'como-comenzar.html')

def formulario(request):
    if request.method == 'POST':
        # Obtener datos del formulario
        nombre_estudiante = request.POST.get('nombre_estudiante', '').strip()
        curso_id = request.POST.get('curso')
        tipo_incidente_id = request.POST.get('tipo_incidente')
        frecuencia = request.POST.get('frecuencia')
        lugar = request.POST.get('lugar', '')
        fecha_hora = request.POST.get('fecha_hora') or None
        titulo = request.POST.get('titulo', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()

        # Validaciones básicas
        if not nombre_estudiante or not curso_id or not tipo_incidente_id or not frecuencia or not titulo or not descripcion:
            messages.error(request, 'Todos los campos obligatorios deben ser llenados.')
            return redirect('formulario')

        try:
            with transaction.atomic():
                # Obtener o crear estudiante (por simplicidad, asumimos que el estudiante ya existe en la BD)
                # Si no existe, lo creamos (puede haber duplicados, pero es aceptable para demo)
                curso = Curso.objects.get(id_curso=curso_id)
                estudiante, created = Estudiante.objects.get_or_create(
                    nombres=nombre_estudiante,
                    ap_paterno='',
                    ap_materno='',
                    id_curso=curso,
                )
                # Obtener tipo incidente y estado por defecto (Pendiente)
                tipo_incidente = TipoIncidente.objects.get(id_tipo_incidente=tipo_incidente_id)
                estado_pendiente = EstadoGeneral.objects.get(nombre='Pendiente')

                # Crear reporte
                reporte = Reporte.objects.create(
                    id_estudiante=estudiante,
                    id_tipo_incidente=tipo_incidente,
                    id_usuario_creador=None,  # usuario anónimo
                    id_estado=estado_pendiente,
                    frecuencia=frecuencia,
                    lugar=lugar,
                    fecha_incidente=fecha_hora,
                    prioridad=1,  # prioridad por defecto
                    observaciones='',
                )
                # Crear detalle_reporte
                DetalleReporte.objects.create(
                    id_reporte=reporte,
                    titulo=titulo,
                    descripcion=descripcion,
                    declaracion_veracidad=True,
                )
            messages.success(request, 'Reporte enviado exitosamente. Gracias por tu colaboración.')
            return redirect('formulario')  # o a una página de agradecimiento
        except Exception as e:
            messages.error(request, f'Error al guardar el reporte: {str(e)}')
            return redirect('formulario')
    else:
        # GET: cargar datos necesarios para el formulario
        cursos = Curso.objects.filter(estado=True).select_related('id_nivel', 'id_grado', 'id_paralelo')
        # Crear lista con nombre legible
        cursos_list = []
        for c in cursos:
            nombre_completo = f"{c.id_grado.numero}° {c.id_paralelo.letra} {c.id_nivel.nombre}"
            cursos_list.append({'id_curso': c.id_curso, 'nombre_completo': nombre_completo})
        tipos_incidente = TipoIncidente.objects.filter(estado=True).order_by('id_gravedad__nivel', 'nombre')
        return render(request, 'formulario.html', {
            'cursos': cursos_list,
            'tipos_incidente': tipos_incidente,
        })

@login_required
def blog_dashboard(request):
    return render(request, 'blog-dashboard.html')

def como_comenzar(request):
    return render(request, 'como-comenzar.html')
