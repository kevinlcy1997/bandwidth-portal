import { Download } from "lucide-react";
import { useWeek } from "../context/WeekContext";
import { useRollup, useTeamBandwidth } from "../api/hooks";
import { ragColor } from "../lib/utilization";

export default function LeadershipRollup() {
  const { weekOf } = useWeek();
  const { data: rollup, isLoading } = useRollup(weekOf);
  const { data: bandwidth } = useTeamBandwidth(weekOf);

  const totalCommitted =
    bandwidth?.reduce((s, r) => s + r.committed_hours, 0) ?? 0;
  const totalCapacity =
    bandwidth?.reduce((s, r) => s + r.capacity_hours, 0) ?? 0;
  const overCapacity =
    bandwidth?.filter((r) => r.utilization_pct > 100).length ?? 0;
  const overallUtil =
    totalCapacity > 0 ? (totalCommitted / totalCapacity) * 100 : 0;

  if (isLoading) {
    return (
      <div className="p-4">
        <p style={{ color: "var(--muted)" }}>Loading…</p>
      </div>
    );
  }

  return (
    <div className="p-4 max-w-5xl mx-auto">
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-xl font-bold" style={{ color: "var(--text)" }}>
          Leadership Roll-up
        </h2>
        <button
          onClick={() =>
            window.open(`/api/bandwidth/rollup.csv?week_of=${weekOf}`)
          }
          className="btn-ghost inline-flex items-center gap-1.5 text-sm"
        >
          <Download size={14} />
          Export CSV
        </button>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        <StatCard label="Total Committed" value={`${totalCommitted.toFixed(1)}h`} />
        <StatCard label="Total Capacity" value={`${totalCapacity.toFixed(1)}h`} />
        <StatCard
          label="Utilization"
          value={`${Math.round(overallUtil)}%`}
          valueColor={ragColor(overallUtil)}
        />
        <StatCard
          label="Over Capacity"
          value={String(overCapacity)}
          valueColor={overCapacity > 0 ? "var(--red)" : "var(--green)"}
        />
      </div>

      {/* Client table */}
      <div
        className="rounded-lg overflow-hidden"
        style={{ background: "var(--panel)" }}
      >
        <table className="w-full text-sm">
          <thead>
            <tr style={{ borderBottom: "1px solid var(--line)" }}>
              <Th>Client</Th>
              <Th align="right">Hours</Th>
              <Th align="right">People</Th>
              <Th>Share</Th>
            </tr>
          </thead>
          <tbody>
            {rollup?.rows.map((r) => (
              <tr
                key={r.client}
                className="hover:bg-[var(--panel2)] transition-colors"
                style={{ borderBottom: "1px solid var(--line)" }}
              >
                <td className="px-4 py-2.5" style={{ color: "var(--text)" }}>
                  {r.client}
                </td>
                <td
                  className="px-4 py-2.5 text-right"
                  style={{ color: "var(--text)" }}
                >
                  {r.hours.toFixed(1)}
                </td>
                <td
                  className="px-4 py-2.5 text-right"
                  style={{ color: "var(--muted)" }}
                >
                  {r.people}
                </td>
                <td className="px-4 py-2.5">
                  <div className="flex items-center gap-2">
                    <div
                      className="flex-1 h-2 rounded-full overflow-hidden"
                      style={{ background: "var(--panel2)" }}
                    >
                      <div
                        className="h-full rounded-full"
                        style={{
                          width: `${r.share_pct}%`,
                          backgroundColor: "var(--accent)",
                        }}
                      />
                    </div>
                    <span
                      className="text-xs w-8 text-right"
                      style={{ color: "var(--muted)" }}
                    >
                      {Math.round(r.share_pct)}%
                    </span>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ── helpers ──

function StatCard({
  label,
  value,
  valueColor,
}: {
  label: string;
  value: string;
  valueColor?: string;
}) {
  return (
    <div className="rounded-lg px-4 py-3" style={{ background: "var(--panel)" }}>
      <p className="text-xs mb-1" style={{ color: "var(--muted)" }}>
        {label}
      </p>
      <p
        className="text-2xl font-bold"
        style={{ color: valueColor ?? "var(--text)" }}
      >
        {value}
      </p>
    </div>
  );
}

function Th({
  children,
  align,
}: {
  children: React.ReactNode;
  align?: "left" | "right";
}) {
  return (
    <th
      className={`px-4 py-2.5 font-medium text-xs ${align === "right" ? "text-right" : "text-left"}`}
      style={{ color: "var(--muted)" }}
    >
      {children}
    </th>
  );
}
