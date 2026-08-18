import { formatBRL } from "../format";

export default function FaturamentoCard({ ano, faturamento, teto, percentual }) {
  const pct = parseFloat(percentual);
  const larguraBarra = Math.min(pct, 100);
  const emAlerta = pct >= 80;

  return (
    <section className="paper-panel rounded-sm p-6">
      <div className="flex items-baseline justify-between">
        <h2 className="font-mono text-xs tracking-[0.15em] uppercase text-caderneta-tinta-suave">
          Faturamento acumulado — {ano}
        </h2>
        {emAlerta && (
          <span className="font-mono text-xs uppercase tracking-wide px-2 py-0.5 border border-caderneta-carimbo text-caderneta-carimbo rotate-[-2deg] rounded-sm">
            {pct >= 100 ? "teto estourado" : "acima de 80%"}
          </span>
        )}
      </div>

      <p className="font-serif text-5xl font-semibold mt-2 tabular-nums">
        {formatBRL(faturamento)}
      </p>

      <div className="mt-5">
        <div className="h-3 w-full bg-caderneta-bg rounded-full border border-caderneta-linha overflow-hidden">
          <div
            className="h-full rounded-full transition-[width] duration-500"
            style={{
              width: `${larguraBarra}%`,
              backgroundColor: emAlerta ? "var(--color-caderneta-carimbo)" : "var(--color-caderneta-verde)",
            }}
          />
        </div>
        <div className="flex justify-between mt-2 font-mono text-xs text-caderneta-tinta-suave">
          <span>{percentual}% do teto</span>
          <span>teto {formatBRL(teto)}</span>
        </div>
      </div>
    </section>
  );
}
