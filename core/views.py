# core/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.db import DatabaseError
from django.views.generic import DetailView
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from alertas.models import AlertaRiesgo
from .nlp_utils import analizar_sentimiento
from .text_triage import classify_review_indicator
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
import json
import logging
logger = logging.getLogger(__name__)


def _create_text_review_alerts(reporte, relato):
    category = classify_review_indicator(relato)
    if category is None:
        return True

    from reportes.models import NivelRiesgo
    from usuarios.models import Usuario

    priority = 5 if category == 'urgent' else 4
    risk_level = NivelRiesgo.objects.filter(
        activo=True,
        nro_riesgo__gte=priority,
    ).order_by('nro_riesgo').first()
    recipients = Usuario.objects.filter(
        estado=True,
        id_rol__activo=True,
        id_rol__nombre_rol__in=['Administrador', 'Director', 'Psicologo'],
    )
    if risk_level is None or not recipients.exists():
        logger.error(
            'No se pudo emitir la alerta de revisión humana para reporte %s: '
            'falta un nivel de riesgo o personal habilitado.',
            reporte.id_reporte,
        )
        return False

    message = (
        'El relato contiene un indicador textual que requiere revisión por '
        'personal autorizado. No constituye diagnóstico ni valoración clínica. '
        f'Reporte #{reporte.id_reporte}.'
    )
    for recipient in recipients:
        alert = AlertaRiesgo.objects.filter(
            id_reporte=reporte,
            id_usuario_destino=recipient,
        ).first()
        if alert is None:
            AlertaRiesgo.objects.create(
                id_reporte=reporte,
                id_usuario_destino=recipient,
                nivel_riesgo=risk_level.id_riesgo,
                mensaje_alerta=message,
                prioridad=priority,
            )
            continue

        alert.nivel_riesgo = risk_level.id_riesgo
        alert.mensaje_alerta = message
        alert.prioridad = max(alert.prioridad, priority)
        alert.leida = False
        alert.fecha_lectura = None
        alert.save(update_fields=[
            'nivel_riesgo',
            'mensaje_alerta',
            'prioridad',
            'leida',
            'fecha_lectura',
        ])
    return True

from .utils import sanitize_text_input, contains_sql_injection

# ===================== DECORADOR (solo para páginas de autenticación) =====================
def redirect_authenticated(view_func):
    """Redirige al dashboard si el usuario ya está autenticado.
       Se usa solo en páginas como login, registro, etc., NO en reportes públicos."""
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(reverse('dashboard'))
        return view_func(request, *args, **kwargs)
    return wrapper

# ===================== VISTAS PÚBLICAS (SIN RESTRICCIÓN) =====================
def index(request):
    return render(request, 'index.html')

def como_comenzar(request):
    return render(request, 'como-comenzar.html')

def forgot_password(request):
    return render(request, 'forgot_password.html')

# Estas vistas ahora son accesibles para todos (autenticados y no autenticados)
def reporte_incidente_escolar(request):
    """Paso 1 del reporte de incidente (público)."""
    from reportes.models import Curso, TipoIncidente
    cursos = Curso.objects.filter(activo=True, id_nivel__activo=True)
    tipos_incidente = TipoIncidente.objects.filter(activo=True)
    return render(request, 'reporte-incidente-escolar.html', {
        'cursos': cursos,
        'tipos_incidente': tipos_incidente,
    })

def detalle_incidente(request):
    """Paso 2 del reporte de incidente (público)."""
    if request.method == 'POST':
        nombre_estudiante = request.POST.get('nombre_estudiante', '')
        curso = request.POST.get('curso', '')
        tipo_incidente = request.POST.get('tipo_incidente', '')
        frecuencia = request.POST.get('frecuencia', '')
        lugar = request.POST.get('lugar', '')
        fecha_hora = request.POST.get('fecha_hora', '')
        titulo = request.POST.get('titulo', '')
        descripcion = request.POST.get('descripcion', '')

        error_msg = None
        try:
            nombre_estudiante = sanitize_text_input(nombre_estudiante)
            lugar = sanitize_text_input(lugar) if lugar else ''
            titulo = sanitize_text_input(titulo) if titulo else ''
            descripcion = sanitize_text_input(descripcion) if descripcion else ''
        except ValueError as e:
            error_msg = str(e)

        if error_msg:
            messages.error(request, f'Contenido no permitido: {error_msg}')
            return redirect('reporte_incidente_escolar')

        request.session['reporte_paso1'] = {
            'nombre_estudiante': nombre_estudiante,
            'curso': curso,
            'tipo_incidente': tipo_incidente,
            'frecuencia': frecuencia,
            'lugar': lugar,
            'fecha_hora': fecha_hora,
            'titulo': titulo,
            'descripcion': descripcion,
        }
        request.session.modified = True
        return redirect('detalle_incidente')

    paso1 = request.session.get('reporte_paso1')
    if not paso1:
        messages.warning(request, 'No se encontraron datos del incidente. Por favor, comience de nuevo.')
        return redirect('reporte_incidente_escolar')

    from reportes.models import Curso, TipoIncidente
    context = {
        'datos_paso1': paso1,
        'curso_nombre': None,
        'tipo_nombre': None,
    }
    try:
        curso_id = paso1.get('curso')
        if curso_id:
            curso = Curso.objects.get(id_curso=int(curso_id))
            context['curso_nombre'] = curso.nombre_completo
    except:
        pass
    try:
        tipo_id = paso1.get('tipo_incidente')
        if tipo_id:
            tipo = TipoIncidente.objects.get(id_tipo_incidente=int(tipo_id))
            context['tipo_nombre'] = tipo.nombre
    except:
        pass
    return render(request, 'detalle-incidente-escolar.html', context)

