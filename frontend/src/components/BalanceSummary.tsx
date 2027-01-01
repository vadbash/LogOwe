import type { CurrencyCode, GroupSummary } from "../types";
import { formatCurrency } from "../utils/currency";

interface BalanceSummaryProps {
  summary: GroupSummary;
  currency: CurrencyCode;
}

export function BalanceSummary({ summary, currency }: BalanceSummaryProps) {
  return (
    <section className="card">
      <h2>Balances</h2>
      <ul className="balance-list">
        {summary.balances.map((balance) => (
          <li key={balance.member}>
            <span>{balance.member}</span>
            <strong className={Number(balance.amount) >= 0 ? "positive" : "negative"}>
              {Number(balance.amount) >= 0 ? "gets back " : "owes "}
              {formatCurrency(Math.abs(Number(balance.amount)), currency)}
            </strong>
          </li>
        ))}
      </ul>
    </section>
  );
}
