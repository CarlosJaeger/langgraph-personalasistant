from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from agent.runtime import create_runtime
from .chat import router as chat_router
from .voice import router as voice_router

def create_app() -> FastAPI:
    env_path = Path(__file__).resolve().parents[2] / "repo" / ".env"
    load_dotenv(env_path)
    app = FastAPI()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Boot del runtime (una vez)
    app.state.runtime = create_runtime()

    app.include_router(chat_router)
    app.include_router(voice_router)

    return app

app = create_app()
