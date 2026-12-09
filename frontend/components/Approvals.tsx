"use client";

import { useState } from "react";
import { api, errorMessage } from "@/lib/api";
import type { Approval } from "@/lib/types";

export default function Approvals({
  approvals,
  onChanged,
}: {
  approvals: Approval[];
  onChanged: () => void;
}) {
  const [busyId, setBusyId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function act(id: string, action: "approve" | "reject") {
    setBusyId(id);
    setError(null);
    try {
      await (action === "approve" ? api.approve(id) : api.reject(id));
      onChanged();
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setBusyId(null);
    }
  }

  if (approvals.length === 0) {
    return <p className="text-slate-500">Nothing waiting for approval.</p>;
  }

  return (
    <div className="space-y-3">
      {error && (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-700">{error}</p>
      )}
      <ul className="space-y-2">
        {approvals.map((a) => (
          <li
            key={a.instance_id}
            className="flex items-center justify-between rounded-lg border border-slate-200 p-3"
          >
            <div>
              <p className="font-medium">
                {a.kid_name}: {a.title}
              </p>
              <p className="text-sm text-slate-500">
                {a.points} {a.points === 1 ? "point" : "points"} · {a.due_date}
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => act(a.instance_id, "reject")}
                disabled={busyId === a.instance_id}
                className="rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-100 disabled:opacity-50"
              >
                Send back
              </button>
              <button
                onClick={() => act(a.instance_id, "approve")}
                disabled={busyId === a.instance_id}
                className="rounded-md bg-emerald-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                Approve
              </button>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
