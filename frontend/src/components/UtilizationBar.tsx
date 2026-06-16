import { useState } from "react";
import { ChevronDown, ChevronRight } from "lucide-react";
import { ragColor } from "../lib/utilization";
import type { TeamBandwidthRow } from "../api/types";

interface UtilizationBarProps {
  row: TeamBandwidthRow;
}

export default function UtilizationBar({ row }: UtilizationBarProps) {
  const [expanded, setExpanded] = useState(false);
  const color = ragColor(row.utilization_pct);

  return (
    <div
      className="rounded-lg overflow-hidden mb-2"
      style={{ background: "var(--panel)" }}
    >
      {/* Main row */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center gap-3 px-4 py-3 hover:bg-[var(--panel2)] transition-colors text-left"
      >
        {expanded ? (
          <ChevronDown size={14} color="var(--muted)" />
        ) : (
          <ChevronRight size={14} color="var(--muted)" />
        )}

        {/* Name + Role + Email */}
        <div className="w-44 shrink-0 truncate">
          <span className="text-sm font-medium" style={{ color: "var(--text)" }}>
            {row.name}
          </span>
          <span className="block text-xs truncate" style={{ color: "var(--muted)" }}>
            {[row.role, row.email].filter(Boolean).join(" · ")}
          </span>
        </div>

        {/* Bar */}
        <div className="flex-1 flex items-center gap-3">
          <div
            className="flex-1 h-3 rounded-full overflow-hidden"
            style={{ background: "var(--panel2)" }}
          >
            <div
              className="h-full rounded-full transition-all duration-300"
              style={{
                width: `${Math.min(row.utilization_pct, 100)}%`,
                backgroundColor: color,
              }}
            />
          </div>

          {/* Pct chip */}
          <span
            className="text-xs font-bold px-2 py-0.5 rounded-full shrink-0"
            style={{ backgroundColor: color, color: "#0f1216" }}
          >
            {Math.round(row.utilization_pct)}%
          </span>

          {/* Hours */}
          <span
            className="text-xs whitespace-nowrap shrink-0"
            style={{ color: "var(--muted)" }}
          >
            {row.committed_hours}h / {row.capacity_hours}h
          </span>
        </div>
      </button>

      {/* Expanded breakdown */}
      {expanded && Object.keys(row.by_project).length > 0 && (
        <div
          className="px-4 pb-3 pt-1 flex flex-wrap gap-2 border-t"
          style={{ borderColor: "var(--line)" }}
        >
          {Object.entries(row.by_project).map(([name, hours]) => (
            <span
              key={name}
              className="inline-flex items-center gap-1.5 text-xs px-2 py-1 rounded"
              style={{ background: "var(--panel2)", color: "var(--text)" }}
            >
              <span
                className="inline-block w-2 h-2 rounded-full"
                style={{ backgroundColor: "var(--accent)" }}
              />
              {name}: {hours}h
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
