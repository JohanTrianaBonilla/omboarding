"""Texto de un documento de vacante: PDF, Word (.docx) o texto plano."""

import io
import re
import zipfile

import pdfplumber

MAX_BYTES = 10 * 1024 * 1024


class UnreadableDocument(ValueError):
    pass


def _docx_text(data: bytes) -> str:
    with zipfile.ZipFile(io.BytesIO(data)) as docx:
        info = docx.getinfo("word/document.xml")
        if info.file_size > 5 * MAX_BYTES:
            raise UnreadableDocument("El documento es demasiado grande")
        xml = docx.read(info).decode("utf-8")
    xml = re.sub(r"<w:(?:br|cr)\b[^>]*/>|</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab\b[^>]*/>", " ", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    for entity, char in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&")):
        text = text.replace(entity, char)
    return text


def read_document(filename: str, data: bytes) -> str:
    if len(data) > MAX_BYTES:
        raise UnreadableDocument("El archivo supera los 10 MB")

    extension = filename.lower().rsplit(".", 1)[-1]
    try:
        if extension == "pdf":
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        elif extension == "docx":
            text = _docx_text(data)
        elif extension in ("txt", "md"):
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = data.decode("cp1252", errors="replace")
        else:
            raise UnreadableDocument("Usa un archivo PDF, Word (.docx) o de texto (.txt)")
    except UnreadableDocument:
        raise
    except Exception as e:  # cada lector lanza errores distintos si el archivo esta danado
        raise UnreadableDocument("No se pudo leer el archivo") from e

    text = re.sub(r"\n{3,}", "\n\n", text.replace("\x00", "")).strip()
    if not text:
        raise UnreadableDocument("El archivo no tiene texto (puede ser una imagen escaneada)")
    return text
