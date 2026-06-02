
from app.processors.base import BaseProcessor
from app.config import settings


class AudioProcessor(BaseProcessor):
    SUPPORTED_EXTENSIONS = {".mp3", ".wav", ".m4a", ".webm"}

    def __init__(self):
        self._model = None

    def _get_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel
            self._model = WhisperModel(
                settings.whisper_model_size,
                device="cpu",
                compute_type="int8",
            )
        return self._model

    def _get_audio_duration(self, file_path: str) -> float | None:
        try:
            from mutagen import File
            audio = File(file_path)
            if audio and audio.info:
                return audio.info.length
        except Exception:
            pass
        return None

    def process(self, file_path: str) -> str:
        model = self._get_model()
        segments, info = model.transcribe(file_path)
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text)
        return "\n".join(text_parts)
