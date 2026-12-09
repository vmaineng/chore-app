"use client";

import { useRouter } from "next/navigation";
import { setStoredUserId } from "@/lib/api";
import type { Role } from "@/lib/types";

export default function Header({ name, role }: { name: string; role: Role }) {
  const router = useRouter();

  function signOut() {
    setStoredUserId(null);
    router.replace("/");
  }

  return (
    <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-4">
      <div>
        <p className="text-lg font-semibold">Chore App</p>
        <p className="text-sm text-slate-500">
          {name} · {role === "admin" ? "Parent" : "Kid"}
        </p>
      </div>
      <button
        onClick={signOut}
        className="rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-100"
      >
        Switch user
      </button>
    </header>
  );
}
