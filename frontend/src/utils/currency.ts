import type { CurrencyCode } from "../types";

export function formatCurrency(amount: string | number, currency: CurrencyCode): string {
  return new Intl.NumberFormat(undefined, {
    style: "currency",
    currency,
  }).format(Number(amount));
}
