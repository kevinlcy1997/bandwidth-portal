import { useTeamList, useSelectUser } from "../api/hooks";

export default function LoginGate() {
  const { data: users, isLoading } = useTeamList();
  const selectUser = useSelectUser();

  return (
    <div
      className="min-h-screen flex items-center justify-center"
      style={{ background: "var(--bg)" }}
    >
      <div
        className="rounded-xl p-8 w-full max-w-sm shadow-xl"
        style={{ background: "var(--panel)" }}
      >
        <h2
          className="text-xl font-bold mb-1"
          style={{ color: "var(--text)" }}
        >
          Bandwidth Portal
        </h2>
        <p className="text-sm mb-5" style={{ color: "var(--muted)" }}>
          Select your name to continue
        </p>

        {isLoading ? (
          <p className="text-sm" style={{ color: "var(--muted)" }}>
            Loading team…
          </p>
        ) : (
          <div className="space-y-1.5">
            {users?.map((u) => (
              <button
                key={u.id}
                onClick={() => selectUser.mutate(u.id)}
                disabled={selectUser.isPending}
                className="w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left hover:bg-[var(--panel2)] transition-colors disabled:opacity-50"
              >
                <span className="text-sm font-medium" style={{ color: "var(--text)" }}>
                  {u.name}
                </span>
                <span className="text-xs" style={{ color: "var(--muted)" }}>
                  {u.role}
                </span>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
