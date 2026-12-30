# نغم AI — خادم الـ Backend (FastAPI + Docker)

مشروع خادم جاهز للربط المباشر مع حزمة الـ JSON القادمة من واجهة **نغم AI** (`arabic_music_studio.html`)، ومهيأ للنشر على RunPod مع نموذج **ACE-Step 1.5**.

## التشغيل المحلي السريع (بدون GPU)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

أو عبر Docker:
```bash
docker compose up --build
```

## اختبار الـ API
```bash
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "ACE-Step-1.5-Turbo",
    "preprocessing": { "language": "ar", "dialect": "مصري", "auto_tashkeel": true, "maqam_scale": "bayati" },
    "prompt": "oud and qanun accents",
    "lyrics": "يا ليل يا عين\nوالهوى بينادينا",
    "bpm": 96,
    "duration_seconds": 90
  }'
```

ثم افحص حالة الطلب عبر:
```bash
curl http://localhost:8000/api/v1/jobs/<JOB_ID>
```

## النشر على RunPod
1. أنشئ Pod ببطاقة RTX 3090 أو RTX 4090 (24GB VRAM) مع Persistent Volume لتخزين أوزان النموذج والمقاطع.
2. ثبّت حزمة **ACE-Step 1.5** داخل الحاوية واربط استدعاء `ACEStepPipeline` داخل `app/engine.py`.
3. غيّر `ENGINE_MODE=acestep` في متغيرات البيئة واضبط `CORS_ORIGINS` على نطاق واجهتك فقط.
4. عند التوسع، انقل `JOBS` إلى **Redis** والـ workers إلى **Celery** مع رفع ملفات WAV/MP3 إلى S3 أو Cloudflare R2.
