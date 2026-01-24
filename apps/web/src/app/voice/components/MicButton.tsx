"use client";

function MicIcon({ size = 28 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill="currentColor"
        d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3Zm5-3a1 1 0 1 1 2 0a7 7 0 0 1-6 6.92V20h2a1 1 0 1 1 0 2H9a1 1 0 1 1 0-2h2v-2.08A7 7 0 0 1 5 11a1 1 0 1 1 2 0a5 5 0 0 0 10 0Z"
      />
    </svg>
  );
}

export default function MicButton(props: {
  recording: boolean;
  disabled: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={props.onClick}
      disabled={props.disabled}
      className={[
        "h-20 w-20 rounded-full border shadow-sm transition active:scale-95",
        "flex items-center justify-center",
        props.disabled ? "opacity-50 cursor-not-allowed" : "",
      ].join(" ")}
      aria-label={props.recording ? "Detener grabación" : "Iniciar grabación"}
    >
      <span className={props.recording ? "animate-pulse" : ""}>
        <MicIcon size={30} />
      </span>
    </button>
  );
}
