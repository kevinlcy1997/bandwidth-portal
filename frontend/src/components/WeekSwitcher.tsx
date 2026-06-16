import { ChevronLeft, ChevronRight } from "lucide-react";
import { useWeek } from "../context/WeekContext";
import { formatWeekLabel } from "../lib/week";

export default function WeekSwitcher() {
  const { weekOf, goToPrev, goToNext } = useWeek();

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={goToPrev}
        className="p-1 rounded hover:bg-[var(--panel2)] transition-colors"
        aria-label="Previous week"
      >
        <ChevronLeft size={18} color="var(--muted)" />
      </button>
      <span className="text-sm font-medium whitespace-nowrap" style={{ color: "var(--text)" }}>
        {formatWeekLabel(weekOf)}
      </span>
      <button
        onClick={goToNext}
        className="p-1 rounded hover:bg-[var(--panel2)] transition-colors"
        aria-label="Next week"
      >
        <ChevronRight size={18} color="var(--muted)" />
      </button>
    </div>
  );
}
