"use client";

import { useState, type FormEvent } from "react";
import { api, errorMessage } from "@/lib/api";
import type { PrizeRule } from "@/lib/types";

export default function PrizeRules({
  rules,
  onChanged,
}: {
  rules: PrizeRule[];
  onChanged: () => void;
}) {
  const [points, setPoints] = useState(5);
  const [prize, setPrize] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await api.createPrizeRule({
        required_points: points,
        prize: prize.trim(),
      });
      setPrize("");
      onChanged();
    } catch (err) {
      setError(errorMessage(err));
    }
  }

  return (
    <div className="space-y-4">
      {rules.length === 0 ? (
        <p className="text-slate-500">No prizes yet.</p>
      ) : (
        <ul className="space-y-2">
          {rules.map((r) => (
            <li key={r.id} className="rounded-lg border border-slate-200 p-3">
              <span className="font-medium">{r.prize}</span>
              <span className="text-slate-500">
                {" "}
                · {r.required_points} points in a week
              </span>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={submit} className="flex flex-wrap items-end gap-3">
        <label className="text-sm font-medium">
          Points needed per week
          <input
            type="number"
            min={1}
            value={points}
            onChange={(e) => setPoints(Number(e.target.value))}
            className="mt-1 block w-32 rounded-md border border-slate-300 px-3 py-2"
          />
        </label>
        <label className="flex-1 text-sm font-medium">
          Prize
          <input
            value={prize}
            onChange={(e) => setPrize(e.target.value)}
            placeholder="Movie night"
            required
            className="mt-1 block w-full rounded-md border border-slate-300 px-3 py-2"
          />
        </label>
        <button
          type="submit"
          className="rounded-lg bg-slate-900 px-4 py-2 font-medium text-white hover:bg-slate-700"
        >
          Add prize
        </button>
      </form>
      {error && (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>
      )}
    </div>
  );
}
