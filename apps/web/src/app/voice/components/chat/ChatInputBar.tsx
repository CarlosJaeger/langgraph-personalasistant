// components/chat/ChatInputBar.tsx
"use client";

import { MicIcon, SendIcon } from "../icons";

export default function ChatInputBar({
  value,
  onChange,
  onSend,
  onMic,
  micActive,
  disabled,
  micDisabled,
  sendDisabled,
  helperText,
}: {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  onMic: () => void;
  micActive: boolean;
  disabled: boolean;
  micDisabled?: boolean;
  sendDisabled?: boolean;
  helperText?: string;
}) {
  return (
    <div className="chat-inputbar">
      <div className="chat-input-inner">
        <div className="chat-input-shell">
          <input
            className="chat-input"
            placeholder="Escribe tu pregunta..."
            value={value}
            onChange={(e) => onChange(e.target.value)}
            disabled={disabled}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                if (!sendDisabled) onSend();
              }
            }}
          />

          <button
            type="button"
            onClick={onMic}
            disabled={micDisabled}
            className="icon-button"
            aria-label={micActive ? "Detener grabacion" : "Iniciar grabacion"}
            title={micActive ? "Detener" : "Grabar"}
          >
            <span className={micActive ? "pulse" : ""}>
              <MicIcon />
            </span>
          </button>

          <button
            type="button"
            onClick={onSend}
            disabled={sendDisabled}
            className="icon-button icon-button--primary"
            aria-label="Enviar"
            title="Enviar"
          >
            <SendIcon />
          </button>
        </div>

        {helperText && <div className="chat-input-helper">{helperText}</div>}
      </div>
    </div>
  );
}
