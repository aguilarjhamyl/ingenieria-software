import pytest
from django.urls import reverse
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, ReporteIncidenteEscolar
from alertas.models import AlertaRiesgo

# Fixtures necesarias
@pytest.fixture
def reporte_con_alerta(django_db_setup):
    nivel = Nivel.objects.get(nombre_nivel='Primaria')
    # Usar get_or_create en lugar de create
    curso, _ = Curso.objects.get_or_create(id_nivel=nivel, nro_grado=1, paralelo='A')
    tipo = TipoIncidente.objects.get(nombre='Amenaza')
    frecuencia = Frecuencia.objects.get(nombre_frecuencia='Primera vez')
    reporte = ReporteIncidenteEscolar.objects.create(
        nombres_estudiante='Test Alerta',
        id_curso=curso,
        id_tipo_incidente=tipo,
        id_frecuencia=frecuencia,
    )
    reporte.refresh_from_db()
    return reporte

@pytest.fixture
def alerta_activa(reporte_con_alerta):
    alerta = AlertaRiesgo.objects.get(id_reporte=reporte_con_alerta)
    alerta.leida = False
    alerta.save()
    return alerta

# ===================== PRUEBAS CORREGIDAS =====================
@pytest.mark.django_db
def test_lista_alertas(admin_client, reporte_con_alerta):
    url = reverse('alertas:lista_alertas')
    response = admin_client.get(url)
    assert response.status_code == 200
    assert 'alertas' in response.context

@pytest.mark.django_db
def test_marcar_alerta_leida(admin_client, alerta_activa):
    url = reverse('alertas:marcar_leida', args=[alerta_activa.id_alerta])
    response = admin_client.post(url)
    assert response.status_code == 302
    alerta_activa.refresh_from_db()
    assert alerta_activa.leida is True

@pytest.mark.django_db
def test_alertas_no_leidas(admin_client, alerta_activa):
    url = reverse('alertas:alertas_no_leidas')
    response = admin_client.get(url)
    assert response.status_code == 200
    assert 'alertas' in response.context

@pytest.mark.django_db
def test_historial_alertas(admin_client, alerta_activa):
    url = reverse('alertas:historial_alertas')
    response = admin_client.get(url)
    assert response.status_code == 200
    assert 'alertas' in response.context

@pytest.mark.django_db
def test_cambiar_estado_caso_invalido(admin_client, reporte_con_alerta):
    url = reverse('alertas:cambiar_estado_caso', args=[reporte_con_alerta.pk])
    response = admin_client.post(url, {'estado': 9999})
    # La vista redirige a lista de alertas (302) cuando el estado no existe
    assert response.status_code == 302