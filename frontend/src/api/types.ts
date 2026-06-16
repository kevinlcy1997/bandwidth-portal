export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
}

export interface TeamListUser {
  id: number;
  name: string;
  role: string;
}

export interface Project {
  id: number;
  name: string;
  client: string;
  color: string;
  active: boolean;
}

export interface Entry {
  id: number;
  user_id: number;
  project_id: number;
  type: string;
  title: string;
  start: string;
  end: string;
  week_of: string;
}

export interface EntryCreate {
  project_id: number;
  type: string;
  title: string;
  start: string;
  end: string;
}

export interface EntryUpdate {
  project_id?: number;
  type?: string;
  title?: string;
  start?: string;
  end?: string;
}

export interface ProjectBreakdown {
  project_id: number;
  project_name: string;
  color: string;
  hours: number;
}

export interface TeamBandwidthRow {
  user_id: number;
  name: string;
  committed_hours: number;
  capacity_hours: number;
  utilization_pct: number;
  rag: string;
  by_project: ProjectBreakdown[];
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
