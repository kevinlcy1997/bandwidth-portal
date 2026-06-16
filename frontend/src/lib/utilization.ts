/** RAG hex color based on utilization percentage. */
export function ragColor(pct: number): string {
  if (pct <= 80) return "#2ecc71";
  if (pct <= 100) return "#f1c40f";
  return "#e74c3c";
}

/** RAG label string. */
export function ragLabel(pct: number): "green" | "amber" | "red" {
  if (pct <= 80) return "green";
  if (pct <= 100) return "amber";
  return "red";
}
