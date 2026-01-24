// components/chat/ChatContent.tsx
"use client";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  audioUrl?: string | null;
  createdAt: number;
};

export default function ChatContent({
  messages,
  error,
  onResetError,
  showTyping,
}: {
  messages: ChatMessage[];
  error: string | null;
  onResetError: () => void;
  showTyping: boolean;
}) {
  return (
    <section className="chat-content">
      {messages.length === 0 && (
        <div className="chat-empty">
          <div className="chat-empty-title">Comienza la conversacion</div>
          <div className="chat-empty-subtitle">
            Escribe una pregunta o graba audio para iniciar.
          </div>
        </div>
      )}

      {messages.map((message) => (
        <div
          key={message.id}
          className={`chat-message chat-message--${message.role}`}
        >
          <div className="chat-message-meta">
            {message.role === "user" ? "Tu" : "Asistente"}
          </div>
          <div className="chat-message-text">{message.text}</div>
          {message.audioUrl && (
            <audio controls src={message.audioUrl} className="chat-audio" />
          )}
        </div>
      ))}

      {showTyping && (
        <div className="chat-message chat-message--assistant chat-message--typing">
          <div className="typing-dots">
            <span />
            <span />
            <span />
          </div>
        </div>
      )}

      {error && (
        <div className="chat-alert">
          <div className="chat-alert-title">Error</div>
          <div className="chat-alert-text">{error}</div>
          <button type="button" className="btn btn-ghost" onClick={onResetError}>
            Volver
          </button>
        </div>
      )}
    </section>
  );
}
