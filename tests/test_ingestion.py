
from app.core.ingestion import get_supported_extensions
from app.core.file_utils import detect_file_type, get_processor_for_file
from app.processors.text import TextProcessor
from app.processors.ocr import OCRProcessor
from app.processors.audio import AudioProcessor


class TestGetProcessor:
    def test_text_processor(self):
        for ext in [".txt", ".md", ".py", ".json", ".csv"]:
            proc = get_processor_for_file(f"file{ext}")
            assert isinstance(proc, TextProcessor), f"Failed for {ext}"

    def test_ocr_processor(self):
        for ext in [".png", ".jpg", ".jpeg", ".webp", ".pdf"]:
            proc = get_processor_for_file(f"file{ext}")
            assert isinstance(proc, OCRProcessor), f"Failed for {ext}"

    def test_audio_processor(self):
        for ext in [".mp3", ".wav", ".m4a", ".webm"]:
            proc = get_processor_for_file(f"file{ext}")
            assert isinstance(proc, AudioProcessor), f"Failed for {ext}"

    def test_unknown_extension(self):
        proc = get_processor_for_file("file.xyz")
        assert proc is None


class TestDetectFileType:
    def test_text_types(self):
        for ext in [".txt", ".md", ".py"]:
            assert detect_file_type(f"f{ext}") == "text"

    def test_image_types(self):
        for ext in [".png", ".jpg", ".jpeg", ".webp"]:
            assert detect_file_type(f"f{ext}") == "image"

    def test_pdf_type(self):
        assert detect_file_type("doc.pdf") == "pdf"

    def test_audio_types(self):
        for ext in [".mp3", ".wav", ".m4a", ".webm"]:
            assert detect_file_type(f"f{ext}") == "audio"

    def test_unknown_type(self):
        assert detect_file_type("f.xyz") == "unknown"


class TestSupportedExtensions:
    def test_common_extensions_present(self):
        exts = get_supported_extensions()
        assert ".txt" in exts
        assert ".md" in exts
        assert ".pdf" in exts
        assert ".png" in exts
        assert ".jpg" in exts
        assert ".mp3" in exts
        assert ".wav" in exts

    def test_no_duplicates(self):
        exts = get_supported_extensions()
        assert len(exts) == len(set(exts))

    def test_all_starts_with_dot(self):
        exts = get_supported_extensions()
        assert all(e.startswith(".") for e in exts)
