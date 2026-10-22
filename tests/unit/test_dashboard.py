# tests/unit/test_dashboard.py
import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_dashboard_view(admin_client):
    url = reverse('dashboard')
    response = admin_client.get(url)
    assert response.status_code == 200


@pytest.mark.django_db
def test_dashboard_uses_vue_for_live_report_search(admin_client):
    response = admin_client.get(reverse('dashboard'))

    assert response.status_code == 200
    assert b'dashboard-recent-reports' in response.content
    assert b'dashboard-reports-app' in response.content
    assert b'vue@3.5.13' in response.content


@pytest.mark.django_db
@pytest.mark.parametrize(
    'route_name',
    ['dashboard_reportes', 'dashboard_reportes_riesgo'],
)
def test_staff_insights_pages_are_reachable(
    route_name, admin_client, director_client, psicologo_client
):
    for client in (admin_client, director_client, psicologo_client):
        response = client.get(reverse(route_name))
        assert response.status_code == 200
        assert b'insights-app' in response.content


@pytest.mark.django_db
def test_case_pages_remain_limited_to_director_and_admin(
    admin_client, director_client, psicologo_client
):
    for route_name in ('dashboard_casos_activos', 'dashboard_historial_seguimientos'):
        assert admin_client.get(reverse(route_name)).status_code == 200
        assert director_client.get(reverse(route_name)).status_code == 200
        assert psicologo_client.get(reverse(route_name)).status_code == 403


@pytest.mark.django_db
def test_facial_history_page_is_only_for_psychologist_and_admin(
    admin_client, psicologo_client, director_client
):
    url = reverse('dashboard_historial_analisis')

    assert admin_client.get(url).status_code == 200
    assert psicologo_client.get(url).status_code == 200
    assert director_client.get(url).status_code == 403

@pytest.mark.django_db
@pytest.mark.skip(reason="URL 'dashboard_stats' no implementada")
def test_dashboard_stats_api(admin_client):
    url = reverse('dashboard_stats')
    response = admin_client.get(url)
    assert response.status_code == 200