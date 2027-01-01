import type { CurrencyCode, Settlement } from "../types";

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
            <li
              className="settlement-row"
              key={`${settlement.payer}-${settlement.recipient}-${index}`}
            >
              <span className="settlement-person">
                <span
                  aria-hidden="true"
                  className={`avatar avatar-tone-${index % 4}`}
                >
                  {settlement.payer.trim().slice(0, 1).toLocaleUpperCase()}
                </span>
                <strong>{settlement.payer}</strong>
              </span>
              <span aria-label="pays" className="settlement-arrow">
                →
              </span>
              <span className="settlement-person">
                <span
                  aria-hidden="true"
                  className={`avatar avatar-tone-${(index + 1) % 4}`}
                >
                  {settlement.recipient.trim().slice(0, 1).toLocaleUpperCase()}
                </span>
                <strong>{settlement.recipient}</strong>
              </span>
              <strong className="settlement-amount">
                {Number(settlement.amount).toFixed(2)} {currency}
              </strong>
            </li>
          ))}
        </ul>
      ) : (
        <p className="muted">Everyone is settled up.</p>
      )}
    </section>
  );
}
