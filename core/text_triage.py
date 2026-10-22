import re
import unicodedata


_URGENT_PATTERNS = (
    re.compile(r"\bquiero suicidarme\b"),
    re.compile(r"\bme quiero suicidar\b"),
    re.compile(r"\bquiero quitarme la vida\b"),
    re.compile(r"\bno quiero seguir viviendo\b"),
    re.compile(r"\bquiero matarme\b"),
    re.compile(r"\bme estoy haciendo dano\b"),
    re.compile(r"\bme estoy cortando\b"),
)

_PRIORITY_PATTERNS = (
    re.compile(r"\bme hacen dano\b"),
    re.compile(r"\bme golpean\b"),
    re.compile(r"\bme golpearon\b"),
    re.compile(r"\bme pegan\b"),
    re.compile(r"\bme insultan\b"),
    re.compile(r"\bme excluyen\b"),
    re.compile(r"\bme amenazan\b"),
    re.compile(r"\bme amenazan de muerte\b"),
    re.compile(r"\bamenaza de muerte\b"),
    re.compile(r"\babuso sexual\b"),
    re.compile(r"\bviolacion\b"),
    re.compile(r"\bme acosan\b"),
    re.compile(r"\bsufro acoso\b"),
    re.compile(r"\bsoy victima de acoso\b"),
    re.compile(r"\bsufro bullying\b"),
    re.compile(r"\bbullying\b"),
)

_NEGATION_PATTERN = re.compile(r"\b(?:no|nunca|jamas)\b[^.!?]{0,32}$")


def classify_review_indicator(text: str) -> str | None:
    """Return an urgency category for explicit text cues, never a diagnosis."""
    normalized = unicodedata.normalize("NFKD", text.casefold())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    normalized = re.sub(r"\s+", " ", normalized)

    for category, patterns in (
        ("urgent", _URGENT_PATTERNS),
        ("priority", _PRIORITY_PATTERNS),
    ):
        for pattern in patterns:
            for match in pattern.finditer(normalized):
                preceding_text = normalized[max(0, match.start() - 40):match.start()]
                if not _NEGATION_PATTERN.search(preceding_text):
                    return category
    return None
