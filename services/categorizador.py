import re
import unicodedata

CATEGORIA_DEFECTO = "Otros"
CATEGORIA_RETIRO = "Retiros"

# Orden estricto de prioridad: primero excepciones específicas, luego categorías generales.
REGLAS_CATEGORIA: tuple[tuple[str, tuple[str, ...]], ...] = (
    # Excepciones antes de las marcas generales
    ("Otros", ("presto pet",)),
    ("Servicios", ("pedidosya plus", "pedidos ya plus")),
    ("Comida", ("uber eats", "ubereats")),
    # Comida, delivery y supermercados (RD)
    (
        "Comida",
        (
            "pedidosya",
            "pedidos ya",
            "didi food",
            "didifood",
            "merca jumbo",
            "jumbo",
            "bravo",
            "la sirena",
            "sirena",
            "supermercado nacional",
            "super nacional",
            "hiper ole",
            "super ole",
            "supermercado ole",
            "pricesmart",
            "carrefour",
            "supermercado",
            "supermercados",
            "colmado",
            "little caesar",
            "little caesars",
            "mc donald",
            "mc donalds",
            "mcdonald",
            "mcdonalds",
            "rico hot dog",
            "rico hotdog",
            "burger king",
            "kfc",
            "wendy",
            "wendys",
            "domino",
            "dominos",
            "pizza",
            "pizzeria",
            "pizzarelli",
            "subway",
            "papa john",
            "papa johns",
            "taco bell",
            "pollo rey",
            "pollo victorina",
            "barra payan",
            "starbucks",
            "krispy kreme",
            "dunkin",
            "helados bon",
            "panaderia",
            "reposteria",
            "restaurante",
            "cafeteria",
            "bakery",
            "sushi",
            "chimi",
            "empanada",
            "empanadas",
        ),
    ),
    # Transporte y combustible
    (
        "Transporte",
        (
            "uber",
            "ubr",
            "didi",
            "indrive",
            "cabify",
            "taxi",
            "opret",
            "metro sd",
            "teleferico",
            "peaje",
            "paso rapido",
            "parqueo",
            "estacionamiento",
            "texaco",
            "shell",
            "sunix",
            "totalenergies",
            "tropigas",
            "estacion next",
            "estacion isla",
            "gasolina",
            "combustible",
        ),
    ),
    # Servicios y suscripciones técnicas
    (
        "Servicios",
        (
            "altice",
            "claro",
            "viva",
            "wind telecom",
            "edesur",
            "edeeste",
            "edenorte",
            "caasd",
            "inapa",
            "coraasan",
            "google one",
            "google storage",
            "icloud",
            "apple com bill",
            "microsoft",
            "openai",
            "chatgpt",
        ),
    ),
    # Ocio y entretenimiento
    (
        "Ocio",
        (
            "netflix",
            "spotify",
            "disney",
            "hbo",
            "hbo max",
            "max com",
            "youtube",
            "prime video",
            "crunchyroll",
            "twitch",
            "steam",
            "playstation",
            "psn",
            "xbox",
            "nintendo",
            "epic games",
            "caribbean cinemas",
            "palacio del cine",
            "cinepolis",
            "cine",
            "billar",
            "bolera",
        ),
    ),
    # Salud y farmacias
    (
        "Salud",
        (
            "farmacia",
            "farmacias",
            "los hidalgos",
            "gbc",
            "carol",
            "medicar",
            "clinica",
            "hospital",
            "laboratorio",
            "amadita",
            "referencia",
            "dental",
            "odontologia",
            "optica",
        ),
    ),
)


def normalizar_texto(texto: str) -> str:
    """Convierte a minúsculas, quita acentos y reemplaza separadores por espacios."""
    sin_acentos = "".join(
        caracter
        for caracter in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(caracter)
    )
    solo_alfanum = re.sub(r"[^a-z0-9]+", " ", sin_acentos.lower())
    return solo_alfanum.strip()


_PATRONES_COMPILADOS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (
        categoria,
        re.compile(
            "|".join(rf"\b{re.escape(normalizar_texto(clave))}\b" for clave in claves)
        ),
    )
    for categoria, claves in REGLAS_CATEGORIA
)


def clasificar_categoria(descripcion: str, tipo: str = "consumo") -> str:
    """Devuelve el nombre de categoría correspondiente a un movimiento."""
    if tipo.strip().lower() == "retiro":
        return CATEGORIA_RETIRO

    texto_norm = normalizar_texto(descripcion)
    if not texto_norm:
        return CATEGORIA_DEFECTO

    for categoria, patron in _PATRONES_COMPILADOS:
        if patron.search(texto_norm):
            return categoria
    return CATEGORIA_DEFECTO
