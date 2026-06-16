import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "./client";
import type {
  User,
  Project,
  Entry,
  EntryCreate,
  EntryUpdate,
  TeamBandwidthRow,
  Rollup,
} from "./types";

// ── Queries ──

export function useMe() {
  return useQuery<User>({
    queryKey: ["me"],
    queryFn: () => api.get("/api/me").then((r) => r.data),
    retry: false,
  });
}

// useTeamList removed — users self-register now

export function useUsers() {
  return useQuery<User[]>({
    queryKey: ["users"],
    queryFn: () => api.get("/api/users").then((r) => r.data),
  });
}

export function useProjects() {
  return useQuery<Project[]>({
    queryKey: ["projects"],
    queryFn: () =>
      api.get("/api/projects", { params: { active: true } }).then((r) => r.data),
  });
}

export function useCreateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { name: string; client?: string; color?: string; visibility?: string }) =>
      api.post<Project>("/api/projects", data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

export function useUpdateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, unknown> }) =>
      api.patch<Project>(`/api/projects/${id}`, data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

export function useEntries(weekOf: string) {
  return useQuery<Entry[]>({
    queryKey: ["entries", weekOf],
    queryFn: () =>
      api.get("/api/entries", { params: { week_of: weekOf } }).then((r) => r.data),
  });
}

export function useTeamBandwidth(weekOf: string) {
  return useQuery<TeamBandwidthRow[]>({
    queryKey: ["bandwidth", "team", weekOf],
    queryFn: () =>
      api
        .get("/api/bandwidth/team", { params: { week_of: weekOf } })
        .then((r) => r.data),
  });
}

export function useRollup(weekOf: string) {
  return useQuery<Rollup>({
    queryKey: ["bandwidth", "rollup", weekOf],
    queryFn: () =>
      api
        .get("/api/bandwidth/rollup", { params: { week_of: weekOf } })
        .then((r) => r.data),
  });
}

// ── Mutations ──

export function useCreateEntry() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: EntryCreate) =>
      api.post<Entry>("/api/entries", data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["entries"] });
      qc.invalidateQueries({ queryKey: ["bandwidth"] });
    },
  });
}

export function useUpdateEntry() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: EntryUpdate }) =>
      api.patch<Entry>(`/api/entries/${id}`, data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["entries"] });
      qc.invalidateQueries({ queryKey: ["bandwidth"] });
    },
  });
}

export function useDeleteEntry() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) =>
      api.delete(`/api/entries/${id}`).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["entries"] });
      qc.invalidateQueries({ queryKey: ["bandwidth"] });
    },
  });
}

export function useSetCapacity() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { week_of: string; capacity_hours: number }) =>
      api.put("/api/capacity", data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["bandwidth"] });
    },
  });
}

export function useAvailableUsers() {
  return useQuery<{ id: string; name: string; email: string; role: string }[]>({
    queryKey: ["team", "available"],
    queryFn: () => api.get("/api/team/available").then((r) => r.data),
  });
}

export function useAddToTeam() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (userId: string) =>
      api.post("/api/team/add", { user_id: userId }).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["team", "available"] });
      qc.invalidateQueries({ queryKey: ["bandwidth"] });
    },
  });
}

export function useRegister() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { name: string; email: string; password: string }) =>
      api.post("/auth/register", data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["me"] });
    },
  });
}

export function useLogin() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { email: string; password: string }) =>
      api.post("/auth/login", data).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["me"] });
    },
  });
}

export function useLogout() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post("/auth/logout").then((r) => r.data),
    onSuccess: () => {
      qc.setQueryData(["me"], null);
      qc.clear();
    },
  });
}
