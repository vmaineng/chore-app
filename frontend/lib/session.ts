"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api, ApiError, getStoredUserId, setStoredUserId } from "./api";
import type { Role, User } from "./types";

export function homeFor(role: Role): string {
  return role === "admin" ? "/admin" : "/chores";
}

/** Returns the logged-in user once verified; redirects away if there isn't one
 *  or if they're on the wrong side of the role split. */
export function useRequireUser(role: Role): { user: User | null } {
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    if (!getStoredUserId()) {
      router.replace("/");
      return;
    }
    api
      .me()
      .then((me) => {
        if (me.role !== role) router.replace(homeFor(me.role));
        else setUser(me);
      })
      .catch((err) => {
        if (err instanceof ApiError && err.status === 401) setStoredUserId(null);
        router.replace("/");
      });
  }, [role, router]);

  return { user };
}