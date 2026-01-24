import os

from fastapi import APIRouter, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel, Field

from agent.llms.deepgram_voice import stt_transcribe_bytes, tts_generate_bytes

router = APIRouter(prefix="/voice", tags=["voice"])

class TTSRequest(BaseModel):
    text: str = Field(min_length=1)
    voice: str | None = None

@router.post("/stt")
async def voice_stt(audio: UploadFile = File(...)):
    audio_bytes = await audio.read()
    mimetype = audio.content_type
    language = os.getenv("DEEPGRAM_STT_LANGUAGE")

    text = await stt_transcribe_bytes(
        audio_bytes,
        mimetype=mimetype,
        language=language,
    )
    return {"text": text}

@router.post("/tts")
async def voice_tts(req: TTSRequest):
    model = req.voice or os.getenv("DEEPGRAM_TTS_MODEL", "aura-asteria-en")

    audio_bytes = await tts_generate_bytes(
        req.text,
        model=model,
    )

    return Response(content=audio_bytes, media_type="audio/mpeg")
