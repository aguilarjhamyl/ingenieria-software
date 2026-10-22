import pytest
import csv
import importlib
import io
from django.db import connection
from django.urls import reverse
from reportes.models import TipoIncidente, Frecuencia, NivelRiesgo, Nivel, Curso
from reportes.models import ReporteIncidenteEscolar
from core.models import EstadoGeneral

# Nota: las fixtures tipo_incidente, frecuencia, nivel_riesgo, curso
# deben estar definidas en conftest.py. Si no, se crean en cada prueba.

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

    def test_tipoincidente_update(self, admin_client):
        tipo = TipoIncidente.objects.create(nombre='ParaActualizar', nivel_riesgo_base=10)
        url = reverse('reportes:tipoincidente_update', args=[tipo.pk])
        response = admin_client.post(url, {
            'nombre': 'Actualizado',
            'nivel_riesgo_base': 30,
            'categoria': 'TEST2',
            'activo': True
        })
        assert response.status_code == 302
        tipo.refresh_from_db()
        assert tipo.nombre == 'Actualizado'

    def test_tipoincidente_delete(self, admin_client):
        tipo = TipoIncidente.objects.create(nombre='ParaBorrar', nivel_riesgo_base=10)
        url = reverse('reportes:tipoincidente_delete', args=[tipo.pk])
        response = admin_client.post(url)
        assert response.status_code == 302
        assert not TipoIncidente.objects.filter(pk=tipo.pk).exists()

    def test_tipoincidente_detail(self, admin_client):
        tipo = TipoIncidente.objects.create(nombre='ParaDetalle', nivel_riesgo_base=10)
        url = reverse('reportes:tipoincidente_detail', args=[tipo.pk])
        response = admin_client.get(url)
        assert response.status_code == 200

    # Frecuencia
    def test_frecuencia_create(self, admin_client):
        url = reverse('reportes:frecuencia_create')
        response = admin_client.post(url, {
            'nombre_frecuencia': 'TestFreq',
            'ponderacion': 15,
            'descripcion': 'Desc'
        })
        assert response.status_code == 302
        assert Frecuencia.objects.filter(nombre_frecuencia='TestFreq').exists()

    def test_tipo_incidente_can_be_deactivated(self, admin_client, tipo_incidente):
        response = admin_client.post(
            reverse('reportes:tipoincidente_toggle', args=[tipo_incidente.pk])
        )

        assert response.status_code == 302
        tipo_incidente.refresh_from_db()
        assert tipo_incidente.activo is False

    def test_frecuencia_can_be_deactivated(self, admin_client, frecuencia):
        response = admin_client.post(
            reverse('reportes:frecuencia_toggle', args=[frecuencia.pk])
        )

        assert response.status_code == 302
        frecuencia.refresh_from_db()
        assert frecuencia.activo is False

    @pytest.mark.parametrize(
        'url_name',
        [
            'reportes:tipoincidente_list',
            'reportes:frecuencia_list',
            'reportes:nivel_list',
        ],
    )
    def test_toggle_catalog_lists_hide_crud_actions(self, admin_client, url_name):
        response = admin_client.get(reverse(url_name))

        assert response.status_code == 200
        assert b'button-toggle' in response.content
        assert b'class="button button-ver"' not in response.content
        assert b'class="button button-editar"' not in response.content
        assert b'class="button button-eliminar"' not in response.content

    def test_risk_level_can_be_deactivated_without_deactivating_last(self, admin_client):
        nivel_riesgo = NivelRiesgo.objects.order_by('nro_riesgo').first()
        response = admin_client.post(
            reverse('reportes:nivelriesgo_toggle', args=[nivel_riesgo.pk])
        )

        assert response.status_code == 302
        nivel_riesgo.refresh_from_db()
        assert nivel_riesgo.activo is False

    # Nivel
    def test_nivel_list_only_has_toggle_action(self, admin_client):
        response = admin_client.get(reverse('reportes:nivel_list'))
        assert response.status_code == 200
        assert b'Activar' in response.content or b'Desactivar' in response.content
        assert b'fa-edit' not in response.content
        assert b'fa-trash' not in response.content

    def test_nivelriesgo_list_renders_vue_catalog_without_template_errors(self, admin_client):
        response = admin_client.get(reverse('reportes:nivelriesgo_list'))
        nivel_riesgo = NivelRiesgo.objects.first()

        assert response.status_code == 200
        assert nivel_riesgo is not None
        assert b'risk-levels-app' in response.content
        assert b'risk-level-data' in response.content
        assert bytes(nivel_riesgo.nombre_riesgo, 'utf-8') in response.content
        assert b'{% url' not in response.content

    def test_educational_level_can_be_deactivated(self, admin_client):
        nivel = Nivel.objects.order_by('id_nivel').first()
        response = admin_client.post(
            reverse('reportes:nivel_toggle', args=[nivel.pk])
        )

        assert response.status_code == 302
        nivel.refresh_from_db()
        assert nivel.activo is False

    def test_risk_calculation_ignores_inactive_bands(self, curso, tipo_incidente, frecuencia):
        migration = importlib.import_module('reportes.migrations.0005_active_risk_calculation')
        all_levels = list(NivelRiesgo.objects.order_by('nro_riesgo'))
        assert len(all_levels) >= 2
        target, fallback = all_levels[:2]

        NivelRiesgo.objects.update(activo=False, puntaje_minimo=90, puntaje_maximo=100)
        tipo_incidente.nivel_riesgo_base = 20
        tipo_incidente.save(update_fields=['nivel_riesgo_base'])
        frecuencia.ponderacion = 5
        frecuencia.save(update_fields=['ponderacion'])
        score = tipo_incidente.nivel_riesgo_base + frecuencia.ponderacion
        NivelRiesgo.objects.filter(pk=target.pk).update(
            puntaje_minimo=score,
            puntaje_maximo=score,
        )
        NivelRiesgo.objects.filter(pk=fallback.pk).update(
            activo=True,
            puntaje_minimo=score + 1,
            puntaje_maximo=score + 2,
            requiere_accion_inmediata=False,
        )

        with connection.cursor() as cursor:
            cursor.execute(migration.FORWARD_SQL)

        reporte = ReporteIncidenteEscolar.objects.create(
            nombres_estudiante='Nivel activo',
            id_curso=curso,
            id_tipo_incidente=tipo_incidente,
            id_frecuencia=frecuencia,
        )
        reporte.refresh_from_db()

        assert reporte.nivel_riesgo_fk_id == fallback.pk
        assert NivelRiesgo.objects.get(pk=reporte.nivel_riesgo_fk_id).activo is True

    # Curso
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
            'paralelo': paralelo
        })
        assert response.status_code == 302, response.content.decode()
        assert Curso.objects.get(
            id_nivel=nivel,
            nro_grado=grado,
            paralelo=paralelo,
        ).nombre_completo

    def test_curso_can_be_deactivated_and_list_hides_crud_actions(self, admin_client, curso):
        response = admin_client.get(reverse('reportes:curso_list'))
        assert response.status_code == 200
        assert b'button-toggle' in response.content
        assert b'class="button button-ver"' not in response.content
        assert b'class="button button-editar"' not in response.content
        assert b'class="button button-eliminar"' not in response.content

        response = admin_client.post(
            reverse('reportes:curso_toggle', args=[curso.pk])
        )
        assert response.status_code == 302
        curso.refresh_from_db()
        assert curso.activo is False

    def test_estado_general_can_be_deactivated_and_list_hides_crud_actions(self, admin_client):
        estado = EstadoGeneral.objects.create(nombre='Estado temporal para toggle')

        response = admin_client.get(reverse('reportes:estadogeneral_list'))
        assert response.status_code == 200
        assert b'button-toggle' in response.content
        assert b'class="button button-ver"' not in response.content
        assert b'class="button button-editar"' not in response.content
        assert b'class="button button-eliminar"' not in response.content

        response = admin_client.post(
            reverse('reportes:estadogeneral_toggle', args=[estado.pk])
        )
        assert response.status_code == 302
        estado.refresh_from_db()
        assert estado.activo is False

    # EstadoGeneral (en core)
    def test_estadogeneral_create(self, admin_client):
        url = reverse('reportes:estadogeneral_create')
        response = admin_client.post(url, {
            'nombre': 'TestEstado',
            'descripcion': 'Desc',
            'aplica_reporte': True,
            'color': '#FFFFFF'
        })
        assert response.status_code == 302
        assert EstadoGeneral.objects.filter(nombre='TestEstado').exists()

    # Reporte administrativo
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
        assert response['Content-Disposition'].startswith('attachment;')

    def test_reporte_administrativo_csv(self, admin_client, reporte_con_alerta):
        url = reverse('reportes:reporte_administrativo') + '?export_csv=1'
        response = admin_client.get(url)
        content = response.content.decode('utf-8-sig')
        assert response.status_code == 200
        assert response['Content-Type'].startswith('text/csv')
        assert response['Content-Disposition'].startswith('attachment;')
        assert 'Estudiante' in content
        assert 'Test Alerta' in content

    def test_reporte_administrativo_csv_respects_filters(
        self, admin_client, reporte_con_alerta, curso, frecuencia
    ):
        otro_tipo = TipoIncidente.objects.create(
            nombre='Tipo fuera del filtro',
            nivel_riesgo_base=10,
        )
        ReporteIncidenteEscolar.objects.create(
            nombres_estudiante='No debe exportarse',
            id_curso=curso,
            id_tipo_incidente=otro_tipo,
            id_frecuencia=frecuencia,
        )
        url = (
            reverse('reportes:reporte_administrativo')
            + f'?export_csv=1&tipo={reporte_con_alerta.id_tipo_incidente_id}'
        )

        response = admin_client.get(url)
        rows = list(csv.reader(io.StringIO(response.content.decode('utf-8-sig'))))

        assert response.status_code == 200
        assert len(rows) == 2
        assert 'Test Alerta' in rows[1]
        assert 'No debe exportarse' not in rows[1]

    def test_reporte_administrativo_csv_escapes_formula_cells(
        self, admin_client, reporte_con_alerta
    ):
        tipo = TipoIncidente.objects.create(
            nombre='Tipo CSV fórmula',
            nivel_riesgo_base=10,
        )
        reporte_con_alerta.id_tipo_incidente = tipo
        reporte_con_alerta.nombres_estudiante = '=HYPERLINK("https://example.com")'
        reporte_con_alerta.save(update_fields=['id_tipo_incidente', 'nombres_estudiante'])

        response = admin_client.get(
            reverse('reportes:reporte_administrativo')
            + f'?export_csv=1&tipo={tipo.pk}'
        )
        rows = list(csv.reader(io.StringIO(response.content.decode('utf-8-sig'))))

        assert response.status_code == 200
        assert rows[1][1] == "'" + '=HYPERLINK("https://example.com")'

    # ReporteIncidenteEscolar list/detail
    def test_reporte_list(self, admin_client):
        url = reverse('reportes:reporte_list')
        response = admin_client.get(url)
        assert response.status_code == 200

    def test_reporte_detail(self, admin_client, reporte_con_alerta):
        # Crear un reporte mínimo
        from reportes.models import ReporteIncidenteEscolar
        nivel = Nivel.objects.get(nombre_nivel='Primaria')
        curso = Curso.objects.first()
        tipo = TipoIncidente.objects.first()
        freq = Frecuencia.objects.first()
        reporte = ReporteIncidenteEscolar.objects.create(
            nombres_estudiante='Test',
            id_curso=curso,
            id_tipo_incidente=tipo,
            id_frecuencia=freq
        )
        url = reverse('reportes:reporte_detail', args=[reporte.pk])
        response = admin_client.get(url)
        assert response.status_code == 200

    @pytest.mark.parametrize('client_fixture', ['director_client', 'psicologo_client'])
    def test_reporte_detail_is_readable_but_edit_remains_admin_only(
        self, request, client_fixture, reporte_con_alerta
    ):
        client = request.getfixturevalue(client_fixture)
        detail_url = reverse('reportes:reporte_detail', args=[reporte_con_alerta.pk])
        edit_url = reverse('reportes:reporte_update', args=[reporte_con_alerta.pk])

        assert client.get(detail_url).status_code == 200
        assert client.get(edit_url).status_code == 403