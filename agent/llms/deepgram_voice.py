import os
from typing import Optional
from deepgram import AsyncDeepgramClient

_dg_client: AsyncDeepgramClient | None = None

def get_deepgram_client() -> AsyncDeepgramClient:
    global _dg_client
    if _dg_client is None:
        if not (os.getenv("DEEPGRAM_TOKEN") or os.getenv("DEEPGRAM_API_KEY")):
            raise RuntimeError("Falta DEEPGRAM_API_KEY o DEEPGRAM_TOKEN")
        _dg_client = AsyncDeepgramClient()
    return _dg_client

# Transcripcion de voz a texto
async def stt_transcribe_bytes(
    audio_bytes: bytes,
    mimetype: Optional[str] = None,
    *,
    model: Optional[str] = None,
    language: Optional[str] = None,
    smart_format: bool = True,
    punctuate: bool = True,
) -> str:
    client = get_deepgram_client()
    stt_model = model or os.getenv("DEEPGRAM_STT_MODEL", "nova-3")

    resp = await client.listen.v1.media.transcribe_file(
        request=audio_bytes,
        model=stt_model,
        mimetype=mimetype,
        language=language,
        smart_format=smart_format,
        punctuate=punctuate,
    )

    try:
        return (resp.results.channels[0].alternatives[0].transcript or "").strip()
    except Exception:
        return ""

# Generar audio a partir de texto
async def tts_generate_bytes(
    text: str,
    *,
    model: Optional[str] = None,
    encoding: Optional[str] = None,
    container: Optional[str] = None,
    sample_rate: Optional[int] = None,
    bit_rate: Optional[int] = None,
) -> bytes:
    client = get_deepgram_client()
    tts_model = model or os.getenv("DEEPGRAM_TTS_MODEL", "aura-asteria-en")

    kwargs: dict = {"text": text, "model": tts_model}
    if encoding:
        kwargs["encoding"] = encoding
    if container:
        kwargs["container"] = container
    if sample_rate:
        kwargs["sample_rate"] = sample_rate
    if bit_rate:
        kwargs["bit_rate"] = bit_rate

    resp = await client.speak.v1.audio.generate(**kwargs)
    return resp.stream.getvalue()
