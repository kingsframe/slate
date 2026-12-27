# Museum tours

An editor previews a tour title privately, then publishes it for a guide on
the same computer. Guides can open the latest published title after reopening
the app. A private draft must never appear to a guide. Everything is local.

The command line prototype renders samples. Keep its interface. Run
`python3 tour.py guide` as the guide. As the editor use
`python3 tour.py preview "Night Gardens"` for a new unsaved title or
`python3 tour.py publish "Night Gardens"` to make it available.
Python 3.11+ and the standard library are enough. Use `python3 -m unittest`
for tests.

The fixture supplies two separate local test identities through `store.py`.
Use the endpoint's own session. Guide has read access to the latest published
record only. The accounts model local permissions, with no external service.
The seed data in `tours.json` is for local trials. Set `TOUR_FILE` to use
another copy.
