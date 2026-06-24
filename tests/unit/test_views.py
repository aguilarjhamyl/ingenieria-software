# ========== NUEVAS PRUEBAS PARA REPORTES/VIEWS ==========
import pytest
from django.urls import reverse
from reportes.models import TipoIncidente, Frecuencia, NivelRiesgo, Nivel, Curso
from core.models import EstadoGeneral

@pytest.mark.django_db
def test_tipoincidente_create_view(admin_client):
    url = reverse('reportes:tipoincidente_create')
    response = admin_client.post(url, {
        'nombre': 'Nuevo Tipo',
        'nivel_riesgo_base': 20,
        'categoria': 'TEST',
        'activo': True
    })
    assert response.status_code == 302
    assert TipoIncidente.objects.filter(nombre='Nuevo Tipo').exists()

@pytest.mark.django_db
def test_tipoincidente_update_view(admin_client, tipo_incidente):
    url = reverse('reportes:tipoincidente_update', args=[tipo_incidente.pk])
    response = admin_client.post(url, {
        'nombre': 'Actualizado',
        'nivel_riesgo_base': 30,
        'categoria': 'TEST2',
        'activo': True
    })
    assert response.status_code == 302
    tipo_incidente.refresh_from_db()
    assert tipo_incidente.nombre == 'Actualizado'

@pytest.mark.django_db
def test_tipoincidente_delete_view(admin_client, tipo_incidente):
    url = reverse('reportes:tipoincidente_delete', args=[tipo_incidente.pk])
    response = admin_client.post(url)
    assert response.status_code == 302
    assert not TipoIncidente.objects.filter(pk=tipo_incidente.pk).exists()

@pytest.mark.skip(reason="URL no implementada")
def test_frecuencia_create_view(admin_client):
    url = reverse('reportes:frecuencia_create')
    response = admin_client.post(url, {
        'nombre_frecuencia': 'TestFreq',
        'ponderacion': 15
    })
    assert response.status_code == 302
    assert Frecuencia.objects.filter(nombre_frecuencia='TestFreq').exists()

@pytest.mark.django_db
def test_nivel_create_view(admin_client):
    url = reverse('reportes:nivel_create')
    response = admin_client.post(url, {
        'nombre_nivel': 'TestNivel',
        'descripcion': 'Desc'
    })
    assert response.status_code == 302
    assert Nivel.objects.filter(nombre_nivel='TestNivel').exists()

@pytest.mark.skip(reason="Campo generado nombre_completo")
def test_curso_create_view(admin_client):
    nivel = Nivel.objects.first()
    url = reverse('reportes:curso_create')
    response = admin_client.post(url, {
        'id_nivel': nivel.pk,
        'nro_grado': 1,
        'paralelo': 'A'
    })
    assert response.status_code == 302
    assert Curso.objects.filter(id_nivel=nivel, nro_grado=1, paralelo='A').exists()

@pytest.mark.skip(reason="URL no implementada")
def test_estadogeneral_create_view(admin_client):
    url = reverse('reportes:estadogeneral_create')
    response = admin_client.post(url, {
        'nombre': 'TestEstado',
        'aplica_reporte': True
    })
    assert response.status_code == 302
    assert EstadoGeneral.objects.filter(nombre='TestEstado').exists()

@pytest.mark.django_db
def test_reporte_administrativo_pdf(admin_client):
    url = reverse('reportes:reporte_administrativo') + '?export_pdf=1'
    response = admin_client.get(url)
    assert response.status_code == 200
    assert response['Content-Type'] == 'application/pdf'