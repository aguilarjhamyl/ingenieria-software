# core/utils.py
import re

# Lista de palabras ofensivas (español e inglés)
PROFANITY_LIST = [
    # Español
    'puta', 'puto', 'putas', 'putos', 'coño', 'cojones', 'carajo', 'mierda', 'pendejo', 'pendeja',
    'cabrón', 'cabrona', 'hijo de puta', 'hijueputa', 'malparido', 'gonorrea', 'marica', 'maricón',
    'joputa', 'jodido', 'joder', 'chingar', 'chingada', 'verga', 'vergas', 'culo', 'culos', 'tetas',
    'teta', 'polla', 'pollas', 'gilipollas', 'imbécil', 'idiota', 'estúpido', 'estúpida', 'estupido',
    'estupida', 'tonto', 'tonta', 'bruto', 'bruta', 'subnormal', 'retrasado', 'retrasada', 'tarado',
    'tarada', 'mongolo', 'mongola', 'zorra', 'zorro', 'perra', 'perro', 'cerdo', 'cerda', 'caca',
    'mierda', 'cojones', 'hostia', 'ostia',
    # Inglés
    'fuck', 'fucking', 'shit', 'shitty', 'asshole', 'bastard', 'bitch', 'whore', 'slut', 'cunt',
    'dick', 'cock', 'pussy', 'motherfucker', 'motherfucking', 'damn', 'damned', 'hell', 'crap',
    'screw you', 'suck', 'sucked', 'sucking', 'prick', 'twat', 'wanker', 'bollocks', 'bloody',
]

# Compilar regex para cada palabra (límites de palabra)
_profanity_regexes = [re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE) for word in PROFANITY_LIST]

# Palabras clave de SQL y patrones peligrosos
SQL_KEYWORDS = [
    'select', 'insert', 'update', 'delete', 'drop', 'create', 'alter', 'truncate', 'rename',
    'replace', 'merge', 'call', 'explain', 'analyze', 'grant', 'revoke', 'lock', 'unlock',
    'table', 'tables', 'database', 'schema', 'index', 'trigger', 'procedure', 'function',
    'view', 'materialized', 'sequence', 'synonym', 'package', 'body', 'cursor', 'declare',
    'set', 'begin', 'commit', 'rollback', 'savepoint', 'execute', 'exec', 'execute immediate',
    'prepare', 'deallocate', 'log', 'logs', 'trigger', 'event', 'condition', 'handler',
    'union', 'join', 'inner', 'outer', 'left', 'right', 'full', 'cross', 'natural', 'using',
    'where', 'having', 'group by', 'order by', 'limit', 'offset', 'fetch', 'for update',
    'case', 'when', 'then', 'else', 'end', 'exists', 'in', 'between', 'like', 'is null',
    'is not null', 'and', 'or', 'not', 'xor', 'any', 'all', 'some', 'distinct', 'count',
    'sum', 'avg', 'min', 'max', 'group_concat', 'concat', 'substring', 'trim', 'cast',
    'convert', 'coalesce', 'nullif', 'if', 'ifnull', 'default', 'constraint',
    'primary key', 'foreign key', 'references', 'check', 'not null', 'unique',
]

# Patrones adicionales peligrosos
SQL_PATTERNS = [
    r'--',           # comentario de línea
    r'/\*',          # inicio comentario bloque
    r'\*/',          # fin comentario bloque
    r';',            # terminador de sentencia
    r'\b0x[0-9a-fA-F]+\b',  # hexadecimal
]

def contains_sql_injection(text):
    """Retorna True si el texto contiene palabras clave SQL o patrones peligrosos."""
    if not text:
        return False
    lower_text = text.lower()
    for kw in SQL_KEYWORDS:
        # Buscar como palabra completa (permite espacios en palabras compuestas)
        pattern = r'\b' + re.escape(kw).replace(r'\ ', r'\s+') + r'\b'
        if re.search(pattern, lower_text):
            return True
    for pattern in SQL_PATTERNS:
        if re.search(pattern, text):
            return True
    return False

def censor_offensive_words(text):
    """Reemplaza palabras ofensivas por asteriscos (mismo número de caracteres)."""
    if not text:
        return text
    result = text
    for regex in _profanity_regexes:
        result = regex.sub(lambda m: '*' * len(m.group()), result)
    return result

def sanitize_text_input(text):
    """
    Limpia un texto:
    1. Si contiene SQL -> lanza ValueError
    2. Censura palabras ofensivas
    """
    if not text:
        return text
    if contains_sql_injection(text):
        raise ValueError("El texto contiene palabras clave de SQL no permitidas.")
    return censor_offensive_words(text)

# =============================================================================
# NUEVA FUNCIÓN para la prueba test_sql_injection_detection
# =============================================================================
def detect_sql_injection(input_str):
    """
    Detecta patrones comunes de inyección SQL (versión específica para pruebas).
    Retorna True si se encuentra algún patrón sospechoso.
    """
    if not input_str:
        return False
    # Patrones comunes (incluye el caso ' OR '1'='1)
    patterns = [
        r"(\bOR\b.*=.*\bOR\b)",
        r"('.*OR.*'.*=.*')",
        r"(--)",
        r"(;.*--)",
        r"(\bUNION\b.*\bSELECT\b)",
        r"(\bDROP\b.*\bTABLE\b)",
        r"(\bINSERT\b.*\bINTO\b)",
        r"('.*OR.*'.*'.*'.*=.*')",   # Patrón ' OR '1'='1
        r"(\bSELECT\b.*\bFROM\b)",
        r"(\bDELETE\b.*\bFROM\b)",
        r"(\bUPDATE\b.*\bSET\b)",
    ]
    for pattern in patterns:
        if re.search(pattern, input_str, re.IGNORECASE):
            return True
    return False