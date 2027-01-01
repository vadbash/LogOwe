import type { CurrencyCode, Expense, Group, GroupSummary } from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as
      | { detail?: string }
      | null;
    throw new Error(body?.detail ?? `Request failed (${response.status})`);
  }
  return (await response.json()) as T;
}

export const api = {
  groups: () => request<Group[]>("/api/groups"),
  group: (id: number) => request<Group>(`/api/groups/${id}`),
  createGroup: (name: string, members: string[], currency: CurrencyCode) =>
    request<Group>("/api/groups", {
      method: "POST",
      body: JSON.stringify({ name, members, currency }),
    }),
  expenses: (groupId: number) =>
    request<Expense[]>(`/api/expenses/group/${groupId}`),
  createExpense: (expense: Omit<Expense, "id">) =>
    request<Expense>("/api/expenses", {
      method: "POST",
      body: JSON.stringify(expense),
    }),
  summary: (groupId: number) =>
    request<GroupSummary>(`/api/groups/${groupId}/summary`),
};
