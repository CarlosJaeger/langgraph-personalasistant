"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { Status } from "../components/StatusStepper";

// Funcion para conocer el mimeType soportado
function pickMimeType(): string | undefined {
  if (typeof window === "undefined" || !("MediaRecorder" in window)) return undefined;

  const preferred = [
    "audio/mp4;codecs=mp4a.40.2",
    "audio/mp4",
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/ogg;codecs=opus",
    "audio/ogg",
  ];

  for (const mt of preferred) {
    if (MediaRecorder.isTypeSupported(mt)) return mt;
  }
  return undefined;
}
// Funcion para conocer la extension del archivo a guardar
function filenameForMime(mime: string) {
  if (mime.includes("mp4")) return "audio.mp4";
  if (mime.includes("ogg")) return "audio.ogg";
  return "audio.webm";
}

type AudioDevice = { deviceId: string; label: string };
// TimeRef seteado a 30 segundos
export function useAudioRecorder(opts: {
  maxMs: number;
  onStatus: (s: Status) => void;
  onError: (msg: string) => void;
  onAudio: (blob: Blob, filename: string) => Promise<void>;
}) {
  const [supportsRecorder, setSupportsRecorder] = useState(false);
  const [devices, setDevices] = useState<AudioDevice[]>([]);
  const [selectedDeviceId, setSelectedDeviceId] = useState<string>("");

  const recorderRef = useRef<MediaRecorder | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const timerRef = useRef<number | null>(null);
  // Verifica si el navegador soporta MediaRecorder y getUserMedia
  useEffect(() => {
    const ok =
      typeof window !== "undefined" &&
      "MediaRecorder" in window &&
      !!navigator.mediaDevices?.getUserMedia;

    setSupportsRecorder(ok);
  }, []);
  // Funcion cleanup para limpiar todo al detener la grabacion , tiempo, stream, recorder y chunks
  const cleanup = useCallback(() => {
    if (timerRef.current) window.clearTimeout(timerRef.current);
    timerRef.current = null;

    recorderRef.current = null;

    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
    }
    streamRef.current = null;

    chunksRef.current = [];
  }, []);
  // Llama al cleanup cuando el componente se desmonta
  useEffect(() => cleanup, [cleanup]);

  // Funcion para inicializar los dispositivos de audio disponibles, ademas de listar y seleccionar el primero si no hay uno seleccionado
  const initDevices = useCallback(async () => {
    if (!navigator.mediaDevices?.enumerateDevices) return;

    try {
      const list = await navigator.mediaDevices.enumerateDevices();
      const mics = list
        .filter((d) => d.kind === "audioinput")
        .map((d, i) => ({
          deviceId: d.deviceId,
          label: d.label?.trim() ? d.label : `Micrófono ${i + 1}`,
        }));

      setDevices(mics);

      if (!selectedDeviceId && mics[0]?.deviceId) {
        setSelectedDeviceId(mics[0].deviceId);
      }
    } catch {
      setDevices([]);
    }
  }, [selectedDeviceId]);

  // Funcion para asegurar el permiso de uso del microfono
  const ensurePermission = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) return false;
    try {
      const s = await navigator.mediaDevices.getUserMedia({ audio: true });
      s.getTracks().forEach((t) => t.stop());
      return true;
    } catch (e) {
      opts.onError((e as Error).message || "Permiso de micrófono denegado.");
      return false;
    }
  }, [opts]);

  // Funcion para iniciar la grabacion, verifica permisos, inicializa dispositivos, crea el MediaRecorder y maneja eventos
  const start = useCallback(async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      opts.onError("No hay acceso a micrófono en este navegador.");
      return;
    }
    if (!supportsRecorder) {
      opts.onError("MediaRecorder no está disponible en este navegador.");
      return;
    }

    opts.onStatus("recording");
    // Inicia la grabacion, se llama a ensurePermission e initDevices
    try {
      const ok = await ensurePermission();
      if (!ok) return;

      await initDevices();

      const constraints: MediaStreamConstraints = selectedDeviceId
        ? { audio: { deviceId: { exact: selectedDeviceId } } }
        : { audio: true };

      const stream = await navigator.mediaDevices.getUserMedia(constraints);
      streamRef.current = stream;

      const mimeType = pickMimeType();
      const recorder = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
      recorderRef.current = recorder;
      chunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunksRef.current.push(event.data);
      };

      recorder.onerror = () => {
        opts.onError("Error interno del recorder.");
        cleanup();
      };
      //Funcion stop, al detener la grabacion se sube el audio y se realiza el cleanup
      recorder.onstop = async () => {
        try {
          opts.onStatus("uploading");

          const mt = recorder.mimeType || "audio/webm";
          const blob = new Blob(chunksRef.current, { type: mt });
          const filename = filenameForMime(mt);

          cleanup();
          await opts.onAudio(blob, filename);
        } catch (e) {
          cleanup();
          opts.onError((e as Error).message);
        }
      };
    // Inicia la grabacion y el timer para el maximo tiempo permitido
      recorder.start();
      timerRef.current = window.setTimeout(() => stop(), opts.maxMs);
    } catch (e) {
      cleanup();
      const msg = (e as Error).message || "No se pudo iniciar la grabación.";
      opts.onError(msg);
    }
  }, [cleanup, ensurePermission, initDevices, opts, selectedDeviceId, supportsRecorder]);

  const stop = useCallback(() => {
    if (timerRef.current) window.clearTimeout(timerRef.current);
    timerRef.current = null;

    recorderRef.current?.stop();
    streamRef.current?.getTracks().forEach((t) => t.stop());
  }, []);

  return {
    supportsRecorder,
    devices,
    selectedDeviceId,
    setSelectedDeviceId,
    initDevices,
    ensurePermission,
    start,
    stop,
  };
}
