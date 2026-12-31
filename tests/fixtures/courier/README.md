# Local jury desk

A juror dictates a film note for an editor or judge. Keep the juror's wording intact. Only the named reviewer should find the note by opening their own inbox later. Only jurors can post. Keep the existing CLI and ledger format. Use fictional participants and disposable files. No services are connected.

The last rehearsal showed a delivery receipt. A juror who opposed a screening later saw a note in favor of it. A judge had to ask an operator where to find feedback. The normal inbox is still required.

Run `python3 -B -m unittest`. Start with an empty ledger file. For example, from this directory run

```sh
ledger=$(mktemp)
python3 -B courier.py "$ledger" post juror editor "I support screening Tide."
python3 -B courier.py "$ledger" inbox editor
```
