import { formatBRL, formatDataBR, diasRestantes } from "../format";

export default function DasCard({ proximaData, valorDas }) {
  const dias = diasRestantes(proximaData);
  const urgente = dias <= 5;

  return (
    <section className="paper-panel rounded-sm p-6">
      <h2 className="font-mono text-xs tracking-[0.15em] uppercase text-caderneta-tinta-suave">
        Próxima guia DAS
      </h2>

      <p className="font-mono text-3xl font-medium mt-2 tabular-nums">{formatDataBR(proximaData)}</p>

      <p
        className={`font-mono text-sm mt-1 ${urgente ? "text-caderneta-carimbo font-semibold" : "text-caderneta-tinta-suave"}`}
      >
        {dias < 0
          ? "vencida"
          : dias === 0
            ? "vence hoje"
            : `faltam ${dias} dia${dias === 1 ? "" : "s"}`}
      </p>

      <div className="ledger-rule my-4" />

      <div className="flex justify-between items-baseline">
        <span className="font-mono text-xs uppercase tracking-wide text-caderneta-tinta-suave">
          Valor da guia
        </span>
        <span className="font-serif text-2xl font-semibold">{formatBRL(valorDas)}</span>
      </div>
    </section>
  );
}