def guardar_reporte_completo(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)

    paso1 = request.session.get('reporte_paso1')
    if not paso1:
        return JsonResponse({'error': 'No se encontraron datos del incidente. Vuelva a empezar.'}, status=400)

    nombre_estudiante = paso1.get('nombre_estudiante', '').strip()
    ip = request.META.get('REMOTE_ADDR')
    session_key = f'report_last_{nombre_estudiante}_{ip}'
    last_report = request.session.get(session_key)
    if last_report:
        try:
            last_time = timezone.datetime.fromisoformat(last_report)
            if timezone.now() - last_time < timedelta(hours=24):
                return JsonResponse({
                    'error': 'Ya has enviado un reporte recientemente. Debes esperar 24 horas para poder enviar otro. Puedes continuar con el chatbot si lo deseas.'
                }, status=429)
        except:
            pass

    razon = request.POST.get('razon', '')
    descripcion_detalle = request.POST.get('descripcion_detalle', '')
    confirmacion = request.POST.get('confirmacion') == 'on'
    archivo = request.FILES.get('archivo_evidencia')

    try:
        razon = sanitize_text_input(razon)
        descripcion_detalle = sanitize_text_input(descripcion_detalle)
    except ValueError as e:
        return JsonResponse({'error': str(e)}, status=400)

    if not confirmacion:
        return JsonResponse({'error': 'Debe aceptar la declaración de veracidad.'}, status=400)

    from reportes.models import Curso, TipoIncidente, Frecuencia, ReporteIncidenteEscolar, DetalleIncidenteEscolar

    try:
        curso = Curso.objects.get(
            id_curso=paso1.get('curso'),
            activo=True,
            id_nivel__activo=True,
        )
    except Curso.DoesNotExist:
        return JsonResponse({'error': 'El curso seleccionado no existe.'}, status=400)

    try:
        tipo_incidente = TipoIncidente.objects.get(
            id_tipo_incidente=paso1.get('tipo_incidente'),
            activo=True,
        )
    except TipoIncidente.DoesNotExist:
        return JsonResponse({'error': 'El tipo de incidente seleccionado no existe.'}, status=400)

    frecuencia_texto = paso1.get('frecuencia', '').strip()
    # Normalizar: reemplazar "más" por "mas" si viene con tilde
    frecuencia_texto = frecuencia_texto.replace('más', 'mas')
    try:
        frecuencia = Frecuencia.objects.get(
            nombre_frecuencia__iexact=frecuencia_texto,
            activo=True,
        )
    except Frecuencia.DoesNotExist:
        return JsonResponse({
            'error': f'La frecuencia "{frecuencia_texto}" no es válida. Las opciones correctas son: "Primera vez" o "Segunda vez o mas".'
        }, status=400)

    reporte = ReporteIncidenteEscolar.objects.create(
        nombres_estudiante=nombre_estudiante,
        id_curso=curso,
        id_tipo_incidente=tipo_incidente,
        id_frecuencia=frecuencia,
        lugar=paso1.get('lugar', ''),
        fecha_hora=paso1.get('fecha_hora') or None,
        titulo_reporte=paso1.get('titulo', ''),
        descripcion_previa=paso1.get('descripcion', ''),
        ip_origen=ip,
        user_agent=request.META.get('HTTP_USER_AGENT'),
    )

    ruta_evidencia = None
    if archivo:
        ruta = default_storage.save(f'evidencias/{archivo.name}', ContentFile(archivo.read()))
        ruta_evidencia = ruta

    DetalleIncidenteEscolar.objects.create(
        id_reporte=reporte,
        razon_principal=razon,
        descripcion_detalle=descripcion_detalle,
        confirmacion_veracidad=confirmacion,
        ruta_evidencia=ruta_evidencia,
        nombre_archivo_evidencia=archivo.name if archivo else None,
        tipo_archivo_evidencia=archivo.content_type if archivo else None,
        tamanio_archivo_evidencia=archivo.size if archivo else None,
    )

    relato = ' '.join(filter(None, (
        paso1.get('titulo', ''),
        paso1.get('descripcion', ''),
        razon,
        descripcion_detalle,
    )))
    try:
        alerta_textual_emitida = _create_text_review_alerts(reporte, relato)
    except DatabaseError:
        logger.exception(
            'No se pudo emitir un aviso de revisión humana para reporte %s.',
            reporte.id_reporte,
        )
        alerta_textual_emitida = False

    request.session[session_key] = timezone.now().isoformat()
    request.session.modified = True

    chatbot_contexto = request.session.get('chatbot_contexto', {})
    resumenes = chatbot_contexto.get('resumenes', [])
    resumenes.append(
        'Quiero orientación después de enviar un reporte de '
        f'{tipo_incidente.nombre} (frecuencia: {frecuencia.nombre_frecuencia}). '
        'Mi nombre y mi relato detallado no se copiaron a este chat.'
    )
    request.session['chatbot_contexto'] = {'resumenes': resumenes[-3:]}
    request.session.modified = True

    del request.session['reporte_paso1']

    response_data = {
        'success': True,
        'message': 'Reporte enviado correctamente.',
    }
    if not alerta_textual_emitida:
        response_data['warning'] = (
            'El reporte fue guardado, pero no se pudo emitir el aviso para '
            'revisión humana. Contacte al personal responsable.'
        )
    return JsonResponse(response_data)

