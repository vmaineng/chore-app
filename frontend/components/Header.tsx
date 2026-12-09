"use client";

import { useRouter } from "next/navigation";
import ThemeToggle from "@/components/ThemeToggle";
import { setStoredUserId } from "@/lib/api";
import type { Role } from "@/lib/types";

export default function Header({ name, role }: { name: string; role: Role }) {
  const router = useRouter();

  function signOut() {
    setStoredUserId(null);
    router.replace("/");
  }

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 border-b-2 border-line bg-surface px-6 py-4">
      <div className="flex items-center gap-3">
        <span className="font-display grid h-10 w-10 place-items-center rounded-xl bg-primary text-xl font-bold text-on-primary">
          C
        </span>
        <div>
          <p className="font-display text-lg font-semibold leading-tight">
            Chore App
          </p>
          <p className="text-sm text-ink-soft">
            {name} · {role === "admin" ? "Parent" : "Kid"}
          </p>
        </div>
      </div>
      <div className="flex items-center gap-3">
        <ThemeToggle />
        <button onClick={signOut} className="btn btn-ghost btn-sm">
          Switch user
        </button>
      </div>
    </header>
  );
}
