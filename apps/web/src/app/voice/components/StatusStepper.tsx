"use client";

export type Status =
  | "idle"
  | "recording"
  | "uploading"
  | "transcribing"
  | "thinking"
  | "speaking"
  | "error";

const STEPS: { key: Status; label: string }[] = [
  { key: "recording", label: "Grabando" },
  { key: "uploading", label: "Subiendo" },
  { key: "transcribing", label: "Transcribiendo" },
  { key: "thinking", label: "Pensando" },
  { key: "speaking", label: "Voz" },
];

function idx(status: Status) {
  return STEPS.findIndex((s) => s.key === status);
}

export default function StatusStepper({ status }: { status: Status }) {
  const i = idx(status);

  return (
    <div className="flex gap-2">
      {STEPS.map((s, k) => {
        const done = i > k;
        const active = i === k;
        const off = i === -1;

        return (
          <div key={s.key} className="flex-1">
            <div
              className={[
                "h-2 rounded-full border",
                off ? "opacity-30" : done ? "opacity-100" : active ? "opacity-90" : "opacity-50",
              ].join(" ")}
            />
            <div className={["mt-1 text-[11px] text-center", off ? "opacity-50" : ""].join(" ")}>
              {s.label}
            </div>
          </div>
        );
      })}
    </div>
  );
}