@ensure_csrf_cookie
def analisis_facial_ia(request):
    """Vista para análisis facial con IA (pública)."""
    from reportes.models import Curso
    cursos = Curso.objects.filter(activo=True, id_nivel__activo=True)
    return render(request, 'analisis-facial-ia.html', {'cursos': cursos})

def chatbot(request):
    """Muestra el chat temporal asociado a la sesión del navegador."""
    mensajes = request.session.get('chat_messages', [])
    contexto = request.session.get('chatbot_contexto', {})

    if contexto.get('resumenes'):
        for resumen in contexto['resumenes']:
            mensajes.extend([
                {'emisor': 'usuario', 'texto': resumen},
                {
                    'emisor': 'bot',
                    'texto': (
                        'Gracias por compartirlo. Este chat no hace diagnósticos; '
                        'si necesitas apoyo, contacta al personal de orientación '
                        'de tu unidad educativa.'
                    ),
                },
            ])
        request.session['chat_messages'] = mensajes[-10:]
        request.session['chat_count'] = len(request.session['chat_messages'])
        request.session.pop('chatbot_contexto', None)
        request.session.modified = True

    request.session.setdefault('chat_messages', mensajes)
    request.session.setdefault('chat_count', len(mensajes))
    if request.method == 'POST':
        mensaje_usuario = request.POST.get('mensaje', '').strip()
        if not mensaje_usuario:
            return JsonResponse({'error': 'Escribe un mensaje antes de enviarlo.'}, status=400)
        if request.session['chat_count'] + 2 > 10:
            return JsonResponse(
                {'error': 'Se alcanzó el límite de mensajes para esta conversación.'},
                status=429,
            )

        respuesta_bot = responder_como_bot(mensaje_usuario, contexto)
        mensajes = request.session['chat_messages']
        mensajes.extend([
            {'emisor': 'usuario', 'texto': mensaje_usuario},
            {'emisor': 'bot', 'texto': respuesta_bot},
        ])
        request.session['chat_messages'] = mensajes[-10:]
        request.session['chat_count'] = len(request.session['chat_messages'])
        request.session.modified = True
        return JsonResponse({
            'mensaje_usuario': mensaje_usuario,
            'respuesta_bot': respuesta_bot,
            'bloqueado': request.session['chat_count'] >= 10,
            'contador': request.session['chat_count'],
        })

    return render(request, 'chatbot.html', {
        'mensajes': request.session['chat_messages'],
        'bloqueado': request.session['chat_count'] >= 10,
        'mensaje_bienvenida': 'Hola, soy el asistente virtual. ¿En qué puedo ayudarte?',
    })

