"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import ThemeToggle from "@/components/ThemeToggle";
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
    <main className="mx-auto max-w-xl px-6 py-12">
      <div className="mb-8 flex justify-end">
        <ThemeToggle />
      </div>

      <h1 className="text-4xl font-bold">Chore App</h1>
      <p className="mt-2 text-ink-soft">
        Dev sign-in: pick who you are. (Real login with Cognito comes later.)
      </p>

      {error && (
        <p className="notice mt-6">
          Can&apos;t reach the API ({error}). Is uvicorn running on port 8000?
        </p>
      )}
      {users && users.length === 0 && (
        <p className="mt-6 text-ink-soft">
          No users yet. Run <code>python scripts/seed.py</code> in the backend
          folder.
        </p>
      )}

      {Object.entries(byFamily).map(([family, members]) => (
        <section key={family} className="mt-8">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-ink-soft">
            {family}
          </h2>
          <div className="mt-3 flex flex-wrap gap-4">
            {members.map((u) => (
              <button
                key={u.id}
                onClick={() => signIn(u)}
                className="card flex items-center gap-3 p-4 text-left transition hover:-translate-y-0.5"
              >
                <span
                  className={`font-display grid h-11 w-11 place-items-center rounded-full text-xl font-bold ${
                    u.role === "admin"
                      ? "bg-primary text-on-primary"
                      : "bg-accent text-on-accent"
                  }`}
                >
                  {u.name.charAt(0).toUpperCase()}
                </span>
                <span>
                  <span className="block font-bold">{u.name}</span>
                  <span className="text-sm text-ink-soft">
                    {u.role === "admin" ? "Parent" : "Kid"}
                  </span>
                </span>
              </button>
            ))}
          </div>
        </section>
      ))}
    </main>
  );
}
