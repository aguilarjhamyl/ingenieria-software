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
    alerta = AlertaRiesgo.objects.filter(id_reporte=reporte_con_alerta).first()
    assert alerta is not None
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
def test_marcar_alerta_leida(admin_client, admin_user, reporte_con_alerta):
    from reportes.models import NivelRiesgo

    riesgo = NivelRiesgo.objects.first()
    alerta = AlertaRiesgo.objects.create(
        id_reporte=reporte_con_alerta,
        id_usuario_destino=admin_user,
        nivel_riesgo=riesgo.pk,
        mensaje_alerta='Aviso de prueba',
        prioridad=4,
    )
    url = reverse('alertas:marcar_leida', args=[alerta.id_alerta])
    response = admin_client.post(url)
    assert response.status_code == 302
    alerta.refresh_from_db()
    assert alerta.leida is True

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


@pytest.mark.django_db
def test_notifications_count_is_not_limited_to_displayed_items(
    admin_client, admin_user, reporte_con_alerta
):
    from reportes.models import NivelRiesgo

    riesgo = NivelRiesgo.objects.first()
    assert riesgo is not None
    for _ in range(35):
        AlertaRiesgo.objects.create(
            id_reporte=reporte_con_alerta,
            id_usuario_destino=admin_user,
            nivel_riesgo=riesgo.pk,
            mensaje_alerta='Aviso de prueba',
            prioridad=4,
        )

    response = admin_client.get(reverse('api_notificaciones'))

    assert response.status_code == 200
    assert response.json()['count'] >= 35
    assert len(response.json()['notificaciones']) == 30


@pytest.mark.django_db
def test_user_cannot_mark_another_users_alerts_read(
    psicologo_client, director_user, reporte_con_alerta
):
    from reportes.models import NivelRiesgo

    riesgo = NivelRiesgo.objects.first()
    alerta = AlertaRiesgo.objects.create(
        id_reporte=reporte_con_alerta,
        id_usuario_destino=director_user,
        nivel_riesgo=riesgo.pk,
        mensaje_alerta='Aviso de prueba',
        prioridad=4,
    )

    response = psicologo_client.post(reverse('marcar_leidas'))

    assert response.status_code == 200
    assert response.json()['actualizadas'] == 0
    alerta.refresh_from_db()
    assert alerta.leida is False