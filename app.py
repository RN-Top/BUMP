import os
import uuid
import shutil
from pathlib import Path
from typing import Optional

import torch
import scipy.io.wavfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from pydub import AudioSegment

# Optional imports with graceful fallback if running on CPU without RVC installed yet
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

try:
    from rvc_python.infer import RVCInference
    HAS_RVC = True
except ImportError:
    HAS_RVC = False

app = FastAPI(title="AI Beat & Vocal Studio")

# Setup directories
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMP_DIR = BASE_DIR / "temp_audio"
MODELS_DIR = BASE_DIR / "models"

for d in [STATIC_DIR, TEMP_DIR, MODELS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/audio", StaticFiles(directory=str(TEMP_DIR)), name="audio")

# Lazy-loaded global models to save RAM/VRAM until needed
music_pipe = None
rvc_engine = None


def get_music_pipeline():
    global music_pipe
    if music_pipe is None:
        if not HAS_TRANSFORMERS:
            raise RuntimeError("transformers library not installed.")
        device = 0 if torch.cuda.is_available() else -1
        # Using facebook/musicgen-small for faster local generation; swap to musicgen-medium for higher fidelity
        music_pipe = pipeline(
            "text-to-audio",
            model="facebook/musicgen-small",
            device=device
        )
    return music_pipe


def get_rvc_engine():
    global rvc_engine
    if rvc_engine is None:
        if not HAS_RVC:
            raise RuntimeError("rvc-python library not installed.")
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        rvc_engine = RVCInference(device=device)
    return rvc_engine


class GenerateBeatRequest(BaseModel):
    prompt: str
    bpm: int = 140
    instruments: list[str] = []
    duration_sec: int = 10


@app.get("/")
async def serve_frontend():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/voice-models")
async def list_voice_models():
    """Lists available custom RVC .pth voice models in the /models folder."""
    models = [f.name for f in MODELS_DIR.glob("*.pth")]
    return {"models": models}


@app.post("/api/generate-beat")
async def generate_beat(req: GenerateBeatRequest):
    """Generates an instrumental track combining panel instrument selections + style prompt."""
    inst_str = ", ".join(req.instruments) if req.instruments else "heavy 808s, crisp hi-hats, ethereal synths"
    full_prompt = f"{req.prompt}. Instrumentation: {inst_str}. Tempo: {req.bpm} BPM. High production quality."

    file_id = f"beat_{uuid.uuid4().hex[:8]}.wav"
    out_path = TEMP_DIR / file_id

    try:
        pipe = get_music_pipeline()
        # MusicGen generates ~50 tokens per second of audio
        max_tokens = int(req.duration_sec * 50)
        output = pipe(full_prompt, forward_params={"max_new_tokens": max_tokens})

        sampling_rate = output["sampling_rate"]
        audio_data = output["audio"][0].T
        scipy.io.wavfile.write(str(out_path), rate=sampling_rate, data=audio_data)

        return {"status": "success", "audio_url": f"/audio/{file_id}", "filename": file_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Beat generation failed: {str(e)}")


@app.post("/api/process-vocals")
async def process_vocals(
    vocal_file: UploadFile = File(...),
    beat_filename: Optional[str] = Form(None),
    voice_model: Optional[str] = Form(None),
    pitch_shift: int = Form(0),
    vocal_gain_db: float = Form(2.0),
    beat_gain_db: float = Form(-2.0)
):
    """
    1. Saves recorded user vocal take.
    2. Optionally converts timbre using a trained RVC voice model.
    3. Mixes converted vocals with the active beat track.
    """
    session_id = uuid.uuid4().hex[:8]
    raw_vocal_path = TEMP_DIR / f"raw_vocal_{session_id}.webm"
    wav_vocal_path = TEMP_DIR / f"clean_vocal_{session_id}.wav"
    converted_vocal_path = TEMP_DIR / f"rvc_vocal_{session_id}.wav"
    final_mix_filename = f"mix_{session_id}.wav"
    final_mix_path = TEMP_DIR / final_mix_filename

    with open
