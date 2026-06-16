import { useState } from "react";
import { Pencil, Plus, X, Lock, Globe } from "lucide-react";
import {
  useProjects,
  useCreateProject,
  useUpdateProject,
  useMe,
} from "../api/hooks";
import type { Project } from "../api/types";

export default function ProjectsPage() {
  const { data: projects, isLoading } = useProjects();
  const { data: me } = useMe();
  const createProject = useCreateProject();
  const updateProject = useUpdateProject();

  const [showCreate, setShowCreate] = useState(false);
  const [editId, setEditId] = useState<string | null>(null);

  return (
    <div className="p-4 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold" style={{ color: "var(--text)" }}>
          Projects
        </h2>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-ghost inline-flex items-center gap-1.5 text-sm"
        >
          <Plus size={14} />
          New Project
        </button>
      </div>

      {showCreate && (
        <ProjectForm
          onSave={(data) => {
            createProject.mutate(data, { onSuccess: () => setShowCreate(false) });
          }}
          onCancel={() => setShowCreate(false)}
          isPending={createProject.isPending}
        />
      )}

      {isLoading ? (
        <p style={{ color: "var(--muted)" }}>Loading…</p>
      ) : !projects?.length ? (
        <p style={{ color: "var(--muted)" }}>No projects yet.</p>
      ) : (
        <div className="space-y-2">
          {projects.map((p) => (
            <div key={p.id}>
              {editId === p.id ? (
                <ProjectForm
                  project={p}
                  onSave={(data) => {
                    updateProject.mutate(
                      { id: p.id, data },
                      { onSuccess: () => setEditId(null) },
                    );
                  }}
                  onCancel={() => setEditId(null)}
                  isPending={updateProject.isPending}
                />
              ) : (
                <ProjectRow
                  project={p}
                  canEdit={!p.created_by || p.created_by === me?.id}
                  onEdit={() => setEditId(p.id)}
                  onArchive={() => {
                    updateProject.mutate({ id: p.id, data: { active: false } });
                  }}
                />
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function ProjectRow({
  project,
  canEdit,
  onEdit,
  onArchive,
}: {
  project: Project;
  canEdit: boolean;
  onEdit: () => void;
  onArchive: () => void;
}) {
  return (
    <div
      className="flex items-center gap-3 px-4 py-3 rounded-lg"
      style={{ background: "var(--panel)" }}
    >
      <span
        className="w-3 h-3 rounded-full shrink-0"
        style={{ backgroundColor: project.color }}
      />
      <div className="flex-1 min-w-0">
        <span className="text-sm font-medium" style={{ color: "var(--text)" }}>
          {project.name}
        </span>
        {project.client && (
          <span className="text-xs ml-2" style={{ color: "var(--muted)" }}>
            · {project.client}
          </span>
        )}
      </div>
      <span className="shrink-0" style={{ color: "var(--muted)" }}>
        {project.visibility === "private" ? (
          <Lock size={13} />
        ) : (
          <Globe size={13} />
        )}
      </span>
      {canEdit && (
        <div className="flex gap-1 shrink-0">
          <button
            onClick={onEdit}
            className="p-1.5 rounded hover:bg-[var(--panel2)]"
            title="Edit"
          >
            <Pencil size={13} color="var(--muted)" />
          </button>
          <button
            onClick={onArchive}
            className="p-1.5 rounded hover:bg-[var(--panel2)]"
            title="Archive"
          >
            <X size={13} color="var(--muted)" />
          </button>
        </div>
      )}
    </div>
  );
}

function ProjectForm({
  project,
  onSave,
  onCancel,
  isPending,
}: {
  project?: Project;
  onSave: (data: {
    name: string;
    client: string;
    color: string;
    visibility: string;
  }) => void;
  onCancel: () => void;
  isPending: boolean;
}) {
  const [name, setName] = useState(project?.name ?? "");
  const [client, setClient] = useState(project?.client ?? "");
  const [color, setColor] = useState(project?.color ?? "#4f8cff");
  const [visibility, setVisibility] = useState(project?.visibility ?? "public");

  return (
    <div
      className="p-4 rounded-lg mb-2 space-y-3"
      style={{ background: "var(--panel)" }}
    >
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
            Name
          </label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Project name"
            className="modal-input"
            autoFocus
          />
        </div>
        <div>
          <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
            Client
          </label>
          <input
            value={client}
            onChange={(e) => setClient(e.target.value)}
            placeholder="Client name (optional)"
            className="modal-input"
          />
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
            Color
          </label>
          <input
            type="color"
            value={color}
            onChange={(e) => setColor(e.target.value)}
            className="modal-input h-9 p-1 cursor-pointer"
          />
        </div>
        <div>
          <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
            Visibility
          </label>
          <select
            value={visibility}
            onChange={(e) => setVisibility(e.target.value)}
            className="modal-input"
          >
            <option value="public">Public</option>
            <option value="private">Private</option>
          </select>
        </div>
      </div>
      <div className="flex gap-2">
        <button
          onClick={() => onSave({ name, client, color, visibility })}
          disabled={isPending || !name.trim()}
          className="btn-primary text-sm py-1.5 px-4"
        >
          {isPending ? "Saving…" : project ? "Update" : "Create"}
        </button>
        <button onClick={onCancel} className="btn-ghost text-sm py-1.5 px-4">
          Cancel
        </button>
      </div>
    </div>
  );
}
