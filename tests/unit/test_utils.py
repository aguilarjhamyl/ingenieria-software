import pytest
from core.utils import detect_sql_injection, censor_offensive_words, sanitize_text_input, contains_sql_injection

@pytest.mark.unit
def test_sql_injection_detection():
    # Verifica que detecte el patrón clásico de inyección
    assert detect_sql_injection("' OR '1'='1") is True
    assert detect_sql_injection("1; DROP TABLE users;") is True
    assert detect_sql_injection("Hola mundo") is False

def test_censor_offensive_words():
    assert censor_offensive_words("puta") == "****"
    assert censor_offensive_words("Hola mundo") == "Hola mundo"
    assert censor_offensive_words("fuck you") == "**** you"

def test_sanitize_text_input_ok():
    text = "texto normal sin ofensas"
    assert sanitize_text_input(text) == text

def test_sanitize_text_input_censors():
    assert sanitize_text_input("palabra puta") == "palabra ****"

def test_sanitize_text_input_raises_sql():
    with pytest.raises(ValueError, match="SQL no permitidas"):
        sanitize_text_input("SELECT * FROM usuario")

def test_contains_sql_injection_true():
    assert contains_sql_injection("DROP TABLE users") is True
    assert contains_sql_injection("'; DELETE FROM logs; --") is True

def test_contains_sql_injection_false():
    assert contains_sql_injection("texto normal") is False