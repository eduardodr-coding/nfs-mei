export function formatBRL(valor) {
  const numero = typeof valor === "string" ? parseFloat(valor) : valor;
  if (Number.isNaN(numero)) return "R$ 0,00";
  return numero.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export function formatDataBR(isoDate) {
  const [ano, mes, dia] = isoDate.split("-");
  return `${dia}/${mes}/${ano}`;
}

const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

export function competenciaLabel(competenciaYYYYMM) {
  const [ano, mes] = competenciaYYYYMM.split("-");
  return `${MESES[parseInt(mes, 10) - 1]}/${ano}`;
}

export function diasRestantes(isoDate) {
  const hoje = new Date();
  hoje.setHours(0, 0, 0, 0);
  const alvo = new Date(`${isoDate}T00:00:00`);
  return Math.round((alvo - hoje) / (1000 * 60 * 60 * 24));
}
