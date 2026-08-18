import { useState } from "react";
import { api } from "../api";
import { formatBRL, competenciaLabel } from "../format";

export default function ServicosMesList({ servicos, onConfirmado }) {
  const [copiandoId, setCopiandoId] = useState(null);
  const [erro, setErro] = useState(null);

  async function copiarECconfirmar(servico) {
    setErro(null);
    setCopiandoId(servico.servico_id);
    try {
      const rascunho = await api.getRascunho(servico.servico_id, servico.competencia);
      await navigator.clipboard.writeText(rascunho.texto);
      await api.confirmarNota(servico.servico_id, servico.competencia);
      onConfirmado(servico.servico_id);
    } catch (e) {
      setErro(e.message);
    } finally {
      setCopiandoId(null);
    }
  }

  if (servicos.length === 0) {
    return (
      <section className="paper-panel rounded-sm p-6">
        <h2 className="font-mono text-xs tracking-[0.15em] uppercase text-caderneta-tinta-suave mb-2">
          Serviços do mês
        </h2>
        <p className="text-caderneta-tinta-suave text-sm">
          Nenhum serviço recorrente cadastrado ainda.
        </p>
      </section>
    );
  }

  return (
    <section className="paper-panel rounded-sm p-6">
      <h2 className="font-mono text-xs tracking-[0.15em] uppercase text-caderneta-tinta-suave mb-1">
        Serviços do mês — {competenciaLabel(servicos[0].competencia)}
      </h2>

      {erro && <p className="text-caderneta-carimbo text-sm mt-2">{erro}</p>}

      <ul className="mt-3 divide-y divide-dashed divide-caderneta-linha">
        {servicos.map((servico) => {
          const confirmada = servico.status === "confirmada";
          return (
            <li key={servico.servico_id} className="py-3 flex items-center justify-between gap-4">
              <div className="min-w-0">
                <p className="font-medium text-caderneta-tinta truncate">{servico.cliente_nome}</p>
                <p className="text-sm text-caderneta-tinta-suave truncate">{servico.descricao}</p>
              </div>

              <span className="font-serif text-lg tabular-nums shrink-0">{formatBRL(servico.valor)}</span>

              {confirmada ? (
                <span className="shrink-0 font-mono text-xs uppercase tracking-wide px-2 py-1 rounded-sm bg-caderneta-verde-suave text-caderneta-verde border border-caderneta-verde/30">
                  ✓ confirmada
                </span>
              ) : (
                <button
                  onClick={() => copiarECconfirmar(servico)}
                  disabled={copiandoId === servico.servico_id}
                  className="shrink-0 font-mono text-xs uppercase tracking-wide px-3 py-2 rounded-sm bg-caderneta-tinta text-caderneta-bg hover:bg-caderneta-verde transition-colors disabled:opacity-50"
                >
                  {copiandoId === servico.servico_id ? "copiando…" : "copiar rascunho"}
                </button>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
