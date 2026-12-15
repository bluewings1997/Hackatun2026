"""Archivos de Word sin librerías adicionales: un .docx es un zip con texto XML."""

import io
import zipfile
from xml.sax.saxutils import escape

_TIPOS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
_RELACIONES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
_FUENTE = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
ANCHO = 9972  # ancho útil de la página carta, en vigésimas de punto
TIPO = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def texto(contenido: str, negrita=False, cursiva=False, tamano=11) -> str:
    estilo = _FUENTE + ("<w:b/>" if negrita else "") + ("<w:i/>" if cursiva else "") + f'<w:sz w:val="{tamano * 2}"/>'
    return f'<w:r><w:rPr>{estilo}</w:rPr><w:t xml:space="preserve">{escape(contenido)}</w:t></w:r>'


def parrafo(contenido: str, propiedades: str = "") -> str:
    return f"<w:p><w:pPr>{propiedades}</w:pPr>{contenido}</w:p>"


def fila(izquierda: str, derecha: str, negrita=False, cursiva=False, antes=0) -> str:
    """Texto a la izquierda y dato alineado a la derecha, como en el formato Harvard."""
    return parrafo(
        texto(izquierda, negrita, cursiva) + "<w:r><w:tab/></w:r>" + texto(derecha),
        f'<w:tabs><w:tab w:val="right" w:pos="{ANCHO}"/></w:tabs><w:spacing w:before="{antes}" w:after="0"/>')


def archivo(cuerpo: str) -> bytes:
    """Junta los párrafos en un archivo .docx tamaño carta."""
    documento = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
        + cuerpo +
        '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="0" w:footer="0" w:gutter="0"/>'
        '</w:sectPr></w:body></w:document>')
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _TIPOS)
        z.writestr("_rels/.rels", _RELACIONES)
        z.writestr("word/document.xml", documento)
    return salida.getvalue()
