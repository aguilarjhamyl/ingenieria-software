import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, ReporteIncidenteEscolar

@pytest.mark.django_db
def test_full_report_creation_flow():
    client = Client()
    nivel = Nivel.objects.get(nombre_nivel='Primaria')
    curso, _ = Curso.objects.get_or_create(id_nivel=nivel, nro_grado=1, paralelo='A')
    tipo = TipoIncidente.objects.get(nombre='Bullying')
    frecuencia = Frecuencia.objects.get(nombre_frecuencia='Primera vez')

    # Paso 1: llenar sesión con datos del reporte
    session = client.session
    session['reporte_paso1'] = {
        'nombre_estudiante': 'Luis',
        'curso': curso.id_curso,
        'tipo_incidente': tipo.id_tipo_incidente,
        'frecuencia': frecuencia.nombre_frecuencia,
        'lugar': 'Patio',
        'fecha_hora': timezone.make_aware(
            __import__('datetime').datetime(2025, 1, 1, 10, 0)
        ).isoformat(timespec='minutes'),
        'titulo': 'Incidente de prueba',
        'descripcion': 'Descripción previa'
    }
    session.save()

    # Paso 2: enviar detalle completo
    response = client.post(reverse('guardar_reporte_completo'), {
        'razon': 'Razón principal',
        'descripcion_detalle': 'Esta es una descripción detallada con más de veinte caracteres.',
        'confirmacion': 'on',
    })
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert ReporteIncidenteEscolar.objects.filter(nombres_estudiante='Luis').exists()