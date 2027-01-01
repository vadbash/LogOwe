import type {
  CurrencyCode,
  Expense,
  ExpenseInput,
  GroupAccess,
  Group,
  GroupSummary,
  User,
} from "../types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    credentials: "include",
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as
      | { detail?: string }
      | null;
    throw new ApiError(body?.detail ?? `Request failed (${response.status})`, response.status);
  }
  return (await response.json()) as T;
}

export const api = {
  register: (username: string, password: string) =>
    request<User>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  login: (username: string, password: string) =>
    request<User>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  me: () => request<User>("/api/auth/me"),
  logout: () => request<{ message: string }>("/api/auth/logout", { method: "POST" }),
  groups: () => request<Group[]>("/api/groups"),
  group: (id: number) => request<Group>(`/api/groups/${id}`),
  createGroup: (name: string, members: string[], currency: CurrencyCode) =>
    request<Group>("/api/groups", {
      method: "POST",
      body: JSON.stringify({ name, members, currency }),
    }),
  groupAccess: (groupId: number) =>
    request<GroupAccess>(`/api/groups/${groupId}/access`),
  inviteCollaborator: (groupId: number, username: string) =>
    request<GroupAccess>(`/api/groups/${groupId}/access`, {
      method: "POST",
      body: JSON.stringify({ username }),
    }),
  removeCollaborator: (groupId: number, userId: number) =>
    request<{ message: string }>(`/api/groups/${groupId}/access/${userId}`, {
      method: "DELETE",
    }),
  addParticipant: (groupId: number, name: string) =>
    request<Group>(`/api/groups/${groupId}/participants`, {
      method: "POST",
      body: JSON.stringify({ name }),
    }),
  removeParticipant: (groupId: number, name: string) =>
    request<Group>(`/api/groups/${groupId}/participants`, {
      method: "DELETE",
      body: JSON.stringify({ name }),
    }),
  expenses: (groupId: number) =>
    request<Expense[]>(`/api/expenses/group/${groupId}`),
  createExpense: (expense: Omit<Expense, "id">) =>
    request<Expense>("/api/expenses", {
      method: "POST",
      body: JSON.stringify(expense),
    }),
  updateExpense: (expenseId: number, expense: ExpenseInput) =>
    request<Expense>(`/api/expenses/${expenseId}`, {
      method: "PATCH",
      body: JSON.stringify(expense),
    }),
  deleteExpense: (expenseId: number) =>
    request<{ message: string }>(`/api/expenses/${expenseId}`, {
      method: "DELETE",
    }),
  summary: (groupId: number) =>
    request<GroupSummary>(`/api/groups/${groupId}/summary`),
};
