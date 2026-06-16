import { useState } from "react";
import { UserPlus, X } from "lucide-react";
import { AxiosError } from "axios";
import { useWeek } from "../context/WeekContext";
import { useTeamBandwidth, useAddTeammate } from "../api/hooks";
import UtilizationBar from "../components/UtilizationBar";

export default function TeamBandwidth() {
  const { weekOf } = useWeek();
  const { data: rows, isLoading } = useTeamBandwidth(weekOf);
  const addTeammate = useAddTeammate();

  const [showModal, setShowModal] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");
  const [error, setError] = useState("");

  const handleAdd = (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    addTeammate.mutate(
      { name, email, role },
      {
        onSuccess: () => {
          setShowModal(false);
          setName("");
          setEmail("");
          setRole("");
        },
        onError: (err) => {
          const msg =
            err instanceof AxiosError
              ? err.response?.data?.detail ?? "Failed to add teammate"
              : "Failed to add teammate";
          setError(String(msg));
        },
      },
    );
  };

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
        <p style={{ color: "var(--muted)" }}>No data for this week.</p>
      ) : (
        <div>
          {rows.map((r) => (
            <UtilizationBar key={r.user_id} row={r} />
          ))}
        </div>
      )}

      {/* Add Teammate Modal */}
      {showModal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center"
          style={{ background: "rgba(0,0,0,0.6)" }}
          onClick={() => setShowModal(false)}
        >
          <form
            onSubmit={handleAdd}
            className="rounded-xl p-6 w-full max-w-sm shadow-xl"
            style={{ background: "var(--panel)" }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold" style={{ color: "var(--text)" }}>
                Add Teammate
              </h3>
              <button
                type="button"
                onClick={() => setShowModal(false)}
                className="p-1 rounded hover:bg-[var(--panel2)]"
              >
                <X size={18} color="var(--muted)" />
              </button>
            </div>

            {error && (
              <p
                className="text-sm mb-3 px-3 py-2 rounded-lg"
                style={{ color: "var(--red)", background: "rgba(231,76,60,0.1)" }}
              >
                {error}
              </p>
            )}

            <div className="space-y-3">
              <div>
                <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
                  Name
                </label>
                <input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Full name"
                  required
                  className="modal-input"
                />
              </div>
              <div>
                <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
                  Email
                </label>
                <input
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  type="email"
                  placeholder="work@example.com"
                  required
                  className="modal-input"
                />
              </div>
              <div>
                <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
                  Role
                </label>
                <input
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  placeholder="e.g. SC2, C, SC1"
                  className="modal-input"
                />
              </div>
            </div>

            <p className="text-xs mt-3" style={{ color: "var(--muted)" }}>
              They can log in with password: <code>changeme123</code>
            </p>

            <button
              type="submit"
              disabled={addTeammate.isPending}
              className="w-full mt-4 py-2.5 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
              style={{ background: "var(--accent)", color: "#fff" }}
            >
              {addTeammate.isPending ? "Adding…" : "Add Teammate"}
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
