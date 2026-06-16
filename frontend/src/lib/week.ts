import { startOfWeek, addWeeks, subWeeks, format } from "date-fns";
import { toZonedTime } from "date-fns-tz";

const TZ = "Asia/Hong_Kong";

/** Current week's Monday in YYYY-MM-DD (HKT). */
export function currentMonday(): string {
  const now = toZonedTime(new Date(), TZ);
  const mon = startOfWeek(now, { weekStartsOn: 1 });
  return format(mon, "yyyy-MM-dd");
}

/** Monday of the week containing `date`, as YYYY-MM-DD. */
export function mondayOf(date: Date): string {
  const mon = startOfWeek(date, { weekStartsOn: 1 });
  return format(mon, "yyyy-MM-dd");
}

/** Human-readable label: "Week of 09 Jun 2025". */
export function formatWeekLabel(mondayStr: string): string {
  const d = new Date(mondayStr + "T00:00:00");
  return `Week of ${format(d, "dd MMM yyyy")}`;
}

/** Previous Monday as YYYY-MM-DD. */
export function prevWeek(mondayStr: string): string {
  const d = new Date(mondayStr + "T00:00:00");
  return format(subWeeks(d, 1), "yyyy-MM-dd");
}

/** Next Monday as YYYY-MM-DD. */
export function nextWeek(mondayStr: string): string {
  const d = new Date(mondayStr + "T00:00:00");
  return format(addWeeks(d, 1), "yyyy-MM-dd");
}
