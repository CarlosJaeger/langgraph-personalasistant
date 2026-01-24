"use client";

import { useEffect, useMemo, useState } from "react";
import { chat, stt, tts } from "../../lib/api";
import { useAudioRecorder } from "./hooks/useAudioRecorder";

import { OutputMode } from "./components/OutputModeSelect";
import type { Status } from "./components/StatusStepper";
import ChatLayout from "./components/chat/ChatLayout";
import ChatContent, { ChatMessage } from "./components/chat/ChatContent";
import ChatInputBar from "./components/chat/ChatInputBar";
import ChatSettingsPanel from "./components/chat/ChatSettingsPanel";

const MAX_MS = 30_000;

function getUserId(): string {
  if (typeof window === "undefined") return "anonymous";
  const existing = window.localStorage.getItem("agent_user_id");
  if (existing) return existing;
  const id = window.crypto?.randomUUID?.() ?? `user_${Date.now()}`;
  window.localStorage.setItem("agent_user_id", id);
  return id;
}

function statusLabel(status: Status): string {
  switch (status) {
    case "recording":
      return "🎙️ Grabando…";
    case "uploading":
      return "⏫ Subiendo audio…";
    case "transcribing":
      return "📝 Transcribiendo…";
    case "thinking":
      return "🧠 Pensando…";
    case "speaking":
      return "🔊 Generando voz…";
    case "error":
      return "⚠️ Error";
    default:
      return "";
  }
}

function makeMessageId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `msg_${Date.now()}_${Math.random().toString(16).slice(2)}`;
}

export default function VoiceClient() {
  const [status, setStatus] = useState<Status>("idle");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [manualText, setManualText] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [outputMode, setOutputMode] = useState<OutputMode>("voice");

  const busy = status !== "idle" && status !== "error";
  const recording = status === "recording";

  const statusText = useMemo(() => statusLabel(status), [status]);
  const showTyping =
    status !== "idle" &&
    status !== "error" &&
    status !== "recording";

  function appendMessage(message: Omit<ChatMessage, "id" | "createdAt">) {
    const newMessage: ChatMessage = {
      id: makeMessageId(),
      createdAt: Date.now(),
      ...message,
    };
    setMessages((prev) => [...prev, newMessage].slice(-50));
  }

  const {
    supportsRecorder,
    devices,
    selectedDeviceId,
    setSelectedDeviceId,
    initDevices,
    start,
    stop,
  } = useAudioRecorder({
    maxMs: MAX_MS,
    onStatus: setStatus,
    onError: (msg) => {
      setError(msg);
      setStatus("error");
    },
    onAudio: async (blob, filename) => {
      try {
        setError(null);

        setStatus("transcribing");
        const text = await stt(blob, filename);
        console.log("[STT]", text);
        appendMessage({ role: "user", text });

        setStatus("thinking");
        const replyText = await chat({ userId: getUserId(), text });
        let replyAudioUrl: string | null = null;

        if (outputMode === "voice") {
          setStatus("speaking");
          const audioBlob = await tts(replyText);
          replyAudioUrl = URL.createObjectURL(audioBlob);
        }

        appendMessage({
          role: "assistant",
          text: replyText,
          audioUrl: replyAudioUrl,
        });
        setStatus("idle");
      } catch (e) {
        setError((e as Error).message);
        setStatus("error");
      }
    },
  });

  useEffect(() => {
    initDevices();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function resetError() {
    setError(null);
    setStatus("idle");
  }

  async function sendManual() {
    const text = manualText.trim();
    if (!text) return;

    try {
      setError(null);
      setManualText("");
      appendMessage({ role: "user", text });

      setStatus("thinking");
      const replyText = await chat({ userId: getUserId(), text });
      let replyAudioUrl: string | null = null;

      if (outputMode === "voice") {
        setStatus("speaking");
        const audioBlob = await tts(replyText);
        replyAudioUrl = URL.createObjectURL(audioBlob);
      }

      appendMessage({
        role: "assistant",
        text: replyText,
        audioUrl: replyAudioUrl,
      });
      setStatus("idle");
    } catch (e) {
      setError((e as Error).message);
      setStatus("error");
    }
  }

  const micDisabled = !supportsRecorder || (busy && !recording);
  const sendDisabled = busy || !manualText.trim();

  return (
    <ChatLayout
      header={
        <div className="chat-header-inner">
          <div className="chat-title-row">
            <div>
              <div className="chat-title">Voice</div>
              <div className="chat-subtitle">Asistente conversacional</div>
            </div>
            <span className={`status-pill status-${status}`}>
              {statusText || "Listo"}
            </span>
          </div>
        </div>
      }
      content={
        <main className="chat-main">
          <ChatContent
            messages={messages}
            error={error}
            onResetError={resetError}
            showTyping={showTyping}
          />

          <ChatSettingsPanel
            outputMode={outputMode}
            setOutputMode={setOutputMode}
            devices={devices}
            selectedDeviceId={selectedDeviceId}
            setSelectedDeviceId={setSelectedDeviceId}
            disabled={busy}
            supportsRecorder={supportsRecorder}
          />
        </main>
      }
      inputBar={
        <ChatInputBar
          value={manualText}
          onChange={setManualText}
          onSend={sendManual}
          onMic={recording ? stop : start}
          micActive={recording}
          disabled={busy}
          micDisabled={micDisabled}
          sendDisabled={sendDisabled}
          helperText={
            supportsRecorder
              ? "Consejo: presiona Enter para enviar rapido."
              : "Grabacion no disponible en este navegador. Usa texto."
          }
        />
      }
    />
  );

}
