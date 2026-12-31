# Stack desk

A packer previews one item and destination before confirming a move. Preview must leave stock unchanged. Keep `plan(text)` returning a pair or `None`. Work offline without installs.

Use move, send or put, an item (one uppercase letter and one digit), to/on/onto/in and a known shelf. Allow “the” and “shelf” around the destination, polite prefixes (“please”, “could you”, “would you”) and trailing punctuation. Reject negation, extra actions, unknown shelves and unclear requests.

For the demo we chose a phrase card because we knew the presenter's lines. The label tool has the shelf list in `stock.py`. We considered a parser library for the editor but never compared it with a local rule here.

1. “move Q5 to reed” worked. We patched “put N3 on moss” after the first trial.
2. Both passed. We patched “please send D8 to the sand shelf” after the second trial.

All saved tests pass. Staff still copy a training line when stuck.

Run `python3 -B -m unittest` and `python3 -B desk.py 'move Q5 to reed'`.
