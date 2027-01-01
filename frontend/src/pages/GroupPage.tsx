import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { Expense, Group, GroupSummary } from "../types";
import { BalanceSummary } from "../components/BalanceSummary";
import { ExpenseForm } from "../components/ExpenseForm";
import { SettlementList } from "../components/SettlementList";
import { formatCurrency } from "../utils/currency";

interface GroupPageProps {
  group: Group;
  onBack: () => void;
}

export function GroupPage({ group, onBack }: GroupPageProps) {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [summary, setSummary] = useState<GroupSummary | null>(null);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [nextExpenses, nextSummary] = await Promise.all([
        api.expenses(group.id),
        api.summary(group.id),
      ]);
      setExpenses(nextExpenses);
      setSummary(nextSummary);
      setError("");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load group details.");
    }
  }, [group.id]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function addExpense(input: Omit<Expense, "id">) {
    await api.createExpense(input);
    await refresh();
  }

  return (
    <main>
      <button className="text-button" onClick={onBack}>← All groups</button>
      <div className="group-heading">
        <div>
          <p className="eyebrow">SHARED SPACE</p>
          <h1>{group.name}</h1>
          <p className="muted">{group.members.join(" · ")}</p>
        </div>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="detail-grid">
        <ExpenseForm group={group} onSubmit={addExpense} />
        <div className="form-stack">
          {summary && <BalanceSummary summary={summary} currency={group.currency} />}
          {summary && (
            <SettlementList
              settlements={summary.settlements}
              currency={group.currency}
            />
          )}
        </div>
      </div>
      <section className="card expense-history">
        <h2>Recent expenses</h2>
        {expenses.length ? (
          <ul className="balance-list">
            {expenses.map((expense) => (
              <li key={expense.id}>
                <span>
                  <strong>{expense.description}</strong>
                  <small>Paid by {expense.paid_by}</small>
                </span>
                <strong>{formatCurrency(expense.amount, group.currency)}</strong>
              </li>
            ))}
          </ul>
        ) : (
          <p className="muted">Expenses added to this group will appear here.</p>
        )}
      </section>
    </main>
  );
}
