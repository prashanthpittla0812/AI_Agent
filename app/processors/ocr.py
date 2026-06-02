import tempfile
from pathlib import Path

import PyPDF2

from app.processors.base import BaseProcessor
from app.config import settings


class OCRProcessor(BaseProcessor):
    SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
    SUPPORTED_EXTENSIONS = SUPPORTED_IMAGE_EXTENSIONS | {".pdf"}

    def _ocr_image(self, image_path: str) -> str:
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:
            raise ImportError(
                "OCR support requires pytesseract and pillow. Install requirements.txt to process images or scanned PDFs."
            ) from exc

        lang = settings.ocr_languages.replace(",", "+")
        img = Image.open(image_path)
        return pytesseract.image_to_string(img, lang=lang).strip()

    def _extract_pdf_text(self, pdf_path: str) -> str:
        text = ""
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text

    def _ocr_pdf(self, pdf_path: str) -> str:
        text = self._extract_pdf_text(pdf_path)
        if len(text.strip()) > 50:
            return text
        try:
            from pdf2image import convert_from_path
        except ImportError as exc:
            raise ImportError(
                "Scanned PDF support requires pdf2image. Install requirements.txt to process scanned PDFs."
            ) from exc

        text = ""
        images = convert_from_path(pdf_path, dpi=300)
        for i, img in enumerate(images):
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                img.save(tmp.name, "PNG")
                page_text = self._ocr_image(tmp.name)
                text += f"\n[Page {i + 1}]\n{page_text}"
                Path(tmp.name).unlink(missing_ok=True)
        return text.strip()

    def process(self, file_path: str) -> str:
        ext = Path(file_path).suffix.lower()
        if ext in self.SUPPORTED_IMAGE_EXTENSIONS:
            return self._ocr_image(file_path)
        elif ext == ".pdf":
            return self._ocr_pdf(file_path)
        raise ValueError(f"Unsupported file type for OCR: {ext}")
