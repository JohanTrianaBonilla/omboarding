"""Correo y telefono a partir del texto de una hoja de vida."""

import re

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")

_NUMBER = r"\(?\+?\(?\d(?:[\s().-]{0,3}\d){6,14}"
_LABELED = re.compile(
    r"(?:tel[eé]fonos?|tel|celular|cel|m[oó]vil|whatsapp|phone|mobile|contacto)\b(?:\s+(?:fijo|celular|m[oó]vil|personal)\b)?[\s.:#/-]*(" + _NUMBER + ")",
    re.IGNORECASE,
)
_INTERNATIONAL = re.compile(r"\+\d(?:[\s().-]{0,3}\d){7,14}")
# Celular colombiano: 10 digitos que empiezan por 3
_MOBILE = re.compile(r"(?<![\d.,])3\d{2}[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}(?![\d.,]\d|\d)")
# Un numero de documento no es un telefono
_ID_LINE = re.compile(r"\b(?:c\.?\s?c\b|c[eé]dula|documento|dni|nit|identificaci[oó]n)", re.IGNORECASE)


def extract_email(text: str) -> str | None:
    match = _EMAIL.search(text)
    return match.group().lower()[:254] if match else None


def extract_phone(text: str) -> str | None:
    lines = text.splitlines()

    # Lo mas confiable primero: con etiqueta, luego con indicativo, luego un celular suelto
    for pattern in (_LABELED, _INTERNATIONAL, _MOBILE):
        for line in lines:
            if pattern is _MOBILE and _ID_LINE.search(line):
                continue
            if match := pattern.search(line):
                number = match.group(match.lastindex or 0)
                return re.sub(r"\s+", " ", number).strip()[:40]
    return None
