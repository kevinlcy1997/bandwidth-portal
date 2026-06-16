import { useState, useEffect } from "react";
import { ragColor } from "../lib/utilization";
import { useSetCapacity } from "../api/hooks";

interface MeterBarProps {
  committedHours: number;
  capacityHours: number;
  utilizationPct: number;
  weekOf: string;
}

export default function MeterBar({
  committedHours,
  capacityHours,
  utilizationPct,
  weekOf,
}: MeterBarProps) {
  const [editing, setEditing] = useState(false);
  const [capInput, setCapInput] = useState(String(capacityHours));
  const setCapacity = useSetCapacity();

  useEffect(() => {
    setCapInput(String(capacityHours));
  }, [capacityHours]);

  const save = () => {
    const n = parseFloat(capInput);
    if (!isNaN(n) && n > 0) {
      setCapacity.mutate({ week_of: weekOf, capacity_hours: n });
    }
    setEditing(false);
  };

  const color = ragColor(utilizationPct);

  return (
    <div
      className="rounded-lg px-4 py-3"
      style={{ background: "var(--panel)" }}
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-lg font-semibold" style={{ color }}>
          {Math.round(utilizationPct)}% committed
        </span>
        <span className="text-sm" style={{ color: "var(--muted)" }}>
          {committedHours.toFixed(1)}h&nbsp;/&nbsp;
          {editing ? (
            <input
              type="number"
              value={capInput}
              onChange={(e) => setCapInput(e.target.value)}
              onBlur={save}
              onKeyDown={(e) => e.key === "Enter" && save()}
              autoFocus
              className="w-14 bg-[var(--panel2)] text-[var(--text)] text-sm px-1 py-0.5 rounded border border-[var(--line)] outline-none"
            />
          ) : (
            <button
              onClick={() => setEditing(true)}
              className="underline decoration-dotted cursor-pointer hover:text-[var(--text)] transition-colors"
            >
              {capacityHours}h capacity
            </button>
          )}
        </span>
      </div>

      <div
        className="h-2 rounded-full overflow-hidden"
        style={{ background: "var(--panel2)" }}
      >
        <div
          className="h-full rounded-full transition-all duration-300"
          style={{
            width: `${Math.min(utilizationPct, 100)}%`,
            backgroundColor: color,
          }}
        />
      </div>
    </div>
  );
}
