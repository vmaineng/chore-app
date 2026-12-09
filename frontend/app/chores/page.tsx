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
  const allDone =
    chores.length > 0 && chores.every((c) => c.status !== "pending");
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
            className="alert-banner p-6 text-center"
          >
            <p className="text-sm font-extrabold uppercase tracking-widest">
              Do this today!
            </p>
            <p className="font-display mt-1 text-3xl font-bold">{c.title}</p>
          </div>
        ))}

        {error && <p className="notice">{error}</p>}

        {progress && (
          <section className="card p-6">
            <div className="flex items-center gap-4">
              <div className="level-bubble" aria-hidden="true">
                {progress.level}
              </div>
              <div className="flex-1">
                <h2 className="text-2xl font-semibold">
                  Level {progress.level}
                </h2>
                <p className="text-sm text-ink-soft">
                  {progress.points_into_level} / {progress.points_per_level}{" "}
                  points to level {progress.level + 1}
                </p>
              </div>
            </div>
            <div
              className="track mt-4"
              role="progressbar"
              aria-label="Progress to next level"
              aria-valuenow={pct}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div className="fill" style={{ width: `${pct}%` }} />
            </div>
            <p className="mt-4 text-sm text-ink-soft">
              {progress.week_points} points this week
            </p>
            {progress.prizes_earned.length > 0 && (
              <ul className="mt-3 space-y-2">
                {progress.prizes_earned.map((p) => (
                  <li key={p.prize} className="prize">
                    ★ Prize earned: {p.prize}
                  </li>
                ))}
              </ul>
            )}
          </section>
        )}

        <section>
          <h2 className="mb-3 text-xl font-semibold">Today&apos;s chores</h2>
          {allDone && (
            <p className="mb-3 rounded-2xl bg-[var(--success-soft)] p-4 text-center font-bold text-[var(--success-ink)]">
              All done for today. Great job!
            </p>
          )}
          {chores.length === 0 && (
            <p className="card p-6 text-center text-ink-soft">
              Nothing to do today.
            </p>
          )}
          <ul className="space-y-3">
            {chores.map((c) => (
              <li
                key={c.instance_id}
                className="card flex items-center justify-between p-4"
              >
                <div>
                  <p className="font-bold">{c.title}</p>
                  <p className="text-sm text-ink-soft">
                    {c.points} {c.points === 1 ? "point" : "points"}
                  </p>
                </div>
                {c.status === "pending" && (
                  <button
                    onClick={() => complete(c.instance_id)}
                    disabled={busyId === c.instance_id}
                    className="btn btn-success"
                  >
                    Done!
                  </button>
                )}
                {c.status === "done" && (
                  <span className="badge badge-warn">Waiting for parent</span>
                )}
                {c.status === "approved" && (
                  <span className="badge badge-success">Approved</span>
                )}
              </li>
            ))}
          </ul>
        </section>
      </main>
    </>
  );
}
