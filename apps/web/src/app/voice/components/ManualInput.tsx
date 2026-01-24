"use client";
// Funcion para el input manual de texto, con value como texto
export default function ManualInput(props: {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  disabled: boolean;
}) {
  return (
    <div>
      <div className="text-sm font-medium mb-2">Input manual</div>
      <div className="flex gap-2">
        <input
          className="flex-1 rounded-xl border px-3 py-2"
          placeholder="Pregunta"
          value={props.value}
          onChange={(e) => props.onChange(e.target.value)}
          disabled={props.disabled}
        />
        <button
          className="rounded-xl border px-4 py-2 shadow-sm disabled:opacity-50"
          onClick={props.onSend}
          disabled={props.disabled || !props.value.trim()}
        >
          Enviar
        </button>
      </div>
    </div>
  );
}
