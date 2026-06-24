import pytest
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, ReporteIncidenteEscolar
from alertas.models import AlertaRiesgo

@pytest.mark.django_db
def test_trigger_calculo_riesgo_alto_crea_alerta():
    nivel = Nivel.objects.get(nombre_nivel='Primaria')
    curso, _ = Curso.objects.get_or_create(id_nivel=nivel, nro_grado=1, paralelo='A')
    tipo = TipoIncidente.objects.get(nombre='Acoso fisico o violencia')  # base=75
    frecuencia = Frecuencia.objects.get(nombre_frecuencia='Segunda vez o mas')  # pond=25 -> total=100 (crítico)
    reporte = ReporteIncidenteEscolar.objects.create(
        nombres_estudiante='Maria',
        id_curso=curso,
        id_tipo_incidente=tipo,
        id_frecuencia=frecuencia,
    )
    reporte.refresh_from_db()
    assert reporte.puntaje_riesgo_calculado == 100
    assert reporte.nivel_riesgo_fk.nro_riesgo == 5   # Crítico
    alertas = AlertaRiesgo.objects.filter(id_reporte=reporte)
    assert alertas.exists()
    assert alertas.first().prioridad == 5