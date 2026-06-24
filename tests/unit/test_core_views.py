# tests/unit/test_core_views.py
import pytest
from django.test import Client
from django.urls import reverse

@pytest.mark.django_db
def test_index_view():
    client = Client()
    response = client.get(reverse('index'))
    assert response.status_code == 200
    # Cambia "Bienvenido" por una palabra que realmente aparezca, por ejemplo "Sistema"
    assert b'Sistema' in response.content