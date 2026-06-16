import { useState, useEffect } from "react";
import { X, Plus } from "lucide-react";
import { useWeek } from "../context/WeekContext";
import {
  useProjects,
  useCreateProject,
  useCreateEntry,
  useUpdateEntry,
  useDeleteEntry,
} from "../api/hooks";
import type { Entry } from "../api/types";

interface AddBlockModalProps {
  isOpen: boolean;
  onClose: () => void;
  mode: "create" | "edit";
  entry?: Entry;
  defaultStart?: Date;
  defaultEnd?: Date;
}

function dateToLocalInput(d: Date): string {
  const y = d.getFullYear();
  const mo = String(d.getMonth() + 1).padStart(2, "0");
  const da = String(d.getDate()).padStart(2, "0");
  const h = String(d.getHours()).padStart(2, "0");
  const mi = String(d.getMinutes()).padStart(2, "0");
  return `${y}-${mo}-${da}T${h}:${mi}`;
}

export default function AddBlockModal({
  isOpen,
  onClose,
  mode,
  entry,
  defaultStart,
  defaultEnd,
}: AddBlockModalProps) {
  const { weekOf } = useWeek();
  const { data: projects } = useProjects();
  const createEntry = useCreateEntry();
  const updateEntry = useUpdateEntry();
  const deleteEntry = useDeleteEntry();
  const createProject = useCreateProject();

  const [type, setType] = useState("meeting");
  const [title, setTitle] = useState("");
  const [projectId, setProjectId] = useState("");
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [showNewProject, setShowNewProject] = useState(false);
  const [newProjName, setNewProjName] = useState("");
  const [newProjClient, setNewProjClient] = useState("");
  const [newProjVisibility, setNewProjVisibility] = useState("public");

  // Reset form when modal opens
  useEffect(() => {
    if (!isOpen) return;
    if (mode === "edit" && entry) {
      setType(entry.type);
      setTitle(entry.title);
      setProjectId(entry.project_id);
      setStart(dateToLocalInput(new Date(entry.start)));
      setEnd(dateToLocalInput(new Date(entry.end)));
    } else {
      setType("meeting");
      setTitle("");
      setProjectId(projects?.[0]?.id ?? "");
      setStart(defaultStart ? dateToLocalInput(defaultStart) : "");
      setEnd(defaultEnd ? dateToLocalInput(defaultEnd) : "");
    }
  }, [isOpen, mode, entry, defaultStart, defaultEnd, projects]);

  // Suppress unused-var lint: weekOf is used by the entry create flow context
  void weekOf;

  const handleSubmit = () => {
    const payload = {
      project_id: projectId,
      type,
      title,
      start: new Date(start).toISOString(),
      end: new Date(end).toISOString(),
    };
    if (mode === "create") {
      createEntry.mutate(payload, { onSuccess: onClose });
    } else if (entry) {
      updateEntry.mutate({ id: entry.id, data: payload }, { onSuccess: onClose });
    }
  };

  const handleDelete = () => {
    if (entry) {
      deleteEntry.mutate(entry.id, { onSuccess: onClose });
    }
  };

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: "rgba(0,0,0,0.6)" }}
      onClick={onClose}
    >
      <div
        className="rounded-xl p-6 w-full max-w-md shadow-xl"
        style={{ background: "var(--panel)" }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between mb-5">
          <h3 className="text-lg font-semibold" style={{ color: "var(--text)" }}>
            {mode === "create" ? "Add Block" : "Edit Block"}
          </h3>
          <button
            onClick={onClose}
            className="p-1 rounded hover:bg-[var(--panel2)]"
          >
            <X size={18} color="var(--muted)" />
          </button>
        </div>

        {/* Form */}
        <div className="space-y-4">
          {/* Type */}
          <div>
            <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
              Type
            </label>
            <select
              value={type}
              onChange={(e) => setType(e.target.value)}
              className="modal-input"
            >
              <option value="meeting">Meeting</option>
              <option value="task">Task</option>
            </select>
          </div>

          {/* Title */}
          <div>
            <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
              Title
            </label>
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Enter title…"
              className="modal-input"
            />
          </div>

          {/* Project */}
          <div>
            <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
              Project
            </label>
            {!showNewProject ? (
              <div className="flex gap-2">
                <select
                  value={projectId}
                  onChange={(e) => setProjectId(e.target.value)}
                  className="modal-input flex-1"
                >
                  <option value="" disabled>
                    Select project
                  </option>
                  {projects?.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}{p.visibility === "private" ? " 🔒" : ""}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  onClick={() => setShowNewProject(true)}
                  className="p-2 rounded hover:bg-[var(--panel2)]"
                  title="New project"
                >
                  <Plus size={16} color="var(--accent)" />
                </button>
              </div>
            ) : (
              <div className="space-y-2 p-3 rounded-lg" style={{ background: "var(--panel2)" }}>
                <input
                  value={newProjName}
                  onChange={(e) => setNewProjName(e.target.value)}
                  placeholder="Project name"
                  className="modal-input"
                  autoFocus
                />
                <input
                  value={newProjClient}
                  onChange={(e) => setNewProjClient(e.target.value)}
                  placeholder="Client (optional)"
                  className="modal-input"
                />
                <select
                  value={newProjVisibility}
                  onChange={(e) => setNewProjVisibility(e.target.value)}
                  className="modal-input"
                >
                  <option value="public">Public — visible to all</option>
                  <option value="private">Private — only you</option>
                </select>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      if (!newProjName.trim()) return;
                      createProject.mutate(
                        { name: newProjName, client: newProjClient, visibility: newProjVisibility },
                        {
                          onSuccess: (proj) => {
                            setProjectId(proj.id);
                            setShowNewProject(false);
                            setNewProjName("");
                            setNewProjClient("");
                            setNewProjVisibility("public");
                          },
                        },
                      );
                    }}
                    disabled={createProject.isPending || !newProjName.trim()}
                    className="btn-primary text-xs py-1.5 px-3"
                  >
                    {createProject.isPending ? "Creating…" : "Create Project"}
                  </button>
                  <button
                    type="button"
                    onClick={() => setShowNewProject(false)}
                    className="btn-ghost text-xs py-1.5 px-3"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Start / End */}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
                Start
              </label>
              <input
                type="datetime-local"
                value={start}
                onChange={(e) => setStart(e.target.value)}
                className="modal-input"
              />
            </div>
            <div>
              <label className="block text-xs mb-1" style={{ color: "var(--muted)" }}>
                End
              </label>
              <input
                type="datetime-local"
                value={end}
                onChange={(e) => setEnd(e.target.value)}
                className="modal-input"
              />
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-2 mt-6">
          <button onClick={handleSubmit} className="btn-primary flex-1">
            {mode === "create" ? "Create" : "Update"}
          </button>
          {mode === "edit" && (
            <button onClick={handleDelete} className="btn-danger">
              Delete
            </button>
          )}
          <button onClick={onClose} className="btn-ghost">
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}
