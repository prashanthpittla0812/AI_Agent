from pathlib import Path

from app.processors.text import TextProcessor
from app.processors.ocr import OCRProcessor
from app.processors.audio import AudioProcessor


def get_processor_for_file(filename: str):
    ext = Path(filename).suffix.lower()
    if ext in TextProcessor.SUPPORTED_EXTENSIONS:
        return TextProcessor()
    if ext in OCRProcessor.SUPPORTED_EXTENSIONS:
        return OCRProcessor()
    if ext in AudioProcessor.SUPPORTED_EXTENSIONS:
        return AudioProcessor()
    return None


def detect_file_type(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in TextProcessor.SUPPORTED_EXTENSIONS:
        return "text"
    if ext in OCRProcessor.SUPPORTED_IMAGE_EXTENSIONS:
        return "image"
    if ext == ".pdf":
        return "pdf"
    if ext in AudioProcessor.SUPPORTED_EXTENSIONS:
        return "audio"
    return "unknown"
