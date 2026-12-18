from pathlib import Path
from typing import List

from langchain_core.documents import Document

from pypdf import PdfReader
from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation
import csv


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".xlsx",
    ".xls",
    ".pptx",
    ".csv",
    ".txt",
}


def load_document(file_path: str) -> List[Document]:
    """
    Load a supported document and return a list of LangChain Documents.

    Supported formats:
        PDF, DOCX, XLSX, XLS, PPTX, CSV, TXT
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if extension == ".pdf":
        return load_pdf(path)

    if extension == ".docx":
        return load_docx(path)

    if extension == ".xlsx":
        return load_xlsx(path)

    if extension == ".xls":
        return load_xls(path)

    if extension == ".pptx":
        return load_pptx(path)

    if extension == ".csv":
        return load_csv(path)

    if extension == ".txt":
        return load_txt(path)

    raise ValueError(f"Unsupported file type: {extension}")


# -------------------------------------------------------------------
# PDF
# -------------------------------------------------------------------

def load_pdf(path: Path) -> List[Document]:
    """Load PDF page-by-page."""

    documents = []

    reader = PdfReader(str(path))

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if not text.strip():
            continue

        metadata = {
            "source": path.name,
            "file_type": "pdf",
            "page_number": page_number,
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=text.strip(),
                metadata=metadata,
            )
        )

    return documents


# -------------------------------------------------------------------
# DOCX
# -------------------------------------------------------------------

def load_docx(path: Path) -> List[Document]:
    """Load DOCX paragraphs."""

    documents = []

    doc = DocxDocument(str(path))

    paragraphs = []

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    if paragraphs:
        text = "\n".join(paragraphs)

        metadata = {
            "source": path.name,
            "file_type": "docx",
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata,
            )
        )

    return documents


# -------------------------------------------------------------------
# XLSX
# -------------------------------------------------------------------

def load_xlsx(path: Path) -> List[Document]:
    """Load XLSX workbook sheet-by-sheet."""

    documents = []

    workbook = load_workbook(
        filename=str(path),
        read_only=True,
        data_only=True,
    )

    for sheet_name in workbook.sheetnames:
        worksheet = workbook[sheet_name]

        rows = []

        for row in worksheet.iter_rows(values_only=True):
            values = []

            for value in row:
                if value is not None:
                    values.append(str(value))

            if values:
                rows.append(" | ".join(values))

        if not rows:
            continue

        text = "\n".join(rows)

        metadata = {
            "source": path.name,
            "file_type": "xlsx",
            "sheet_name": sheet_name,
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata,
            )
        )

    workbook.close()

    return documents


# -------------------------------------------------------------------
# XLS
# -------------------------------------------------------------------

def load_xls(path: Path) -> List[Document]:
    """Load legacy XLS workbook using xlrd."""

    try:
        import xlrd
    except ImportError:
        raise ImportError(
            "xlrd is required to read .xls files. "
            "Install it with: pip install xlrd"
        )

    documents = []

    workbook = xlrd.open_workbook(str(path))

    for sheet in workbook.sheets():
        rows = []

        for row_index in range(sheet.nrows):
            values = []

            for col_index in range(sheet.ncols):
                value = sheet.cell_value(row_index, col_index)

                if value != "":
                    values.append(str(value))

            if values:
                rows.append(" | ".join(values))

        if not rows:
            continue

        text = "\n".join(rows)

        metadata = {
            "source": path.name,
            "file_type": "xls",
            "sheet_name": sheet.name,
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata,
            )
        )

    return documents


# -------------------------------------------------------------------
# PPTX
# -------------------------------------------------------------------

def load_pptx(path: Path) -> List[Document]:
    """Load PowerPoint slide-by-slide."""

    documents = []

    presentation = Presentation(str(path))

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1,
    ):
        texts = []

        for shape in slide.shapes:

            if not hasattr(shape, "text"):
                continue

            text = shape.text.strip()

            if text:
                texts.append(text)

        if not texts:
            continue

        page_content = "\n".join(texts)

        metadata = {
            "source": path.name,
            "file_type": "pptx",
            "slide_number": slide_number,
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=page_content,
                metadata=metadata,
            )
        )

    return documents


# -------------------------------------------------------------------
# CSV
# -------------------------------------------------------------------

def load_csv(path: Path) -> List[Document]:
    """Load CSV file."""

    documents = []

    rows = []

    with open(
        path,
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.reader(file)

        for row in reader:

            values = [
                str(value).strip()
                for value in row
                if str(value).strip()
            ]

            if values:
                rows.append(" | ".join(values))

    if rows:
        text = "\n".join(rows)

        metadata = {
            "source": path.name,
            "file_type": "csv",
            "file_path": str(path),
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata,
            )
        )

    return documents


# -------------------------------------------------------------------
# TXT
# -------------------------------------------------------------------

def load_txt(path: Path) -> List[Document]:
    """Load plain text file."""

    text = path.read_text(
        encoding="utf-8",
        errors="replace",
    )

    if not text.strip():
        return []

    metadata = {
        "source": path.name,
        "file_type": "txt",
        "file_path": str(path),
    }

    return [
        Document(
            page_content=text.strip(),
            metadata=metadata,
        )
    ]
