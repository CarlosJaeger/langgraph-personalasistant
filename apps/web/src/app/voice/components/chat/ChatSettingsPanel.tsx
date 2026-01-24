// components/chat/ChatSettingsPanel.tsx
"use client";

import OutputModeSelect, { OutputMode } from "../OutputModeSelect";
import DeviceSelect from "../DeviceSelect";

export default function ChatSettingsPanel(props: {
  outputMode: OutputMode;
  setOutputMode: (v: OutputMode) => void;
  devices: { deviceId: string; label: string }[];
  selectedDeviceId: string;
  setSelectedDeviceId: (v: string) => void;
  disabled: boolean;
  supportsRecorder: boolean;
}) {
  return (
    <div className="chat-settings">
      <div className="chat-settings-inner">
        <OutputModeSelect
          value={props.outputMode}
          onChange={props.setOutputMode}
          disabled={props.disabled}
        />
        <DeviceSelect
          devices={props.devices}
          selectedDeviceId={props.selectedDeviceId}
          onChange={props.setSelectedDeviceId}
          disabled={props.disabled}
          supportsRecorder={props.supportsRecorder}
        />
      </div>
    </div>
  );
}
