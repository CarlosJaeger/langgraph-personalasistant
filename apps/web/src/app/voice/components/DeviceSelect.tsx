"use client";

export default function DeviceSelect(props: {
  devices: { deviceId: string; label: string }[];
  selectedDeviceId: string;
  onChange: (id: string) => void;
  disabled: boolean;
  supportsRecorder: boolean;
}) {
  return (
    <div className="control-block">
      <div className="control-label">Microfono</div>
      <select
        className="select"
        value={props.selectedDeviceId}
        onChange={(e) => props.onChange(e.target.value)}
        disabled={props.disabled || props.devices.length === 0}
      >
        {props.devices.length === 0 ? (
          <option value="">
            {props.supportsRecorder ? "No hay dispositivos" : "No disponible"}
          </option>
        ) : (
          props.devices.map((d) => (
            <option key={d.deviceId} value={d.deviceId}>
              {d.label}
            </option>
          ))
        )}
      </select>
    </div>
  );
}
