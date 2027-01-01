from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Group, User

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
    client.cookies.clear()
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def register_user(username: str = "alex") -> dict[str, object]:
    response = client.post(
        "/api/auth/register",
        json={"username": username, "password": "correct-horse-battery"},
    )
    assert response.status_code == 201
    return response.json()


def login_user(username: str) -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": "correct-horse-battery"},
    )
    assert response.status_code == 200


def test_root_reports_api_links() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Logowe API is running.",
        "docs": "/docs",
        "health": "/health",
    }


def test_registration_login_and_logout() -> None:
    registered = client.post(
        "/api/auth/register",
        json={"username": "Alex", "password": "correct-horse-battery"},
    )

    assert registered.status_code == 201
    assert registered.json()["username"] == "alex"
    assert "password" not in registered.json()
    assert "httponly" in registered.headers["set-cookie"].lower()
    with TestingSessionLocal() as db:
        user = db.query(User).filter_by(username="alex").one()
        assert user.password_hash != "correct-horse-battery"
    assert client.get("/api/auth/me").json()["username"] == "alex"

    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401

    invalid_login = client.post(
        "/api/auth/login",
        json={"username": "alex", "password": "incorrect-password"},
    )
    assert invalid_login.status_code == 401

    logged_in = client.post(
        "/api/auth/login",
        json={"username": "ALEX", "password": "correct-horse-battery"},
    )
    assert logged_in.status_code == 200
    assert client.get("/api/auth/me").json()["username"] == "alex"


def test_rejects_duplicate_usernames_case_insensitively() -> None:
    register_user("Alex")

    response = client.post(
        "/api/auth/register",
        json={"username": "aLeX", "password": "another-password"},
    )

    assert response.status_code == 409


def test_protected_group_routes_require_login() -> None:
    assert client.get("/api/groups").status_code == 401
    assert client.get("/api/expenses/group/1").status_code == 401


def test_group_expense_and_summary_flow() -> None:
    register_user()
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
    register_user(f"user_{currency.lower()}")
    response = client.post(
        "/api/groups",
        json={"name": "Trip", "members": ["Alex"], "currency": currency},
    )

    assert response.status_code == 201
    assert response.json()["currency"] == currency


def test_group_rejects_unsupported_currency() -> None:
    register_user()
    response = client.post(
        "/api/groups",
        json={"name": "Trip", "members": ["Alex"], "currency": "CAD"},
    )

    assert response.status_code == 422


def test_rejects_non_member_payer() -> None:
    register_user()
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


def test_first_user_claims_legacy_groups_and_groups_are_private() -> None:
    with TestingSessionLocal() as db:
        legacy_group = Group(name="Old trip", members=["Casey"])
        db.add(legacy_group)
        db.commit()
        legacy_group_id = legacy_group.id

    register_user("alice")
    owned_groups = client.get("/api/groups").json()
    assert [group["id"] for group in owned_groups] == [legacy_group_id]

    created = client.post(
        "/api/groups",
        json={"name": "Alice's trip", "members": ["Alice"], "currency": "EUR"},
    )
    assert created.status_code == 201
    alice_group_id = created.json()["id"]

    assert client.post("/api/auth/logout").status_code == 200
    register_user("bob")

    assert client.get("/api/groups").json() == []
    assert client.get(f"/api/groups/{alice_group_id}").status_code == 404
    assert client.get(
        f"/api/expenses/group/{alice_group_id}"
    ).status_code == 404


def test_invited_collaborator_can_manage_group_and_expenses() -> None:
    register_user("alice")
    group_response = client.post(
        "/api/groups",
        json={"name": "Trip", "members": ["Alex", "Blair"]},
    )
    group_id = group_response.json()["id"]

    client.post("/api/auth/logout")
    bob = register_user("bob")
    bob_id = bob["id"]
    assert client.get(f"/api/groups/{group_id}").status_code == 404

    client.post("/api/auth/logout")
    login_user("alice")
    invite = client.post(
        f"/api/groups/{group_id}/access",
        json={"username": "bob"},
    )
    assert invite.status_code == 201
    assert [user["username"] for user in invite.json()["collaborators"]] == ["bob"]

    client.post("/api/auth/logout")
    login_user("bob")
    assert client.get(f"/api/groups/{group_id}").status_code == 200
    expense = client.post(
        "/api/expenses",
        json={
            "group_id": group_id,
            "description": "Dinner",
            "amount": "30.00",
            "paid_by": "Alex",
            "participants": ["Alex", "Blair"],
        },
    )
    assert expense.status_code == 201
    expense_id = expense.json()["id"]

    update = client.patch(
        f"/api/expenses/{expense_id}",
        json={
            "description": "Updated dinner",
            "amount": "40.00",
            "paid_by": "Blair",
            "participants": ["Alex", "Blair"],
        },
    )
    assert update.status_code == 200
    assert update.json()["description"] == "Updated dinner"

    blocked_remove = client.request(
        "DELETE",
        f"/api/groups/{group_id}/participants",
        json={"name": "Blair"},
    )
    assert blocked_remove.status_code == 409

    added_participant = client.post(
        f"/api/groups/{group_id}/participants",
        json={"name": "Casey"},
    )
    assert added_participant.status_code == 200
    assert "Casey" in added_participant.json()["members"]

    assert client.delete(f"/api/expenses/{expense_id}").status_code == 200
    removed_participant = client.request(
        "DELETE",
        f"/api/groups/{group_id}/participants",
        json={"name": "Blair"},
    )
    assert removed_participant.status_code == 200
    assert "Blair" not in removed_participant.json()["members"]

    assert client.delete(
        f"/api/groups/{group_id}/access/{bob_id}"
    ).status_code == 200
    assert client.get(f"/api/groups/{group_id}").status_code == 404
