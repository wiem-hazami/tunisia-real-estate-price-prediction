import re

NUMBER_WORDS = {"zero": 0, "un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5}
WORDS = "|".join(NUMBER_WORDS)

ROOMS = r"\bs\s*(?:\+|plus)?\s*(\d)\b"
MULTI = r"\bs\s*(?:\+|plus)?\s*\d(?:\s*[/,-]\s*\d\b)+"
ROOMS_WORD = rf"\bs\s*(?:\+|plus)\s*({WORDS})\b"
BEDROOMS = rf"\b(\d|{WORDS})\s+chambres?\b"


def to_number(token):
    """Transforme '3' ou 'trois' en 3."""
    if token.isdigit():
        return int(token)
    return NUMBER_WORDS[token]


def find_rooms(text):
    """Renvoie la liste triée des nombres de pièces trouvés dans le texte."""
    values = {int(n) for n in re.findall(ROOMS, text)}

    for match in re.findall(MULTI, text):
        values.update(int(d) for d in re.findall(r"\d", match))

    values.update(to_number(w) for w in re.findall(ROOMS_WORD, text))

    if not values:
        values.update(to_number(t) for t in re.findall(BEDROOMS, text))

    if not values and re.search(r"\bstudio\b", text):
        values.add(0)

    return sorted(values)
SURFACE_KEYWORD = r"(?:superficie|surface|\bsup\b)\D{0,20}?(\d{2,3}(?:[.,]\d+)?)"
SURFACE_UNIT = r"\b(\d{2,3}(?:[.,]\d+)?)\s*(?:m2|metres?\s*carres?|mc\b)"
MIN_SURFACE, MAX_SURFACE = 15, 400


def to_float(token):
    """Transforme '75,5' ou '75.5' en 75.5."""
    return float(token.replace(",", "."))


def find_surface(text):
    """Renvoie la surface en m², ou None si elle n'est pas trouvée."""
    for token in re.findall(SURFACE_KEYWORD, text):
        value = to_float(token)
        if MIN_SURFACE <= value <= MAX_SURFACE:
            return value

    values = [to_float(t) for t in re.findall(SURFACE_UNIT, text)]
    values = [v for v in values if MIN_SURFACE <= v <= MAX_SURFACE]
    if values:
        return max(values)
    return None