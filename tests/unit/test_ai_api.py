import json

import pytest
from django.test import Client
from django.urls import reverse


def test_sentiment_api_returns_model_result(monkeypatch):
    from core import nlp_utils

    class FakePipeline:
        def __call__(self, text, **kwargs):
            assert text == 'Me siento muy bien'
            assert kwargs == {'truncation': True, 'max_length': 512}
            return [{'label': '5 stars', 'score': 0.97}]

    monkeypatch.setattr(nlp_utils, '_get_sentiment_pipeline', lambda: FakePipeline())
    response = Client().post(
        reverse('api_analizar_sentimiento'),
        data=json.dumps({'texto': 'Me siento muy bien'}),
        content_type='application/json',
    )

    assert response.status_code == 200
    assert response.json() == {'label': 'POSITIVE', 'score': 0.97, 'stars': 5}


@pytest.mark.parametrize(
    ('body', 'expected_error'),
    [
        ('{', 'JSON válido'),
        (b'\xff', 'JSON válido'),
        ('[]', 'objeto JSON'),
        ('{"texto": 10}', 'cadena'),
    ],
)
def test_sentiment_api_rejects_invalid_body(body, expected_error):
    response = Client().post(
        reverse('api_analizar_sentimiento'),
        data=body,
        content_type='application/json',
    )

    assert response.status_code == 400
    assert expected_error in response.json()['error']


def test_sentiment_api_rejects_non_post_requests():
    response = Client().get(reverse('api_analizar_sentimiento'))

    assert response.status_code == 405


def test_sentiment_api_does_not_load_model_for_short_text(monkeypatch):
    from core import nlp_utils

    def unexpected_model_load():
        pytest.fail('No se debe cargar el modelo para textos cortos.')

    monkeypatch.setattr(nlp_utils, '_get_sentiment_pipeline', unexpected_model_load)
    response = Client().post(
        reverse('api_analizar_sentimiento'),
        data=json.dumps({'texto': '  '}),
        content_type='application/json',
    )

    assert response.status_code == 200
    assert response.json() == {'label': 'NEUTRAL', 'score': 0.5, 'stars': 3}


@pytest.mark.django_db
def test_facial_analysis_page_renders_observational_results(curso):
    response = Client().get(reverse('analisis_facial:analisis_facial'))

    assert response.status_code == 200
    assert b'Fotogramas con rostro' in response.content
    assert b'No se genera un diagn\xc3\xb3stico ni una alerta autom\xc3\xa1tica' in response.content


@pytest.mark.django_db
def test_facial_analysis_api_saves_analysis_and_frames(curso):
    from analisis_facial.models import AnalisisFacialIa, BitacoraEmociones

    client = Client()
    response = client.post(
        reverse('analisis_facial:guardar_sesion_facial'),
        data=json.dumps({
            'curso_id': curso.pk,
            'frames': [
                {'emotion': None, 'intensity': None},
                {'emotion': None, 'intensity': None},
            ],
            'resultado': {
                'afecto_predominante': None,
                'reactividad': None,
                'expresividad': None,
                'nivel_riesgo': None,
                'metadatos': {
                    'fotogramas_procesados': 3,
                    'fotogramas_con_rostro': 2,
                    'duracion_segundos': 5,
                },
            },
        }),
        content_type='application/json',
    )

    assert response.status_code == 200
    assert response.json()['success'] is True
    analisis = AnalisisFacialIa.objects.get(pk=response.json()['id_analisis'])
    assert analisis.afecto_predominante is None
    assert analisis.puntaje_riesgo_emocional is None
    assert analisis.nivel_riesgo_detectado_id is None
    assert analisis.frames_analizados == 3
    assert analisis.duracion_segundos == 5
    assert analisis.metadata['revision_humana_requerida'] is True
    assert BitacoraEmociones.objects.filter(id_analisis=analisis).count() == 2
    assert BitacoraEmociones.objects.filter(
        id_analisis=analisis,
        emocion_dominante__isnull=True,
        intensidad__isnull=True,
    ).count() == 2
    assert BitacoraEmociones.objects.filter(id_analisis=analisis, confidence__isnull=True).count() == 2
    assert response.json()['observaciones']['fotogramas_con_rostro'] == 2
    assert 'diagnóstico' in response.json()['mensaje']
    resumen_chat = client.session['chatbot_contexto']['resumenes'][-1]
    assert 'no determina emociones ni nivel de riesgo' in resumen_chat
    assert 'curso' not in resumen_chat


@pytest.mark.django_db
def test_facial_analysis_api_rejects_invalid_data(curso):
    response = Client().post(
        reverse('analisis_facial:guardar_sesion_facial'),
        data=json.dumps({
            'curso_id': curso.pk,
            'frames': [{'emotion': 'Tristeza', 'intensity': None}],
            'resultado': {
                'metadatos': {
                    'fotogramas_procesados': 1,
                    'fotogramas_con_rostro': 1,
                    'duracion_segundos': 1,
                },
            },
        }),
        content_type='application/json',
    )

    assert response.status_code == 400
    assert 'emocionales' in response.json()['error']


@pytest.mark.django_db
def test_facial_analysis_api_rolls_back_partial_saves(curso, monkeypatch):
    from django.db import DatabaseError
    from analisis_facial.models import AnalisisFacialIa, BitacoraEmociones

    def fail_to_save_frames(*args, **kwargs):
        raise DatabaseError('forced test failure')

    monkeypatch.setattr(BitacoraEmociones.objects, 'bulk_create', fail_to_save_frames)
    response = Client().post(
        reverse('analisis_facial:guardar_sesion_facial'),
        data=json.dumps({
            'curso_id': curso.pk,
            'frames': [{'emotion': None, 'intensity': None}],
            'resultado': {
                'metadatos': {
                    'fotogramas_procesados': 1,
                    'fotogramas_con_rostro': 1,
                    'duracion_segundos': 1,
                },
            },
        }),
        content_type='application/json',
    )

    assert response.status_code == 500
    assert AnalisisFacialIa.objects.filter(
        id_curso=curso,
        metadata__tipo_resultado='observacion_landmarks_sin_inferencia',
    ).count() == 0
