// components/chat/ChatLayout.tsx
"use client";

export default function ChatLayout({
  header,
  content,
  inputBar,
}: {
  header?: React.ReactNode;
  content: React.ReactNode;
  inputBar: React.ReactNode;
}) {
  return (
    <div className="app-shell">
      {header && <div className="chat-header">{header}</div>}

      <div className="chat-body">{content}</div>

      <div className="chat-input-dock">{inputBar}</div>
    </div>
  );
}
