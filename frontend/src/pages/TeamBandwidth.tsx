import { useState } from "react";
import { UserPlus, X } from "lucide-react";
import { useWeek } from "../context/WeekContext";
import { useTeamBandwidth, useAvailableUsers, useAddToTeam } from "../api/hooks";
import UtilizationBar from "../components/UtilizationBar";

export default function TeamBandwidth() {
  const { weekOf } = useWeek();
  const { data: rows, isLoading } = useTeamBandwidth(weekOf);
  const [showModal, setShowModal] = useState(false);

  return (
    <div className="p-4 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold" style={{ color: "var(--text)" }}>
          Team Bandwidth
        </h2>
        <button
          onClick={() => setShowModal(true)}
          className="btn-ghost inline-flex items-center gap-1.5 text-sm"
        >
          <UserPlus size={14} />
          Add Teammate
        </button>
      </div>

      {isLoading ? (
        <p style={{ color: "var(--muted)" }}>Loading…</p>
      ) : !rows?.length ? (
        <p style={{ color: "var(--muted)" }}>No team members yet.</p>
      ) : (
        <div>
          {rows.map((r) => (
            <UtilizationBar key={r.user_id} row={r} />
          ))}
        </div>
      )}

      {showModal && (
        <AddTeammateModal onClose={() => setShowModal(false)} />
      )}
    </div>
  );
}

function AddTeammateModal({ onClose }: { onClose: () => void }) {
  const { data: available, isLoading } = useAvailableUsers();
  const addToTeam = useAddToTeam();

  const handleAdd = (userId: string) => {
    addToTeam.mutate(userId, { onSuccess: onClose });
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: "rgba(0,0,0,0.6)" }}
      onClick={onClose}
    >
      <div
        className="rounded-xl p-6 w-full max-w-sm shadow-xl max-h-[70vh] flex flex-col"
        style={{ background: "var(--panel)" }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold" style={{ color: "var(--text)" }}>
            Add Teammate
          </h3>
          <button
            onClick={onClose}
            className="p-1 rounded hover:bg-[var(--panel2)]"
          >
            <X size={18} color="var(--muted)" />
          </button>
        </div>

        <p className="text-xs mb-3" style={{ color: "var(--muted)" }}>
          Select a registered user to add to the team.
        </p>

        <div className="flex-1 overflow-auto space-y-1.5">
          {isLoading ? (
            <p className="text-sm" style={{ color: "var(--muted)" }}>Loading…</p>
          ) : !available?.length ? (
            <p className="text-sm" style={{ color: "var(--muted)" }}>
              No available users. Everyone is already on the team.
            </p>
          ) : (
            available.map((u) => (
              <button
                key={u.id}
                onClick={() => handleAdd(u.id)}
                disabled={addToTeam.isPending}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left hover:bg-[var(--panel2)] transition-colors disabled:opacity-50"
              >
                <div className="truncate">
                  <span className="text-sm font-medium" style={{ color: "var(--text)" }}>
                    {u.name}
                  </span>
                  <span className="block text-xs truncate" style={{ color: "var(--muted)" }}>
                    {[u.role, u.email].filter(Boolean).join(" · ")}
                  </span>
                </div>
                <span className="text-xs shrink-0 ml-2" style={{ color: "var(--accent)" }}>
                  + Add
                </span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
