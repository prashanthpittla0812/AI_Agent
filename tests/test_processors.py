import pytest

from app.processors.text import TextProcessor
from app.processors.ocr import OCRProcessor
from app.processors.base import BaseProcessor


class TestTextProcessor:
    def test_supported_extensions(self):
        assert ".txt" in TextProcessor.SUPPORTED_EXTENSIONS
        assert ".md" in TextProcessor.SUPPORTED_EXTENSIONS
        assert ".pdf" not in TextProcessor.SUPPORTED_EXTENSIONS
        assert ".png" not in TextProcessor.SUPPORTED_EXTENSIONS

    def test_process_text(self, sample_text_file):
        processor = TextProcessor()
        result = processor.process(sample_text_file)
        assert "sample text document" in result

    def test_process_markdown(self, sample_markdown_file):
        processor = TextProcessor()
        result = processor.process(sample_markdown_file)
        assert "Test Document" in result
        assert "Section 1" in result

    def test_process_empty_file(self, temp_dir):
        path = temp_dir / "empty.txt"
        path.write_text("")
        processor = TextProcessor()
        result = processor.process(str(path))
        assert result == ""

    def test_inherits_base(self):
        assert issubclass(TextProcessor, BaseProcessor)


class TestOCRProcessor:
    def test_supported_image_extensions(self):
        assert ".png" in OCRProcessor.SUPPORTED_IMAGE_EXTENSIONS
        assert ".jpg" in OCRProcessor.SUPPORTED_IMAGE_EXTENSIONS
        assert ".jpeg" in OCRProcessor.SUPPORTED_IMAGE_EXTENSIONS
        assert ".webp" in OCRProcessor.SUPPORTED_IMAGE_EXTENSIONS

    def test_supported_extensions_includes_pdf(self):
        assert ".pdf" in OCRProcessor.SUPPORTED_EXTENSIONS

    def test_ocr_image_basic(self, sample_image_file):
        try:
            processor = OCRProcessor()
            result = processor.process(sample_image_file)
            assert isinstance(result, str)
            assert len(result) > 0
        except Exception as e:
            if "tesseract" in str(type(e).__name__).lower():
                pytest.skip("tesseract not available")
            raise

    def test_unsupported_extension(self):
        processor = OCRProcessor()
        with pytest.raises(ValueError, match="Unsupported file type"):
            processor.process("test.xyz")

    def test_inherits_base(self):
        assert issubclass(OCRProcessor, BaseProcessor)
