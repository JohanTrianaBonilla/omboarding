"""Enlaces, proyectos propios y años de experiencia laboral de una hoja de vida."""

import re
from urllib.parse import urlsplit

MAX_LINKS = 10
MAX_PROJECTS = 3000

_URL = re.compile(r"(?:https?://|www\.)[^\s<>()\[\]|,;\"'•]+", re.IGNORECASE)
_PROFILE = re.compile(
    r"(?<![\w@./-])(?:[\w-]+\.)?(?:linkedin\.com|github\.com|gitlab\.com|behance\.net|dribbble\.com)/[^\s<>()\[\]|,;\"'•]+",
    re.IGNORECASE,
)
_HOSTED = re.compile(
    r"(?<![\w@./-])[\w-]+\.(?:vercel\.app|netlify\.app|github\.io|gitlab\.io|web\.app|pages\.dev|onrender\.com|herokuapp\.com|wixsite\.com)(?:/[^\s<>()\[\]|,;\"'•]*)?",
    re.IGNORECASE,
)
# Un dominio suelto solo cuenta si la linea dice que es una web: "Socket.io" y "ASP.NET" no lo son
_WEB_LABEL = re.compile(r"\b(?:portafolio|portfolio|sitio|p[aá]gina|web|website|blog)\b", re.IGNORECASE)
_DOMAIN = re.compile(
    r"(?<![\w@./-])(?:[\w-]+\.)+(?:com|co|dev|io|app|me|net|org|tech|site|online|xyz|page|es|info)(?:/[^\s<>()\[\]|,;\"'•]*)?(?![\w@])",
    re.IGNORECASE,
)
_NOT_PROFILES = ("wa.me", "whatsapp.com", "maps.google.com", "goo.gl")


def clean_link(link: str) -> str | None:
    """Devuelve la direccion con https://, o None si no es una pagina web."""
    link = link.strip().rstrip(".,;:")
    if not re.match(r"https?://", link, re.IGNORECASE):
        if re.match(r"[a-z][a-z0-9+.-]*:", link, re.IGNORECASE):
            return None  # mailto:, tel:, javascript:
        link = f"https://{link}"
    try:
        host = urlsplit(link).hostname or ""
    except ValueError:
        return None
    if re.search(r"\s", link) or not re.fullmatch(r"(?:[\w-]+\.)+[a-z]{2,}", host, re.IGNORECASE):
        return None
    return link[:300]


def _key(link: str) -> str:
    return re.sub(r"^https?://(?:www\.)?", "", link, flags=re.IGNORECASE).rstrip("/").lower()


def _order(link: str) -> int:
    key = _key(link)
    return 0 if "linkedin.com" in key else 1 if key.startswith(("github.com", "gitlab.com")) else 2


def extract_links(text: str, hyperlinks: list[str] | tuple = ()) -> str | None:
    """Un enlace por linea. hyperlinks: los que el PDF esconde detras de una palabra."""
    found = list(hyperlinks)
    for line in text.splitlines():
        patterns = [_URL, _PROFILE, _HOSTED] + ([_DOMAIN] if _WEB_LABEL.search(line) else [])
        for pattern in patterns:
            found += [m.group() for m in pattern.finditer(line)]

    unique: dict[str, str] = {}
    for link in filter(None, map(clean_link, found)):
        key = _key(link)
        if not key.startswith(_NOT_PROFILES):
            unique.setdefault(key, link)
    links = sorted(unique.values(), key=_order)[:MAX_LINKS]
    return "\n".join(links) or None


_PROJECTS_TITLE = re.compile(
    r"^\W*(?:mis |otros |principales )?(?:proyectos?|projects?|portafolio|portfolio)"
    r"(?: (?:personales|personal|propios|destacados|realizados|desarrollados|acad[eé]micos|de software|web|y portafolio|y logros))*"
    r"\s*(?P<rest>:.*)?\W*$",
    re.IGNORECASE,
)
_OTHER_TITLE = re.compile(
    r"^\W*(?:experiencia|experience|educaci[oó]n|education|formaci[oó]n|estudios|habilidades|skills|aptitudes|competencias"
    r"|conocimientos|tecnolog[ií]as|herramientas|idiomas|languages|referencias|certificaciones|certificados|cursos|contacto|perfil|sobre m[ií]"
    r"|intereses|logros|datos personales|resumen|informaci[oó]n)\b(?P<rest>[^:]*)\W*$",
    re.IGNORECASE,
)


def extract_projects(text: str) -> str | None:
    """Texto de la seccion de proyectos, hasta el siguiente titulo."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    collected: list[str] = []
    inside = False
    for line in lines:
        if title := _PROJECTS_TITLE.match(line):
            inside = True
            if title["rest"] and (rest := title["rest"].lstrip(": ")):
                collected.append(rest)
            continue
        other = _OTHER_TITLE.match(line)
        # Un titulo es corto: "Herramientas usadas en el proyecto Talento..." es contenido
        if inside and other and len(line) <= 40 and len(other["rest"].split()) <= 3:
            inside = False
        if inside and line:
            collected.append(line)

    projects = "\n".join(collected).strip()
    without_links = _DOMAIN.sub("", _HOSTED.sub("", _PROFILE.sub("", _URL.sub("", projects))))
    return projects[:MAX_PROJECTS] if len(re.findall(r"[^\W\d_]{3,}", without_links)) >= 2 else None


_YEARS = re.compile(r"(\d+)\s+años? de experiencia(?=(?P<after>.{0,70}))", re.IGNORECASE)
_OWN_WORK = re.compile(
    r"\b(?:proyectos? (?:personales|propios|acad[eé]micos|independientes)|(?:mis|creando) (?:propios )?proyectos|por mi cuenta|autodidacta|sin experiencia laboral)\b",
    re.IGNORECASE,
)
_NO_JOB = re.compile(
    r"\b(?:sin experiencia (?:laboral|profesional)|no (?:tengo|cuento con|poseo) experiencia (?:laboral|profesional)|(?:busco|buscando) (?:mi )?primer(?:a)? (?:empleo|trabajo|experiencia laboral))\b",
    re.IGNORECASE,
)
NO_JOB_LABEL = "Sin experiencia laboral"


def extract_experience(text: str) -> str | None:
    """Años de empleo. Los años creando proyectos propios no se cuentan como laborales."""
    flat = re.sub(r"\s+", " ", text)
    for match in _YEARS.finditer(flat):
        same_sentence = re.split(r"[.;]\s", match["after"])[0]
        if not _OWN_WORK.search(same_sentence):
            return match.group(1)  # texto: la API espera string
    return NO_JOB_LABEL if _NO_JOB.search(flat) else None
