import pytest
from django.test import Client
from django.urls import reverse

@pytest.mark.django_db
def test_login_view_sql_injection_branch():
    client = Client()
    # Enviar payload malicioso, esperar que no explote y devuelva 200
    response = client.post(reverse('login'), {
        'correo': "' OR '1'='1",
        'password': 'anything'
    })
    assert response.status_code == 200
    # Verificar que el mensaje de error esté presente
    assert b'Correo o contrase' in response.content