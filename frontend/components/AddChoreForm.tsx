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

  const field = "w-full rounded-md border border-slate-300 bg-white px-3 py-2";

  return (
    <form onSubmit={submit} className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-sm font-medium">
          Chore
          <input
            className={field}
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Take out the trash"
            required
          />
        </label>
        <label className="block text-sm font-medium">
          For
          <select
            className={field}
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
        <label className="block text-sm font-medium">
          Repeats
          <select
            className={field}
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
          <label className="block text-sm font-medium">
            On
            <select
              className={field}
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
        <label className="block text-sm font-medium">
          Points
          <input
            className={field}
            type="number"
            min={0}
            value={points}
            onChange={(e) => setPoints(Number(e.target.value))}
          />
        </label>
        <label className="flex items-center gap-2 pt-6 text-sm font-medium">
          <input
            type="checkbox"
            checked={urgent}
            onChange={(e) => setUrgent(e.target.checked)}
          />
          Urgent (shows a big red alert, like trash day)
        </label>
      </div>
      {error && (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>
      )}
      <button
        type="submit"
        disabled={saving || !kidId}
        className="rounded-lg bg-slate-900 px-4 py-2 font-medium text-white hover:bg-slate-700 disabled:opacity-50"
      >
        Add chore
      </button>
    </form>
  );
}
