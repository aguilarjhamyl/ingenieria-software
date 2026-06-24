import pytest
from django.test import Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
def test_login_endpoint_redirects():
    client = Client()
    # Asegurar que existe un usuario admin en la base de pruebas (viene de la plantilla)
    # Obtener el usuario admin real (correo 'admin@email.com')
    admin_user = User.objects.get(correo='admin@email.com')
    
    # Obtener página de login para extraer CSRF token
    login_page = client.get(reverse('login'))
    csrf_token = login_page.cookies.get('csrftoken', '').value if login_page.cookies.get('csrftoken') else ''
    
    response = client.post(reverse('login'), {
        'correo': 'admin@email.com',
        'password': '123456'  # La contraseña real del admin en la plantilla
    }, HTTP_X_CSRFTOKEN=csrf_token)
    
    # Debe redirigir al dashboard (302)
    assert response.status_code == 302
    assert response.url == reverse('dashboard')

@pytest.mark.django_db
def test_protected_page_requires_login():
    client = Client()
    response = client.get(reverse('dashboard'))
    assert response.status_code == 302
    assert response.url.startswith('/login/')