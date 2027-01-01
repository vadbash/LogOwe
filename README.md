# Logowe

A small shared-expense starter with a FastAPI API and React/TypeScript frontend.
Each group uses one currency: USD, EUR, PLN, or UAH. Currency conversion is not
performed.
Accounts use a unique username and password. Passwords are stored as Argon2id
hashes; login sessions use HttpOnly cookies. Groups belong to their creator
and can be shared with other registered users by username. Collaborators can
manage group access, participants, and expenses.
Groups created before accounts are assigned to the first account that registers.

## Screenshots

### Sign in

![Logowe sign-in page](docs/screenshots/login.png)

### Groups dashboard

![Logowe groups dashboard](docs/screenshots/groups.png)

### Shared group access

![Group collaborators, expense participants, and recent expenses](docs/screenshots/shared_space.png)

### Expense splitting and suggested settlements

![Group expense form, balances, and suggested settlements](docs/screenshots/expenses.png)


## Requirements

- Python 3.10 or later
- Node.js 20.19+ or 22.12+

## Run locally

In one terminal, start the API:

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

In another terminal, start the frontend:

```sh
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173`; the API docs are at
`http://localhost:8000/docs`. SQLite is used by default, and its database file
is created in the backend working directory. To run backend tests, activate the
backend virtual environment and run `pytest` from `backend/`.

For HTTPS deployments, set `COOKIE_SECURE=true` before starting the API.
