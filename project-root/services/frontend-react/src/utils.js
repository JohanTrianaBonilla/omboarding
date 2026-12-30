export const splitSkills = (skills) =>
  (skills || "").split(",").map((s) => s.trim()).filter(Boolean);

export const experienceLabel = (experience) => {
  if (!experience) return "Experiencia sin registrar";
  return /^\d+$/.test(experience)
    ? `${experience} ${experience === "1" ? "año" : "años"} de experiencia`
    : experience;
};

export const telUrl = (phone) => `tel:${phone.replace(/[^\d+]/g, "")}`;

// WhatsApp exige el indicativo del país: a un celular colombiano de 10 dígitos se le agrega 57
export const whatsappUrl = (phone) => {
  const digits = phone.replace(/\D/g, "");
  return `https://wa.me/${/^3\d{9}$/.test(digits) ? `57${digits}` : digits}`;
};

export const errorMessage = (err, fallback) => {
  if (!err.response) return "No hay conexión con el servidor. Revisa que el proyecto esté iniciado.";
  const detail = err.response.data?.detail;
  return typeof detail === "string" ? detail : fallback;
};
