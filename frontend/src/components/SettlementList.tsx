import type { Settlement } from "../types";

interface SettlementListProps {
  settlements: Settlement[];
}

export function SettlementList({ settlements }: SettlementListProps) {
  return (
    <section className="card">
      <h2>Suggested settlements</h2>
      {settlements.length ? (
        <ul className="settlement-list">
          {settlements.map((settlement, index) => (
            <li key={`${settlement.payer}-${settlement.recipient}-${index}`}>
              <strong>{settlement.payer}</strong> pays{" "}
              <strong>{settlement.recipient}</strong>{" "}
              <strong>{Number(settlement.amount).toFixed(2)}</strong>
            </li>
          ))}
        </ul>
      ) : (
        <p className="muted">Everyone is settled up.</p>
      )}
    </section>
  );
}
