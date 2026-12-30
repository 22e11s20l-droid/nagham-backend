import math
import os
import struct
import wave
from pathlib import Path
from app.schemas import GenerateRequest


class MusicEngine:
    def __init__(self) -> None:
        self.mode = os.getenv("ENGINE_MODE", "mock").lower()
        self.output_dir = Path(os.getenv("OUTPUT_DIR", "/tmp/nagham_outputs"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.model_id = os.getenv("MODEL_ID", "ACE-Step/ACE-Step-1.5")
        self._pipeline = None

    def _load_acestep(self):
        if self._pipeline is not None:
            return self._pipeline
        # عند التشغيل على RunPod GPU مع تثبيت ACE-Step 1.5، اربط مسار الاستدلال الفعلي هنا.
        # مثال:
        # from acestep.pipeline_ace_step import ACEStepPipeline
        # self._pipeline = ACEStepPipeline(checkpoint_dir=...)
        raise RuntimeError(
            f"ENGINE_MODE=acestep يتطلب تثبيت حزمة ACE-Step 1.5 وأوزان {self.model_id} داخل حاوية GPU."
        )

    def _write_mock_wav(self, out_path: Path, duration_sec: float = 4.0) -> None:
        sr = 44100
        n_samples = int(sr * duration_sec)
        freq = 293.66  # D4
        with wave.open(str(out_path), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            frames = bytearray()
            for i in range(n_samples):
                t = i / sr
                env = min(1.0, t / 0.05) * max(0.0, 1.0 - (t / duration_sec))
                val = int(12000 * env * math.sin(2 * math.pi * freq * t))
                frames.extend(struct.pack("<h", val))
            wf.writeframes(bytes(frames))

    def generate(self, job_id: str, req: GenerateRequest, prompt: str, lyrics: str) -> str:
        filename = f"{job_id}.wav"
        out_path = self.output_dir / filename

        if self.mode == "mock":
            self._write_mock_wav(out_path, duration_sec=min(6.0, float(req.duration_seconds)))
            return filename

        pipeline = self._load_acestep()
        pipeline(
            prompt=prompt,
            lyrics=lyrics,
            audio_duration=req.duration_seconds,
            save_path=str(out_path),
        )
        return filename
