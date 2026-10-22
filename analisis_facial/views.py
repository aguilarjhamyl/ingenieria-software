# analisis_facial/views.py
import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.db import DatabaseError, transaction
from reportes.models import Curso
from .models import AnalisisFacialIa, BitacoraEmociones
from django.shortcuts import render

logger = logging.getLogger(__name__)


@ensure_csrf_cookie
def analisis_facial_view(request):
    """Vista para la página de análisis facial asistido por IA."""
    cursos = Curso.objects.filter(
        activo=True,
        id_nivel__activo=True,
    ).order_by('nro_grado', 'paralelo')
    return render(request, 'analisis-facial-ia.html', {'cursos': cursos})

@require_POST
def guardar_sesion_facial(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': 'El cuerpo de la solicitud no contiene JSON válido.'}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({'error': 'El cuerpo debe ser un objeto JSON.'}, status=400)

    try:
        curso_id = int(data.get('curso_id'))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Curso no especificado o inválido.'}, status=400)

    frames = data.get('frames', [])
    resultado = data.get('resultado')
    if not isinstance(frames, list) or len(frames) > 300:
        return JsonResponse({'error': 'La lista de fotogramas no es válida.'}, status=400)
    if not all(isinstance(frame, dict) for frame in frames):
        return JsonResponse({'error': 'Cada fotograma debe ser un objeto.'}, status=400)
    if not isinstance(resultado, dict):
        return JsonResponse({'error': 'El resultado del análisis no es válido.'}, status=400)

    if any(resultado.get(field) is not None for field in (
        'afecto_predominante',
        'reactividad',
        'expresividad',
        'nivel_riesgo',
    )):
        return JsonResponse(
            {'error': 'Este análisis solo admite observaciones técnicas, no emociones ni niveles de riesgo.'},
            status=400,
        )

    metadata = resultado.get('metadatos')
    if not isinstance(metadata, dict):
        return JsonResponse({'error': 'Los metadatos observacionales no son válidos.'}, status=400)
    fotogramas_procesados = metadata.get('fotogramas_procesados')
    fotogramas_con_rostro = metadata.get('fotogramas_con_rostro')
    duracion_segundos = metadata.get('duracion_segundos')
    if (
        isinstance(fotogramas_procesados, bool)
        or not isinstance(fotogramas_procesados, int)
        or fotogramas_procesados < 0
        or isinstance(fotogramas_con_rostro, bool)
        or not isinstance(fotogramas_con_rostro, int)
        or not 0 <= fotogramas_con_rostro <= fotogramas_procesados
        or isinstance(duracion_segundos, bool)
        or not isinstance(duracion_segundos, int)
        or not 0 <= duracion_segundos <= 120
    ):
        return JsonResponse({'error': 'Las métricas observacionales están fuera de rango.'}, status=400)

    frame_timestamps = []
    for frame in frames:
        emotion = frame.get('emotion')
        intensity = frame.get('intensity')
        if emotion is not None or intensity is not None:
            return JsonResponse(
                {'error': 'No se aceptan etiquetas emocionales ni puntuaciones de intensidad.'},
                status=400,
            )
        timestamp_value = frame.get('timestamp')
        if timestamp_value is not None and not isinstance(timestamp_value, str):
            return JsonResponse({'error': 'La marca temporal de un fotograma no es válida.'}, status=400)
        frame_timestamp = parse_datetime(timestamp_value) if timestamp_value else None
        if timestamp_value and frame_timestamp is None:
            return JsonResponse({'error': 'La marca temporal de un fotograma no es válida.'}, status=400)
        if frame_timestamp and timezone.is_naive(frame_timestamp):
            frame_timestamp = timezone.make_aware(frame_timestamp)
        frame_timestamps.append(frame_timestamp)
    if len(frames) > fotogramas_con_rostro:
        return JsonResponse({'error': 'Hay más fotogramas registrados que rostros detectados.'}, status=400)

    try:
        curso = Curso.objects.get(
            id_curso=curso_id,
            activo=True,
            id_nivel__activo=True,
        )
    except Curso.DoesNotExist:
        return JsonResponse({'error': 'Curso no existe.'}, status=404)

    try:
        with transaction.atomic():
            analisis = AnalisisFacialIa.objects.create(
                id_curso=curso,
                nombres_estudiante=None,
                emociones={
                    'tipo_resultado': 'observacion_landmarks_sin_inferencia',
                    'revision_humana_requerida': True,
                    'fotogramas_procesados': fotogramas_procesados,
                    'fotogramas_con_rostro': fotogramas_con_rostro,
                },
                afecto_predominante=None,
                reactividad_emocional=None,
                expresion_facial=None,
                puntaje_riesgo_emocional=None,
                nivel_riesgo_detectado=None,
                frames_analizados=fotogramas_procesados,
                duracion_segundos=duracion_segundos,
                metadata={
                    'tipo_resultado': 'observacion_landmarks_sin_inferencia',
                    'revision_humana_requerida': True,
                    'fotogramas_procesados': fotogramas_procesados,
                    'fotogramas_con_rostro': fotogramas_con_rostro,
                },
            )
            timestamp = timezone.now()
            BitacoraEmociones.objects.bulk_create([
                BitacoraEmociones(
                    id_analisis=analisis,
                    timestamp_frame=frame_timestamp or timestamp,
                    emocion_dominante=None,
                    intensidad=None,
                )
                for frame, frame_timestamp in zip(frames, frame_timestamps)
            ])
    except DatabaseError:
        logger.exception('No se pudo guardar la sesión de análisis facial.')
        return JsonResponse(
            {'error': 'No se pudo guardar el análisis. Inténtelo nuevamente.'},
            status=500,
        )

    resumenes = request.session.get('chatbot_contexto', {}).get('resumenes', [])
    resumenes.append(
        'He realizado una observación técnica de presencia facial. '
        'El sistema no determina emociones ni nivel de riesgo; '
        'quiero orientación de una persona capacitada.'
    )
    request.session['chatbot_contexto'] = {'resumenes': resumenes[-3:]}
    request.session.modified = True

    return JsonResponse({
        'success': True,
        'id_analisis': analisis.id_analisis,
        'observaciones': {
            'fotogramas_procesados': fotogramas_procesados,
            'fotogramas_con_rostro': fotogramas_con_rostro,
            'duracion_segundos': duracion_segundos,
            'revision_humana_requerida': True,
        },
        'mensaje': 'Observación guardada; no es una evaluación emocional ni un diagnóstico.',
    })