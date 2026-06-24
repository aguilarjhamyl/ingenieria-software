# analisis_facial/views.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from reportes.models import Curso
from .models import AnalisisFacialIa, BitacoraEmociones
from django.shortcuts import render

def analisis_facial_view(request):
    """Vista para la página de análisis facial asistido por IA."""
    cursos = Curso.objects.all().order_by('nro_grado', 'paralelo')
    return render(request, 'analisis-facial-ia.html', {'cursos': cursos})

@csrf_exempt
@require_POST
def guardar_sesion_facial(request):
    try:
        data = json.loads(request.body)
        curso_id = data.get('curso_id')
        frames = data.get('frames', [])
        resultado = data.get('resultado', {})

        if not curso_id:
            return JsonResponse({'error': 'Curso no especificado'}, status=400)

        try:
            curso = Curso.objects.get(id_curso=curso_id)
        except Curso.DoesNotExist:
            return JsonResponse({'error': 'Curso no existe'}, status=404)

        # Crear el análisis principal
        analisis = AnalisisFacialIa.objects.create(
            id_curso=curso,
            nombres_estudiante='Anónimo',  # Puedes pasar el nombre desde el frontend si lo deseas
            afecto_predominante=resultado.get('afecto_predominante'),
            reactividad_emocional=resultado.get('reactividad'),
            expresion_facial=resultado.get('expresividad'),
            puntaje_riesgo_emocional=0,  # Lo calcularás después con reglas de negocio
            fecha_analisis=timezone.now()
        )

        # Guardar bitácora de emociones
        for frame in frames:
            BitacoraEmociones.objects.create(
                id_analisis=analisis,
                timestamp_frame=timezone.now(),
                emocion_dominante=frame.get('emotion'),
                intensidad=frame.get('intensity', 0),
                confidence=0.0  # La confianza real la da MediaPipe, pero no la tenemos aquí
            )

        return JsonResponse({'success': True, 'id_analisis': analisis.id_analisis})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)