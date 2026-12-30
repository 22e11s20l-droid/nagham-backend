from typing import Tuple

MAQAM_HINTS = {
    "bayati": "Bayati maqam (Arabic quarter-tone microtonal feel, D tonic)",
    "rast": "Rast maqam (traditional Arabic scale, uplifting quarter-tone)",
    "hijaz": "Hijaz maqam (dramatic Middle Eastern augmented second interval)",
    "nahawand": "Nahawand maqam (romantic minor Eastern phrasing)",
    "kurd": "Kurd maqam (modern Arabic pop scale)",
    "ajam": "Ajam maqam (bright major Arabic phrasing)",
    "saba": "Saba maqam (melancholic soulful Arabic scale)",
}


def ensure_structure_tags(lyrics: str) -> str:
    text = lyrics.strip()
    if "[Verse]" in text or "[Chorus]" in text:
        return text
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return text
    mid = max(1, (len(lines) + 1) // 2)
    verse = "\n".join(lines[:mid])
    chorus = "\n".join(lines[mid:]) if len(lines) > mid else lines[0]
    return f"[Verse]\n{verse}\n\n[Chorus]\n{chorus}"


def apply_optional_tashkeel(lyrics: str, enabled: bool) -> str:
    """
    نقطة ربط (Hook) لنموذج تشكيل تلقائي خارجي (مثل Mishkal أو CAMeL Tools أو LLM).
    حاليًا تُعيد النص كما هو للحفاظ على عدم إضافة تبعيات ثقيلة في النسخة الأساسية.
    """
    if not enabled:
        return lyrics
    return lyrics


def prepare_arabic_job(
    raw_lyrics: str,
    user_prompt: str,
    dialect: str,
    maqam_scale: str,
    auto_tashkeel: bool,
) -> Tuple[str, str]:
    structured = ensure_structure_tags(raw_lyrics)
    final_lyrics = apply_optional_tashkeel(structured, auto_tashkeel)
    maqam_desc = MAQAM_HINTS.get(maqam_scale, MAQAM_HINTS["bayati"])
    parts = [p.strip() for p in [user_prompt, f"Arabic {dialect} vocals", maqam_desc] if p.strip()]
    normalized_prompt = ", ".join(parts)
    return normalized_prompt, final_lyrics