def responder_como_bot(mensaje, contexto):
    """Genera una respuesta automática del bot según el mensaje y el contexto."""
    mensaje_lower = mensaje.lower()
    indicador = classify_review_indicator(mensaje)
    if indicador == 'urgent':
        return (
            'Lo que compartes requiere apoyo inmediato de una persona. Si estás en '
            'peligro ahora, acércate a un adulto de confianza o a los servicios de '
            'emergencia de tu zona. No te quedes a solas; informa cuanto antes al '
            'personal de orientación de tu unidad educativa.'
        )
    if indicador == 'priority':
        return (
            'Gracias por contarlo. Lo que describes merece ser escuchado y revisado '
            'por una persona capacitada. Acércate al personal de orientación o a un '
            'adulto de confianza de tu unidad educativa.'
        )
    if 'gracias' in mensaje_lower:
        return "¡De nada! Estoy aquí para ayudarte. Si necesitas algo más, dime."
    elif 'ayuda' in mensaje_lower:
        return (
            'Puedes contarme cómo te sientes o hacer preguntas sobre tu reporte. '
            'Este asistente no reemplaza el apoyo de una persona capacitada.'
        )
    elif 'triste' in mensaje_lower or 'mal' in mensaje_lower:
        return "Lamento que te sientas así. ¿Quieres hablar con un psicólogo? Puedo ayudarte a solicitar una cita."
    elif 'miedo' in mensaje_lower:
        return "Es normal sentir miedo. No estás solo. ¿Te gustaría que alguien te escuche personalmente?"
    elif 'reporte' in mensaje_lower:
        tipo = contexto.get('tipo_incidente', 'tu incidente')
        return f"Tu reporte sobre {tipo} ya está en revisión. Pronto se pondrán en contacto contigo si es necesario."
    else:
        return "Entiendo. ¿Hay algo más que quieras decirme? Puedes escribir 'ayuda' si necesitas orientación."

# ===================== VISTAS DE AUTENTICACIÓN (con decorador) =====================
@redirect_authenticated
def login_view(request):
    # Esta vista debería estar en usuarios/views.py, pero si está aquí la incluimos
    from usuarios.views import login_view as original_login
    return original_login(request)





@login_required
def api_notificaciones(request):
    """Retorna las alertas no leídas con prioridad alta (>=4) para el usuario actual."""
    alertas = AlertaRiesgo.objects.filter(
        id_usuario_destino=request.user.id_usuario,
        leida=False,
        prioridad__gte=4
    ).order_by('-fecha_alerta')[:30]
    
    data = {
        'count': AlertaRiesgo.objects.filter(
            id_usuario_destino=request.user.id_usuario,
            leida=False,
            prioridad__gte=4,
        ).count(),
        'notificaciones': [
            {
                'id': a.id_alerta,
                'mensaje': a.mensaje_alerta[:100],
                'fecha': a.fecha_alerta.strftime('%d/%m/%Y %H:%M'),
                'prioridad': a.prioridad,
                'reporte_id': a.id_reporte_id,
            } for a in alertas
        ]
    }
    return JsonResponse(data)

@login_required
@require_POST
def marcar_notificaciones_leidas(request):
    updated = AlertaRiesgo.objects.filter(
        id_usuario_destino=request.user.id_usuario,
        leida=False,
        prioridad__gte=4
    ).update(leida=True, fecha_lectura=timezone.now())
    return JsonResponse({'success': True, 'actualizadas': updated})

class BaseDetailView(DetailView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = self.get_object()
        fields = []
        for field in obj._meta.get_fields():
            if field.one_to_many or field.many_to_many:
                continue
            value = field.value_from_object(obj)
            verbose_name = field.verbose_name
            if field.many_to_one and value is not None:
                display_value = f"{value} (ID: {value.pk})"
            else:
                display_value = value
            fields.append({'name': verbose_name, 'value': display_value})
        context['fields'] = fields
        context['model_name'] = obj._meta.verbose_name
        return context
    
@csrf_exempt
def api_analizar_sentimiento(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    try:
        data = json.loads(request.body)
        if not isinstance(data, dict):
            return JsonResponse({'error': 'El cuerpo debe ser un objeto JSON.'}, status=400)
        texto = data.get('texto')
        if not isinstance(texto, str):
            return JsonResponse({'error': 'El campo "texto" debe ser una cadena.'}, status=400)
        resultado = analizar_sentimiento(texto)
        return JsonResponse(resultado)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': 'El cuerpo de la solicitud no contiene JSON válido.'}, status=400)
    
