# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## Run it

```bash
pip install -r requirements-dev.txt
pytest -q                      # 12 tests: the 3 given + 9 for search/dedupe/API
uvicorn app:app --reload       # then open http://127.0.0.1:8000/jobs?city=Pune&q=analyst
```

`GET /jobs` query params: `city` (any case or alias, e.g. `bangalore`), `q` (title contains, any case),
`fresher_only` (default `true`). Returns a JSON list, newest first. What changed and why: see `NOTES.md`.
