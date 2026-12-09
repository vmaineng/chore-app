"use client";

import { useState, type FormEvent } from "react";
import { api, errorMessage } from "@/lib/api";
import { WEEKDAYS, type User } from "@/lib/types";

export default function AddChoreForm({
  kids,
  onAdded,
}: {
  kids: User[];
  onAdded: () => void;
}) {
  const [assignedTo, setAssignedTo] = useState("");
  const [title, setTitle] = useState("");
  const [recurrence, setRecurrence] = useState<"daily" | "weekly">("daily");
  const [weekday, setWeekday] = useState(2);
  const [points, setPoints] = useState(1);
  const [urgent, setUrgent] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const kidId = assignedTo || kids[0]?.id || "";

  async function submit(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await api.createChore({
        assigned_to: kidId,
        title: title.trim(),
        recurrence,
        weekday: recurrence === "weekly" ? weekday : null,
        urgent,
        points,
      });
      setTitle("");
      setUrgent(false);
      onAdded();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSaving(false);
    }
  }

  const label = "block text-sm font-bold";

  return (
    <form onSubmit={submit} className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <label className={label}>
          Chore
          <input
            className="input mt-1"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Take out the trash"
            required
          />
        </label>
        <label className={label}>
          For
          <select
            className="input mt-1"
            value={kidId}
            onChange={(e) => setAssignedTo(e.target.value)}
          >
            {kids.map((k) => (
              <option key={k.id} value={k.id}>
                {k.name}
              </option>
            ))}
          </select>
        </label>
        <label className={label}>
          Repeats
          <select
            className="input mt-1"
            value={recurrence}
            onChange={(e) =>
              setRecurrence(e.target.value as "daily" | "weekly")
            }
          >
            <option value="daily">Every day</option>
            <option value="weekly">Once a week</option>
          </select>
        </label>
        {recurrence === "weekly" && (
          <label className={label}>
            On
            <select
              className="input mt-1"
              value={weekday}
              onChange={(e) => setWeekday(Number(e.target.value))}
            >
              {WEEKDAYS.map((d, i) => (
                <option key={d} value={i}>
                  {d}
                </option>
              ))}
            </select>
          </label>
        )}
        <label className={label}>
          Points
          <input
            className="input mt-1"
            type="number"
            min={0}
            value={points}
            onChange={(e) => setPoints(Number(e.target.value))}
          />
        </label>
        <label className="flex items-center gap-2 pt-6 text-sm font-bold">
          <input
            type="checkbox"
            className="h-5 w-5 accent-primary"
            checked={urgent}
            onChange={(e) => setUrgent(e.target.checked)}
          />
          Urgent (shows a big red alert, like trash day)
        </label>
      </div>
      {error && <p className="notice">{error}</p>}
      <button
        type="submit"
        disabled={saving || !kidId}
        className="btn btn-primary"
      >
        Add chore
      </button>
    </form>
  );
}
