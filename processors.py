import pdfplumber
import openpyxl
import pytesseract
from PIL import Image
from settings import CHUNK_SIZE, CHUNK_OVERLAP
from utils import logger

def chunk_text(text: str) -> list[str]:
    """Разбивает текст на части для лучшего поиска"""
    chunks = []
    for i in range(0, len(text), CHUNK_SIZE - CHUNK_OVERLAP):
        chunk = text[i : i + CHUNK_SIZE]
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def process_pdf(file_path: str) -> list[str]:
    """Извлечение текста и таблиц из PDF"""
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    text += "\n".join([" | ".join([str(c) for c in row if c]) for row in table])
                page_text = page.extract_text()
                if page_text:
                    text += page_text
    except Exception as e:
        logger.error(f"Ошибка PDF {file_path}: {e}")
    return chunk_text(text)

def process_xlsx(file_path: str) -> list[str]:
    """Чтение Excel"""
    text = ""
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        for sheet in wb.sheetnames:
            ws = wb[sheet]
            for row in ws.iter_rows(values_only=True):
                text += " | ".join([str(cell) for cell in row if cell]) + "\n"
    except Exception as e:
        logger.error(f"Ошибка XLSX {file_path}: {e}")
    return chunk_text(text)

def process_image(file_path: str) -> list[str]:
    """OCR для картинок и сканов"""
    text = ""
    try:
        img = Image.open(file_path)
        text = pytesseract.image_to_string(img, lang='rus+eng')
    except Exception as e:
        logger.error(f"Ошибка IMG {file_path}: {e}")
    return chunk_text(text)

def get_processor(file_name: str):
    """Выбор обработчика по расширению"""
    ext = file_name.split(".")[-1].lower()
    if ext == "pdf": return process_pdf
    if ext in ["xlsx", "xls"]: return process_xlsx
    if ext in ["jpg", "jpeg", "png", "tiff"]: return process_image
    return None
