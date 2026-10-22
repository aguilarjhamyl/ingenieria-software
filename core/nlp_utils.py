from threading import Lock

_sentiment_pipeline = None
_pipeline_lock = Lock()


def _get_sentiment_pipeline():
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        with _pipeline_lock:
            if _sentiment_pipeline is None:
                from transformers import pipeline

                _sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model="nlptown/bert-base-multilingual-uncased-sentiment",
                    device=-1,
                )
    return _sentiment_pipeline


def analizar_sentimiento(texto):
    """
    Retorna un diccionario con:
    - label: 'POSITIVE', 'NEGATIVE', 'NEUTRAL' (según modelo)
    - score: confianza (0-1)
    - puntaje_estrellas: si usas el modelo de estrellas
    """
    if not isinstance(texto, str):
        raise TypeError("El texto debe ser una cadena.")

    texto = texto.strip()
    if len(texto) < 3:
        return {'label': 'NEUTRAL', 'score': 0.5, 'stars': 3}
    
    resultado = _get_sentiment_pipeline()(texto, truncation=True, max_length=512)[0]
    # El modelo devuelve etiquetas como '1 star', '2 stars', etc.
    label = str(resultado['label'])
    score = float(resultado['score'])
    
    # Convertir a categoría simple
    try:
        stars = int(label.split()[0])
    except (ValueError, IndexError):
        stars = 3

    if stars in (1, 2):
        categoria = 'NEGATIVE'
    elif stars in (4, 5):
        categoria = 'POSITIVE'
    else:
        categoria = 'NEUTRAL'
    
    return {
        'label': categoria,
        'score': score,
        'stars': stars
    }