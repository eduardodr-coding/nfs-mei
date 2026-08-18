import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import Header from "./components/Header";
import FaturamentoCard from "./components/FaturamentoCard";
import DasCard from "./components/DasCard";
import ServicosMesList from "./components/ServicosMesList";
import CadastroForm from "./components/CadastroForm";

export default function App() {
  const [dashboard, setDashboard] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState(null);
  const [aviso, setAviso] = useState(null);

  const carregarDashboard = useCallback(async () => {
    try {
      setErro(null);
      setDashboard(await api.getDashboard());
    } catch (e) {
      setErro(e.message);
    } finally {
      setCarregando(false);
    }
  }, []);

  useEffect(() => {
    carregarDashboard();
  }, [carregarDashboard]);

  function mostrarAviso(texto) {
    setAviso(texto);
    setTimeout(() => setAviso(null), 3000);
  }

  async function handleConfirmado(servicoId) {
    setDashboard((atual) => ({
      ...atual,
      servicos_mes_atual: atual.servicos_mes_atual.map((s) =>
        s.servico_id === servicoId ? { ...s, status: "confirmada" } : s,
      ),
    }));
    mostrarAviso("Rascunho copiado e nota confirmada.");
    carregarDashboard();
  }

  return (
    <div className="min-h-screen px-4 py-10 md:py-16">
      <div className="mx-auto max-w-4xl">
        <Header />

        {aviso && (
          <div className="mb-6 font-mono text-sm px-4 py-3 rounded-sm bg-caderneta-verde-suave text-caderneta-verde border border-caderneta-verde/30">
            {aviso}
          </div>
        )}

        {carregando && <p className="text-caderneta-tinta-suave">Carregando…</p>}

        {erro && !carregando && (
          <p className="text-caderneta-carimbo">
            Não consegui falar com a API: {erro}. Confira se o backend está rodando.
          </p>
        )}

        {dashboard && (
          <div className="space-y-6">
            <div className="grid md:grid-cols-2 gap-6">
              <FaturamentoCard
                ano={dashboard.ano}
                faturamento={dashboard.faturamento_acumulado}
                teto={dashboard.teto_mei_anual}
                percentual={dashboard.percentual_teto}
              />
              <DasCard proximaData={dashboard.proxima_data_das} valorDas={dashboard.valor_das_mei} />
            </div>

            <ServicosMesList
              servicos={dashboard.servicos_mes_atual}
              onConfirmado={handleConfirmado}
            />

            <CadastroForm onCadastrado={carregarDashboard} />
          </div>
        )}
      </div>
    </div>
  );
}
