import json
import sys
import urllib.error
import urllib.request

BASE = "http://localhost:8000"
failures = 0


def call(method: str, path: str, body: dict | None = None, user_id: str | None = None):
    headers = {"Content-Type": "application/json"}
    if user_id:
        headers["X-User-Id"] = user_id
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def check(label: str, got, want) -> None:
    global failures
    ok = got == want
    failures += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  (got {got!r}, want {want!r})"))


# --- setup: two families so we can test isolation -----------------------------
_, family = call("POST", "/families", {"name": "Test Family"})
_, parent = call("POST", "/users", {"family_id": family["id"], "name": "Parent", "role": "admin"})
_, kid = call("POST", "/users", {"family_id": family["id"], "name": "Sam", "role": "kid"})

_, other_family = call("POST", "/families", {"name": "Other Family"})
_, other_parent = call("POST", "/users", {"family_id": other_family["id"], "name": "Other Parent", "role": "admin"})

P, K, O = parent["id"], kid["id"], other_parent["id"]

# weekday: Monday = 0 ... Sunday = 6, so Wednesday = 2
status, _ = call("POST", "/chores", {
    "assigned_to": K, "title": "Take out the trash",
    "recurrence": "weekly", "weekday": 2, "urgent": True, "points": 2,
}, user_id=P)
check("parent creates trash chore", status, 201)

status, _ = call("POST", "/chores", {
    "assigned_to": K, "title": "Make your bed", "recurrence": "daily", "points": 1,
}, user_id=P)
check("parent creates daily chore", status, 201)

status, _ = call("POST", "/chores", {
    "assigned_to": K, "title": "Sneaky chore", "recurrence": "daily",
}, user_id=K)
check("kid cannot create chores", status, 403)

status, _ = call("POST", "/chores", {"assigned_to": K, "title": "x", "recurrence": "daily"})
check("no header -> 401", status, 401)

# --- the Wednesday flow --------------------------------------------------------
DAY = "2026-12-09"  # a Wednesday
_, gen = call("POST", f"/generate?day={DAY}", user_id=P)
check("generate creates 2 instances", gen["created"], 2)

_, chores = call("GET", f"/kids/{K}/chores?day={DAY}", user_id=K)
check("kid sees trash chore first", chores[0]["title"], "Take out the trash")
trash_id = chores[0]["instance_id"]

status, _ = call("GET", f"/kids/{K}/chores?day={DAY}", user_id=O)
check("other family's parent can't see the kid", status, 404)

status, _ = call("POST", f"/instances/{trash_id}/approve", user_id=K)
check("kid cannot approve", status, 403)

status, body = call("POST", f"/instances/{trash_id}/complete", user_id=K)
check("kid completes chore", (status, body["status"]), (200, "done"))

status, _ = call("POST", f"/instances/{trash_id}/complete", user_id=K)
check("completing twice -> 409", status, 409)

status, _ = call("POST", f"/instances/{trash_id}/approve", user_id=O)
check("other family's parent can't approve", status, 404)

_, progress = call("GET", f"/kids/{K}/progress?day={DAY}", user_id=K)
check("points don't count before approval", progress["total_points"], 0)

status, body = call("POST", f"/instances/{trash_id}/approve", user_id=P)
check("parent approves", (status, body["status"]), (200, "approved"))

_, progress = call("GET", f"/kids/{K}/progress?day={DAY}", user_id=K)
check("2 points after approval", progress["total_points"], 2)
check("still level 1", progress["level"], 1)
check("week points = 2", progress["week_points"], 2)
check("no prizes yet (no rules)", progress["prizes_earned"], [])

status, _ = call("POST", "/prize-rules", {"required_points": 2, "prize": "Movie night"}, user_id=K)
check("kid cannot create prize rules", status, 403)

status, _ = call("POST", "/prize-rules", {"required_points": 2, "prize": "Movie night"}, user_id=P)
check("parent creates prize rule", status, 201)

_, progress = call("GET", f"/kids/{K}/progress?day={DAY}", user_id=K)
check("prize earned", [p["prize"] for p in progress["prizes_earned"]], ["Movie night"])

print(f"\n{'All checks passed' if failures == 0 else str(failures) + ' check(s) FAILED'}")
sys.exit(1 if failures else 0)