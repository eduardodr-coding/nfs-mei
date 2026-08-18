import { useEffect, useState } from "react";
import { api } from "../api";

const CAMPOS_CLIENTE = { nome: "", cnpj_cpf: "", email: "" };
const CAMPOS_SERVICO = { cliente_id: "", descricao: "", codigo_lc116: "", valor: "", dia_do_mes: "" };

export default function CadastroForm({ onCadastrado }) {
  const [aberto, setAberto] = useState(false);
  const [clientes, setClientes] = useState([]);
  const [novoCliente, setNovoCliente] = useState(CAMPOS_CLIENTE);
  const [novoServico, setNovoServico] = useState(CAMPOS_SERVICO);
  const [salvando, setSalvando] = useState(false);
  const [erro, setErro] = useState(null);

  useEffect(() => {
    if (aberto) recarregarClientes();
  }, [aberto]);

  async function recarregarClientes() {
    try {
      setClientes(await api.listClientes());
    } catch (e) {
      setErro(e.message);
    }
  }

  async function salvarCliente(evento) {
    evento.preventDefault();
    setSalvando(true);
    setErro(null);
    try {
      await api.createCliente(novoCliente);
      setNovoCliente(CAMPOS_CLIENTE);
      await recarregarClientes();
    } catch (e) {
      setErro(e.message);
    } finally {
      setSalvando(false);
    }
  }

  async function salvarServico(evento) {
    evento.preventDefault();
    setSalvando(true);
    setErro(null);
    try {
      await api.createServico({
        ...novoServico,
        cliente_id: parseInt(novoServico.cliente_id, 10),
        dia_do_mes: parseInt(novoServico.dia_do_mes, 10),
      });
      setNovoServico(CAMPOS_SERVICO);
      onCadastrado();
    } catch (e) {
      setErro(e.message);
    } finally {
      setSalvando(false);
    }
  }

  if (!aberto) {
    return (
      <button
        onClick={() => setAberto(true)}
        className="font-mono text-xs uppercase tracking-wide text-caderneta-tinta-suave hover:text-caderneta-tinta underline underline-offset-4"
      >
        + cadastrar cliente ou serviço recorrente
      </button>
    );
  }

  return (
    <section className="paper-panel rounded-sm p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="font-mono text-xs tracking-[0.15em] uppercase text-caderneta-tinta-suave">
          Novo cadastro
        </h2>
        <button
          onClick={() => setAberto(false)}
          className="font-mono text-xs text-caderneta-tinta-suave hover:text-caderneta-tinta"
        >
          fechar
        </button>
      </div>

      {erro && <p className="text-caderneta-carimbo text-sm mb-3">{erro}</p>}

      <div className="grid md:grid-cols-2 gap-6">
        <form onSubmit={salvarCliente} className="space-y-2">
          <p className="text-sm font-medium">Cliente</p>
          <input
            required
            placeholder="Nome / razão social"
            value={novoCliente.nome}
            onChange={(e) => setNovoCliente({ ...novoCliente, nome: e.target.value })}
            className="w-full border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
          />
          <input
            required
            placeholder="CNPJ ou CPF"
            value={novoCliente.cnpj_cpf}
            onChange={(e) => setNovoCliente({ ...novoCliente, cnpj_cpf: e.target.value })}
            className="w-full border border-caderneta-linha rounded-sm px-3 py-2 text-sm font-mono bg-caderneta-bg"
          />
          <input
            required
            type="email"
            placeholder="E-mail"
            value={novoCliente.email}
            onChange={(e) => setNovoCliente({ ...novoCliente, email: e.target.value })}
            className="w-full border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
          />
          <button
            type="submit"
            disabled={salvando}
            className="font-mono text-xs uppercase tracking-wide px-3 py-2 rounded-sm bg-caderneta-tinta text-caderneta-bg hover:bg-caderneta-verde transition-colors disabled:opacity-50"
          >
            salvar cliente
          </button>
        </form>

        <form onSubmit={salvarServico} className="space-y-2">
          <p className="text-sm font-medium">Serviço recorrente</p>
          <select
            required
            value={novoServico.cliente_id}
            onChange={(e) => setNovoServico({ ...novoServico, cliente_id: e.target.value })}
            className="w-full border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
          >
            <option value="">Selecione o cliente…</option>
            {clientes.map((c) => (
              <option key={c.id} value={c.id}>
                {c.nome}
              </option>
            ))}
          </select>
          <input
            required
            placeholder="Descrição do serviço"
            value={novoServico.descricao}
            onChange={(e) => setNovoServico({ ...novoServico, descricao: e.target.value })}
            className="w-full border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
          />
          <div className="grid grid-cols-3 gap-2">
            <input
              required
              placeholder="Cód. LC116"
              value={novoServico.codigo_lc116}
              onChange={(e) => setNovoServico({ ...novoServico, codigo_lc116: e.target.value })}
              className="border border-caderneta-linha rounded-sm px-3 py-2 text-sm font-mono bg-caderneta-bg"
            />
            <input
              required
              type="number"
              step="0.01"
              min="0"
              placeholder="Valor"
              value={novoServico.valor}
              onChange={(e) => setNovoServico({ ...novoServico, valor: e.target.value })}
              className="border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
            />
            <input
              required
              type="number"
              min="1"
              max="28"
              placeholder="Dia"
              value={novoServico.dia_do_mes}
              onChange={(e) => setNovoServico({ ...novoServico, dia_do_mes: e.target.value })}
              className="border border-caderneta-linha rounded-sm px-3 py-2 text-sm bg-caderneta-bg"
            />
          </div>
          <button
            type="submit"
            disabled={salvando || clientes.length === 0}
            className="font-mono text-xs uppercase tracking-wide px-3 py-2 rounded-sm bg-caderneta-tinta text-caderneta-bg hover:bg-caderneta-verde transition-colors disabled:opacity-50"
          >
            salvar serviço
          </button>
          {clientes.length === 0 && (
            <p className="text-xs text-caderneta-tinta-suave">cadastre um cliente primeiro</p>
          )}
        </form>
      </div>
    </section>
  );
}
