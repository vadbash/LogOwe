import { useEffect, useState, type FormEvent } from "react";
import { api } from "../api/client";
import {
  CURRENCIES,
  isCurrencyCode,
  type CurrencyCode,
  type Group,
} from "../types";

interface HomePageProps {
  onSelectGroup: (group: Group) => void;
}

export function HomePage({ onSelectGroup }: HomePageProps) {
  const [groups, setGroups] = useState<Group[]>([]);
  const [name, setName] = useState("");
  const [members, setMembers] = useState("");
  const [currency, setCurrency] = useState<CurrencyCode>("USD");
  const [error, setError] = useState("");

  async function refreshGroups() {
    try {
      setGroups(await api.groups());
      setError("");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not load groups.");
    }
  }

  useEffect(() => {
    void refreshGroups();
  }, []);

  async function createGroup(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      const group = await api.createGroup(
        name.trim(),
        members.split(",").map((member) => member.trim()).filter(Boolean),
        currency,
      );
      setGroups((current) => [...current, group]);
      setName("");
      setMembers("");
      setCurrency("USD");
      onSelectGroup(group);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not create group.");
    }
  }

  return (
    <main className="page-grid">
      <section>
        <p className="eyebrow">YOUR SPACES</p>
        <h1>Groups</h1>
        {error && <p className="error">{error}</p>}
        {groups.length ? (
          <div className="group-grid">
            {groups.map((group) => (
              <button
                className="group-card"
                key={group.id}
                onClick={() => onSelectGroup(group)}
              >
                <strong>{group.name}</strong>
                <span>{group.currency} · {group.members.join(" · ")}</span>
              </button>
            ))}
          </div>
        ) : (
          !error && <p className="muted">Create a group to start sharing expenses.</p>
        )}
      </section>
      <form className="card form-stack" onSubmit={createGroup}>
        <h2>Start a group</h2>
        <label>
          Group name
          <input
            required
            maxLength={120}
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Weekend away"
          />
        </label>
        <label>
          Members, separated by commas
          <input
            required
            value={members}
            onChange={(event) => setMembers(event.target.value)}
            placeholder="Alex, Blair, Casey"
          />
        </label>
        <label>
          Group currency
          <select
            value={currency}
            onChange={(event) => {
              const value = event.target.value;
              if (isCurrencyCode(value)) {
                setCurrency(value);
              }
            }}
          >
            {CURRENCIES.map(({ code, name: currencyName }) => (
              <option key={code} value={code}>
                {code} — {currencyName}
              </option>
            ))}
          </select>
        </label>
        <button type="submit">Create group</button>
      </form>
    </main>
  );
}
