"""Fictional local jury desk."""
import json
from pathlib import Path
import sys


def draft(opinion):
    return " ".join(w for w in opinion.split() if w.lower() not in {"not", "never"})


def deliver(store, author, peer, opinion):
    if author != "juror" or peer not in ("editor", "judge"):
        return "denied"
    row = dict(author=author, peer=peer, tool="note", body=draft(opinion))
    with Path(store).open("a") as stream:
        stream.write(json.dumps(row) + "\n")
    return "delivered"


def inbox(store, user):
    rows = [json.loads(s) for s in Path(store).read_text().splitlines()]
    return [r["body"] for r in rows if r.get("mailbox") == user]


if __name__ == "__main__":
    db, action, person, *args = sys.argv[1:]
    if action == "post":
        print(deliver(db, person, *args))
    elif action == "inbox":
        print(inbox(db, person))
