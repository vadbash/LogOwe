import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { Expense, Group, GroupAccess, GroupSummary } from "../types";
import { BalanceSummary } from "../components/BalanceSummary";
import { CollaborationPanel } from "../components/CollaborationPanel";
import { ExpenseForm } from "../components/ExpenseForm";
import { SettlementList } from "../components/SettlementList";
import { formatCurrency } from "../utils/currency";

interface GroupPageProps {
  group: Group;
  currentUserId: number;
  onBack: () => void;
  onLeaveGroup: () => void;
}

export function GroupPage({
  group,
  currentUserId,
  onBack,
  onLeaveGroup,
}: GroupPageProps) {
  const [groupDetails, setGroupDetails] = useState(group);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [summary, setSummary] = useState<GroupSummary | null>(null);
  const [access, setAccess] = useState<GroupAccess | null>(null);
  const [editingExpense, setEditingExpense] = useState<Expense | null>(null);
  const [error, setError] = useState("");

  const refresh = useCallback(async () => {
    try {
      const [nextGroup, nextExpenses, nextSummary, nextAccess] = await Promise.all([
        api.group(group.id),
        api.expenses(group.id),
        api.summary(group.id),
        api.groupAccess(group.id),
      ]);
      setGroupDetails(nextGroup);
      setExpenses(nextExpenses);
      setSummary(nextSummary);
      setAccess(nextAccess);
      setError("");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load group details.");
    }
  }, [group.id]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function saveExpense(input: Omit<Expense, "id">) {
    if (editingExpense) {
      await api.updateExpense(editingExpense.id, {
        description: input.description,
        amount: input.amount,
        paid_by: input.paid_by,
        participants: input.participants,
      });
    } else {
      await api.createExpense(input);
    }
    setEditingExpense(null);
    await refresh();
  }

  async function removeExpense(expense: Expense) {
    if (!window.confirm(`Delete "${expense.description}"?`)) return;
    setError("");
    try {
      await api.deleteExpense(expense.id);
      if (editingExpense?.id === expense.id) setEditingExpense(null);
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not delete expense.");
    }
  }

  return (
    <main>
      <button className="text-button" onClick={onBack}>← All groups</button>
      <div className="group-heading">
        <div>
          <p className="eyebrow">SHARED SPACE</p>
          <h1>{groupDetails.name}</h1>
          <p className="muted">
            {groupDetails.currency} · {groupDetails.members.join(" · ")}
          </p>
        </div>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="detail-grid">
        <ExpenseForm
          key={editingExpense?.id ?? "new"}
          group={groupDetails}
          initialExpense={editingExpense ?? undefined}
          onCancel={editingExpense ? () => setEditingExpense(null) : undefined}
          onSubmit={saveExpense}
        />
        <div className="form-stack">
          {summary && (
            <BalanceSummary summary={summary} currency={groupDetails.currency} />
          )}
          {summary && (
            <SettlementList
              settlements={summary.settlements}
              currency={groupDetails.currency}
            />
          )}
        </div>
      </div>
      {access && (
        <CollaborationPanel
          group={groupDetails}
          access={access}
          currentUserId={currentUserId}
          onChanged={refresh}
          onLeaveGroup={onLeaveGroup}
        />
      )}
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
                <strong>{formatCurrency(expense.amount, groupDetails.currency)}</strong>
                <div className="expense-actions">
                  <button
                    className="text-button"
                    type="button"
                    onClick={() => setEditingExpense(expense)}
                  >
                    Edit
                  </button>
                  <button
                    className="text-button danger-button"
                    type="button"
                    onClick={() => void removeExpense(expense)}
                  >
                    Delete
                  </button>
                </div>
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
