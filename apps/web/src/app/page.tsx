import Link from "next/link";

export default function HomePage() {
  return (
    <div className="card">
      <h1>Agent Voice</h1>
      <p>Interfaz de voz para el agente (STT + Chat + TTS).</p>
      <Link href="/voice">Ir a /voice</Link>
    </div>
  );
}
