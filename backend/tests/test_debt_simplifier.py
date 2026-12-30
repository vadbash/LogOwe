from decimal import Decimal

from app.services.debt_simplifier import simplify_debts


def test_simplifies_multiple_debts_into_transfers() -> None:
    settlements = simplify_debts(
        {
            "Alex": Decimal("10.00"),
            "Blair": Decimal("-6.00"),
            "Casey": Decimal("-4.00"),
        }
    )

    assert [(item.payer, item.recipient, item.amount) for item in settlements] == [
        ("Blair", "Alex", Decimal("6.00")),
        ("Casey", "Alex", Decimal("4.00")),
    ]


def test_returns_no_settlements_for_zero_balances() -> None:
    assert simplify_debts({"Alex": Decimal("0.00")}) == []
