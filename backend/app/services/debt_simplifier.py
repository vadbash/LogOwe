from decimal import Decimal, ROUND_HALF_UP

from app.schemas.summary import Settlement


def simplify_debts(balances: dict[str, Decimal]) -> list[Settlement]:
    """Return a compact set of transfers for member balances (positive means owed)."""
    scale = Decimal("0.01")
    creditors = [
        [member, int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))]
        for member, amount in balances.items()
        if amount > 0
    ]
    debtors = [
        [member, int((-amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))]
        for member, amount in balances.items()
        if amount < 0
    ]
    creditors.sort(key=lambda entry: entry[0])
    debtors.sort(key=lambda entry: entry[0])

    transfers: list[Settlement] = []
    creditor_index = debtor_index = 0
    while creditor_index < len(creditors) and debtor_index < len(debtors):
        creditor, credit = creditors[creditor_index]
        debtor, debt = debtors[debtor_index]
        amount_cents = min(credit, debt)
        transfers.append(
            Settlement(
                payer=debtor,
                recipient=creditor,
                amount=(Decimal(amount_cents) / 100).quantize(scale),
            )
        )
        creditors[creditor_index][1] -= amount_cents
        debtors[debtor_index][1] -= amount_cents
        if creditors[creditor_index][1] == 0:
            creditor_index += 1
        if debtors[debtor_index][1] == 0:
            debtor_index += 1
    return transfers
