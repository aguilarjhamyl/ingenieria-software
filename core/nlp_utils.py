from transformers import pipeline

sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="nlptown/bert-base-multilingual-uncased-sentiment",
    device=-1  # -1 para CPU, 0 para GPU si tienes
)

def analizar_sentimiento(texto):
    """
    Retorna un diccionario con:
    - label: 'POSITIVE', 'NEGATIVE', 'NEUTRAL' (según modelo)
    - score: confianza (0-1)
    - puntaje_estrellas: si usas el modelo de estrellas
    """
    if not texto or len(texto.strip()) < 3:
        return {'label': 'NEUTRAL', 'score': 0.5, 'stars': 3}
    
    resultado = sentiment_pipeline(texto[:512])[0]  # limitar a 512 tokens
    # El modelo devuelve etiquetas como '1 star', '2 stars', etc.
    label = resultado['label']
    score = resultado['score']
    
    # Convertir a categoría simple
    if '1' in label or '2' in label:
        categoria = 'NEGATIVE'
    elif '4' in label or '5' in label:
        categoria = 'POSITIVE'
    else:
        categoria = 'NEUTRAL'
    
    return {
        'label': categoria,
        'score': score,
        'stars': int(label.split()[0]) if label[0].isdigit() else 3
    }