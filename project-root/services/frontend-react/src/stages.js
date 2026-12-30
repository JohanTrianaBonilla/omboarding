export const STAGES = [
  { id: "nuevo", label: "Nuevo", purpose: "invitar" },
  { id: "contactado", label: "Contactado", purpose: "entrevista" },
  { id: "entrevista", label: "Entrevista", purpose: "oferta" },
  { id: "oferta", label: "Oferta", purpose: "oferta" },
  { id: "contratado", label: "Contratado", purpose: "oferta" },
  { id: "descartado", label: "Descartado", purpose: "descartar" },
];

export const stageLabel = (id) => STAGES.find((stage) => stage.id === id)?.label;
