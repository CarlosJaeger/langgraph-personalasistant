"use client";

export type OutputMode = "text" | "voice";

export default function OutputModeSelect(props: {
  value: OutputMode;
  onChange: (v: OutputMode) => void;
  disabled: boolean;
}) {
  return (
    <div className="control-block">
      <div className="control-label">Modo de salida</div>
      <div className="segmented">
        <button
          type="button"
          onClick={() => props.onChange("voice")}
          disabled={props.disabled}
          className={`segmented-btn ${props.value === "voice" ? "active" : ""}`}
          aria-pressed={props.value === "voice"}
        >
          Texto + Voz
        </button>

        <button
          type="button"
          onClick={() => props.onChange("text")}
          disabled={props.disabled}
          className={`segmented-btn ${props.value === "text" ? "active" : ""}`}
          aria-pressed={props.value === "text"}
        >
          Solo texto
        </button>
      </div>
    </div>
  );
}
