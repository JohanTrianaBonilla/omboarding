import PageHeader from "../components/PageHeader";

const svelteUrl = import.meta.env.VITE_SVELTE_MF_URL || "http://127.0.0.1:5174";

export default function Microfrontend() {
  return (
    <div>
      <PageHeader title="Resumen" description="Cuántas personas tienes registradas y qué habilidades se repiten más." />
      <iframe className="frame" title="Resumen de candidatos" src={svelteUrl} />
    </div>
  );
}
