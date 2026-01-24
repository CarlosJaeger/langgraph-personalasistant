"use client";

//Funcion para mostrar la respuesta del agente y el audio sintetizado
export default function ReplyPanel(props: { reply: string; audioUrl: string | null }) {
  return (
    <div>
      <textarea className="w-full rounded-xl border p-3" rows={5} readOnly value={props.reply} />
      {props.audioUrl && <audio controls src={props.audioUrl} className="w-full mt-3" />}
    </div>
  );
}
