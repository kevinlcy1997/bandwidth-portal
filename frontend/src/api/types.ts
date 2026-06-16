export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
}

export interface Project {
  id: string;
  name: string;
  client: string;
  color: string;
  visibility: string;
  created_by: string | null;
  active: boolean;
}

export interface Entry {
  id: string;
  user_id: string;
  project_id: string;
  type: string;
  title: string;
  start: string;
  end: string;
  week_of: string;
}

export interface EntryCreate {
  project_id: string;
  type: string;
  title: string;
  start: string;
  end: string;
}

export interface EntryUpdate {
  project_id?: string;
  type?: string;
  title?: string;
  start?: string;
  end?: string;
}

export interface TeamBandwidthRow {
  user_id: string;
  name: string;
  email: string;
  role: string;
  committed_hours: number;
  capacity_hours: number;
  utilization_pct: number;
  rag: string;
  by_project: Record<string, number>;
}

export interface RollupRow {
  client: string;
  hours: number;
  people: number;
  share_pct: number;
}

export interface Rollup {
  week_of: string;
  rows: RollupRow[];
  total_hours: number;
}
