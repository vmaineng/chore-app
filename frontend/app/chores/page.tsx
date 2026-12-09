"use client";

import { useCallback, useEffect, useState } from "react";
import Header from "@/components/Header";
import { api, errorMessage } from "@/lib/api";
import { useRequireUser } from "@/lib/session";
import type { Progress, TodayChore } from "@/lib/types";

export default function KidPage() {
  const { user } = useRequireUser("kid");
  const [chores, setChores] = useState<TodayChore[]>([]);
  const [progress, setProgress] = useState<Progress | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async (kidId: string) => {
    try {
      const [c, p] = await Promise.all([
        api.kidChores(kidId),
        api.kidProgress(kidId),
      ]);
      setChores(c);
      setProgress(p);
      setError(null);
    } catch (e) {
      setError(errorMessage(e));
    }
  }, []);

  useEffect(() => {
    if (user) load(user.id);
  }, [user, load]);

  async function complete(instanceId: string) {
    if (!user) return;
    setBusyId(instanceId);
    try {
      await api.complete(instanceId);
      await load(user.id);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  }

  if (!user) return null;

  const urgentToDo = chores.filter((c) => c.urgent && c.status === "pending");
  const pct = progress
    ? Math.round((progress.points_into_level / progress.points_per_level) * 100)
    : 0;

  return (
    <>
      <Header name={user.name} role={user.role} />
      <main className="mx-auto max-w-2xl space-y-6 px-6 py-8">
        {urgentToDo.map((c) => (
          <div
            key={c.instance_id}
            role="alert"
            className="rounded-xl bg-red-600 p-6 text-center text-white shadow-lg"
          >
            <p className="text-sm font-semibold uppercase tracking-widest">
              Do this today
            </p>
            <p className="mt-1 text-3xl font-extrabold">{c.title}</p>
          </div>
        ))}

        {error && (
          <p className="rounded-md bg-red-50 p-4 text-red-700">{error}</p>
        )}

        {progress && (
          <section className="rounded-xl border border-slate-200 bg-white p-6">
            <div className="flex items-baseline justify-between">
              <h2 className="text-2xl font-bold">Level {progress.level}</h2>
              <p className="text-sm text-slate-500">
                {progress.points_into_level} / {progress.points_per_level}{" "}
                points to next level
              </p>
            </div>
            <div className="mt-3 h-4 overflow-hidden rounded-full bg-slate-200">
              <div
                className="h-full rounded-full bg-emerald-500 transition-all"
                style={{ width: `${pct}%` }}
              />
            </div>
            <p className="mt-4 text-sm text-slate-600">
              {progress.week_points} points this week
            </p>
            {progress.prizes_earned.length > 0 && (
              <ul className="mt-3 space-y-1">
                {progress.prizes_earned.map((p) => (
                  <li
                    key={p.prize}
                    className="rounded-md bg-amber-50 px-3 py-2 text-sm font-medium text-amber-800"
                  >
                    Prize earned: {p.prize}
                  </li>
                ))}
              </ul>
            )}
          </section>
        )}

        <section>
          <h2 className="mb-3 text-lg font-semibold">Today&apos;s chores</h2>
          {chores.length === 0 && (
            <p className="rounded-xl border border-dashed border-slate-300 p-6 text-center text-slate-500">
              Nothing to do today.
            </p>
          )}
          <ul className="space-y-3">
            {chores.map((c) => (
              <li
                key={c.instance_id}
                className="flex items-center justify-between rounded-xl border border-slate-200 bg-white p-4"
              >
                <div>
                  <p className="font-medium">{c.title}</p>
                  <p className="text-sm text-slate-500">
                    {c.points} {c.points === 1 ? "point" : "points"}
                  </p>
                </div>
                {c.status === "pending" && (
                  <button
                    onClick={() => complete(c.instance_id)}
                    disabled={busyId === c.instance_id}
                    className="rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
                  >
                    Done
                  </button>
                )}
                {c.status === "done" && (
                  <span className="rounded-full bg-amber-100 px-3 py-1 text-sm text-amber-800">
                    Waiting for parent
                  </span>
                )}
                {c.status === "approved" && (
                  <span className="rounded-full bg-emerald-100 px-3 py-1 text-sm text-emerald-800">
                    Approved
                  </span>
                )}
              </li>
            ))}
          </ul>
        </section>
      </main>
    </>
  );
}
