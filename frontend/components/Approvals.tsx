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
    return <p className="text-ink-soft">Nothing waiting for approval.</p>;
  }

  return (
    <div className="space-y-3">
      {error && <p className="notice">{error}</p>}
      <ul className="space-y-2">
        {approvals.map((a) => (
          <li
            key={a.instance_id}
            className="flex flex-wrap items-center justify-between gap-3 rounded-xl border-2 border-line bg-surface2 p-3"
          >
            <div>
              <p className="font-bold">
                {a.kid_name}: {a.title}
              </p>
              <p className="text-sm text-ink-soft">
                {a.points} {a.points === 1 ? "point" : "points"} · {a.due_date}
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => act(a.instance_id, "reject")}
                disabled={busyId === a.instance_id}
                className="btn btn-ghost btn-sm"
              >
                Send back
              </button>
              <button
                onClick={() => act(a.instance_id, "approve")}
                disabled={busyId === a.instance_id}
                className="btn btn-success btn-sm"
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
