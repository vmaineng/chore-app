"use client";

import { useCallback, useEffect, useState, type ReactNode } from "react";
import AddChoreForm from "@/components/AddChoreForm";
import Approvals from "@/components/Approvals";
import Header from "@/components/Header";
import PrizeRules from "@/components/PrizeRules";
import { api, errorMessage } from "@/lib/api";
import { useRequireUser } from "@/lib/session";
import {
  WEEKDAYS,
  type Approval,
  type Chore,
  type PrizeRule,
  type User,
} from "@/lib/types";

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="card p-6">
      <h2 className="mb-4 text-xl font-semibold">{title}</h2>
      {children}
    </section>
  );
}

export default function AdminPage() {
  const { user } = useRequireUser("admin");
  const [kids, setKids] = useState<User[]>([]);
  const [chores, setChores] = useState<Chore[]>([]);
  const [approvals, setApprovals] = useState<Approval[]>([]);
  const [rules, setRules] = useState<PrizeRule[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [k, c, a, r] = await Promise.all([
        api.kids(),
        api.chores(),
        api.approvals(),
        api.prizeRules(),
      ]);
      setKids(k);
      setChores(c);
      setApprovals(a);
      setRules(r);
      setError(null);
    } catch (e) {
      setError(errorMessage(e));
    }
  }, []);

  useEffect(() => {
    if (user) load();
  }, [user, load]);

  async function generateToday() {
    setNotice(null);
    try {
      const res = await api.generate();
      setNotice(
        res.created === 0
          ? `Today's chores (${res.date}) were already set up.`
          : `Created ${res.created} chores for ${res.date}.`,
      );
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  if (!user) return null;

  const kidName = (id: string) =>
    kids.find((k) => k.id === id)?.name ?? "Unknown";

  return (
    <>
      <Header name={user.name} role={user.role} />
      <main className="mx-auto max-w-3xl space-y-6 px-6 py-8">
        {error && <p className="notice">{error}</p>}

        <Card title="Today">
          <div className="flex flex-wrap items-center gap-4">
            <button onClick={generateToday} className="btn btn-primary">
              Set up today&apos;s chores
            </button>
            {notice && <p className="text-sm text-ink-soft">{notice}</p>}
          </div>
          <p className="mt-3 text-sm text-ink-soft">
            In production this runs automatically every night. Pressing it twice
            is safe.
          </p>
        </Card>

        <Card title={`Waiting for approval (${approvals.length})`}>
          <Approvals approvals={approvals} onChanged={load} />
        </Card>

        <Card title="Add a chore">
          {kids.length === 0 ? (
            <p className="text-ink-soft">Add a kid first.</p>
          ) : (
            <AddChoreForm kids={kids} onAdded={load} />
          )}
        </Card>

        <Card title="All chores">
          {chores.length === 0 ? (
            <p className="text-ink-soft">No chores yet.</p>
          ) : (
            <ul className="space-y-2">
              {chores.map((c) => (
                <li
                  key={c.id}
                  className="flex items-center justify-between rounded-xl border-2 border-line bg-surface2 p-3"
                >
                  <div>
                    <p className="font-bold">
                      {c.title}
                      {c.urgent && (
                        <span className="badge badge-danger ml-2">URGENT</span>
                      )}
                    </p>
                    <p className="text-sm text-ink-soft">
                      {kidName(c.assigned_to)} ·{" "}
                      {c.recurrence === "daily"
                        ? "Every day"
                        : `Every ${WEEKDAYS[c.weekday ?? 0]}`}
                    </p>
                  </div>
                  <span className="text-sm font-bold text-ink-soft">
                    {c.points} {c.points === 1 ? "point" : "points"}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>

        <Card title="Weekly prizes">
          <PrizeRules rules={rules} onChanged={load} />
        </Card>
      </main>
    </>
  );
}
