const BASE_URL = "/api";

async function request(path, options = {}) {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    const detalhe = await response.json().catch(() => ({}));
    throw new Error(detalhe.detail || `Erro ${response.status} em ${path}`);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  getDashboard: () => request("/dashboard"),
  listClientes: () => request("/clientes"),
  createCliente: (dados) => request("/clientes", { method: "POST", body: JSON.stringify(dados) }),
  listServicos: () => request("/servicos"),
  createServico: (dados) => request("/servicos", { method: "POST", body: JSON.stringify(dados) }),
  getRascunho: (servicoId, competencia) => request(`/servicos/${servicoId}/rascunho/${competencia}`),
  confirmarNota: (servicoId, competencia) =>
    request(`/servicos/${servicoId}/confirmar/${competencia}`, { method: "POST" }),
};
