import type { CurrencyCode, Settlement } from "../types";
import { formatCurrency } from "../utils/currency";

interface SettlementListProps {
  settlements: Settlement[];
  currency: CurrencyCode;
}

export function SettlementList({ settlements, currency }: SettlementListProps) {
  return (
    <section className="card">
      <h2>Suggested settlements</h2>
      {settlements.length ? (
        <ul className="settlement-list">
          {settlements.map((settlement, index) => (
            <li key={`${settlement.payer}-${settlement.recipient}-${index}`}>
              <strong>{settlement.payer}</strong> pays{" "}
              <strong>{settlement.recipient}</strong>{" "}
              <strong>{formatCurrency(settlement.amount, currency)}</strong>
            </li>
          ))}
        </ul>
      ) : (
        <p className="muted">Everyone is settled up.</p>
      )}
    </section>
  );
}
