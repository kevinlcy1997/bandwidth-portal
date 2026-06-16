import { useState, useMemo, useCallback } from "react";
import {
  Calendar,
  dateFnsLocalizer,
  type SlotInfo,
} from "react-big-calendar";
import { format, parse, startOfWeek, getDay } from "date-fns";
import { enUS } from "date-fns/locale";
import { useWeek } from "../context/WeekContext";
import { useMe, useEntries, useProjects, useTeamBandwidth } from "../api/hooks";
import type { Entry, Project } from "../api/types";
import MeterBar from "../components/MeterBar";
import AddBlockModal from "../components/AddBlockModal";

// ── date-fns localizer ──
const locales = { "en-US": enUS };
const localizer = dateFnsLocalizer({
  format,
  parse,
  startOfWeek,
  getDay,
  locales,
});

// ── Calendar event shape ──
interface CalendarEvent {
  id: string;
  title: string;
  start: Date;
  end: Date;
  type: string;
  color: string;
  projectId: string;
}

// ── Time boundaries for the visible grid ──
const MIN_TIME = new Date(0, 0, 0, 9, 0, 0);
const MAX_TIME = new Date(0, 0, 0, 18, 0, 0);

export default function MyWeek() {
  const { weekOf } = useWeek();
  const { data: me } = useMe();
  const { data: entries } = useEntries(weekOf);
  const { data: projects } = useProjects();
  const { data: bandwidth } = useTeamBandwidth(weekOf);

  // Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [modalMode, setModalMode] = useState<"create" | "edit">("create");
  const [editEntry, setEditEntry] = useState<Entry | undefined>();
  const [slotStart, setSlotStart] = useState<Date | undefined>();
  const [slotEnd, setSlotEnd] = useState<Date | undefined>();

  // Build a project lookup map
  const projectMap = useMemo(() => {
    const m = new Map<string, Project>();
    projects?.forEach((p) => m.set(p.id, p));
    return m;
  }, [projects]);

  // Transform API entries → calendar events
  const events: CalendarEvent[] = useMemo(() => {
    if (!entries) return [];
    return entries.map((e) => ({
      id: e.id,
      title: e.title,
      start: new Date(e.start.endsWith("Z") ? e.start : e.start + "Z"),
      end: new Date(e.end.endsWith("Z") ? e.end : e.end + "Z"),
      type: e.type,
      color: projectMap.get(e.project_id)?.color ?? "#7f8c9a",
      projectId: e.project_id,
    }));
  }, [entries, projectMap]);

  // Current user's bandwidth row
  const myBandwidth = bandwidth?.find((b) => b.user_id === me?.id);

  // Slot selection → create modal
  const handleSelectSlot = useCallback((slot: SlotInfo) => {
    setModalMode("create");
    setEditEntry(undefined);
    setSlotStart(slot.start);
    setSlotEnd(slot.end);
    setModalOpen(true);
  }, []);

  // Event click → edit modal
  const handleSelectEvent = useCallback(
    (event: CalendarEvent) => {
      const original = entries?.find((e) => e.id === event.id);
      if (!original) return;
      setModalMode("edit");
      setEditEntry(original);
      setSlotStart(undefined);
      setSlotEnd(undefined);
      setModalOpen(true);
    },
    [entries],
  );

  // Event styling: solid for meetings, hatched for tasks
  const eventPropGetter = useCallback((event: CalendarEvent) => {
    const isMeeting = event.type === "meeting";
    return {
      className: isMeeting ? "" : "event-task",
      style: {
        backgroundColor: isMeeting ? event.color : `${event.color}22`,
        border: `2px solid ${event.color}`,
        color: "var(--text)",
        borderRadius: "4px",
        fontSize: "0.75rem",
      },
    };
  }, []);

  // Calendar shows the selected week
  const calendarDate = useMemo(
    () => new Date(weekOf + "T00:00:00"),
    [weekOf],
  );

  return (
    <div className="flex flex-col h-full p-4 gap-4">
      {/* Meter */}
      <MeterBar
        committedHours={myBandwidth?.committed_hours ?? 0}
        capacityHours={myBandwidth?.capacity_hours ?? 40}
        utilizationPct={myBandwidth?.utilization_pct ?? 0}
        weekOf={weekOf}
      />

      {/* Calendar */}
      <div className="flex-1 min-h-0">
        <Calendar<CalendarEvent>
          localizer={localizer}
          events={events}
          date={calendarDate}
          view="work_week"
          views={["work_week"]}
          onNavigate={() => undefined}
          onView={() => undefined}
          toolbar={false}
          selectable
          onSelectSlot={handleSelectSlot}
          onSelectEvent={handleSelectEvent}
          eventPropGetter={eventPropGetter}
          min={MIN_TIME}
          max={MAX_TIME}
          step={30}
          timeslots={1}
          style={{ height: "100%" }}
        />
      </div>

      {/* Modal */}
      <AddBlockModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        mode={modalMode}
        entry={editEntry}
        defaultStart={slotStart}
        defaultEnd={slotEnd}
      />
    </div>
  );
}
