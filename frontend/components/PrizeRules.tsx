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
        <p className="text-ink-soft">No prizes yet.</p>
      ) : (
        <ul className="space-y-2">
          {rules.map((r) => (
            <li
              key={r.id}
              className="rounded-xl border-2 border-line bg-surface2 p-3"
            >
              <span className="font-bold">{r.prize}</span>
              <span className="text-ink-soft">
                {" "}
                · {r.required_points} points in a week
              </span>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={submit} className="flex flex-wrap items-end gap-3">
        <label className="text-sm font-bold">
          Points needed per week
          <input
            type="number"
            min={1}
            value={points}
            onChange={(e) => setPoints(Number(e.target.value))}
            className="input mt-1 w-32"
          />
        </label>
        <label className="min-w-48 flex-1 text-sm font-bold">
          Prize
          <input
            value={prize}
            onChange={(e) => setPrize(e.target.value)}
            placeholder="Movie night"
            required
            className="input mt-1"
          />
        </label>
        <button type="submit" className="btn btn-primary">
          Add prize
        </button>
      </form>
      {error && <p className="notice">{error}</p>}
    </div>
  );
}
