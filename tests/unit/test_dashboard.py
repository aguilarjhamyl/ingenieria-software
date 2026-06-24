# tests/unit/test_dashboard.py
import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_dashboard_view(admin_client):
    url = reverse('dashboard')
    response = admin_client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db
@pytest.mark.skip(reason="URL 'dashboard_stats' no implementada")
def test_dashboard_stats_api(admin_client):
    url = reverse('dashboard_stats')
    response = admin_client.get(url)
    assert response.status_code == 200