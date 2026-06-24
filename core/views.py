# core/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from alertas.models import AlertaRiesgo
from .nlp_utils import analizar_sentimiento
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
import json
import logging
logger = logging.getLogger(__name__)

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
    cursos = Curso.objects.all()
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
        curso = Curso.objects.get(id_curso=paso1.get('curso'))
    except Curso.DoesNotExist:
        return JsonResponse({'error': 'El curso seleccionado no existe.'}, status=400)

    try:
        tipo_incidente = TipoIncidente.objects.get(id_tipo_incidente=paso1.get('tipo_incidente'))
    except TipoIncidente.DoesNotExist:
        return JsonResponse({'error': 'El tipo de incidente seleccionado no existe.'}, status=400)

    frecuencia_texto = paso1.get('frecuencia', '').strip()
    # Normalizar: reemplazar "más" por "mas" si viene con tilde
    frecuencia_texto = frecuencia_texto.replace('más', 'mas')
    try:
        frecuencia = Frecuencia.objects.get(nombre_frecuencia__iexact=frecuencia_texto)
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

    request.session[session_key] = timezone.now().isoformat()
    request.session.modified = True

    request.session['chatbot_contexto'] = {
        'nombre_estudiante': nombre_estudiante,
        'tipo_incidente': tipo_incidente.nombre,
        'descripcion': descripcion_detalle,
        'razon': razon,
        'frecuencia': frecuencia.nombre_frecuencia,
        'curso': curso.nombre_completo,
        'fecha_reporte': timezone.now().isoformat()
    }
    request.session.modified = True

    del request.session['reporte_paso1']

    return JsonResponse({'success': True, 'message': 'Reporte enviado correctamente.'})

def analisis_facial_ia(request):
    """Vista para análisis facial con IA (pública)."""
    from reportes.models import Curso
    cursos = Curso.objects.all()
    return render(request, 'analisis-facial-ia.html', {'cursos': cursos})

def chatbot(request):
    """Vista del chatbot (paso 3). Muestra el chat con límite de 10 mensajes y contexto del incidente."""
    contexto = request.session.get('chatbot_contexto', {})
    
    # Si no hay contexto, mostrar un mensaje genérico
    if not contexto:
        mensaje_bienvenida = "Hola, soy el asistente virtual. ¿En qué puedo ayudarte?"
    else:
        mensaje_bienvenida = (
            f"Hola {contexto.get('nombre_estudiante', 'estudiante')}, he leído tu reporte sobre "
            f"{contexto.get('tipo_incidente', 'un incidente')}. ¿Cómo te sientes ahora? "
            "Puedes contarme más detalles o hacer preguntas."
        )
    
    # Inicializar conversación en sesión si no existe
    if 'chat_messages' not in request.session:
        request.session['chat_messages'] = []
        request.session['chat_count'] = 0
    
    # Limitar a 10 mensajes
    if request.session['chat_count'] >= 10:
        return render(request, 'chatbot.html', {
            'mensajes': request.session['chat_messages'],
            'bloqueado': True,
            'mensaje_bienvenida': mensaje_bienvenida
        })
    
    # Procesar mensaje enviado por POST (AJAX o normal)
    if request.method == 'POST' and request.POST.get('mensaje'):
        mensaje_usuario = request.POST.get('mensaje').strip()
        if mensaje_usuario:
            # Guardar mensaje del usuario
            request.session['chat_messages'].append({'emisor': 'usuario', 'texto': mensaje_usuario})
            request.session['chat_count'] += 1
            
            # Respuesta simple del bot (puedes mejorarla)
            respuesta_bot = responder_como_bot(mensaje_usuario, contexto)
            request.session['chat_messages'].append({'emisor': 'bot', 'texto': respuesta_bot})
            request.session['chat_count'] += 1
            
            request.session.modified = True
            
            # Si ya superó el límite, marcar bloqueado
            bloqueado = request.session['chat_count'] >= 10
            return JsonResponse({
                'mensaje_usuario': mensaje_usuario,
                'respuesta_bot': respuesta_bot,
                'bloqueado': bloqueado,
                'contador': request.session['chat_count']
            })
    
    # GET: mostrar el chat
    return render(request, 'chatbot.html', {
        'mensajes': request.session['chat_messages'],
        'bloqueado': request.session['chat_count'] >= 10,
        'mensaje_bienvenida': mensaje_bienvenida
    })

def responder_como_bot(mensaje, contexto):
    """Genera una respuesta automática del bot según el mensaje y el contexto."""
    # Lógica simple; puedes mejorarla con IA o respuestas predefinidas
    mensaje_lower = mensaje.lower()
    if 'gracias' in mensaje_lower:
        return "¡De nada! Estoy aquí para ayudarte. Si necesitas algo más, dime."
    elif 'ayuda' in mensaje_lower:
        return "Puedes contarme cómo te sientes o hacer preguntas sobre tu reporte. Recuerda que este chat es confidencial."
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
        'count': alertas.count(),
        'notificaciones': [
            {
                'id': a.id_alerta,
                'mensaje': a.mensaje_alerta[:100],
                'fecha': a.fecha_alerta.strftime('%d/%m/%Y %H:%M'),
                'prioridad': a.prioridad,
            } for a in alertas
        ]
    }
    return JsonResponse(data)

@login_required
def marcar_notificaciones_leidas(request):
    if request.method == 'POST':
        AlertaRiesgo.objects.filter(
            id_usuario_destino=request.user.id_usuario,
            leida=False,
            prioridad__gte=4
        ).update(leida=True, fecha_lectura=timezone.now())
        return JsonResponse({'success': True})
    return JsonResponse({'error': 'Método no permitido'}, status=405)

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
        texto = data.get('texto', '')
        resultado = analizar_sentimiento(texto)
        return JsonResponse(resultado)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    
