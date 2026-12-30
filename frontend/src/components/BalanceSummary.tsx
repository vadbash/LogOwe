import type { GroupSummary } from "../types";

interface BalanceSummaryProps {
  summary: GroupSummary;
}

export function BalanceSummary({ summary }: BalanceSummaryProps) {
  return (
    <section className="card">
      <h2>Balances</h2>
      <ul className="balance-list">
        {summary.balances.map((balance) => (
          <li key={balance.member}>
            <span>{balance.member}</span>
            <strong className={Number(balance.amount) >= 0 ? "positive" : "negative"}>
              {Number(balance.amount) >= 0 ? "gets back " : "owes "}
              {Math.abs(Number(balance.amount)).toFixed(2)}
            </strong>
          </li>
        ))}
      </ul>
    </section>
  );
}
