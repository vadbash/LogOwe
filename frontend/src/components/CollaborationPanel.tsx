import { useState, type FormEvent } from "react";
import { api } from "../api/client";
import type { Group, GroupAccess } from "../types";

interface CollaborationPanelProps {
  group: Group;
  access: GroupAccess;
  currentUserId: number;
  onChanged: () => Promise<void>;
  onLeaveGroup: () => void;
}

export function CollaborationPanel({
  group,
  access,
  currentUserId,
  onChanged,
  onLeaveGroup,
}: CollaborationPanelProps) {
  const [username, setUsername] = useState("");
  const [participantName, setParticipantName] = useState("");
  const [error, setError] = useState("");

  async function invite(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      await api.inviteCollaborator(group.id, username.trim());
      setUsername("");
      await onChanged();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not invite user.");
    }
  }

  async function removeCollaborator(userId: number) {
    setError("");
    try {
      await api.removeCollaborator(group.id, userId);
      if (userId === currentUserId) {
        onLeaveGroup();
      } else {
        await onChanged();
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not remove access.");
    }
  }

  async function addParticipant(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      await api.addParticipant(group.id, participantName.trim());
      setParticipantName("");
      await onChanged();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not add participant.");
    }
  }

  async function removeParticipant(name: string) {
    setError("");
    try {
      await api.removeParticipant(group.id, name);
      await onChanged();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not remove participant.");
    }
  }

  return (
    <section className="card form-stack collaboration-panel">
      <div>
        <h2>People with access</h2>
        <p className="muted">Everyone here can manage this group and its expenses.</p>
      </div>
      <ul className="collaborator-list">
        <li className="collaborator-row" key={`owner-${access.owner.id}`}>
          <span className="person-label">
            <span aria-hidden="true" className="avatar avatar-tone-0">
              {access.owner.username.trim().slice(0, 1).toLocaleUpperCase()}
            </span>
            <span>{access.owner.username}</span>
          </span>
          <small className="owner-badge">Owner</small>
        </li>
        {access.collaborators.map((collaborator, index) => (
          <li key={collaborator.id}>
            <span className="person-label">
              <span
                aria-hidden="true"
                className={`avatar avatar-tone-${(index + 1) % 4}`}
              >
                {collaborator.username.trim().slice(0, 1).toLocaleUpperCase()}
              </span>
              <span>{collaborator.username}</span>
            </span>
            <button
              className="text-button ghost-button remove-button"
              type="button"
              onClick={() => void removeCollaborator(collaborator.id)}
            >
              {collaborator.id === currentUserId ? "Leave group" : "Remove"}
            </button>
          </li>
        ))}
      </ul>
      <form className="inline-form" onSubmit={invite}>
        <label>
          Invite by username
          <input
            required
            minLength={3}
            maxLength={32}
            pattern="[A-Za-z0-9_]+"
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            placeholder="friend_username"
          />
        </label>
        <button type="submit">Invite</button>
      </form>

      <div className="panel-divider" />
      <div>
        <h2>Expense participants</h2>
        <p className="muted">Names who can be included in expense splits.</p>
      </div>
      <ul className="collaborator-list">
        {group.members.map((member, index) => (
          <li className="collaborator-row" key={member}>
            <span className="person-label">
              <span
                aria-hidden="true"
                className={`avatar avatar-tone-${index % 4}`}
              >
                {member.trim().slice(0, 1).toLocaleUpperCase()}
              </span>
              <span>{member}</span>
            </span>
            <button
              className="text-button ghost-button remove-button"
              type="button"
              onClick={() => void removeParticipant(member)}
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
      <form className="inline-form" onSubmit={addParticipant}>
        <label>
          Add participant
          <input
            required
            maxLength={120}
            value={participantName}
            onChange={(event) => setParticipantName(event.target.value)}
            placeholder="Participant name"
          />
        </label>
        <button type="submit">Add</button>
      </form>
      {error && <p className="error">{error}</p>}
    </section>
  );
}
