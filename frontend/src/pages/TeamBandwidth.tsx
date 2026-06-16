import { useWeek } from "../context/WeekContext";
import { useTeamBandwidth } from "../api/hooks";
import UtilizationBar from "../components/UtilizationBar";

export default function TeamBandwidth() {
  const { weekOf } = useWeek();
  const { data: rows, isLoading } = useTeamBandwidth(weekOf);

  return (
    <div className="p-4 max-w-4xl mx-auto">
      <h2
        className="text-xl font-bold mb-4"
        style={{ color: "var(--text)" }}
      >
        Team Bandwidth
      </h2>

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
    </div>
  );
}
