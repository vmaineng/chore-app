"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, errorMessage, setStoredUserId } from "@/lib/api";
import { homeFor } from "@/lib/session";
import type { DevUser } from "@/lib/types";

export default function LoginPage() {
  const router = useRouter();
  const [users, setUsers] = useState<DevUser[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .devUsers()
      .then(setUsers)
      .catch((e) => setError(errorMessage(e)));
  }, []);

  function signIn(user: DevUser) {
    setStoredUserId(user.id);
    router.push(homeFor(user.role));
  }

  const byFamily = (users ?? []).reduce<Record<string, DevUser[]>>((acc, u) => {
    (acc[u.family_name] ??= []).push(u);
    return acc;
  }, {});

  return (
    <main className="mx-auto max-w-xl px-6 py-16">
      <h1 className="text-3xl font-bold">Chore App</h1>
      <p className="mt-2 text-slate-600">
        Dev sign-in: pick who you are. (Real login with Cognito comes later.)
      </p>

      {error && (
        <p className="mt-6 rounded-md bg-red-50 p-4 text-red-700">
          Can&apos;t reach the API ({error}). Is uvicorn running on port 8000?
        </p>
      )}
      {users && users.length === 0 && (
        <p className="mt-6 text-slate-600">
          No users yet. Run <code>python scripts/seed.py</code> in the backend
          folder.
        </p>
      )}

      {Object.entries(byFamily).map(([family, members]) => (
        <section key={family} className="mt-8">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
            {family}
          </h2>
          <div className="mt-3 flex flex-wrap gap-3">
            {members.map((u) => (
              <button
                key={u.id}
                onClick={() => signIn(u)}
                className="rounded-lg border border-slate-300 bg-white px-5 py-3 text-left shadow-sm hover:border-slate-400 hover:bg-slate-100"
              >
                <span className="block font-medium">{u.name}</span>
                <span className="text-sm text-slate-500">
                  {u.role === "admin" ? "Parent" : "Kid"}
                </span>
              </button>
            ))}
          </div>
        </section>
      ))}
    </main>
  );
}
