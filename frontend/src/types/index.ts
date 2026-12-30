export interface Group {
  id: number;
  name: string;
  members: string[];
}

export interface Expense {
  id: number;
  group_id: number;
  description: string;
  amount: string;
  paid_by: string;
  participants: string[];
}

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
  balances: Balance[];
  settlements: Settlement[];
}
