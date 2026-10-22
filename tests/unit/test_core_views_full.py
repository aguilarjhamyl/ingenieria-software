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

    # ===================== Frecuencia =====================
    def test_frecuencia_create(self, admin_client):
        url = reverse('reportes:frecuencia_create')
        response = admin_client.post(url, {'nombre_frecuencia': 'TestFreq', 'ponderacion': 15})
        assert response.status_code == 302

    # ===================== Nivel educativo =====================
    def test_nivel_toggle_active(self, admin_client):
        nivel = Nivel.objects.filter(activo=True).order_by('id_nivel').first()
        response = admin_client.post(reverse('reportes:nivel_toggle', args=[nivel.pk]))
        assert response.status_code == 302
        nivel.refresh_from_db()
        assert nivel.activo is False

    # ===================== Curso =====================
    def test_curso_create(self, admin_client):
        nivel = Nivel.objects.order_by('id_nivel').first()
        existentes = set(Curso.objects.values_list('nro_grado', 'paralelo', 'id_nivel'))
        grado, paralelo = next(
            (grado, paralelo)
            for grado in range(1, 7)
            for paralelo in ('A', 'B', 'C', 'D')
            if (grado, paralelo, nivel.pk) not in existentes
        )
        url = reverse('reportes:curso_create')
        response = admin_client.post(url, {
            'id_nivel': nivel.pk,
            'nro_grado': grado,
            'paralelo': paralelo,
        })
        assert response.status_code == 302, response.content.decode()
        assert Curso.objects.get(
            id_nivel=nivel,
            nro_grado=grado,
            paralelo=paralelo,
        ).nombre_completo

    # ===================== EstadoGeneral =====================
    @pytest.mark.django_db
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