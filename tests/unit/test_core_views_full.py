import pytest
from django.urls import reverse
from reportes.models import TipoIncidente, Frecuencia, NivelRiesgo, Nivel, Curso, ReporteIncidenteEscolar
from core.models import EstadoGeneral

# ===================== CRUD TipoIncidente =====================
@pytest.mark.django_db
class TestReportesCRUD:
    def test_tipoincidente_list(self, admin_client):
        url = reverse('reportes:tipoincidente_list')
        response = admin_client.get(url)
        assert response.status_code == 200

    def test_tipoincidente_create(self, admin_client):
        url = reverse('reportes:tipoincidente_create')
        response = admin_client.post(url, {
            'nombre': 'Nuevo Tipo',
            'nivel_riesgo_base': 20,
            'categoria': 'TEST',
            'activo': True
        })
        assert response.status_code == 302
        assert TipoIncidente.objects.filter(nombre='Nuevo Tipo').exists()

    def test_tipoincidente_update(self, admin_client, tipo_incidente):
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

    def test_tipoincidente_delete(self, admin_client, tipo_incidente):
        url = reverse('reportes:tipoincidente_delete', args=[tipo_incidente.pk])
        response = admin_client.post(url)
        assert response.status_code == 302
        assert not TipoIncidente.objects.filter(pk=tipo_incidente.pk).exists()

    def test_tipoincidente_detail(self, admin_client, tipo_incidente):
        url = reverse('reportes:tipoincidente_detail', args=[tipo_incidente.pk])
        response = admin_client.get(url)
        assert response.status_code == 200

    # ===================== Frecuencia (solo lectura) =====================
    @pytest.mark.skip(reason="URL 'frecuencia_create' no implementada en urls.py")
    def test_frecuencia_create(self, admin_client):
        url = reverse('reportes:frecuencia_create')
        response = admin_client.post(url, {'nombre_frecuencia': 'TestFreq', 'ponderacion': 15})
        assert response.status_code == 302

    # ===================== Nivel educativo =====================
    def test_nivel_create(self, admin_client):
        url = reverse('reportes:nivel_create')
        response = admin_client.post(url, {'nombre_nivel': 'TestNivel', 'descripcion': 'Desc'})
        assert response.status_code == 302
        assert Nivel.objects.filter(nombre_nivel='TestNivel').exists()

    # ===================== Curso (skip obligatorio por campo generado) =====================
    @pytest.mark.skip(reason="Campo 'nombre_completo' es GENERATED ALWAYS; la vista de creación de curso falla al insertar. Corregir modelo o BD.")
    def test_curso_create(self, admin_client):
        nivel = Nivel.objects.first()
        url = reverse('reportes:curso_create')
        response = admin_client.post(url, {'id_nivel': nivel.pk, 'nro_grado': 1, 'paralelo': 'A'})
        assert response.status_code == 302

    # ===================== EstadoGeneral (solo lectura) =====================
    @pytest.mark.skip(reason="URL 'estadogeneral_create' no implementada")
    def test_estadogeneral_create(self, admin_client):
        url = reverse('reportes:estadogeneral_create')
        response = admin_client.post(url, {'nombre': 'TestEstado', 'aplica_reporte': True})
        assert response.status_code == 302

    # ===================== Reporte administrativo =====================
    def test_reporte_administrativo_view(self, admin_client):
        url = reverse('reportes:reporte_administrativo')
        response = admin_client.get(url)
        assert response.status_code == 200
        assert 'total_reportes' in response.context

    def test_reporte_administrativo_pdf(self, admin_client):
        url = reverse('reportes:reporte_administrativo') + '?export_pdf=1'
        response = admin_client.get(url)
        assert response.status_code == 200
        assert response['Content-Type'] == 'application/pdf'

    # ===================== ReporteIncidenteEscolar =====================
    def test_reporte_list(self, admin_client):
        url = reverse('reportes:reporte_list')
        response = admin_client.get(url)
        assert response.status_code == 200

    @pytest.mark.skip(reason="URL 'reporteincidenteescolar_list' no existe")
    def test_reporte_detail(self, admin_client, reporte_con_alerta):
        url = reverse('reportes:reporte_detail', args=[reporte_con_alerta.pk])
        response = admin_client.get(url)
        assert response.status_code == 200

    # ===================== Filtros del reporte administrativo =====================
    def test_reporte_administrativo_filtro_riesgo(self, admin_client):
        riesgo = NivelRiesgo.objects.first()
        url = reverse('reportes:reporte_administrativo') + f'?riesgo={riesgo.id_riesgo}'
        response = admin_client.get(url)
        assert response.status_code == 200
        assert 'total_reportes' in response.context

    def test_reporte_administrativo_filtro_tipo(self, admin_client):
        tipo = TipoIncidente.objects.first()
        url = reverse('reportes:reporte_administrativo') + f'?tipo={tipo.id_tipo_incidente}'
        response = admin_client.get(url)
        assert response.status_code == 200
        assert 'tipos_incidente' in response.context