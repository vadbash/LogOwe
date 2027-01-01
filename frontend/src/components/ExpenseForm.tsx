import { useState, type FormEvent } from "react";
import type { Expense, Group } from "../types";

interface ExpenseFormProps {
  group: Group;
  initialExpense?: Expense;
  onCancel?: () => void;
  onSubmit: (expense: {
    group_id: number;
    description: string;
    amount: string;
    paid_by: string;
    participants: string[];
  }) => Promise<void>;
}

export function ExpenseForm({
  group,
  initialExpense,
  onCancel,
  onSubmit,
}: ExpenseFormProps) {
  const [description, setDescription] = useState(initialExpense?.description ?? "");
  const [amount, setAmount] = useState(initialExpense?.amount ?? "");
  const [paidBy, setPaidBy] = useState(
    initialExpense?.paid_by ?? group.members[0] ?? "",
  );
  const [participants, setParticipants] = useState(
    initialExpense?.participants ?? group.members,
  );
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      await onSubmit({
        group_id: group.id,
        description,
        amount,
        paid_by: paidBy,
        participants,
      });
      setDescription("");
      setAmount("");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not add expense.");
    }
  }

  return (
    <form className="card form-stack" onSubmit={handleSubmit}>
      <h2>Add an expense</h2>
      <label>
        What was it for?
        <input
          required
          maxLength={200}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          placeholder="Dinner"
        />
      </label>
      <label>
        Amount ({group.currency})
        <input
          required
          min="0.01"
          step="0.01"
          type="number"
          value={amount}
          onChange={(event) => setAmount(event.target.value)}
          placeholder="0.00"
        />
      </label>
      <label>
        Paid by
        <select value={paidBy} onChange={(event) => setPaidBy(event.target.value)}>
          {group.members.map((member) => (
            <option key={member}>{member}</option>
          ))}
        </select>
      </label>
      <fieldset>
        <legend>Split between</legend>
        {group.members.map((member) => (
          <label
            className={`check-label ${participants.includes(member) ? "selected" : ""}`}
            key={member}
          >
            <input
              type="checkbox"
              checked={participants.includes(member)}
              onChange={(event) =>
                setParticipants((current) =>
                  event.target.checked
                    ? [...current, member]
                    : current.filter((name) => name !== member),
                )
              }
            />
            {member}
          </label>
        ))}
      </fieldset>
      {error && <p className="error">{error}</p>}
      <div className="form-actions">
        <button type="submit" disabled={!participants.length}>
          {initialExpense ? "Save changes" : "Save expense"}
        </button>
        {onCancel && (
          <button className="text-button" type="button" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
