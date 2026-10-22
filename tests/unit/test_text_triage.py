import pytest
from django.test import Client
from django.urls import reverse

from core.text_triage import classify_review_indicator


@pytest.mark.parametrize(
    ('text', 'expected'),
    [
        ('Quiero suicidarme', 'urgent'),
        ('Me estoy haciendo daño', 'urgent'),
        ('No quiero seguir viviendo', 'urgent'),
        ('Me golpearon varias veces', 'priority'),
        ('Sufro acoso en el curso', 'priority'),
        ('No me golpearon', None),
        ('Me siento preocupado por el examen', None),
    ],
)
def test_classify_review_indicator(text, expected):
    assert classify_review_indicator(text) == expected


@pytest.mark.django_db
def test_chatbot_includes_submitted_anonymous_summary_and_consumes_context():
    client = Client()
    session = client.session
    session['chatbot_contexto'] = {
        'resumenes': [
            'Quiero orientación después de enviar un reporte de Acoso.'
        ],
        'nombre_estudiante': 'No debe aparecer',
        'descripcion': 'No debe aparecer el relato',
    }
    session.save()

    response = client.get(reverse('chatbot'))

    assert response.status_code == 200
    assert b'Quiero orientaci\xc3\xb3n despu\xc3\xa9s de enviar un reporte de Acoso.' in response.content
    assert b'No debe aparecer' not in response.content
    assert b'No debe aparecer el relato' not in response.content
    assert client.session.get('chatbot_contexto') is None
    assert len(client.session['chat_messages']) == 2


@pytest.mark.django_db
def test_chatbot_post_is_saved_and_returns_response():
    client = Client()

    response = client.post(reverse('chatbot'), {'mensaje': 'Necesito ayuda'})

    assert response.status_code == 200
    assert response.json()['mensaje_usuario'] == 'Necesito ayuda'
    assert response.json()['contador'] == 2
    assert len(client.session['chat_messages']) == 2


def test_chatbot_responds_to_explicit_urgent_indicator():
    from core.views import responder_como_bot

    response = responder_como_bot('No quiero seguir viviendo', {})

    assert 'apoyo inmediato' in response
    assert 'servicios de emergencia' in response


def test_chatbot_does_not_claim_confidentiality():
    from core.views import responder_como_bot

    response = responder_como_bot('Necesito ayuda', {})

    assert 'confidencial' not in response
    assert 'no reemplaza' in response
