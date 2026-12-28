"""Extract plain text from locally uploaded resume documents."""
from io import BytesIO
from pathlib import Path

MAX_DOCUMENT_BYTES = 8 * 1024 * 1024
MAX_PAGES = 12


def extract_document(filename, data):
    if not data:
        raise ValueError("The document is empty.")
    if len(data)>MAX_DOCUMENT_BYTES:
        raise ValueError("Please choose a document under 8 MB.")
    suffix=Path(filename).suffix.lower()
    if suffix==".txt":
        try:
            return data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError("Save text files as UTF-8 and try again.") from None
    if suffix==".pdf":
        from pypdf import PdfReader
        reader=PdfReader(BytesIO(data),strict=False)
        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")
        if len(reader.pages)>MAX_PAGES:
            raise ValueError("Use a PDF of no more than 12 pages.")
        text="\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix==".docx":
        from zipfile import ZipFile
        with ZipFile(BytesIO(data)) as archive:
            if sum(item.file_size for item in archive.infolist())>40*1024*1024:
                raise ValueError("The Word document expands beyond the safe size limit.")
        from docx import Document
        doc=Document(BytesIO(data))
        from docx.text.paragraph import Paragraph
        from docx.table import Table
        parts=[]
        for child in doc.element.body:
            if child.tag.endswith("}p"):
                parts.append(Paragraph(child,doc).text)
            elif child.tag.endswith("}tbl"):
                table=Table(child,doc)
                for row in table.rows:
                    # Avoid duplicated content from merged cells.
                    parts.append(" | ".join(dict.fromkeys(cell.text for cell in row.cells)))
        text="\n".join(parts)
    else:
        raise ValueError("Choose a PDF, DOCX or TXT file.")
    if not text.strip():
        raise ValueError("No readable text was found. Scanned/image-only PDFs require OCR; paste the text instead.")
    return text
