export const CURRENCIES = [
  { code: "USD", name: "US Dollar" },
  { code: "EUR", name: "Euro" },
  { code: "PLN", name: "Polish złoty" },
  { code: "UAH", name: "Ukrainian hryvnia" },
] as const;

export type CurrencyCode = (typeof CURRENCIES)[number]["code"];

export function isCurrencyCode(value: string): value is CurrencyCode {
  return CURRENCIES.some(({ code }) => code === value);
}

export interface Group {
  id: number;
  name: string;
  members: string[];
  currency: CurrencyCode;
}

export interface User {
  id: number;
  username: string;
}

export interface GroupAccess {
  owner: User;
  collaborators: User[];
}

export interface Expense {
  id: number;
  group_id: number;
  description: string;
  amount: string;
  paid_by: string;
  participants: string[];
}

export type ExpenseInput = Pick<
  Expense,
  "description" | "amount" | "paid_by" | "participants"
>;

export interface Balance {
  member: string;
  amount: string;
}

export interface Settlement {
  payer: string;
  recipient: string;
  amount: string;
}

export interface GroupSummary {
  group_id: number;
  currency: CurrencyCode;
  balances: Balance[];
  settlements: Settlement[];
}
