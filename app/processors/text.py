from pathlib import Path

from app.processors.base import BaseProcessor


class TextProcessor(BaseProcessor):
    SUPPORTED_EXTENSIONS = {
        ".txt", ".md", ".csv", ".json", ".py", ".js", ".ts",
        ".html", ".css", ".xml", ".yaml", ".yml", ".ini", ".cfg", ".log",
    }

    def process(self, file_path: str) -> str:
        path = Path(file_path)
        encoding = "utf-8"
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            for enc in ["latin-1", "cp1252", "iso-8859-1"]:
                try:
                    return path.read_text(encoding=enc)
                except UnicodeDecodeError:
                    continue
            return path.read_text(encoding="utf-8", errors="replace")
