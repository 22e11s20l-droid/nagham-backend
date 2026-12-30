from typing import Optional
from pydantic import BaseModel, Field


class PreprocessingConfig(BaseModel):
    language: str = Field(default="ar")
    dialect: str = Field(default="مصري")
    auto_tashkeel: bool = Field(default=True)
    maqam_scale: str = Field(default="bayati")


class GenerateRequest(BaseModel):
    model: str = Field(default="ACE-Step-1.5-Turbo")
    preprocessing: PreprocessingConfig = Field(default_factory=PreprocessingConfig)
    prompt: str = Field(default="")
    lyrics: str = Field(..., min_length=1)
    bpm: int = Field(default=96, ge=50, le=200)
    duration_seconds: int = Field(default=90, ge=10, le=600)
    output_format: str = Field(default="wav_48khz")


class JobCreatedResponse(BaseModel):
    job_id: str
    status: str
    normalized_prompt: str
    normalized_lyrics: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: int
    audio_url: Optional[str] = None
    error: Optional[str] = None
    engine_mode: str
