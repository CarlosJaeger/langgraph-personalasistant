const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export type ChatPayload = {
  userId: string;
  text: string;
  channel?: string;
};

// Funcion para enviar audio a la API y obtener el texto transcrito
export async function stt(audio: Blob, filename: string): Promise<string> {
  const form = new FormData();
  form.append("audio", audio, filename);
  const res = await fetch(`${API_BASE}/voice/stt`, {
    method: "POST",
    body: form
  });
  if (!res.ok) {
    throw new Error(`STT failed: ${res.status}`);
  }
  const data = (await res.json()) as { text: string };
  return data.text || "";
}

//1.- Funcion para enviar un mensaje de chat a la API y obtener una respuesta
export async function chat(payload: ChatPayload): Promise<string> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      user_id: payload.userId,
      text: payload.text,
      channel: payload.channel ?? "api"
    })
  });
  if (!res.ok) {
    throw new Error(`Chat failed: ${res.status}`);
  }
  const data = (await res.json()) as { result: string };
  return data.result || "";
}

// Funcion para enviar texto a la API y obtener un audio sintetizado
export async function tts(text: string, voice?: string): Promise<Blob> {
  const res = await fetch(`${API_BASE}/voice/tts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, voice })
  });
  if (!res.ok) {
    throw new Error(`TTS failed: ${res.status}`);
  }
  return res.blob();
}
