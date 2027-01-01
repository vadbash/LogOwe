from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


def override_get_db() -> Generator[Session, None, None]:
    with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function() -> None:
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def test_root_reports_api_links() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Logowe API is running.",
        "docs": "/docs",
        "health": "/health",
    }


def test_group_expense_and_summary_flow() -> None:
    group_response = client.post(
        "/api/groups",
        json={"name": "Weekend", "members": ["Alex", "Blair"]},
    )
    assert group_response.status_code == 201
    assert group_response.json()["currency"] == "USD"
    group_id = group_response.json()["id"]

    expense_response = client.post(
        "/api/expenses",
        json={
            "group_id": group_id,
            "description": "Dinner",
            "amount": "30.00",
            "paid_by": "Alex",
            "participants": ["Alex", "Blair"],
        },
    )
    assert expense_response.status_code == 201

    summary = client.get(f"/api/groups/{group_id}/summary")
    assert summary.status_code == 200
    assert summary.json()["currency"] == "USD"
    assert summary.json()["settlements"] == [
        {"payer": "Blair", "recipient": "Alex", "amount": "15.00"}
    ]


@pytest.mark.parametrize("currency", ["USD", "EUR", "PLN", "UAH"])
def test_group_supports_selected_currency(currency: str) -> None:
    response = client.post(
        "/api/groups",
        json={"name": "Trip", "members": ["Alex"], "currency": currency},
    )

    assert response.status_code == 201
    assert response.json()["currency"] == currency


def test_group_rejects_unsupported_currency() -> None:
    response = client.post(
        "/api/groups",
        json={"name": "Trip", "members": ["Alex"], "currency": "CAD"},
    )

    assert response.status_code == 422


def test_rejects_non_member_payer() -> None:
    group = client.post(
        "/api/groups",
        json={"name": "Weekend", "members": ["Alex"]},
    ).json()

    response = client.post(
        "/api/expenses",
        json={
            "group_id": group["id"],
            "description": "Dinner",
            "amount": "10.00",
            "paid_by": "Blair",
            "participants": ["Alex"],
        },
    )
    assert response.status_code == 422
