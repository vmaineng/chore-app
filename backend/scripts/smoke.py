import json
import urllib.request

BASE = "http://localhost:8000"


def call(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


family = call("POST", "/families", {"name": "Test Family"})
parent = call("POST", "/users", {"family_id": family["id"], "name": "Parent", "role": "admin"})
kid = call("POST", "/users", {"family_id": family["id"], "name": "Sam", "role": "kid"})

# weekday: Monday = 0 ... Sunday = 6, so Wednesday = 2
call("POST", "/chores", {
    "family_id": family["id"], "assigned_to": kid["id"],
    "title": "Take out the trash", "recurrence": "weekly",
    "weekday": 2, "urgent": True, "points": 2,
})
call("POST", "/chores", {
    "family_id": family["id"], "assigned_to": kid["id"],
    "title": "Make your bed", "recurrence": "daily", "points": 1,
})

for day in ("2026-12-08", "2026-12-09"):  # Tuesday, Wednesday
    first = call("POST", f"/families/{family['id']}/generate?day={day}")
    again = call("POST", f"/families/{family['id']}/generate?day={day}")
    print(f"\n{day}: created {first['created']}, re-run created {again['created']}")
    for chore in call("GET", f"/kids/{kid['id']}/chores?day={day}"):
        flag = "URGENT" if chore["urgent"] else "      "
        print(f"  {flag} {chore['title']} ({chore['points']} pts, {chore['status']})")