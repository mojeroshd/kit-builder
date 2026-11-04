from __future__ import annotations

from langdetect import DetectorFactory, LangDetectException, detect_langs

DetectorFactory.seed = 0


def normalize(code: str | None) -> str | None:
    if not code:
        return None
    return code.lower().split("-")[0].split("_")[0]


def detect_language(
    video: dict, caption_languages: list[str] | None, min_chars: int = 30
) -> tuple[str | None, str, float | None]:
    audio = normalize(video.get("default_audio_language"))
    if audio:
        return audio, "defaultAudioLanguage", 1.0
    default = normalize(video.get("default_language"))
    if default:
        return default, "defaultLanguage", 0.98
    if caption_languages:
        langs = [normalize(x) for x in caption_languages if normalize(x)]
        if langs:
            if "en" in langs:
                return "en", "captionMetadata", 0.95
            return langs[0], "captionMetadata", 0.85
    text = f"{video.get('title') or ''}. {video.get('description') or ''}".strip()
    if len(text) < min_chars:
        return None, "unknown", None
    try:
        guesses = detect_langs(text)
        if not guesses:
            return None, "unknown", None
        return normalize(guesses[0].lang), "titleDescription", float(guesses[0].prob)
    except LangDetectException:
        return None, "unknown", None
