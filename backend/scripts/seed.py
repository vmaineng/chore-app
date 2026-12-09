import json
import urllib.request

BASE = "http://localhost:8000"


def call(method: str, path: str, body: dict | None = None, user_id: str | None = None):
    headers = {"Content-Type": "application/json"}
    if user_id:
        headers["X-User-Id"] = user_id
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


family = call("POST", "/families", {"name": "Demo Family"})
parent = call("POST", "/users", {"family_id": family["id"], "name": "Parent", "role": "admin"})
sam = call("POST", "/users", {"family_id": family["id"], "name": "Sam", "role": "kid"})
alex = call("POST", "/users", {"family_id": family["id"], "name": "Alex", "role": "kid"})
P = parent["id"]

# weekday: Monday = 0 ... Sunday = 6, so Wednesday = 2
call("POST", "/chores", {"assigned_to": sam["id"], "title": "Take out the trash",
                         "recurrence": "weekly", "weekday": 2, "urgent": True, "points": 2}, P)
call("POST", "/chores", {"assigned_to": sam["id"], "title": "Make your bed",
                         "recurrence": "daily", "points": 1}, P)
call("POST", "/chores", {"assigned_to": sam["id"], "title": "Feed the dog",
                         "recurrence": "daily", "points": 1}, P)
call("POST", "/chores", {"assigned_to": alex["id"], "title": "Set the table",
                         "recurrence": "daily", "points": 1}, P)
call("POST", "/chores", {"assigned_to": alex["id"], "title": "Unload the dishwasher",
                         "recurrence": "daily", "points": 2}, P)

call("POST", "/prize-rules", {"required_points": 5, "prize": "Pick the movie"}, P)
call("POST", "/prize-rules", {"required_points": 10, "prize": "Ice cream trip"}, P)

result = call("POST", "/generate", None, P)
print(f"Seeded Demo Family. Generated {result['created']} chores for {result['date']}.")